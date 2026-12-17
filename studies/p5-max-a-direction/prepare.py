"""Freeze public MAX recipes and build the separately reviewed source tape."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np


EXPERIMENT = 137
ROWS = 1298
SOURCE_SHA256 = "8b5b56c8b886918b8c40582ec35c3ab5b7bac4bc95c4a0e3baa323a20489dacb"
SOURCE_ROSTER_SHA256 = "e8fc983eef436c6dcb8f42d0ee5124723e28344015c450e6676e43482c2c5a28"
SOURCE_NOMINAL_RECEIPT_SHA256 = "cd5b3ad27a33777b16ac27b162fc32ecb3f084113da0dd76f9836c1b8a7fd58a"
RADII_REFERENCE = "10.1039/B801115J"
RADII_SOURCE = "https://gitlab.com/ase/ase/-/blob/6cb8784ac1056b7b897822ff7b763a323d92a543/ase/data/__init__.py"
RADII = {"Al": 1.21, "As": 1.19, "C": 0.76, "Cd": 1.44, "Cr": 1.39, "Ga": 1.22, "Ge": 1.20,
         "Hf": 1.75, "In": 1.42, "Mn": 1.39, "Mo": 1.54, "Nb": 1.64, "P": 1.07, "Pb": 1.46,
         "S": 1.05, "Sc": 1.70, "Si": 1.11, "Sn": 1.39, "Ta": 1.70, "Ti": 1.60, "Tl": 1.45,
         "V": 1.53, "W": 1.62, "Zr": 1.75}


def digest(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def recipe_metadata(base):
    roster_path = base / "nominal_roster.json"
    original_receipt = base / "source_nominal_receipt.json"
    if digest(roster_path) != SOURCE_ROSTER_SHA256 or digest(original_receipt) != SOURCE_NOMINAL_RECEIPT_SHA256:
        raise ValueError("public MAX precursor roster or original source receipt changed")
    rows = read(roster_path)
    if (len(rows) != ROWS or len({row["id"] for row in rows}) != ROWS
            or len({tuple(row["key"]) for row in rows}) != ROWS
            or [row["key"] for row in rows] != sorted(row["key"] for row in rows)):
        raise ValueError("missing unique canonical MAX source keys")
    for row in rows:
        m1, m2, a = row["key"]
        if (m1 == m2 or row["source_m1_m2"] != [m1, m2] or row["cell_atoms"] != 12
                or row["nominal_composition"] != {m1: 2.0, m2: 1.0, a: 1.0, "C": 2.0}
                or row["kpoints"] != [18, 18, 3] or row["cutoff_ev"] != 500 or row["xc"] != "PE"):
            raise ValueError("MAX nominal formula or uniform calculation protocol changed")
    return rows


def encode(rows):
    keys = [row["key"] for row in rows]
    roles = list(zip(*keys))
    vocab = [sorted(set(role)) for role in roles]
    if [len(role) for role in vocab] != [11, 11, 12] or vocab[0] != vocab[1]:
        raise ValueError("unexpected nominal MAX role catalog")
    indicators = [np.array([[float(value == atom) for atom in symbols] for value in role])
                  for role, symbols in zip(roles, vocab)]
    radii = np.array([[RADII[atom] for atom in key] for key in keys])
    minima, span = radii.min(axis=0), np.ptp(radii, axis=0)
    x = np.column_stack([*indicators, 0.5 * (radii - minima) / span])
    families = sorted({tuple(key[:2]) for key in keys})
    family_ids = {pair: index for index, pair in enumerate(families)}
    metals = {atom: index for index, atom in enumerate(vocab[0])}
    arrays = {
        "x": x, "family": np.array([family_ids[tuple(key[:2])] for key in keys]),
        "m1": np.array([metals[key[0]] for key in keys]), "m2": np.array([metals[key[1]] for key in keys]),
        "radius_a": radii[:, 2], "radius_m1": radii[:, 0], "is_al": np.array(roles[2]) == "Al",
        "source_ids": np.array([row["id"] for row in rows]), "nominal_keys": np.array(keys),
    }
    return arrays, families, vocab, minima, span


def nominal(base, rows):
    arrays, families, vocab, minima, span = encode(rows)
    family_idx, anchors = arrays["family"], arrays["is_al"]
    valid = np.sort(family_idx[anchors])
    if len(families) != 110 or len(valid) != len(np.unique(valid)) or len(valid) != 107:
        raise ValueError("published Al anchor family count changed")
    by_family = {}
    for index, pair in enumerate(families):
        family_rows = family_idx == index
        alternatives = family_rows & ~anchors
        radii_delta = arrays["radius_a"][alternatives] - RADII["Al"]
        same_role = sum(other != index and (families[other][0] == pair[0] or families[other][1] == pair[1]) for other in valid)
        by_family[str(index)] = {"ordered_metals": pair, "count": int(family_rows.sum()),
                                 "has_al": bool((family_rows & anchors).any()), "nonal_above_al_radius": int((radii_delta > 0).sum()),
                                 "nonal_below_al_radius": int((radii_delta < 0).sum()), "eligible_same_role_donor_anchors": int(same_role)}
    path = base / "nominal.npz"
    np.savez_compressed(path, **arrays)
    receipt = {"experiment": EXPERIMENT, "source_sha256": SOURCE_SHA256, "n_rows": ROWS, "nominal_feature_count": arrays["x"].shape[1],
               "nominal_metadata_sha256": SOURCE_NOMINAL_RECEIPT_SHA256, "nominal_roster_file_sha256": SOURCE_ROSTER_SHA256,
               "nominal_inputs_sha256": digest(path), "radius_doi": RADII_REFERENCE, "radius_table_ase": RADII_SOURCE,
               "radii_angstrom": RADII, "radius_minima": minima.tolist(), "radius_spans": span.tolist(), "role_catalogue": vocab,
               "anchor_families": len(valid), "unanchored_families": len(families)-len(valid),
               "eligible_anchor_family_rows": int(np.isin(family_idx, valid).sum()), "families": by_family}
    write(base / "nominal_input_receipt.json", receipt)


def assembly_binding(base):
    registration = base / "registration.json"
    review = base / "PLAN_REVIEW.md"
    nominal_path = base / "nominal.npz"
    input_receipt = base / "nominal_input_receipt.json"
    support = base / "nominal_support_receipt.json"
    settings = read(registration)
    registered = {"experiment": EXPERIMENT, "source_sha256": SOURCE_SHA256,
                  "nominal_metadata_sha256": SOURCE_NOMINAL_RECEIPT_SHA256, "nominal_recipe_count": ROWS,
                  "nominal_inputs_sha256": digest(nominal_path), "nominal_input_receipt_sha256": digest(input_receipt),
                  "nominal_support_receipt_sha256": digest(support)}
    if any(settings.get(key) != value for key, value in registered.items()) or not review.read_bytes().strip():
        raise ValueError("approved registration/review does not bind the exact source and nominal geometry")
    return {**registered, "registration_sha256": digest(registration), "plan_review_sha256": digest(review)}


def site_elements(blob, begin, required):
    """Verify published bond site identities without decoding atomic coordinates."""
    from qualify import object_fields, value_end, value_start

    sites = next((low for name, low, _ in object_fields(blob, begin) if name == "sites"), None)
    if sites is None or blob[sites:sites + 1] != b"[":
        raise ValueError("the public MAX structure has no source site data")
    result = {}
    cursor = value_start(blob, sites + 1)
    for index in range(12):
        end = value_end(blob, cursor)
        if index in required:
            low, high = next((lo, hi) for key, lo, hi in object_fields(blob, cursor) if key == "species")
            entry = json.loads(blob[low:high])
            if len(entry) != 1 or entry[0]["occu"] != 1:
                raise ValueError("published Al bond endpoints must have single unit-occupancy species")
            result[index] = entry[0]["element"]
        cursor = value_start(blob, end)
        if blob[cursor:cursor + 1] != (b"]" if index == 11 else b","):
            raise ValueError("source structure differs from the fixed 12-site n=2 protocol")
        cursor = value_start(blob, cursor + 1)
    return result


def selected_values(blob, column, ids):
    from qualify import object_fields

    values = {row_id: json.loads(blob[low:high]) for row_id, low, high in object_fields(blob, column) if row_id in ids}
    if values.keys() != ids or any(type(value) not in (int, float) or not np.isfinite(value) for value in values.values()):
        raise ValueError("exact archive query contains missing, malformed or nonfinite required source fields")
    return values


def reconstruct_source(blob, rows):
    from qualify import object_fields, value_start

    columns = {key: low for key, low, _ in object_fields(blob, value_start(blob, 0))}
    anchor_rows = {row["id"]: row for row in rows if row["key"][2] == "Al"}
    validated = set()
    for row_id, low, _ in object_fields(blob, columns["structure"]):
        if row_id not in anchor_rows:
            continue
        role = anchor_rows[row_id]["key"][0]
        if site_elements(blob, low, {3, 6}) != {3: role, 6: "Al"}:
            raise ValueError(f"publisher r_MA does not join the prespecified outer-metal–Al species for source {row_id}")
        validated.add(row_id)
    if len(validated) != 107 or validated != anchor_rows.keys():
        raise ValueError("incomplete physical site identity verification for all eligible Al anchors")
    validated_bonds = selected_values(blob, columns["r_MA"], validated)
    if any(value <= 0 for value in validated_bonds.values()):
        raise ValueError("a required Al anchor has a nonpositive published bond distance")
    if any(RADII[record["key"][0]] + RADII["Al"] <= 0 for record in anchor_rows.values()):
        raise ValueError("a required Al anchor has an invalid nominal normalization")

    ids = {row["id"] for row in rows}
    energy = selected_values(blob, columns["formation_energy_per_atom"], ids)
    reward = np.array([-1000.0 * energy[row["id"]] for row in rows])
    bond_ma = np.array([validated_bonds.get(row["id"], np.nan) for row in rows])
    return reward, bond_ma


def assemble(base, rows, source_path):
    binding = assembly_binding(base)
    if digest(source_path) != SOURCE_SHA256:
        raise ValueError("the approved immutable publisher archive is required")
    with np.load(base / "nominal.npz", allow_pickle=False) as bank:
        arrays = {key: bank[key] for key in bank.files}
    reconstructed, _, _, _, _ = encode(rows)
    if arrays.keys() != reconstructed.keys() or any(not np.array_equal(arrays[key], value) for key, value in reconstructed.items()):
        raise ValueError("nominal input arrays differ from the independently verified public recipe metadata")
    reward, bond_ma = reconstruct_source(source_path.read_bytes(), rows)
    al = arrays["is_al"]
    if not np.all(np.isfinite(reward)) or not np.all(np.isfinite(bond_ma[al])) or not np.all(np.isnan(bond_ma[~al])):
        raise ValueError("physical marker presence is inconsistent with the paid-Al-only design")
    output = base / "development.npz"
    np.savez_compressed(output, **arrays, y=reward, bond_ma=bond_ma)
    write(base / "input_receipt.json", {**binding, "n_rows": len(rows), "n_al_bond_rows": int(al.sum()),
                                      "development_sha256": digest(output), "property_unit": "meV/atom",
                                      "property": "negative signed published formation energy per atom",
                                      "anchor_bond": "published relaxed r_MA at checked sites 3 and 6, in angstrom"})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("mode", choices=("nominal", "assemble"))
    parser.add_argument("--source", type=Path)
    args = parser.parse_args()
    rows = recipe_metadata(args.base)
    if args.mode == "nominal":
        nominal(args.base, rows)
    else:
        if args.source is None:
            parser.error("approved assembly requires the exact sealed public source path")
        assemble(args.base, rows, args.source)
    print(f"E137 {args.mode}: {len(rows)} exact public recipes")


if __name__ == "__main__":
    main()
