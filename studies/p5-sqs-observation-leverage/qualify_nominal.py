"""Freeze a fixed fcc, 27-ion, three-component SQS roster using nominal fields."""

import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path
import re


FILENAME = "hea.2023-04-06.complete.opaque.csv"
EXPECTED_BYTES = 452858376
PUBLISHER_MD5 = "4754d35ac163bb8804ef2f24ace659f7"
ELEMENTS = {"Al", "Co", "Cr", "Cu", "Fe", "Mn", "Ni", "Si"}
FORMULA = re.compile(r"([A-Z][a-z]?)([1-9][0-9]*)?|(\()|(\))([1-9][0-9]*)?")
SOURCE = "https://zenodo.org/api/records/10854500/files/hea.2023-04-06.csv/content"
MEASURED_COLUMNS = ("structure_ini_as_dict", "structure_as_dict", "Ef_per_atom")


def digest(path, method):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, method).hexdigest()


def counts(formula, chemical_system, ions):
    matches = list(FORMULA.finditer(formula))
    if "".join(match[0] for match in matches) != formula:
        raise ValueError(f"unsupported nominal formula syntax: {formula}")
    groups = [Counter()]
    seen = set()
    for match in matches:
        element, amount, start, end, group_amount = match.groups()
        if element:
            if element in seen:
                raise ValueError("duplicate element in reduced nominal formula")
            seen.add(element)
            groups[-1][element] = int(amount or 1)
        elif start:
            groups.append(Counter())
        elif end:
            if len(groups) == 1 or not groups[-1]:
                raise ValueError("unmatched or empty nominal formula group")
            members = groups.pop()
            groups[-1].update({name: count * int(group_amount or 1) for name, count in members.items()})
    if len(groups) != 1:
        raise ValueError("unclosed nominal formula group")
    reduced = groups[0]
    if (set(reduced) != set(chemical_system.split("-")) or len(reduced) != 3
            or not set(reduced).issubset(ELEMENTS)):
        raise ValueError("nominal chemical system and reduced integer formula disagree")
    factor, extra = divmod(ions, sum(reduced.values()))
    if not factor or extra:
        raise ValueError("nominal reduced composition cannot be expanded to the recorded fixed SQS size")
    return tuple((name, factor * count) for name, count in sorted(reduced.items()))


def nominal_scan(path):
    source_rows = 0
    rejected = Counter()
    groups = defaultdict(list)
    exact_ids = set()
    csv.field_size_limit(5_000_000)
    with path.open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.reader(stream)
        header = next(reader)
        locations = {name: index for index, name in enumerate(header)}
        for row in reader:
            source_rows += 1
            if len(row) != len(header):
                raise ValueError(f"malformed archive CSV row {source_rows}")
            index = source_rows - 1
            get = lambda name: row[locations[name]]
            if get("lattice").strip().lower() != "fcc" or get("NIONS") != "27" or get("nelements") != "3":
                continue
            fid = get("fid").strip()
            if not fid or fid in exact_ids:
                raise ValueError("duplicate or absent raw source record ID in the fixed nominal cohort")
            exact_ids.add(fid)
            composition = counts(get("reduced_formula"), get("chemical_system"), 27)
            kmesh = tuple(int(number) for number in get("kpt").split())
            if len(kmesh) != 3 or min(kmesh) <= 0:
                raise ValueError("missing exact positive recorded k point mesh")
            record = {"source_index": index, "fid": fid, "source_formula": get("reduced_formula"),
                      "chemical_system": get("chemical_system"), "counts": composition, "kmesh": kmesh}
            # These fields are checked only for nonempty source cells. Their contents are never interpreted here.
            record["required_fields_present"] = all(get(name).strip().lower() not in ("", "none", "nan", "null")
                                                    for name in MEASURED_COLUMNS)
            if not record["required_fields_present"]:
                rejected[kmesh] += 1
            groups[kmesh].append(record)
    return source_rows, groups, rejected


def freeze(path):
    if path.stat().st_size != EXPECTED_BYTES or digest(path, "md5") != PUBLISHER_MD5:
        raise ValueError("source bytes do not match the official Zenodo archive")
    n, groups, missing = nominal_scan(path)
    if not groups:
        raise ValueError("no fcc 27-ion three-component source rows")
    schemes = {mesh: len({row["counts"] for row in members}) for mesh, members in groups.items()}
    # Largest nominal unique composition count, lexicographic mesh tie. No content of measurement fields enters selection.
    mesh = min(groups, key=lambda choice: (-schemes[choice], choice))
    if missing[mesh] != 0:
        raise ValueError("a measured-field presence check failed in the largest nominal mesh group")
    selected = {}
    for row in sorted(groups[mesh], key=lambda member: (member["counts"], member["fid"], member["source_index"])):
        selected.setdefault(row["counts"], row)
    records = list(selected.values())
    chemistry = Counter(row["chemical_system"] for row in records)
    multiplicities = Counter(row["counts"] for row in groups[mesh])
    histogram = Counter(multiplicities.values())
    fid_shapes = Counter(re.sub(r"[a-zA-Z0-9]+", lambda token: f"<{len(token[0])}>", row["fid"])
                         for row in groups[mesh])
    receipt = {"source": SOURCE, "doi": "10.5281/zenodo.10854500", "publication": "10.1039/D4TA00982G",
               "source_bytes": path.stat().st_size, "source_md5": PUBLISHER_MD5, "source_sha256": digest(path, "sha256"),
               "release_rows": n, "rule": "nominal fcc, NIONS 27, three alloy elements, largest exact k-mesh by unique composition",
               "initial_lattice": "fcc", "NIONS": 27, "nelements": 3, "kmesh": mesh,
               "all_nominal_fcc27_ternary_rows": sum(map(len, groups.values())),
               "unique_compositions_by_kmesh": {" ".join(map(str, item)): count for item, count in sorted(schemes.items())},
               "rows_by_kmesh": {" ".join(map(str, item)): len(members) for item, members in sorted(groups.items())},
               "selected_nominal_rows_before_id_rule": len(groups[mesh]), "nominal_count": len(records),
               "multiplicity_handling": "use lexicographically first public fid for repeated nominal atom-count keys within mesh",
               "nominal_multiplicity_histogram": dict(sorted(histogram.items())),
               "nominal_compositions_with_at_least_m_rows": {
                   minimum: sum(count for replicas, count in histogram.items() if replicas >= minimum)
                   for minimum in (2, 4, 8, 20)},
               "source_id_token_shapes": dict(sorted(fid_shapes.items())),
               "all_selected_fields_present": list(MEASURED_COLUMNS), "chemical_system_n": len(chemistry),
               "composition_recipes_by_chemical_system": dict(sorted(chemistry.items())),
               "nominal_roster_sha256": hashlib.sha256(json.dumps(records, sort_keys=True, separators=(",", ":")).encode()).hexdigest()}
    return records, receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("--source", type=Path)
    args = parser.parse_args()
    rows, receipt = freeze(args.source or args.base / FILENAME)
    for name, obj in (("nominal_roster.json", rows), ("nominal_receipt.json", receipt)):
        (args.base / name).write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: v for key, v in receipt.items() if key != "composition_recipes_by_chemical_system"}, indent=2))


if __name__ == "__main__":
    main()
