"""Prepare a hash-pinned Li–Hattrick-Simpers tape, keeping outcomes sealed through nominal qualification."""

import argparse
import ast
from collections import Counter
import csv
import json
from pathlib import Path

import numpy as np

from qualify_nominal import digest as hash_file, freeze


EXPERIMENT = 140
N_ROWS = 975
N_SITES = 27
SOURCE_SHA256 = "42722654902f03efde4e1d53284741033f4c43b77d7ba5ced29e4cf873c455fe"
ROSTER_SHA256 = "338556c75ad7136315dadb5a2a364842ba12d156742c813ba93b70621db2d9f7"
RADII_SHA256 = "1ad29ae71b4638ff83b9fac13cf00adf61fd87f6316b8e138f51b0372ffd79ce"
ELEMENTS = ("Al", "Co", "Cr", "Cu", "Fe", "Mn", "Ni", "Si")
NOMINAL_KEYS = ("x", "composition", "nominal_disorder")


def digest(path):
    return hash_file(path, "sha256")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def exact_public_roster(source):
    roster, receipt = freeze(source)
    keys = (receipt["source_sha256"], receipt["nominal_roster_sha256"], receipt["kmesh"], len(roster))
    if keys != (SOURCE_SHA256, ROSTER_SHA256, (4, 4, 4), N_ROWS):
        raise ValueError("the released source does not reproduce the fixed 975-recipe FCC27 roster")
    return roster, receipt


def public_features(roster, radii):
    composition = np.array([[dict(row["counts"]).get(symbol, 0) for symbol in ELEMENTS]
                            for row in roster], dtype=float) / N_SITES
    radius = np.array([radii[symbol] for symbol in ELEMENTS])
    mean = composition @ radius
    variance = ((radius[None, :] - mean[:, None]) ** 2 * composition).sum(axis=1)
    coefficient = np.sqrt(variance) / mean
    scaled = 0.5 * (coefficient - coefficient.min()) / np.ptp(coefficient)
    return dict(zip(NOMINAL_KEYS, (np.column_stack((composition, scaled)), composition, coefficient)))


def nominal(base, source, radii):
    roster, qualification = exact_public_roster(source)
    roster_file = base / "nominal_roster.json"
    qualification_file = base / "source_nominal_qualification.json"
    public_path = base / "nominal.npz"
    write(roster_file, roster)
    write(qualification_file, qualification)
    np.savez_compressed(public_path, **public_features(roster, radii))
    write(base / "nominal_input_receipt.json", {
        "experiment": EXPERIMENT, "source_sha256": SOURCE_SHA256, "radii_receipt_sha256": RADII_SHA256,
        "nominal_recipe_count": N_ROWS, "nominal_roster_file_sha256": digest(roster_file),
        "source_nominal_qualification_sha256": digest(qualification_file),
        "nominal_inputs_sha256": digest(public_path), "element_order": ELEMENTS,
        "common_feature_recipe": "eight nominal atom fractions, then 0.5 min–max-scaled nominal radius CV",
        "structure_values_opened": False, "target_values_opened": False,
    })


def approved_binding(base):
    registration, review = base / "registration.json", base / "PLAN_REVIEW.md"
    receipt_file = base / "nominal_input_receipt.json"
    receipt = read(receipt_file)
    stable = {"experiment": EXPERIMENT, "source_sha256": SOURCE_SHA256, "nominal_recipe_count": N_ROWS,
              "radii_receipt_sha256": RADII_SHA256, "nominal_inputs_sha256": digest(base / "nominal.npz"),
              "nominal_roster_file_sha256": digest(base / "nominal_roster.json"),
              "source_nominal_qualification_sha256": digest(base / "source_nominal_qualification.json")}
    preregistered = {**stable, "nominal_input_receipt_sha256": digest(receipt_file)}
    settings = read(registration)
    if (any(receipt.get(key) != value for key, value in stable.items())
            or any(settings.get(key) != value for key, value in preregistered.items())
            or not review.read_bytes().strip()):
        raise ValueError("passed review must bind the exact registered nominal source and features")
    return {**preregistered, "registration_sha256": digest(registration), "plan_review_sha256": digest(review)}


def snapshots(text):
    try:
        document = json.loads(text)
    except json.JSONDecodeError:
        document = ast.literal_eval(text)
    if not isinstance(document, dict):
        raise ValueError("the released snapshot is not a Pymatgen Structure mapping")
    lattice = document["lattice"]
    sites = document["sites"]
    if len(sites) != N_SITES or tuple(lattice.get("pbc", (True, True, True))) != (True, True, True):
        raise ValueError("snapshots must be the exact 27-site three-axis periodic VASP cells")
    if any(len(site["species"]) != 1 or site["species"][0]["occu"] != 1 for site in sites):
        raise ValueError("source sites must each have exactly one fully occupied species")
    species = [site["species"][0]["element"] for site in sites]
    cell = np.asarray(lattice["matrix"], dtype=float)
    fractional = np.asarray([site["abc"] for site in sites], dtype=float)
    if (cell.shape != (3, 3) or fractional.shape != (N_SITES, 3) or not np.isfinite(cell).all()
            or not np.isfinite(fractional).all() or np.linalg.det(cell) <= 0):
        raise ValueError("the source lacks a valid right-handed row-vector VASP cell and fractional positions")
    return cell, fractional, species


def readout(initial_text, relaxed_text, nominal_counts):
    from displacement import normalized_nonaffine

    initial_cell, initial_fractional, initial_species = snapshots(initial_text)
    relaxed_cell, relaxed_fractional, relaxed_species = snapshots(relaxed_text)
    if Counter(initial_species) != Counter(dict(nominal_counts)) or initial_species != relaxed_species:
        raise ValueError("ordered initial and relaxed site species must agree with the exact nominal recipe")
    value = normalized_nonaffine(initial_cell, relaxed_cell, initial_fractional, relaxed_fractional,
                                 initial_species, relaxed_species)
    if not np.isfinite(value) or value < 0:
        raise ValueError("invalid normalized nonaffine displacement")
    return value


def source_rows(source, roster):
    by_index = {row["source_index"]: row for row in roster}
    observed = {}
    csv.field_size_limit(5_000_000)
    with source.open(newline="", encoding="utf-8-sig") as stream:
        for index, row in enumerate(csv.DictReader(stream)):
            if index not in by_index:
                continue
            frozen = by_index[index]
            if row["fid"] != frozen["fid"] or row["reduced_formula"] != frozen["source_formula"]:
                raise ValueError("archived fid or nominal formula changed at the frozen row")
            try:
                structural_value = readout(row["structure_ini_as_dict"], row["structure_as_dict"], frozen["counts"])
            except (ValueError, KeyError, IndexError, TypeError, SyntaxError) as problem:
                raise ValueError(f"archived fid {frozen['fid']} failed paired geometry validation: {problem}") from None
            observed[index] = (structural_value, row["Ef_per_atom"])
    if len(observed) != N_ROWS:
        raise ValueError("missing exact selected source rows")
    return [observed[row["source_index"]] for row in roster]


def assemble(base, source, radii):
    binding = approved_binding(base)
    roster, _ = exact_public_roster(source)
    if json.loads(json.dumps(roster)) != read(base / "nominal_roster.json"):
        raise ValueError("published and frozen nominal compositions disagree")
    public = public_features(roster, radii)
    with np.load(base / "nominal.npz", allow_pickle=False) as tape:
        if set(tape.files) != set(public) or any(not np.array_equal(tape[key], arr) for key, arr in public.items()):
            raise ValueError("exact roster does not reconstruct registered public geometry")
    displacement, raw_energy = zip(*source_rows(source, roster))
    try:
        formation = np.asarray([float(value) for value in raw_energy])
    except ValueError:
        raise ValueError("an approved row lacks signed Ef_per_atom") from None
    if not np.isfinite(formation).all():
        raise ValueError("an approved row lacks finite Ef_per_atom")
    development = base / "development.npz"
    np.savez_compressed(development, **public, y=-1000.0 * formation,
                        nonaffine_displacement=np.array(displacement))
    write(base / "input_receipt.json", {**binding, "development_sha256": digest(development), "n_rows": N_ROWS,
                                      "property": "negative signed formation energy meV/atom",
                                      "structure": "dimensionless normalized nonaffine displacement on acquired records"})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("mode", choices=("nominal", "assemble"))
    parser.add_argument("--source", type=Path, required=True)
    args = parser.parse_args()
    radii_file = args.base / "radii_receipt.json"
    if digest(radii_file) != RADII_SHA256:
        raise ValueError("the frozen external Cordero radius receipt is required")
    radii = read(radii_file)["values_angstrom"]
    if args.mode == "nominal":
        nominal(args.base, args.source, radii)
    else:
        assemble(args.base, args.source, radii)
    print(f"E140 {args.mode}: {N_ROWS} exact fixed-protocol recipes")


if __name__ == "__main__":
    main()
