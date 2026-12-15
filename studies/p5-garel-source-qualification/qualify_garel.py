"""Outcome-blind intake of Garel et al.'s public thin-film archive."""

import csv
from collections import Counter, defaultdict
from hashlib import sha256
import io
import json
from pathlib import Path
import re
from zipfile import ZipFile

import numpy as np


ROOT = Path(__file__).resolve().parent
RELEASE = "https://doi.org/10.5281/zenodo.8025653"
SOURCE = "https://doi.org/10.1016/j.matdes.2023.112055"
CODE_COMMIT = "c4dd310dbb4b48c8733ffced768a9680fee1ad94"
ORIGINAL_CODE_COMMIT = "0d20110b7acb13d592a3fffd1b3069502877fc15"
ID_RULE = re.compile(
    r"(grad|binaire)([0-9]+)-([a-zA-Z]+) (?:measure|mesure) ([0-9]+)(?: indent ([0-9]+))?",
    re.IGNORECASE,
)
ELEMENT_FIELDS = ("Zr_at", "Nb_at", "Mo_at", "Ti_at", "Cr_at", "Zr_m", "Nb_m", "Mo_m", "Ti_m", "Cr_m")


def check(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def table(zip_path, name):
    with ZipFile(zip_path) as container:
        entries = [
            entry for entry in container.namelist()
            if Path(entry).name == name and not entry.startswith("__MACOSX/")
        ]
        check(len(entries) == 1, f"Expected one archive member named {name}.")
        with container.open(entries[0]) as data:
            reader = csv.DictReader(io.TextIOWrapper(data, encoding="utf-8-sig", newline=""))
            return reader.fieldnames, list(reader)


def site_key(text):
    match = ID_RULE.fullmatch(text.strip())
    check(match is not None, f"Unrecognized specimen identifier {text!r}.")
    series, number, endpoint, site, indent = match.groups()
    return (series.lower(), int(number), endpoint.lower(), int(site)), int(indent) if indent else None


def keyed(rows, field):
    output = {}
    for row in rows:
        key, extra = site_key(row[field])
        check(extra is None and key not in output, f"Unexpected duplicate or indent suffix in {field}.")
        output[key] = row
    return output


def summarize_indent(rows):
    sites = defaultdict(list)
    for row in rows:
        key, indent = site_key(row["Indent"])
        check(indent is not None, "Expected a numbered within-site indentation.")
        sites[key].append(indent)
    check(all(sorted(indices) == list(range(1, 6)) for indices in sites.values()),
          "Expected exact groups of five indentations.")
    return set(sites)


def instrument_position(header, axis):
    match = re.search(rf'^\*MEAS_COND_AXIS_NAME-([0-9]+) "{axis}"\s*$', header, flags=re.M)
    check(match is not None, f"Sensor axis {axis} missing.")
    pattern = rf'^\*MEAS_COND_AXIS_POSITION-{match[1]} "([^"]+)"'
    coordinate = re.search(pattern, header, flags=re.M)
    check(coordinate is not None, f"Sensor coordinate {axis} missing.")
    return float(coordinate[1])


def inspect_scans():
    spots = []
    with ZipFile(ROOT / "XRD.zip") as container:
        members = [
            item for item in container.infolist()
            if not item.is_dir() and not item.filename.startswith("__MACOSX/")
        ]
        for member in members:
            name = member.filename
            if not name.startswith("Grad") or Path(name).suffix != ".ras":
                continue
            gradient = int(re.match(r"Grad([0-9]+)", name)[1])
            content = container.read(member)
            header, tail = content.split(b"*RAS_HEADER_END", 1)
            header = header.decode("ascii", errors="ignore")
            scan = tail.split(b"*RAS_INT_START", 1)[1].split(b"*RAS_INT_END", 1)[0].strip()
            pattern = np.loadtxt(io.BytesIO(scan), usecols=(0, 1))
            theta, counts = pattern.T
            check(np.isfinite(pattern).all() and np.all(np.diff(theta) > 0) and np.all(counts >= 0),
                  f"Invalid diffraction axis or counts in {name}.")
            check(counts.max() > 0, f"Zero-count scan in {name}.")
            spots.append({
                "member": name,
                "member_sha256": sha256(content).hexdigest(),
                "gradient": gradient,
                "native_stage_x": instrument_position(header, "X"),
                "native_stage_y": instrument_position(header, "Y"),
                "points": len(theta),
                "angle_first": float(theta[0]),
                "angle_last": float(theta[-1]),
                "median_angle_step": round(float(np.median(np.diff(theta))), 5),
                "variable_angle_step": bool(not np.allclose(np.diff(theta), np.median(np.diff(theta)), rtol=0, atol=1e-6)),
            })
    stage_keys = {(spot["gradient"], spot["native_stage_x"], spot["native_stage_y"]) for spot in spots}
    check(len(stage_keys) == len(spots), "The RAS scan inventory has duplicate native stage keys.")
    return spots, dict(Counter(Path(item.filename).suffix for item in members))


def main():
    download = json.loads((ROOT / "download_receipt.json").read_text(encoding="utf-8-sig"))
    check(download["record"] == "10.5281/zenodo.8025653" and download["version"] == "1.3",
          "Unexpected Zenodo version.")
    for status in download["files"]:
        local = ROOT / status["filename"]
        check(local.stat().st_size == status["bytes"] and digest(local) == status["sha256"], f"Archive changed: {local.name}.")
    initial = ROOT / "dataset_initial.zip"
    binaries = ROOT / "dataset_adding_binaries.zip"
    _, raw_rows = table(initial, "Raw_data.csv")
    raw_headers, corrected_rows = table(initial, "Raw_data_corrected.csv")
    _, site_rows = table(initial, "Raw_data_corrected_averaged.csv")
    site_headers, avg_rows = table(initial, "Data_averaged.csv")
    _, add_rows = table(binaries, "Data_averaged_3_binaires.csv")
    phase_headers, phase_rows = table(binaries, "Database_XRD_3_binaries.csv")
    initial_sites = keyed(avg_rows, "Sample")
    all_sites = keyed(add_rows, "Sample")
    phase_sites = keyed(phase_rows, "Sample")
    sites_from_raw = summarize_indent(raw_rows)
    sites_from_corrected = summarize_indent(corrected_rows)
    averaged_corrected = keyed(site_rows, "Indent")
    check(sites_from_raw == sites_from_corrected == set(initial_sites) == set(averaged_corrected),
          "Initial mechanical tables do not contain the same source sites.")
    check(set(initial_sites) <= set(all_sites), "Cumulative binary table omitted initial site keys.")
    check(set(phase_sites) <= set(all_sites), "A phase-table site has no mechanical sample record.")
    normalized_phase = {}
    phase_composition_exact = 0
    for key, row in phase_sites.items():
        code = float(row["XRD (0: amorphous)"])
        check(code in (0, 1), "XRD class is not one of the two documented labels.")
        normalized_phase[key] = int(code)
        if all(float(row[f]) == float(all_sites[key][f]) for f in ELEMENT_FIELDS):
            phase_composition_exact += 1
    same_label_site = set(initial_sites) & set(phase_sites)
    absent_label_sites = sorted(set(initial_sites) - set(phase_sites))
    check(all("H (GPa)" in header for header in (site_headers, raw_headers)),
          "Hardness field missing from either archive.")
    scan_rows, format_counts = inspect_scans()
    thin_film_details = []
    for gradient in range(6, 26):
        mechanical = [key for key in initial_sites if key[:2] == ("grad", gradient)]
        class_keys = [key for key in same_label_site if key[:2] == ("grad", gradient)]
        scan_spots = [row for row in scan_rows if row["gradient"] == gradient]
        x = sorted({row["native_stage_x"] for row in scan_spots})
        adjacent_keys = sum((k[:3] + (k[-1] + 1,)) in normalized_phase for k in class_keys)
        label_changes = sum(
            normalized_phase[k] != normalized_phase[k[:3] + (k[-1] + 1,)]
            for k in class_keys if (k[:3] + (k[-1] + 1,)) in normalized_phase
        )
        thin_film_details.append({
            "gradient": gradient,
            "mechanical_named_sites": len(mechanical),
            "derived_phase_named_sites": len(class_keys),
            "ras_stage_positions": len(scan_spots),
            "native_stage_y_positions": sorted({row["native_stage_y"] for row in scan_spots}),
            "native_stage_x_positions": x,
            "mech_sample_ids_by_endpoint": {
                endpoint: sorted(k[-1] for k in mechanical if k[2] == endpoint)
                for endpoint in sorted({k[2] for k in mechanical})
            },
            "named_phase_classes": dict(Counter(normalized_phase[k] for k in class_keys)),
            "neighbor_ordinal_comparisons": adjacent_keys,
            "neighbor_ordinal_phase_changes": label_changes,
        })
    axis_types = Counter(
        (r["points"], r["angle_first"], r["angle_last"], r["median_angle_step"], r["variable_angle_step"])
        for r in scan_rows
    )
    receipt = {
        "paper": SOURCE,
        "release": RELEASE,
        "author_repository_commit": CODE_COMMIT,
        "original_repository_commit": ORIGINAL_CODE_COMMIT,
        "source_archives": download["files"],
        "raw_resolved_source_unit": "Physical gradient strip and native instrument X/Y stage position.",
        "mechanical_source_unit": "Physical gradient ID, named cathode-end half, and ordinal sample number.",
        "case_supported_by_named_phase_table": "XRD-derived amorphous or nanocrystalline/crystalline class and indentation hardness share a named sample identity.",
        "wide_scope_registration": "Not eligible for planned raw-XRD and nominal composition optimization.",
        "fields": {
            "indentation_note": "Raw and corrected per-indent tables contain five within-site indents each.",
            "mechanical_sample_fields": site_headers,
            "derived_phase_sample_fields": phase_headers,
            "per_indent_fields": raw_headers,
            "hardness_target": "H (GPa), nanoindentation hardness.",
            "hardness_used_in_audit_selection": False,
            "nominal_pointwise_fields_found": [],
            "mechanical_stage_coordinates_found": [],
        },
        "counts": {
            "initial_named_sites": len(initial_sites),
            "raw_indents": len(raw_rows),
            "cumulative_mechanical_named_sites": len(all_sites),
            "cumulative_derived_phase_sites": len(phase_sites),
            "derived_phase_initial_named_id_matches": len(same_label_site),
            "derived_phase_all_named_id_matches": len(phase_sites),
            "derived_phase_cumulative_exact_edx_agreement": phase_composition_exact,
            "native_ras_positions": len(scan_rows),
            "raw_xrd_to_mechanical_exact_verified_pairs": 0,
            "common_nominal_input_eligible_pairs": 0,
            "gradient_strips_with_public_ras": len(thin_film_details),
            "same_recipe_independent_remakes_verified": 0,
        },
        "missing_initial_derived_phase_site_keys": absent_label_sites,
        "xrd_member_format_counts": format_counts,
        "xrd_axis_types": [
            {"points": k[0], "start": k[1], "stop": k[2], "median_step": k[3], "variable_step": k[4], "n": v}
            for k, v in sorted(axis_types.items())
        ],
        "thin_film_inventory": thin_film_details,
        "limitations": [
            "The shared 4 mm characterization convention does not establish a row-level transform between the raw scan stage and the indentation site identifiers.",
            "The planned cathode endpoint chemistries and broad gradient design do not establish calibrated composition values at individual sites before measurement.",
            "The named row-level chemical fields are post-synthesis EDX, not prospective nominal inputs.",
            "Common reported fabrication settings apply across gradients, but the archive does not establish independent remakes of the same recipe.",
        ],
    }
    (ROOT / "qualification_receipt.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8", newline="\n")
    with (ROOT / "raw_xrd_stage_inventory.csv").open("w", encoding="utf-8", newline="") as f:
        rows = sorted(scan_rows, key=lambda r: (r["gradient"], r["native_stage_x"]))
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(json.dumps({
        "counts": receipt["counts"],
        "xrd_axis_types": receipt["xrd_axis_types"],
        "raw_xrd_and_hardness_counts_by_gradient": [
            [r["gradient"], r["ras_stage_positions"], r["mechanical_named_sites"], r["derived_phase_named_sites"]]
            for r in thin_film_details
        ],
        "named_phase_neighbor_changes": sum(r["neighbor_ordinal_phase_changes"] for r in thin_film_details),
        "named_phase_neighbor_comparisons": sum(r["neighbor_ordinal_comparisons"] for r in thin_film_details),
    }, indent=2))


if __name__ == "__main__":
    main()
