"""Bind a nominal Castelli O2N roster before loading reviewed structure and energy."""

import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re

import numpy as np

from archive_index import archive_rows, items


EXPERIMENT = 139
ROWS = 1378
SOURCE_SHA256 = "fc8b44d7213515f9bc2ef3a5a5d3e4b946b321c1311f14c8be31f857b61b10d7"
RADII_SHA256 = "1ad29ae71b4638ff83b9fac13cf00adf61fd87f6316b8e138f51b0372ffd79ce"
FORMULA = re.compile(r"([A-Z][a-z]?)([A-Z][a-z]?)O2N")
SHELL_COUNTS = np.array([8, 4, 4, 2])
ALPHA = np.array([1 / np.sqrt(2), 1 / np.sqrt(2), 1 / 2, 1 / 2])
WEIGHT = SHELL_COUNTS / SHELL_COUNTS.sum()


def digest(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def official_rows(path):
    if digest(path) != SOURCE_SHA256:
        raise ValueError("the exact verified Castelli source release is required")
    blob, columns, spans = archive_rows(path)
    if len(spans) != 18928 or not {"formula", "structure", "e_form"}.issubset(columns):
        raise ValueError("Castelli source schema differs from the original archive")
    return blob, columns, spans


def nominal_rows(blob, columns, spans, radii):
    choices = defaultdict(dict)
    for source_id, (begin, _) in spans.items():
        entries = list(items(blob, begin))
        if len(entries) != len(columns):
            raise ValueError("published row has an unexpected number of fields")
        formula = json.loads(blob[slice(*entries[columns["formula"]])])
        match = FORMULA.fullmatch(formula)
        if match is None:
            continue
        ordering = match.groups()
        unordered = tuple(sorted(ordering))
        if ordering in choices[unordered]:
            raise ValueError("source duplicates a nominal A/B ordered O2N formula")
        choices[unordered][ordering] = {"source_id": source_id, "formula": formula, "roles": list(ordering)}
    if len(choices) != ROWS or sum(map(len, choices.values())) != 2704:
        raise ValueError("source O2N cohort does not match the frozen study size")
    selected = []
    for pair, records in choices.items():
        if set(records) != {pair, pair[::-1]}:
            raise ValueError("both ordered cation records are required for heterogeneous formulas")
        convention = tuple(sorted(pair, key=lambda element: (-radii[element], element)))
        selected.append(records[convention])
    return sorted(selected, key=lambda row: row["roles"])


def features(rows, radii):
    role_names = list(zip(*(row["roles"] for row in rows)))
    vocab = [sorted(set(names)) for names in role_names]
    onehot = [np.array([[float(name == atom) for atom in allowed] for name in names])
              for names, allowed in zip(role_names, vocab)]
    role_radius = np.array([[radii[atom] for atom in row["roles"]] for row in rows])
    nominal_bonds = np.repeat(role_radius, 2, axis=1) + [radii["O"], radii["N"], radii["O"], radii["N"]]
    a0 = nominal_bonds @ (WEIGHT * ALPHA) / (WEIGHT @ ALPHA ** 2)
    q0 = (a0[:, None] * ALPHA - nominal_bonds) ** 2 @ WEIGHT
    continuous = np.column_stack((role_radius, q0))
    x = np.column_stack((*onehot, 0.5 * (continuous - continuous.min(axis=0)) / np.ptp(continuous, axis=0)))
    code = {name: idx for idx, name in enumerate(vocab[0])}
    return {"x": x, "a_element": np.array([code[name] for name in role_names[0]]), "nominal_bonds": nominal_bonds,
            "source_ids": np.array([row["source_id"] for row in rows]), "nominal_keys": np.array([row["roles"] for row in rows]),
            "nominal_a0": a0, "nominal_q0": q0}, vocab


def nominal(base, source_path, radii):
    blob, columns, spans = official_rows(source_path)
    rows = nominal_rows(blob, columns, spans, radii)
    public, catalog = features(rows, radii)
    roster_path, dataset = base / "nominal_roster.json", base / "nominal.npz"
    write(roster_path, rows)
    np.savez_compressed(dataset, **public)
    counts = Counter(row["roles"][0] for row in rows)
    write(base / "nominal_input_receipt.json", {
        "experiment": EXPERIMENT, "source_sha256": SOURCE_SHA256, "radii_receipt_sha256": RADII_SHA256,
        "nominal_recipe_count": ROWS, "nominal_ordered_source_rows": 2704, "nominal_roster_file_sha256": digest(roster_path),
        "nominal_inputs_sha256": digest(dataset), "nominal_feature_count": public["x"].shape[1], "role_catalog": catalog,
        "nominal_a_role_group_sizes": counts, "nominal_a_groups_with_same_role_neighbor": sum(n >= 2 for n in counts.values()),
        "nominal_role_rule": "assign larger Cordero covalent radius to A; tie by alphabetically first symbol; select exact ordered source formula",
        "descriptor_normalization": {"shell_counts": SHELL_COUNTS.tolist(), "cubic_distance_factor": ALPHA.tolist()},
        "target_values_opened": False, "structure_values_opened": False,
    })


def approved_binding(base):
    registration = base / "registration.json"
    plan = base / "PLAN_REVIEW.md"
    receipt = base / "nominal_input_receipt.json"
    recorded = read(receipt)
    expected = {"experiment": EXPERIMENT, "source_sha256": SOURCE_SHA256, "radii_receipt_sha256": RADII_SHA256,
                "nominal_recipe_count": ROWS, "nominal_roster_file_sha256": digest(base / "nominal_roster.json"),
                "nominal_inputs_sha256": digest(base / "nominal.npz")}
    settings = read(registration)
    preregistered = {**expected, "nominal_input_receipt_sha256": digest(receipt)}
    if (any(recorded.get(key) != value for key, value in expected.items())
            or any(settings.get(key) != value for key, value in preregistered.items()) or not plan.read_bytes().strip()):
        raise ValueError("approved registration and plan review must bind the exact outcome-blind inputs")
    return {**preregistered, "registration_sha256": digest(registration), "plan_review_sha256": digest(plan)}


def cubic_length(structure, roles, source_id):
    sites = structure["sites"]
    if len(sites) != 5:
        raise ValueError(f"source {source_id} is not the required five-atom perovskite cell")
    if any(len(site["species"]) != 1 or site["species"][0]["occu"] != 1 for site in sites):
        raise ValueError(f"source {source_id} has a partially occupied archived site")
    symbols = [site["species"][0]["element"] for site in sites]
    if Counter(symbols) != Counter([*roles, "O", "O", "N"]):
        raise ValueError(f"source {source_id} does not contain the exact nominal A/B/O2N stoichiometry")
    lattice = np.array(structure["lattice"]["matrix"], dtype=float)
    if lattice.shape != (3, 3) or not np.isfinite(lattice).all():
        raise ValueError(f"source {source_id} has invalid published lattice vectors")
    gram = lattice @ lattice.T
    a_squared = float(np.trace(gram) / 3)
    if a_squared <= 0 or not np.allclose(gram, np.eye(3)*a_squared, rtol=1e-7, atol=1e-7):
        raise ValueError(f"source {source_id} is not a single conventional cubic cell")
    return np.sqrt(a_squared)


def assemble(base, source_path, radii):
    binding = approved_binding(base)
    blob, columns, spans = official_rows(source_path)
    rows = read(base / "nominal_roster.json")
    if rows != nominal_rows(blob, columns, spans, radii):
        raise ValueError("reviewed nominal row roster differs from the exact public release")
    with np.load(base / "nominal.npz", allow_pickle=False) as bank:
        public = {key: bank[key] for key in bank.files}
    reconstructed, _ = features(rows, radii)
    if reconstructed.keys() != public.keys() or any(not np.array_equal(public[key], value) for key, value in reconstructed.items()):
        raise ValueError("approved public arrays do not match the exact nominal roster")
    cells = []
    row_spans = [list(items(blob, spans[row["source_id"]][0])) for row in rows]
    for row, bounds in zip(rows, row_spans):
        structure = json.loads(blob[slice(*bounds[columns["structure"]])])
        cells.append(cubic_length(structure, row["roles"], row["source_id"]))
    raw = [json.loads(blob[slice(*bounds[columns["e_form"]])]) for bounds in row_spans]
    if any(type(value) not in (float, int) or not np.isfinite(value) for value in raw):
        raise ValueError("an approved Castelli row lacks finite signed e_form (eV per five-atom cell)")
    path = base / "development.npz"
    np.savez_compressed(path, **public, y=-1000.0 * np.array(raw) / 5, lattice_a=np.array(cells))
    write(base / "input_receipt.json", {**binding, "development_sha256": digest(path), "n_rows": len(rows),
                                      "property": "negative signed published formation energy in meV/atom",
                                      "structure": "single positive conventional cubic lattice parameter in angstrom"})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("mode", choices=("nominal", "assemble"))
    parser.add_argument("--source", type=Path, required=True)
    args = parser.parse_args()
    radii_path = args.base / "radii_receipt.json"
    if digest(radii_path) != RADII_SHA256:
        raise ValueError("the frozen external Cordero radius receipt is required")
    radii = read(radii_path)["values_angstrom"]
    if args.mode == "nominal":
        nominal(args.base, args.source, radii)
    else:
        assemble(args.base, args.source, radii)
    print(f"E139 {args.mode}: {ROWS} exact O2N recipes")


if __name__ == "__main__":
    main()
