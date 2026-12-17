"""Reuse the frozen E137 MAX bank with a reviewed all-row M–A bond tape."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from qualify import object_fields, value_end, value_start


EXPERIMENT = 138
ROWS = 1298
SOURCE_SHA256 = "8b5b56c8b886918b8c40582ec35c3ab5b7bac4bc95c4a0e3baa323a20489dacb"
E137_ASSETS = {
    "nominal_roster.json": ("nominal_roster_file_sha256", "e8fc983eef436c6dcb8f42d0ee5124723e28344015c450e6676e43482c2c5a28"),
    "source_nominal_receipt.json": ("nominal_metadata_sha256", "cd5b3ad27a33777b16ac27b162fc32ecb3f084113da0dd76f9836c1b8a7fd58a"),
    "nominal.npz": ("nominal_inputs_sha256", "d67af7a58c69b70b306ca63529f81036ae05309f8a0040f6be3ce98986d5fe8a"),
    "nominal_input_receipt.json": ("nominal_input_receipt_sha256", "544185ce634fc8761ad530bd299f8c01ac58d5c256601d399e79f77bb937d512"),
    "e137_nominal_support_receipt.json": ("e137_nominal_support_receipt_sha256", "ec3d38e5d0e353781f528092bbbc386b41bff55c04a93b3bfc04bdde284c1e65"),
}


def digest(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def nominal_inputs(base):
    pins = {}
    for name, (key, expected) in E137_ASSETS.items():
        if digest(base / name) != expected:
            raise ValueError(f"exact inherited public MAX metadata changed: {name}")
        pins[key] = expected
    rows = read(base / "nominal_roster.json")
    source = read(base / "source_nominal_receipt.json")
    required = ("structure", "r_MA", "formation_energy_per_atom")
    if (source["source_sha256"] != SOURCE_SHA256 or source["uniform_recipe_count"] != ROWS
            or any(source["present_rows_per_outcome_column"][field] != ROWS for field in required)):
        raise ValueError("the metadata-only receipt does not qualify exact presence of every required field")
    with np.load(base / "nominal.npz", allow_pickle=False) as bank:
        if {"y", "bond_ma"} & set(bank.files):
            raise ValueError("the inherited nominal matrix must contain no source outcomes")
        public = {key: bank[key] for key in bank.files}
    if (len(rows) != ROWS or len({row["id"] for row in rows}) != ROWS
            or len({tuple(row["key"]) for row in rows}) != ROWS or public["x"].shape != (ROWS, 37)
            or not np.array_equal(public["source_ids"], [row["id"] for row in rows])
            or not np.array_equal(public["nominal_keys"], [row["key"] for row in rows])):
        raise ValueError("inherited nominal source rows do not match the archived recipe matrix")
    return rows, public, pins


def approved_binding(base, pins):
    registry = base / "registration.json"
    review = base / "PLAN_REVIEW.md"
    registered = {"experiment": EXPERIMENT, "source_sha256": SOURCE_SHA256, "nominal_recipe_count": ROWS, **pins,
                  "nominal_support_receipt_sha256": digest(base / "nominal_support_receipt.json")}
    settings = read(registry)
    if any(settings.get(key) != value for key, value in registered.items()) or not review.read_bytes().strip():
        raise ValueError("registration or independent review does not bind this exact inherited public tape")
    return {**registered, "registration_sha256": digest(registry), "plan_review_sha256": digest(review)}


def site_species(blob, location):
    """Read source categories at the author's distance endpoints only."""
    sites = next((lo for key, lo, _ in object_fields(blob, location) if key == "sites"), None)
    if sites is None or blob[sites:sites + 1] != b"[":
        raise ValueError("no ordered sites in the author's distance source")
    start = value_start(blob, sites + 1)
    result = []
    for i in range(12):
        end = value_end(blob, start)
        if i in (3, 6):
            low, high = next((lo, hi) for key, lo, hi in object_fields(blob, start) if key == "species")
            site = json.loads(blob[low:high])
            if len(site) != 1 or site[0]["occu"] != 1:
                raise ValueError("the published ordered bond endpoints require unit occupancy")
            result.append(site[0]["element"])
        delimiter = value_start(blob, end)
        if blob[delimiter:delimiter + 1] != (b"]" if i == 11 else b","):
            raise ValueError("the observed structure does not contain the fixed 12-site ordered carbide cell")
        start = value_start(blob, delimiter + 1)
    return tuple(result)


def numeric_column(blob, start, expected):
    values = {}
    for source_id, low, high in object_fields(blob, start):
        if source_id not in expected:
            continue
        value = json.loads(blob[low:high])
        if source_id in values or type(value) not in (int, float) or not np.isfinite(value):
            raise ValueError("invalid numeric value or duplicate archived recipe ID")
        values[source_id] = value
    if values.keys() != expected:
        raise ValueError("required archive field lacks an exact roster row")
    return values


def observed_arrays(blob, rows):
    columns = {key: low for key, low, _ in object_fields(blob, value_start(blob, 0))}
    roles = {row["id"]: (row["key"][0], row["key"][2]) for row in rows}
    checked = set()
    for source_id, start, _ in object_fields(blob, columns["structure"]):
        if source_id not in roles:
            continue
        if source_id in checked or site_species(blob, start) != roles[source_id]:
            raise ValueError(f"published r_MA does not join exact majority metal to actual A for source {source_id}")
        checked.add(source_id)
    if checked != roles.keys():
        raise ValueError("failed to verify physical bond roles on every admitted public row")
    distance = numeric_column(blob, columns["r_MA"], checked)
    if any(value <= 0 for value in distance.values()):
        raise ValueError("publisher r_MA must be a strictly positive distance in angstrom")
    formation = numeric_column(blob, columns["formation_energy_per_atom"], checked)
    order = [row["id"] for row in rows]
    return np.array([-1000 * formation[key] for key in order]), np.array([distance[key] for key in order])


def assemble(base, source_path, rows, public, pins):
    binding = approved_binding(base, pins)
    if digest(source_path) != SOURCE_SHA256:
        raise ValueError("the exact public E137 source artifact is required")
    y, bond = observed_arrays(source_path.read_bytes(), rows)
    path = base / "development.npz"
    np.savez_compressed(path, **public, y=y, bond_ma=bond)
    write(base / "input_receipt.json", {
        **binding, "development_sha256": digest(path), "n_rows": len(rows), "n_bond_rows": len(bond),
        "n_new_non_al_bond_rows": int((~public["is_al"]).sum()),
        "source_field": "r_MA in angstrom at checked ordered-cell sites (3,6)",
        "target_field": "negative signed formation_energy_per_atom expressed in meV/atom",
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("mode", choices=("nominal", "assemble"))
    parser.add_argument("--source", type=Path)
    args = parser.parse_args()
    rows, public, pins = nominal_inputs(args.base)
    if args.mode == "assemble":
        if args.source is None:
            parser.error("approved assembly requires the immutable public E137 source archive path")
        assemble(args.base, args.source, rows, public, pins)
    print(f"E138 {args.mode}: {len(rows)} exact inherited public recipes")


if __name__ == "__main__":
    main()
