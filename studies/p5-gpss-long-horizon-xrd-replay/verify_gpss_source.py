"""Qualify a pinned public GPSS archive without exposing objective values."""

from argparse import ArgumentParser
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
from hashlib import sha1, sha256
from json import dumps, loads
from math import isfinite
from pathlib import Path
import re
from urllib.parse import quote
from urllib.request import urlopen
from xml.etree import ElementTree


REPOSITORY = "CederGroupHub/alab_gpss_public"
COMMIT = "1be61e7751553d6725d9bd1825dabf7ced186101"
TREE = "3ec2147965bb7341886068184d61d3477efa809a"
RAW = f"https://raw.githubusercontent.com/{REPOSITORY}/{COMMIT}/"
INDEX = "data/dataset.json"
TARGET = "ionic_conductivity_room_temperature (S/cm)"
N = 352


def retrieve(url, limit):
    with urlopen(url, timeout=25) as response:
        data = response.read(limit + 1)
    if len(data) > limit:
        raise ValueError(f"Response exceeds the declared inspection size at {url}.")
    return data


def archive_blob(path, metadata):
    data = retrieve(RAW + quote(path, safe="/"), metadata["size"])
    digest = sha1(f"blob {len(data)}\0".encode("ascii") + data).hexdigest()
    if len(data) != metadata["size"] or digest != metadata["sha"]:
        raise ValueError(f"Published content does not match the pinned Git blob at {path}.")
    return data


def tag(element):
    return element.tag.rsplit("}", 1)[-1]


def child_number(element, name):
    matches = [item for item in element if tag(item) == name]
    if len(matches) != 1:
        raise ValueError(f"Require one {name} in diffraction axis.")
    return float(matches[0].text)


def diffraction_grid(data):
    root = ElementTree.fromstring(data)
    axes = [element for element in root.iter() if tag(element) == "positions" and element.get("axis") == "2Theta"]
    signals = [element for element in root.iter() if tag(element) in {"counts", "intensities"}]
    if len(axes) != 1 or len(signals) != 1 or axes[0].get("unit") != "deg":
        raise ValueError("Require one degree-valued 2θ scan and its measured signal.")
    axis, signal = axes[0], signals[0]
    if sorted(tag(item) for item in axis) != ["endPosition", "startPosition"]:
        raise ValueError("The 2θ grid must use implicit uniform start and end positions.")
    counts = [float(token) for token in signal.text.split()]
    bounds = child_number(axis, "startPosition"), child_number(axis, "endPosition")
    if (len(counts) < 661 or not all(isfinite(x) and x >= 0 for x in counts)
            or not any(x > 0 for x in counts) or not all(isfinite(x) for x in bounds) or bounds[1] <= bounds[0]):
        raise ValueError("Invalid intensity values or insufficient diffraction coverage.")
    return (*bounds, len(counts), signal.get("unit"))


def nominal_fractions(formula):
    token = re.compile(r"([A-Z][a-z]?)([0-9]+(?:\.[0-9]+)?|\.[0-9]+)?")
    amounts = {}
    end = 0
    for part in token.finditer(formula):
        if part.start() != end or part[1] in amounts:
            raise ValueError(f"Ambiguous nominal formula {formula}.")
        amounts[part[1]] = Fraction(part[2] or "1")
        end = part.end()
    if end != len(formula) or not amounts or any(value <= 0 for value in amounts.values()):
        raise ValueError(f"Unsupported nominal formula {formula}.")
    total = sum(amounts.values())
    return tuple(sorted((element, count / total) for element, count in amounts.items()))


def verify_source():
    tree = loads(retrieve(f"https://api.github.com/repos/{REPOSITORY}/git/trees/{TREE}?recursive=1", 4_000_000))
    if tree["sha"] != TREE or tree["truncated"]:
        raise ValueError("Incomplete or different public Git tree.")
    paths = {entry["path"]: entry for entry in tree["tree"] if entry["path"].startswith("data/")}
    folders = sorted(path for path, item in paths.items() if item["type"] == "tree" and path.count("/") == 1)
    data = archive_blob(INDEX, paths[INDEX])
    rows = sorted(loads(data), key=lambda row: row["sample_index"])
    if len(folders) != N or [r["sample_index"] for r in rows] != list(range(N)):
        raise ValueError("Expected 352 uniquely indexed syntheses and physical-sample folders.")
    counts = Counter()
    recipes = Counter()
    nominal_recipes = Counter()
    by_composition = {}
    records = []
    for row, folder in zip(rows, folders, strict=True):
        composition, temperature = row["composition"], row["synthesis_temperature"]
        if folder != f"data/{row['sample_index']:03}_{composition}" or not isinstance(temperature, (int, float)) or not isfinite(temperature):
            raise ValueError(f"Recipe identity or temperature differs at {folder}.")
        target = row[TARGET]
        counts["finite_positive_targets"] += int(isinstance(target, (int, float)) and isfinite(target) and target > 0)
        counts["finite_nonpositive_targets"] += int(isinstance(target, (int, float)) and isfinite(target) and target <= 0)
        counts["targets_with_batch_number"] += int(row["batch_number"] is not None)
        recipes[composition, temperature] += 1
        nominal_recipes[nominal_fractions(composition), temperature] += 1
        by_composition.setdefault(composition, set()).add(temperature)
        spectrum, impedance = (paths[f"{folder}/{name}"] for name in ("pattern.xrdml", "eis_data.csv"))
        if any(member["type"] != "blob" or member["size"] == 0 for member in (spectrum, impedance)):
            raise ValueError(f"Missing or empty measurement at {folder}.")
        records.append({"sample_id": row["sample_index"], "folder": folder, "temperature": temperature,
                        "spectrum_blob_sha1": spectrum["sha"], "eis_blob_sha1": impedance["sha"]})

    def inspect(record):
        path = record["folder"] + "/pattern.xrdml"
        return diffraction_grid(archive_blob(path, paths[path]))

    with ThreadPoolExecutor(max_workers=8) as pool:
        grids = list(pool.map(inspect, records))
    if len(set(grids)) != 1:
        raise ValueError("Native 2θ and signal grids differ across recipes.")
    common_window = list(grids[0][:2])
    for record, grid in zip(records, grids, strict=True):
        record["native_grid"] = grid
    return {
        "repository": f"https://github.com/{REPOSITORY}", "commit_sha1": COMMIT, "git_tree_sha1": TREE,
        "official_dataset": "https://zenodo.org/records/19396297", "indexed_samples": len(records),
        "metadata_sha256": sha256(data).hexdigest(), "schema": ["sample_index", "composition", "synthesis_temperature", TARGET, "batch_number", "provenance"],
        "distinct_recipe_keys": len(recipes), "repeated_recipe_keys": sum(n > 1 for n in recipes.values()),
        "distinct_nominal_stoichiometry_temperature_keys": len(nominal_recipes),
        "nominal_key_groups_with_multiple_samples": sum(n > 1 for n in nominal_recipes.values()),
        "distinct_composition_labels": len(by_composition),
        "compositions_at_multiple_temperatures": sum(len(t) > 1 for t in by_composition.values()),
        "temperature_setting_counts": dict(sorted(Counter(row["synthesis_temperature"] for row in rows).items())),
        "distinct_numbered_batches": len({row["batch_number"] for row in rows if row["batch_number"] is not None}),
        "native_grid_classes": [(*grid, count) for grid, count in sorted(Counter(grids).items())],
        "complete_native_xrd_verified": len(grids), "eis_files_in_pinned_inventory": len(records),
        "common_2theta_deg": common_window, **counts,
        "aggregation": "Recipe keys use exact published labels and temperatures. A second count normalizes nominal elemental fractions, which does not resolve hidden precursor identity or processing variables.",
        "scope": "Full raw XRD grid/literal-value audit and EIS blob inventory. The independent objective is the publisher's corrected index value. No optimum, fitted models or regret were computed.",
        "records": records,
    }


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    receipt = verify_source()
    with args.destination.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(dumps(receipt, indent=2, sort_keys=True, allow_nan=False) + "\n")
    print(dumps({key: value for key, value in receipt.items() if key not in {"records", "temperature_setting_counts"}}, indent=2))


if __name__ == "__main__":
    main()
