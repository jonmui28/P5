"""Stage public nominal inputs and sealed archived observations for P5 E118."""

import argparse
from collections import Counter
import hashlib
import importlib.util
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import numpy as np


HERE = Path(__file__).resolve().parent
TARGET = "formation_energy_peratom"
FUNCTIONAL = "OptB88vdW"
ATOMIC_NUMBER = {
    symbol: number for number, symbol in enumerate((
        "H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn "
        "Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba "
        "La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb "
        "Bi Po At Rn Fr Ra Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr Rf Db Sg Bh Hs "
        "Mt Ds Rg Cn Nh Fl Mc Lv Ts Og"
    ).split(), start=1)
}
ALKALINE = frozenset("Li Na K Rb Cs Fr Be Mg Ca Sr Ba Ra".split())
LANTHANIDE = frozenset("La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu".split())
TRANSITION = frozenset((
    "Sc Ti V Cr Mn Fe Co Ni Cu Zn Y Zr Nb Mo Tc Ru Rh Pd Ag Cd "
    "Hf Ta W Re Os Ir Pt Au Hg Rf Db Sg Bh Hs Mt Ds Rg Cn"
).split())
EXPECTED = {"alkaline_transition": 98, "lanthanide_transition": 75}
QUALIFICATION_PINS = {
    "qualify_jarvis.py": "f07850c7c751336b14932273c0304ada3f9e822dd1cd4b1f69e83adbf96d143b",
    "jarvis_public_nominal_pool.json": "382b56c2e98159c29aa72c9928314495fa5c05b40b8f0d526f405134928d26f6",
    "jarvis_candidate_provenance.json": "bdc773de0147fb3a9b33ae4049b7b8a31e4bbcfff6c9aa0e82c55f5c2abde51f",
    "public_download_receipt.json": "4dbfab55060107b786952460a3cf2a73c72249af6325499eccf2aca3bde213f5",
}


def digest(file_path):
    with file_path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def load_audit(audit_dir):
    for name, expected in QUALIFICATION_PINS.items():
        if digest(audit_dir / name) != expected:
            raise ValueError(f"Prior qualification artifact changed: {name}")
    path = audit_dir / "qualify_jarvis.py"
    spec = importlib.util.spec_from_file_location("jarvis_qualification", path)
    audit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(audit)
    return audit


def cohort(first, second):
    elements = {first, second}
    if len(elements & TRANSITION) == 1:
        if len(elements & ALKALINE) == 1:
            return "alkaline_transition"
        if len(elements & LANTHANIDE) == 1:
            return "lanthanide_transition"
    return None


def inventory(audit_dir, audit):
    nominal = read_json(audit_dir / "jarvis_public_nominal_pool.json")
    crosswalk_rows = read_json(audit_dir / "jarvis_candidate_provenance.json")
    crosswalk = {row["candidate_id"]: row for row in crosswalk_rows}
    if len(nominal) != 632 or len(crosswalk_rows) != 632 or len(crosswalk) != 632:
        raise ValueError("Prior strict qualification did not contain 632 unique identifiers.")
    if {row["candidate_id"] for row in nominal} != crosswalk.keys():
        raise ValueError("Prior qualification row identifiers do not align.")
    rows = []
    for row in nominal:
        formula = tuple(sorted(row["reduced_nominal_composition"].items()))
        if not audit.abo3(formula):
            raise ValueError("Prior nominal manifest contains a non-ABO3 row.")
        elements = audit.composition_controls(formula)
        stratum = cohort(*elements)
        if stratum is None:
            continue
        numbers = sorted(ATOMIC_NUMBER[e] for e in elements)
        namespace = f"P5-E118-nominal-ABO3-v1/{numbers[0]}/{numbers[1]}"
        public_id = "oxide-" + hashlib.sha256(namespace.encode("ascii")).hexdigest()[:16]
        rows.append((public_id, stratum, numbers, formula, crosswalk[row["candidate_id"]]))
    rows.sort(key=lambda row: row[0])
    if Counter(row[1] for row in rows) != EXPECTED:
        raise ValueError("The frozen nominal cohort membership changed.")
    if any(len({row[index] for row in rows}) != len(rows) for index in (0, 3)):
        raise ValueError("Public nominal rows are not unique.")
    if len({row[4]["jarvis_id"] for row in rows}) != len(rows):
        raise ValueError("Evaluator crosswalk sources are not unique.")
    return rows


def diffraction_records(source_dir, audit, selected_jids):
    diffraction = {}
    for split in ("train", "val"):
        with (source_dir / f"diffractgpt_{split}.json").open(encoding="utf-8") as stream:
            for row in audit.records(stream):
                jid = row["id"]
                if jid not in selected_jids:
                    continue
                if jid in diffraction:
                    raise ValueError("Selected diffraction identifier is not unique.")
                expected = selected_jids[jid][4]
                if split != expected["diffraction_source_split"]:
                    raise ValueError("Selected diffraction source split changed.")
                formula = audit.named_formula(row["input"])
                peaks = audit.pattern(row["input"])
                if not peaks or len(peaks) != expected["published_retained_peak_count"]:
                    raise ValueError("Selected published peak list changed.")
                diffraction[jid] = (formula, peaks, audit.structural_output(row["output"]))
    if diffraction.keys() != selected_jids.keys():
        raise ValueError("Some selected rows are missing their exact published diffraction record.")
    return diffraction


def evaluator_records(source_dir, audit, selected_jids, diffraction):
    selected_formulas = {row[3] for row in selected_jids.values()}
    archive_occurrences = Counter()
    result = {}
    with ZipFile(source_dir / "jarvis_2025.zip") as archive:
        files = [name for name in archive.namelist() if name.endswith(".json")]
        if len(files) != 1:
            raise ValueError("Expected one archive metadata JSON member.")
        with archive.open(files[0]) as raw, io.TextIOWrapper(raw, encoding="utf-8") as stream:
            for row in audit.records(stream):
                atoms = row["atoms"]
                atom_formula = audit.reduced(Counter(atoms["elements"]))
                if atom_formula in selected_formulas:
                    archive_occurrences[atom_formula] += 1
                jid = row["jid"]
                if jid not in selected_jids:
                    continue
                if jid in result:
                    raise ValueError("Selected JARVIS identifier is not unique.")
                named, peaks, structure = diffraction[jid]
                formula = audit.formula_key(row["formula"])
                if formula != named or formula != atom_formula or formula != selected_jids[jid][3]:
                    raise ValueError("Selected rows disagree on nominal formula.")
                if row["func"] != FUNCTIONAL or not all(audit.structurally_consistent(atoms, structure)):
                    raise ValueError("Selected OptB88vdW calculation or rounded atomic record changed.")
                target = audit.as_finite(row.get(TARGET))
                if target is None:
                    raise ValueError("Selected row has no finite archived formation energy. Do not substitute rows.")
                result[jid] = (target, peaks)
    if result.keys() != selected_jids.keys():
        raise ValueError("Some selected rows are missing their exact archived calculation.")
    if archive_occurrences.keys() != selected_formulas or set(archive_occurrences.values()) != {1}:
        raise ValueError("A selected candidate formula is not unique across the full JARVIS archive.")
    return result


def stage(audit_dir, source_dir, output_dir):
    audit = load_audit(audit_dir)
    sources = read_json(audit_dir / "public_download_receipt.json")
    audit.verify_source_pins(source_dir, sources)
    rows = inventory(audit_dir, audit)
    selected_jids = {row[4]["jarvis_id"]: row for row in rows}
    diffraction = diffraction_records(source_dir, audit, selected_jids)
    evaluated = evaluator_records(source_dir, audit, selected_jids, diffraction)

    ids = np.asarray([row[0] for row in rows], dtype="U22")
    stratum = np.asarray([row[1] for row in rows], dtype="U21")
    pair = np.asarray([row[2] for row in rows], dtype=np.int16)
    x = np.zeros((len(rows), len(ATOMIC_NUMBER)), dtype=np.float64)
    x[:, ATOMIC_NUMBER["O"] - 1] = 0.6
    x[np.arange(len(rows))[:, None], pair - 1] = 0.2
    y = np.empty(len(rows), dtype=np.float64)
    peaks = np.zeros((len(rows), 20, 2), dtype=np.float64)
    for index, row in enumerate(rows):
        y[index], peak_list = evaluated[row[4]["jarvis_id"]]
        peaks[index, :len(peak_list)] = peak_list

    output_dir.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="jarvis-intake-", dir=output_dir) as staging:
        pending = Path(staging)
        np.savez_compressed(pending / "public.npz", ids=ids, x=x, pair=pair, stratum=stratum)
        np.savez_compressed(pending / "evaluator.npz", ids=ids, y=y, peaks=peaks)
        files = ("public.npz", "evaluator.npz")
        receipt = {
            "experiment": 118,
            "registered_target": {"field": TARGET, "method": FUNCTIONAL, "unit": "eV/atom", "goal": "minimize"},
            "archived_peaks": "Published DiffractGPT simulated Cu K-alpha rounded 2theta degrees and relative intensity, source order, zero-padded.",
            "prior_audit_sha256": QUALIFICATION_PINS,
            "public_sources": sources,
            "cohorts": EXPECTED,
            "nominal_chemistry_groups": {
                "group_1_2_metals": sorted(ALKALINE),
                "lanthanides": sorted(LANTHANIDE),
                "transition_set": sorted(TRANSITION),
            },
            "join": "Exact unique JVASP ID, equal nominal and atomic formula, OptB88vdW, rounded cell and ordered species plus fractional coordinates modulo periodic translations, selected formula unique in entire source release.",
            "availability_only_counts": {
                "strict_nominal_manifest": 632,
                "complete_registered_target_and_peak_list": len(rows),
                "eligible_rows_dropped_for_target_or_peaks": 0,
            },
            "inputs_sha256": {name: digest(pending / name) for name in files},
            "array_schema": {
                "public.npz": {"ids": [len(rows)], "stratum": [len(rows)], "pair": [len(rows), 2], "x": list(x.shape)},
                "evaluator.npz": {"ids": [len(rows)], "y": [len(rows)], "peaks": list(peaks.shape)},
            },
            "custody": {
                "public_ids": "SHA-256 over a fixed namespace and sorted nominal atomic numbers, sorted by opaque ID.",
                "public_features": "Only nominal chemistry and its cohort. A column k in x is atomic fraction for Z=k+1.",
                "evaluator_only": "Target and archived peaks. No published source ID, split, per-row availability or targets are included in the public input.",
                "target_inspection": "Automated alignment and finite checks only. No property magnitudes, performance, or targets per row are reported.",
            },
        }
        (pending / "DATA_RECEIPT.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
        files += ("DATA_RECEIPT.json",)
        for name in files:
            destination = output_dir / name
            if destination.exists() and digest(destination) != digest(pending / name):
                raise ValueError(f"Existing frozen artifact differs: {name}")
        for name in files:
            destination = output_dir / name
            if not destination.exists():
                (pending / name).replace(destination)
    print(f"Verified staged input packages for {len(rows)} complete archived rows. No targets reported.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit-dir", type=Path, default=HERE.parent / "p5-archive-benchmark-audit")
    parser.add_argument("--source-dir", type=Path)
    parser.add_argument("--output-dir", type=Path, default=HERE)
    args = parser.parse_args()
    stage(args.audit_dir, args.source_dir or args.audit_dir / "public_sources", args.output_dir)


if __name__ == "__main__":
    main()
