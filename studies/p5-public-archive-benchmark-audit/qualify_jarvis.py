"""Audit frozen public diffraction and property rows without printing targets."""

import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import hashlib
import io
import json
import math
from pathlib import Path
import re
from zipfile import ZipFile

import numpy as np


HERE = Path(__file__).resolve().parent
SOURCES = HERE / "public_sources"
FIELD = "optb88vdw_bandgap"
AUTHOR_FORMAT = "OptB88vdW"
HF_PREFIX = re.compile(r"^The chemical formula is:\s*([^\r\n]+?)\.\s*$", re.M)
HF_PATTERN = re.compile(r"^The XRD pattern shows main peaks at:\s*([^\r\n]+?)\.\s*$", re.M)
FORMULA = re.compile(r"([A-Z][a-z]?)([0-9]*(?:\.[0-9]+)?)")
PEAK = re.compile(r"([0-9]+(?:\.[0-9]+)?)°\(([0-9]+(?:\.[0-9]+)?)\)")


def records(stream):
    """Yield one object at a time from a public JSON array."""
    decode = json.JSONDecoder().raw_decode
    buffer = stream.read(1 << 20)
    cursor = buffer.find("[") + 1
    if not cursor:
        raise ValueError("Expected JSON array.")
    while True:
        while cursor < len(buffer) and (buffer[cursor].isspace() or buffer[cursor] == ","):
            cursor += 1
        if cursor < len(buffer) and buffer[cursor] == "]":
            return
        try:
            record, end = decode(buffer, cursor)
        except json.JSONDecodeError:
            more = stream.read(1 << 20)
            if not more:
                raise ValueError("Truncated JSON array.")
            buffer, cursor = buffer[cursor:] + more, 0
            continue
        yield record
        cursor = end


def reduced(values):
    divisor = math.gcd(*values.values())
    return tuple(sorted((element, count // divisor) for element, count in values.items()))


def formula_key(formula):
    data = FORMULA.findall(formula)
    if not data or "".join(symbol + quantity for symbol, quantity in data) != formula:
        return None
    values = Counter()
    for species, amount in data:
        values[species] += Fraction(amount or "1")
    if min(values.values()) <= 0:
        return None
    multiplier = math.lcm(*(amount.denominator for amount in values.values()))
    return reduced({element: int(amount * multiplier) for element, amount in values.items()})


def named_formula(text):
    matched = HF_PREFIX.search(text)
    return formula_key(matched[1]) if matched else None


def pattern(text):
    matched = HF_PATTERN.search(text)
    if matched is None:
        return ()
    tokens = [item.strip() for item in matched[1].split(",")]
    if not all(PEAK.fullmatch(token) for token in tokens):
        return ()
    peaks = tuple(tuple(map(float, PEAK.fullmatch(token).groups())) for token in tokens)
    if not (0 < len(peaks) <= 20 and all(0 < t < 180 and 0 <= i <= 1.001 for t, i in peaks)):
        return ()
    if max(i for _, i in peaks) <= 0:
        return ()
    return peaks


def structural_output(row):
    lines = row.splitlines()
    try:
        lengths = tuple(map(float, lines[0].split()))
        angles = tuple(map(float, lines[1].split()))
        atoms = [line.split() for line in lines[2:] if line.strip()]
        sites = tuple(a[0] for a in atoms)
        coordinates = [tuple(map(float, a[1:])) for a in atoms]
        if not (len(lengths) == len(angles) == 3 and sites and all(len(c) == 3 for c in coordinates)):
            return None
        if not all(map(math.isfinite, (*lengths, *angles, *(v for c in coordinates for v in c)))):
            return None
        return lengths, angles, sites, coordinates
    except (IndexError, ValueError):
        return None


def structurally_consistent(source, recorded):
    if recorded is None:
        return False, False
    lengths, angles, sites, frac = recorded
    if sites != tuple(source["elements"]):
        return False, False
    matches_cell = (
        np.allclose(lengths, source["abc"], rtol=0.0, atol=0.0051)
        and np.allclose(angles, source["angles"], rtol=0.0, atol=0.501)
    )
    if not matches_cell:
        return False, False
    from_archive = np.asarray(source["coords"], dtype=float)
    if source["cartesian"]:
        from_archive = np.linalg.solve(np.asarray(source["lattice_mat"]).T, from_archive.T).T
    delta = from_archive - np.asarray(frac)
    periodic_delta = delta - np.rint(delta)
    matches_coordinates = bool(np.all(np.abs(periodic_delta) <= 0.000501))
    return True, matches_coordinates


def as_finite(value):
    try:
        numeric = float(value)
    except (TypeError, ValueError):
        return None
    return numeric if math.isfinite(numeric) else None


def abo3(formula):
    return formula is not None and len(formula) == 3 and ("O", 3) in formula and sorted(n for _, n in formula) == [1, 1, 3]


def composition_controls(formula):
    cations = [element for element, count in formula if element != "O" and count == 1]
    return list(cations)


def verify_source_pins(source_dir, pins):
    for pin in pins:
        path = source_dir / pin["name"]
        with path.open("rb") as reader:
            checksum = hashlib.file_digest(reader, "sha256").hexdigest()
        if path.stat().st_size != pin["bytes"] or checksum != pin["sha256"]:
            raise ValueError(f"Source file changed since download: {path.name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, default=SOURCES, help="Directory containing the three pinned public files.")
    source_dir = parser.parse_args().source_dir
    receipt_path = HERE / "public_download_receipt.json"
    if not receipt_path.exists():
        receipt_path = source_dir / "public_download_receipt.json"
    download_pins = json.loads(receipt_path.read_text(encoding="utf-8"))
    verify_source_pins(source_dir, download_pins)
    diffraction = {}
    diffraction_ids = Counter()
    totals = Counter()
    duplicates_by_split = Counter()
    for split in ("train", "val"):
        with (source_dir / f"diffractgpt_{split}.json").open(encoding="utf-8") as stream:
            seen = set()
            for row in records(stream):
                totals[f"diffractgpt_{split}"] += 1
                key = row["id"]
                diffraction_ids[key] += 1
                if key in seen:
                    duplicates_by_split[split] += 1
                seen.add(key)
                text = row["input"]
                diffraction[key] = (named_formula(text), pattern(text), structural_output(row["output"]), split)
    totals["diffractgpt_unique_ids"] = len(diffraction_ids)
    totals["diffractgpt_id_collisions"] = sum(n > 1 for n in diffraction_ids.values())

    metadata_ids = Counter()
    metadata_formula_counts = Counter()
    candidates = []
    target_counts = Counter()
    prototype_field_counts = Counter()
    with ZipFile(source_dir / "jarvis_2025.zip") as archive:
        entry = next(name for name in archive.namelist() if name.endswith(".json"))
        with archive.open(entry) as raw, io.TextIOWrapper(raw, encoding="utf-8") as stream:
            for row in records(stream):
                totals["jarvis_rows"] += 1
                jid = row["jid"]
                metadata_ids[jid] += 1
                source_atoms = row["atoms"]
                formula = formula_key(row["formula"])
                atom_formula = reduced(Counter(source_atoms["elements"]))
                metadata_formula_counts[atom_formula] += 1
                if abo3(formula) and row["func"] == AUTHOR_FORMAT:
                    totals["nominal_abo3_optb88vdw"] += 1
                if jid not in diffraction:
                    continue
                totals["id_join_rows"] += 1
                named, peaks, output, split = diffraction[jid]
                if formula is None or formula != atom_formula or named != formula:
                    totals["joined_formula_disagreements_or_parse_failures"] += 1
                    continue
                totals["id_formula_agrees"] += 1
                if not peaks:
                    totals["joined_formula_agree_invalid_or_empty_peak_vector"] += 1
                    continue
                totals["id_formula_and_peaks"] += 1
                if row["func"] != AUTHOR_FORMAT:
                    totals["joined_peaks_other_method"] += 1
                    continue
                gap = as_finite(row.get(FIELD))
                if gap is None or gap < 0.0:
                    totals["joined_peaks_optb88vdw_missing_gap"] += 1
                    continue
                totals["id_formula_peaks_optb88vdw_finite_gap"] += 1
                lattice_ok, coordinates_ok = structurally_consistent(source_atoms, output)
                totals["complete_with_rounded_cell_and_ordered_elements"] += lattice_ok
                totals["complete_with_rounded_periodic_coords"] += coordinates_ok
                target_counts["formation_energy_available"] += as_finite(row.get("formation_energy_peratom")) is not None
                for field in ("initial_prototype", "prototype", "starting_structure", "initial_structure"):
                    prototype_field_counts[field] += row.get(field) is not None
                if abo3(formula):
                    totals["nominal_abo3_complete_before_structure_or_duplicates"] += 1
                    candidates.append({
                        "jid": jid, "formula": formula, "split": split, "n_peaks": len(peaks), "gap": gap,
                        "lattice_ok": lattice_ok, "coordinates_ok": coordinates_ok,
                    })

    totals["jarvis_unique_ids"] = len(metadata_ids)
    totals["jarvis_id_collisions"] = sum(n > 1 for n in metadata_ids.values())
    totals["joined_unique_ids"] = len(metadata_ids.keys() & diffraction_ids.keys())
    totals["jarvis_ids_without_diffraction"] = len(metadata_ids.keys() - diffraction_ids.keys())
    totals["diffraction_ids_without_jarvis"] = len(diffraction_ids.keys() - metadata_ids.keys())
    for row in candidates:
        formula_group_count = metadata_formula_counts[row["formula"]]
        row["formula_is_unique_in_entire_jarvis"] = formula_group_count == 1
        row["id_is_unique"] = metadata_ids[row["jid"]] == diffraction_ids[row["jid"]] == 1
    totals["nominal_abo3_complete_unique_formula"] = sum(
        r["formula_is_unique_in_entire_jarvis"] and r["id_is_unique"] for r in candidates
    )
    pool = [r for r in candidates if r["coordinates_ok"] and r["formula_is_unique_in_entire_jarvis"] and r["id_is_unique"]]
    totals["nominal_abo3_complete_strict_pool"] = len(pool)
    split_counts = Counter(r["split"] for r in pool)
    nonoxygen_labels = Counter(element for row in pool for element in composition_controls(row["formula"]))
    by_nonoxygen_pair = [tuple(composition_controls(row["formula"])) for row in pool]
    shared_neighbors = [sum(nonoxygen_labels[e] - 1 for e in pair) for pair in by_nonoxygen_pair]
    y = [row["gap"] for row in pool]
    public_rows, source_rows = [], []
    for slot, row in enumerate(sorted(pool, key=lambda item: item["formula"]), 1):
        candidate_id = f"oxide-{slot:04d}"
        public_rows.append({
            "candidate_id": candidate_id, "reduced_nominal_composition": dict(row["formula"]),
        })
        source_rows.append({
            "candidate_id": candidate_id, "jarvis_id": row["jid"],
            "diffraction_source_split": row["split"], "published_retained_peak_count": row["n_peaks"],
        })
    details = {
        "scope": "Frozen public precomputed records. No property values or diffraction arrays released by validation.",
        "diffraction": {"revision": "68aaa60d8c363e2d33912ee7d19845cd50d76d50", "repository": "knc6/diffractgpt_dft"},
        "metadata": {"doi": "10.6084/m9.figshare.6815699.v11", "file_id": 64391379},
        "public_downloads": download_pins,
        "counts": dict(totals),
        "diffraction_duplicate_ids_by_split": dict(duplicates_by_split),
        "target_finite_counts": dict(target_counts),
        "known_initial_prototype_field_coverage": dict(prototype_field_counts),
        "primary_pool_shape": {
            "definition": "ABO3 nominal reduced formula, two chemically distinct nonoxygen elements, OptB88vdW, one JVASP ID and one formula in entire pinned archive, verified published archived diffraction and rounded atomic record.",
            "n": len(pool),
            "by_existing_diffraction_split_not_independent_chemistry": dict(split_counts),
            "distinct_nonoxygen_elements": len(nonoxygen_labels),
            "max_fixed_element_pool_size": max(nonoxygen_labels.values(), default=0),
            "shared_nonoxygen_element_neighbor_count_range": [min(shared_neighbors), max(shared_neighbors)] if pool else None,
            "shared_nonoxygen_element_pairs": sum(shared_neighbors) // 2,
            "distinct_finite_gap_values": len(set(y)),
            "strictly_positive_gap_count": sum(v > 0 for v in y),
            "maximum_gap_tie_count_anonymous": y.count(max(y)) if y else 0,
        },
        "selection_rule": "No property ranking or relaxed space group used to select candidates. Numeric target presence only. Full-archive reduced-formula collisions excluded.",
        "ceiling_limit": "Capacity and anonymous variation alone do not demonstrate headroom against a composition-only optimizer. No search run or target preference selected.",
    }
    (HERE / "jarvis_public_nominal_pool.json").write_text(json.dumps(public_rows, indent=2) + "\n", encoding="utf-8")
    (HERE / "jarvis_candidate_provenance.json").write_text(json.dumps(source_rows, indent=2) + "\n", encoding="utf-8")
    (HERE / "jarvis_qualification_receipt.json").write_text(json.dumps(details, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in details.items() if k not in ("public_downloads", "selection_rule", "ceiling_limit")}, indent=2))


if __name__ == "__main__":
    main()
