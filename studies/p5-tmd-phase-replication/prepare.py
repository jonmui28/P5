"""Prepare E143 from a sealed publisher index and exact nominal phase pairs."""

import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction
import hashlib
from itertools import combinations
import json
from pathlib import Path
import re
import sqlite3

import numpy as np

from phase_geometry import H_LIKE, T_LIKE, THRESHOLDS, UNKNOWN, classify
from seal_source import MEMBERS


EXPERIMENT, ROWS, N_ATOMS, N_METAL = 143, 126, 48, 16
PHASES = ("1T", "2H")
ELEMENTS = ("Hf", "Mo", "Nb", "S", "Se", "Ta", "Te", "Ti", "V", "W")
ATOMIC_NUMBERS = dict(zip(ELEMENTS, (72, 42, 41, 16, 34, 73, 52, 22, 23, 74), strict=True))
VALENCE = (4, 6, 5, 6, 6, 5, 6, 4, 5, 6)
INDEX_PREFIX = "MXY_DB/datasets/VASP_structural_relaxations/"
ROSTER_SHA256 = "a58499745376b21bdbac2c6e3b620b461f5426713f1ee68f8e1020895db1ca94"
RADII_SHA256 = "4f9598129d9a9c758174db4e5be4f371803f69118da61794509222510c002895"
GEOMETRY = "geometry_classification_receipt.json"
INTERNAL = "geometry_phase_tape.evaluator.npz"
LABELS = {UNKNOWN: "unknown", T_LIKE: "T-like", H_LIKE: "H-like"}


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n")


def recipe_counts(record):
    lower, higher = re.findall(r"[A-Z][a-z]*", record["chalcogen_pair"])
    dopant = N_METAL * Fraction(str(record["delta"]))
    if dopant.denominator != 1 or not 0 < dopant < 2 * N_METAL:
        raise ValueError("expected exact nominal integer 48-atom stoichiometry")
    return {record["metal"]: N_METAL, lower: int(dopant), higher: int(2 * N_METAL - dopant)}


def roster(base):
    path = base / "nominal_roster.json"
    if digest(path) != ROSTER_SHA256:
        raise ValueError("expected the exact outcome-blind MXY_DB pair roster")
    rows = read(path)["records"]
    if (len(rows) != ROWS or len({tuple(sorted(recipe_counts(row).items())) for row in rows}) != ROWS
            or len({row["source"][phase]["path"] for row in rows for phase in PHASES}) != 2 * ROWS):
        raise ValueError("nominal MXY_DB pairs are not exact and unique")
    return rows


def features(rows, radii):
    counts = [recipe_counts(row) for row in rows]
    composition = np.array([[row.get(symbol, 0) for symbol in ELEMENTS] for row in counts]) / N_ATOMS
    r = np.array([radii[element] for element in ELEMENTS])
    mean = composition @ r
    cv = np.sqrt((composition * (r - mean[:, None]) ** 2).sum(axis=1)) / mean
    vec = composition @ np.asarray(VALENCE)
    descriptors = np.column_stack((cv, vec))
    scaled = 0.5 * (descriptors - descriptors.min(axis=0)) / np.ptp(descriptors, axis=0)
    return {"x": np.column_stack((composition, scaled)), "composition": composition, "vec": vec,
            "source_ids": np.array([[row["source"][phase]["path"] for phase in PHASES] for row in rows])}


def verify_sealed(base):
    path = base / "sealed_source_receipt.json"
    provenance = read(path)
    members = provenance["members"]
    if set(members) != set(MEMBERS):
        raise ValueError("sealed receipt has wrong publisher members")
    for local, (expected_path, expected_crc) in MEMBERS.items():
        source = base / local
        row = members[local]
        if (row["publisher_member"] != expected_path or row["archive_member_crc32"] != f"{expected_crc:08x}"
                or source.stat().st_size != row["bytes"] or digest(source) != row["sha256"]):
            raise ValueError(f"sealed publisher member differs from receipt: {local}")
    return digest(path)


def bindings(base):
    return {"experiment": EXPERIMENT, "n_rows": ROWS, "source_sha256": verify_sealed(base),
            "nominal_roster_file_sha256": ROSTER_SHA256, "radii_receipt_sha256": RADII_SHA256,
            "nominal_inputs_sha256": digest(base / "nominal.npz"), "prepare_sha256": digest(base / "prepare.py"),
            "phase_geometry_sha256": digest(base / "phase_geometry.py")}


def nominal(base, rows, radii):
    np.savez_compressed(base / "nominal.npz", **features(rows, radii))
    write(base / "nominal_input_receipt.json", {**bindings(base), "element_order": ELEMENTS, "parent_order": PHASES,
          "valence_electrons": VALENCE, "geometry_decoded": False, "energy_values_decoded": False})


def approved_binding(base):
    stable = bindings(base)
    nominal_receipt = base / "nominal_input_receipt.json"
    settings_file = base / "registration.json"
    review = base / "PLAN_REVIEW.md"
    recorded, settings = read(nominal_receipt), read(settings_file)
    preregistered = {**stable, "nominal_input_receipt_sha256": digest(nominal_receipt)}
    if (any(recorded.get(key) != val for key, val in stable.items())
            or any(settings.get(key) != val for key, val in preregistered.items()) or not review.read_bytes().strip()):
        raise ValueError("independent plan review must pin the exact sealed source, nominal inputs and geometry code")
    return {**preregistered, "registration_sha256": digest(settings_file), "plan_review_sha256": digest(review)}


def numeric_key(counts):
    return tuple(sorted((ATOMIC_NUMBERS[atom], count) for atom, count in counts.items()))


def table_index(base, energy_paths=()):
    results = {}
    composition_paths = defaultdict(list)
    with (base / "structural_index.sealed.csv").open(newline="", encoding="utf-8-sig") as source:
        for row in csv.DictReader(source):
            file = INDEX_PREFIX + row["structural_relaxation"].removeprefix("./")
            branch, metal = row["polytype"], row["M"]
            counts = {metal: N_METAL}
            for chalcogen in ("S", "Se", "Te"):
                n_sites = N_METAL * Fraction(row[f"{chalcogen}_delta"])
                if n_sites.denominator != 1:
                    raise ValueError("publisher index has invalid nominal stoichiometry")
                if n_sites:
                    counts[chalcogen] = int(n_sites)
            key = numeric_key(counts)
            if sum(counts.values()) != N_ATOMS or branch not in PHASES or file in results:
                raise ValueError("publisher index does not have exact nominal 48-site identifiers")
            results[file] = (branch, key, row["Eform"] if file in energy_paths else None)
            composition_paths[branch, key].append(file)
    return results, composition_paths


def database_index(database):
    atomic = defaultdict(list)
    for source_id, element, number in database.execute("SELECT id,Z,n FROM species ORDER BY id,Z"):
        atomic[source_id].append((element, number))
    mapping = defaultdict(list)
    for source_id, counts in atomic.items():
        mapping[tuple(counts)].append(source_id)
    total = database.execute("SELECT count(*) FROM systems").fetchone()[0]
    if total != len(atomic):
        raise ValueError("ASE source element catalog does not cover every published relaxed record")
    return mapping, total


def check_compact_phase_catalog(table, phase, database_counts):
    """Allow only the exact pre-excluded binary and equimolar duplicates in the compact release."""
    chalcogens = ("S", "Se", "Te")
    metals = [element for element in ELEMENTS if element not in chalcogens]
    additional_keys = [numeric_key({metal: N_METAL, "S": 2 * N_METAL}) for metal in metals]
    additional_keys.extend(numeric_key({metal: N_METAL, first: N_METAL, second: N_METAL})
                           for metal in metals for first, second in combinations(chalcogens, 2))
    indexed = Counter(key for branch, key, _ in table.values() if branch == phase)
    compact = Counter({key: len(ids) for key, ids in database_counts.items()})
    if any(indexed[key] != 1 for key in additional_keys) or compact != indexed + Counter(additional_keys):
        raise ValueError("compact ASE multiplicities differ beyond the predefined excluded nominal duplicate keys")
    return {"index_rows": sum(indexed.values()), "compact_rows": sum(compact.values()),
            "excluded_binary_sulfide_excess": len(metals), "excluded_equimolar_ternary_excess": len(additional_keys) - len(metals)}


def frame(archive, source_id, exact_key, metal):
    row = archive.execute("SELECT natoms,pbc,numbers,positions,cell FROM systems WHERE id=?", (source_id,)).fetchone()
    if row is None:
        raise ValueError("missing verified source geometry ID")
    size, pbc, raw_numbers, raw_positions, raw_cell = row
    if size != N_ATOMS or pbc != 7:
        raise ValueError("source frame must contain 48 sites in a fully periodic bulk cell")
    numbers = np.frombuffer(raw_numbers, dtype="<i4")
    positions = np.frombuffer(raw_positions, dtype="<f8").reshape(N_ATOMS, 3)
    cell = np.frombuffer(raw_cell, dtype="<f8").reshape(3, 3)
    if numbers.shape != (N_ATOMS,) or Counter(numbers) != Counter(dict(exact_key)):
        raise ValueError("exact source geometry species do not agree with the nominal index")
    if not np.isfinite(positions).all() or not np.isfinite(cell).all() or np.linalg.det(cell) == 0:
        raise ValueError("invalid geometry coordinates in published source")
    return classify(cell, positions @ np.linalg.inv(cell), numbers == ATOMIC_NUMBERS[metal])


def geometry(base, rows, binding):
    table, chemistry = table_index(base)
    outcomes = np.empty((ROWS, 2), dtype=np.int8)
    catalog = {}
    for side, phase in enumerate(PHASES):
        source = (base / f"{phase}_relaxed.sealed.db").resolve()
        with sqlite3.connect(f"{source.as_uri()}?mode=ro&immutable=1", uri=True) as database:
            db_index, _ = database_index(database)
            catalog[phase] = check_compact_phase_catalog(table, phase, db_index)
            for idx, recipe in enumerate(rows):
                path = recipe["source"][phase]["path"]
                exact = numeric_key(recipe_counts(recipe))
                ids = db_index[exact]
                if table.get(path) != (phase, exact, None) or chemistry[phase, exact] != [path] or len(ids) != 1:
                    raise ValueError(f"relaxed source geometry is not uniquely identifiable for nominal row {idx}/{phase}")
                outcomes[idx, side] = frame(database, ids[0], exact, recipe["metal"])
    path = base / INTERNAL
    np.savez_compressed(path, relaxed=outcomes)
    joint = Counter(f"{LABELS[first]} / {LABELS[second]}" for first, second in outcomes)
    resolved = np.all(np.sort(outcomes, axis=1) == [T_LIKE, H_LIKE], axis=1)
    write(base / GEOMETRY, {**binding, "classifier_thresholds": THRESHOLDS, "archive_parent_order": PHASES,
          "geometry_phase_tape_sha256": digest(path), "n_pairs_with_two_distinct_classified_geometries": int(resolved.sum()),
          "relaxed_pair_geometry_counts_1T_start_first": dict(sorted(joint.items())),
          "compact_catalog_adjustment_only_preexcluded": catalog,
          "formation_energy_values_accessed": False})


def assemble(base, rows, radii, binding):
    receipt = read(base / GEOMETRY)
    approved = base / "GEOMETRY_STAGE_REVIEW.md"
    if (any(receipt.get(key) != value for key, value in binding.items()) or receipt["formation_energy_values_accessed"] is not False
            or receipt["geometry_phase_tape_sha256"] != digest(base / INTERNAL) or not approved.read_bytes().strip()):
        raise ValueError("energy access requires independent sign-off on the exact geometry-only receipt")
    with np.load(base / INTERNAL, allow_pickle=False) as sealed:
        geometry_values = sealed["relaxed"]
    if geometry_values.shape != (ROWS, 2) or not np.isin(geometry_values, [UNKNOWN, T_LIKE, H_LIKE]).all():
        raise ValueError("invalid approved phase-label geometry tape")
    public = features(rows, radii)
    with np.load(base / "nominal.npz", allow_pickle=False) as snapshot:
        if set(snapshot.files) != set(public) or any(not np.array_equal(snapshot[key], value) for key, value in public.items()):
            raise ValueError("composition inputs do not reproduce the registered source roster")
    selected_paths = {recipe["source"][phase]["path"] for recipe in rows for phase in PHASES}
    index, _ = table_index(base, energy_paths=selected_paths)
    energy = np.array([[float(index[recipe["source"][phase]["path"]][2]) for phase in PHASES] for recipe in rows])
    if energy.shape != (ROWS, 2) or not np.isfinite(energy).all():
        raise ValueError("all candidate compositions must have exact finite source Eform on both branches")
    selected = np.argmin(energy, axis=1)
    distinct = np.all(np.sort(geometry_values, axis=1) == [T_LIKE, H_LIKE], axis=1)
    usable = distinct & (energy[:, 0] != energy[:, 1])
    labels = np.where(usable, geometry_values[np.arange(ROWS), selected], UNKNOWN).astype(np.int8)
    path = base / "development.npz"
    public.pop("source_ids")
    np.savez_compressed(path, **public, y=-1000 * energy.min(axis=1), structure=labels)
    write(base / "input_receipt.json", {**binding, "development_sha256": digest(path),
          "geometry_classification_receipt_sha256": digest(base / GEOMETRY), "geometry_stage_review_sha256": digest(approved),
          "property": "negative signed lower archived formation energy meV/atom",
          "structure": "acquired winning local T-like versus H-like coordination for untied distinct-geometry pairs"})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("mode", choices=("nominal", "geometry", "assemble"))
    args = parser.parse_args()
    base = args.base
    radii_path = base / "radii_receipt.json"
    if digest(radii_path) != RADII_SHA256:
        raise ValueError("exact external public Cordero radii receipt required")
    radii = read(radii_path)["values_angstrom"]
    rows = roster(base)
    if args.mode == "nominal":
        nominal(base, rows, radii)
    elif args.mode == "geometry":
        geometry(base, rows, approved_binding(base))
    else:
        assemble(base, rows, radii, approved_binding(base))
    print(f"E143 {args.mode}: {ROWS} exact fixed 1T/2H parent pairs")


if __name__ == "__main__":
    main()
