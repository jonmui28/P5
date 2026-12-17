"""Prepare E144 from exact paired archived relaxations, with an energy-blind geometry audit."""

import argparse
import ast
from collections import Counter
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np

from phase_geometry import BCC, FCC, THRESHOLDS, UNKNOWN, classify


EXPERIMENT = 144
N_ROWS, N_SITES = 968, 27
ELEMENTS = ("Al", "Co", "Cr", "Cu", "Fe", "Mn", "Ni", "Si")
VEC = (3, 9, 6, 11, 8, 7, 10, 4)
PARENTS = ("bcc", "fcc")
PHASE_NAMES = {UNKNOWN: "unknown", BCC: "bcc", FCC: "fcc"}
SOURCE = "https://zenodo.org/api/records/10854500/files/hea.2023-04-06.csv/content"
SOURCE_SHA256 = "42722654902f03efde4e1d53284741033f4c43b77d7ba5ced29e4cf873c455fe"
ROSTER_SHA256 = "27955bd47b4206b2a8018b442ae75473e7f773b28282b11c7eff546ff287631b"
QUALIFICATION_SHA256 = "01bb00a99521021409ad51d63cc0c950312abd11bdeda09395f60c3f965f8320"
RADII_SHA256 = "1ad29ae71b4638ff83b9fac13cf00adf61fd87f6316b8e138f51b0372ffd79ce"
GEOMETRY_RECEIPT = "geometry_classification_receipt.json"
GEOMETRY_TAPE = "geometry_phase_labels.evaluator.npz"
SOURCE_GEOMETRY_FIELDS = ("structure_ini_as_dict", "structure_as_dict")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n")


def roster(base):
    roster_path = base / "nominal_roster.json"
    qualification = base / "source_pair_qualification.json"
    if digest(roster_path) != ROSTER_SHA256 or digest(qualification) != QUALIFICATION_SHA256:
        raise ValueError("the exact outcome-blind source census is required")
    rows = read(roster_path)
    if (len(rows) != N_ROWS or len({tuple(map(tuple, row["counts"])) for row in rows}) != N_ROWS
            or len({row[parent]["fid"] for row in rows for parent in PARENTS}) != 2 * N_ROWS
            or any(row["n_sites"] != N_SITES or row["kmesh"] != [4, 4, 4]
                   or len(row["counts"]) != 3 or sum(amount for _, amount in row["counts"]) != N_SITES
                   or any(symbol not in ELEMENTS or not isinstance(amount, int) or amount <= 0
                          for symbol, amount in row["counts"]) for row in rows)):
        raise ValueError("the fixed one-pair-per-composition 27-site roster is invalid")
    return rows


def public_features(rows, radii):
    counts = np.array([[dict(row["counts"]).get(symbol, 0) for symbol in ELEMENTS]
                       for row in rows], dtype=int)
    composition = counts / N_SITES
    radius = np.array([radii[symbol] for symbol in ELEMENTS])
    mean = composition @ radius
    cv = np.sqrt(((radius[None, :] - mean[:, None]) ** 2 * composition).sum(axis=1)) / mean
    vec = (counts @ np.array(VEC)) / N_SITES
    continuous = np.column_stack((cv, vec))
    scaled = 0.5 * (continuous - continuous.min(axis=0)) / np.ptp(continuous, axis=0)
    return {"x": np.column_stack((composition, scaled)), "composition": composition, "vec": vec,
            "source_ids": np.array([[row[parent]["fid"] for parent in PARENTS] for row in rows])}


def bindings(base):
    return {"experiment": EXPERIMENT, "n_rows": N_ROWS, "source_sha256": SOURCE_SHA256,
            "nominal_roster_file_sha256": ROSTER_SHA256, "source_pair_qualification_sha256": QUALIFICATION_SHA256,
            "radii_receipt_sha256": RADII_SHA256, "nominal_inputs_sha256": digest(base / "nominal.npz"),
            "phase_geometry_sha256": digest(base / "phase_geometry.py"), "prepare_sha256": digest(base / "prepare.py")}


def nominal(base, radii):
    np.savez_compressed(base / "nominal.npz", **public_features(roster(base), radii))
    write(base / "nominal_input_receipt.json", {**bindings(base), "element_order": ELEMENTS, "valence_electrons": VEC,
          "parent_order": PARENTS, "common_features": "element fractions plus 0.5 range-scaled Cordero radius CV and VEC",
          "geometry_values_opened": False, "energy_values_opened": False})


def approved_binding(base):
    stable = bindings(base)
    nominal_receipt = base / "nominal_input_receipt.json"
    registration, review = base / "registration.json", base / "PLAN_REVIEW.md"
    preregistered = {**stable, "nominal_input_receipt_sha256": digest(nominal_receipt)}
    recorded = read(nominal_receipt)
    settings = read(registration)
    if (any(recorded.get(key) != value for key, value in stable.items())
            or any(settings.get(key) != value for key, value in preregistered.items())
            or not review.read_bytes().strip()):
        raise ValueError("independent review must bind the exact staged classifier, source and nominal rows")
    return {**preregistered, "registration_sha256": digest(registration), "plan_review_sha256": digest(review)}


def select(source, rows, fields):
    positions = {row[parent]["source_index"]: (case, arm)
                 for case, row in enumerate(rows) for arm, parent in enumerate(PARENTS)}
    selected = [[None, None] for _ in rows]
    csv.field_size_limit(5_000_000)
    with source.open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        for index, record in enumerate(reader):
            if index not in positions:
                continue
            case, arm = positions[index]
            parent = PARENTS[arm]
            frozen = rows[case][parent]
            if (record["fid"] != frozen["fid"] or record["reduced_formula"] != frozen["formula"]
                    or sorted(record["chemical_system"].split("-")) != [element for element, _ in rows[case]["counts"]]
                    or record["lattice"].strip().lower() != parent or record["nelements"] != "3"
                    or record["NIONS"] != str(N_SITES) or list(map(int, record["kpt"].split())) != [4, 4, 4]):
                raise ValueError("an archived row does not match its exact nominal pair identity")
            selected[case][arm] = tuple(record[field] for field in fields)
    if any(item is None for pair in selected for item in pair):
        raise ValueError("a preregistered source pair is incomplete")
    return selected


def snapshot(text, nominal_counts):
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        data = ast.literal_eval(text)
    lattice, sites = data["lattice"], data["sites"]
    if len(sites) != N_SITES or tuple(lattice.get("pbc", (True, True, True))) != (True, True, True):
        raise ValueError("source must contain a 27-site three-axis periodic cell")
    if any(len(site["species"]) != 1 or site["species"][0]["occu"] != 1 for site in sites):
        raise ValueError("source must have exactly one fully occupied species per site")
    if Counter(site["species"][0]["element"] for site in sites) != Counter(dict(nominal_counts)):
        raise ValueError("source snapshot species counts do not match nominal composition")
    cell = np.asarray(lattice["matrix"], dtype=float)
    fractional = np.asarray([site["abc"] for site in sites], dtype=float)
    if (cell.shape != (3, 3) or fractional.shape != (N_SITES, 3) or not np.isfinite(cell).all()
            or not np.isfinite(fractional).all() or np.linalg.det(cell) == 0):
        raise ValueError("source requires nonsingular finite lattice and fractional sites")
    return classify(cell, fractional)[0]


def geometry(base, source, rows, binding):
    geometry_rows = select(source, rows, SOURCE_GEOMETRY_FIELDS)
    before = np.empty((N_ROWS, 2), dtype=np.int8)
    after = np.empty((N_ROWS, 2), dtype=np.int8)
    for case, (row, pair) in enumerate(zip(rows, geometry_rows, strict=True)):
        for arm, ((initial, relaxed), parent) in enumerate(zip(pair, PARENTS, strict=True)):
            try:
                before[case, arm] = snapshot(initial, row["counts"])
                after[case, arm] = snapshot(relaxed, row["counts"])
            except (ValueError, TypeError, SyntaxError, KeyError, np.linalg.LinAlgError) as err:
                raise ValueError(f"invalid released geometry for source fid {row[parent]['fid']} ({type(err).__name__})") from None
    path = base / GEOMETRY_TAPE
    np.savez_compressed(path, initial=before, relaxed=after)
    joint = Counter(f"{PHASE_NAMES[first]} / {PHASE_NAMES[second]}" for first, second in after)
    resolved = np.all(np.sort(after, axis=1) == [BCC, FCC], axis=1)
    write(base / GEOMETRY_RECEIPT, {**binding, "archive_parent_order": PARENTS, "classifier_thresholds": THRESHOLDS,
          "geometry_tape_sha256": digest(path), "n_pairs_with_two_distinct_classified_geometries": int(resolved.sum()),
          "initial_agreement_counts": {parent: int(np.sum(before[:, idx] == expected))
                                       for idx, (parent, expected) in enumerate(zip(PARENTS, (BCC, FCC), strict=True))},
          "relaxed_pair_geometry_counts_bcc_start_first": dict(sorted(joint.items())),
          "phase_label_values": PHASE_NAMES, "formation_energy_values_accessed": False})


def load_geometry(base, binding):
    receipt = read(base / GEOMETRY_RECEIPT)
    path = base / GEOMETRY_TAPE
    if (any(receipt.get(key) != value for key, value in binding.items()) or digest(path) != receipt["geometry_tape_sha256"]
            or receipt["formation_energy_values_accessed"] is not False or receipt["classifier_thresholds"] != THRESHOLDS):
        raise ValueError("assemble requires the exact approved geometry-only audit")
    with np.load(path, allow_pickle=False) as evaluator:
        relaxed = evaluator["relaxed"]
    if relaxed.shape != (N_ROWS, 2) or not np.isin(relaxed, [UNKNOWN, BCC, FCC]).all():
        raise ValueError("invalid validated relaxed geometry phase labels")
    return relaxed


def assemble(base, source, rows, radii, binding):
    relaxed = load_geometry(base, binding)
    public = public_features(rows, radii)
    with np.load(base / "nominal.npz", allow_pickle=False) as frozen:
        if (set(frozen.files) != set(public)
                or any(not np.array_equal(frozen[key], public[key])
                       for key in ("composition", "vec", "source_ids"))
                or not np.allclose(frozen["x"], public["x"], rtol=0, atol=1e-14)):
            raise ValueError("recomputed public features differ from the approved nominal data")
        # Keep the registered features rather than substituting BLAS-dependent recomputation.
        public = {key: frozen[key] for key in public}
    energies = np.asarray(select(source, rows, ("Ef_per_atom",)), dtype=float).reshape(N_ROWS, 2)
    if not np.isfinite(energies).all():
        raise ValueError("expected finite signed formation energy for each of the exact pairs")
    winning = np.argmin(energies, axis=1)
    resolved_geometry = np.all(np.sort(relaxed, axis=1) == [BCC, FCC], axis=1)
    usable = resolved_geometry & (energies[:, BCC] != energies[:, FCC])
    labels = np.where(usable, relaxed[np.arange(N_ROWS), winning], UNKNOWN).astype(np.int8)
    path = base / "development.npz"
    public.pop("source_ids")
    np.savez_compressed(path, **public, y=-1000.0 * energies.min(axis=1), structure=labels)
    with ZipFile(path) as tape:
        expected = {f"{key}.npy" for key in (*public, "y", "structure")}
        if set(tape.namelist()) != expected:
            raise ValueError("an unapproved evaluator-only array was included in the replay input")
    write(base / "input_receipt.json", {**binding, "development_sha256": digest(path),
          "geometry_classification_receipt_sha256": digest(base / GEOMETRY_RECEIPT),
          "property": "negative signed lower archived formation energy in meV/atom",
          "structure": "phase label from the winning relaxed geometry if both archived relaxed phases resolve distinctly and reward is untied",
          "source_ids_and_losing_record_excluded_from_development": True})


def export_source(base, source, rows, binding):
    receipt = read(base / "input_receipt.json")
    if (any(receipt.get(key) != value for key, value in binding.items())
            or receipt["development_sha256"] != digest(base / "development.npz")):
        raise ValueError("the compact projection requires the exact assembled tape")
    fields = ("fid", "lattice", "reduced_formula", "chemical_system", "nelements", "NIONS", "kpt",
              *SOURCE_GEOMETRY_FIELDS, "Ef_per_atom")
    projected = select(source, rows, fields)
    header = ("source_index", *fields)
    expected = [(str(row[parent]["source_index"]), *record) for row, pair in zip(rows, projected, strict=True)
                for parent, record in zip(PARENTS, pair, strict=True)]
    path = base / "selected_source_pairs.csv.gz"
    with path.open("xb") as raw:
        with gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0, compresslevel=6) as compressed:
            with io.TextIOWrapper(compressed, encoding="utf-8", newline="") as output:
                writer = csv.writer(output, lineterminator="\n")
                writer.writerow(header)
                writer.writerows(expected)
    with gzip.open(path, "rt", encoding="utf-8", newline="") as stream:
        reader = csv.reader(stream)
        if tuple(next(reader)) != header or any(tuple(actual) != original for actual, original in zip(reader, expected, strict=True)):
            raise ValueError("export changed exact publisher fields, order or scope")
    write(base / "selected_source_pairs_receipt.json", {**binding, "source": SOURCE, "rows": len(expected),
          "source_projection_sha256": digest(path), "source_fields": fields,
          "order": "nominal roster ascending, BCC start then FCC start for each pair",
          "source_index": "zero-based original CSV data-record index excluding header",
          "exact_decoded_csv_string_match": True, "development_sha256": receipt["development_sha256"]})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("mode", choices=("nominal", "geometry", "assemble", "export"))
    parser.add_argument("--source", type=Path)
    args = parser.parse_args()
    radii_path = args.base / "radii_receipt.json"
    if digest(radii_path) != RADII_SHA256:
        raise ValueError("exact public Cordero radii receipt required")
    radii = read(radii_path)["values_angstrom"]
    if args.mode == "nominal":
        nominal(args.base, radii)
    else:
        binding = approved_binding(args.base)
        if args.source is None or digest(args.source) != SOURCE_SHA256:
            raise ValueError("post-review phases require the exact hash-pinned publisher CSV")
        rows = roster(args.base)
        if args.mode == "geometry":
            geometry(args.base, args.source, rows, binding)
        elif args.mode == "assemble":
            assemble(args.base, args.source, rows, radii, binding)
        else:
            export_source(args.base, args.source, rows, binding)
    print(f"E144 {args.mode}: {N_ROWS} exact fixed FCC/BCC parent pairs")


if __name__ == "__main__":
    main()
