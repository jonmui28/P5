"""Check source joins and stage a locally sealed W-Re-Os phase-label replay."""

import csv
import hashlib
import io
import json
import math
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import openpyxl


ROOT = Path(__file__).resolve().parent
ZIP_PATH = ROOT / "wang_source_data.zip"
GRAPHFLA_PATH = ROOT / "graphfla_wreos.csv"
SOURCE_URL = (
    "https://static-content.springer.com/esm/art:10.1038%2Fs41467-025-67301-7/"
    "MediaObjects/41467_2025_67301_MOESM5_ESM.zip"
)
MIRROR_COMMIT = "a9c75bd9428f95dc8ee665754ac69413e3bffc4c"
MIRROR_URL = (
    f"https://raw.githubusercontent.com/COLA-Laboratory/GraphFLA/{MIRROR_COMMIT}"
    "/tutorials/datasets/data/wreos.csv"
)
WORKBOOK_MEMBER = "Data Source/Figures-Data Source.xlsx"
PHASES = ("HCP", "HCP+BCT", "BCT", "BCT+BCC", "BCC")
PHASE_COLUMNS = (
    "HCP solid solution",
    "HCP + BCT-ReW",
    "BCT-ReW intermetallic",
    "BCT-ReW + BCC",
    "BCC solid solution",
)
MIRROR_LABEL_MAP = {
    "HCP": "HCP",
    "HCP+BCT-ReW": "HCP+BCT",
    "BCT-ReW": "BCT",
    "BCT-ReW+BCC": "BCT+BCC",
    "BCC": "BCC",
}
PURE_ELEMENT_RECIPES = {(0, 0, 100), (0, 100, 0), (100, 0, 0)}


def sha256(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def nominal_composition(values):
    key = tuple(values)
    integral_percents = all(isinstance(value, int) and 0 <= value <= 100 for value in key)
    if len(key) != 3 or not integral_percents or sum(key) != 100:
        raise ValueError("Invalid nominal W/Re/Os composition")
    return key


def read_phase_map(sheet):
    rows = sheet.iter_rows(min_row=1, max_col=15, values_only=True)
    if tuple(next(rows)[::3]) != PHASE_COLUMNS or next(rows) != ("W", "Re", "Os") * 5:
        raise ValueError("Unexpected Figure 2a phase headers")
    phase_by_recipe = {}
    for row in rows:
        for code, name in enumerate(PHASES):
            recipe = row[3 * code:3 * (code + 1)]
            if recipe == (None, None, None):
                continue
            recipe = nominal_composition(recipe)
            if recipe in phase_by_recipe:
                raise ValueError("Duplicate recipe in Figure 2a")
            phase_by_recipe[recipe] = name
    return phase_by_recipe


def read_hardness(sheet):
    rows = sheet.iter_rows(min_row=1, max_col=4, values_only=True)
    header = next(rows)
    if (
        " ".join(header[0].split()) != "Theoretical composition (at. %)"
        or " ".join(header[3].split()) != "Room-temperature Hardness ( HV)"
        or next(rows)[:3] != ("W", "Re", "Os")
    ):
        raise ValueError("Unexpected Figure 3a hardness headers")
    hardness_by_recipe = {}
    for w, re, os, hardness in rows:
        recipe = nominal_composition((w, re, os))
        if recipe in hardness_by_recipe or not isinstance(hardness, (float, int)):
            raise ValueError("Duplicate recipe or invalid Figure 3a hardness")
        if not math.isfinite(hardness):
            raise ValueError("Nonfinite Figure 3a hardness")
        hardness_by_recipe[recipe] = hardness
    return hardness_by_recipe


def verify_mirror(phase_by_recipe, hardness_by_recipe):
    with GRAPHFLA_PATH.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    ids = {}
    for row in rows:
        recipe = nominal_composition(int(row[name]) for name in ("W", "Re", "Os"))
        expected_id = "W{}Re{}Os{}".format(*recipe)
        if row["composition_id"] != expected_id or recipe in ids:
            raise ValueError("GraphFLA composition identifier mismatch or duplicate")
        if MIRROR_LABEL_MAP[row["phase_label"]] != phase_by_recipe[recipe]:
            raise ValueError("Disagreement between Figure 2a and GraphFLA phase")
        if float(row["H25_HV"]) != hardness_by_recipe[recipe]:
            raise ValueError("Disagreement between Figure 3a and GraphFLA hardness")
        ids[recipe] = expected_id
    if set(ids) != set(phase_by_recipe):
        raise ValueError("GraphFLA composition set differs from Figure 2a")
    return ids


def verify_geometry(recipes):
    lattice = np.abs(recipes[:, None, :] - recipes[None, :, :]).sum(axis=2)
    if np.any(lattice % 6):
        raise ValueError("Expected 3 at.% exchange lattice")
    hops = lattice // 6
    neighbors = hops == 1
    degree = neighbors.sum(axis=0)
    two_hop_degree = ((hops > 0) & (hops <= 2)).sum(axis=0)
    found = {0}
    frontier = [0]
    while frontier:
        adjacent = set(np.flatnonzero(neighbors[frontier.pop()])).difference(found)
        found.update(adjacent)
        frontier.extend(adjacent)
    minimum_span = len(recipes)
    for seed in range(256):
        rng = np.random.default_rng(seed)
        start = int(rng.integers(len(recipes)))
        selected = []
        anchors = []
        for _ in range(6):
            available = np.ones(len(recipes), dtype=bool)
            available[selected] = False
            eligible = np.flatnonzero(available & (neighbors @ available))
            if selected:
                spread = hops[eligible][:, selected].min(axis=1)
                start = int(rng.choice(eligible[spread == spread.max()]))
            partner = int(rng.choice(np.flatnonzero(neighbors[start] & available)))
            selected.extend([start, partner])
            anchors.append(start)
        if len(set(selected)) != 12 or not np.all(hops[selected[::2], selected[1::2]] == 1):
            raise ValueError("Geometry-only start lacks one-hop donor pairs")
        anchor_hops = hops[np.ix_(anchors, anchors)][np.triu_indices(len(anchors), 1)]
        minimum_span = min(minimum_span, int(anchor_hops.min()))
    return {
        "one_hop_definition": "L1 nominal at.% distance of 6, exchanging 3 at.% between two elements",
        "one_hop_undirected_edges": int(degree.sum() // 2),
        "one_hop_degree_min_max": [int(degree.min()), int(degree.max())],
        "one_hop_connected_vertices": len(found),
        "two_hop_degree_min_max": [int(two_hop_degree.min()), int(two_hop_degree.max())],
        "six_pair_geometry_seed_checks": 256,
        "smallest_pair_anchor_separation_across_seed_checks_hops": minimum_span,
    }


def main():
    input_hashes = {
        ZIP_PATH: "eef7f7f97e75db445ee84343d06fda717e22d42a5ed97bedde408c0ad873be3a",
        GRAPHFLA_PATH: "e303690c25fd07a72f523564e1b516fcc86e50aa4b9b997e18d54f62eaa4f40c",
    }
    for path, expected in input_hashes.items():
        if sha256(path) != expected:
            raise ValueError(f"Public archive hash mismatch for {path.name}")
    with ZipFile(ZIP_PATH) as archive:
        workbook_data = archive.read(WORKBOOK_MEMBER)
        members = [entry.filename for entry in archive.infolist() if not entry.is_dir()]
    workbook = openpyxl.load_workbook(io.BytesIO(workbook_data), data_only=True, read_only=True)
    phase_by_recipe = read_phase_map(workbook["Figure 2a"])
    hardness_by_recipe = read_hardness(workbook["Figure 3a"])
    workbook.close()
    intended_grid = {
        (w, re, 100 - w - re)
        for w in range(3, 94, 3)
        for re in range(3, 94, 3)
        if w + re <= 96
    }
    if (
        len(intended_grid) != 496
        or set(phase_by_recipe) != intended_grid
        or set(hardness_by_recipe) != intended_grid | PURE_ELEMENT_RECIPES
    ):
        raise ValueError("Unexpected composition audit coverage")
    ids_by_recipe = verify_mirror(phase_by_recipe, hardness_by_recipe)
    keys = sorted(ids_by_recipe)
    ids = np.array([ids_by_recipe[recipe] for recipe in keys])
    recipes = np.array(keys, dtype=np.int16)
    geometry = verify_geometry(recipes)
    phase_codes = np.array([PHASES.index(phase_by_recipe[key]) for key in keys], dtype=np.uint8)
    hardness = np.array([hardness_by_recipe[key] for key in keys], dtype=float)
    public = ROOT / "public_nominal_recipes.npz"
    sealed = ROOT / "sealed_phase_hardness25_evaluator.npz"
    np.savez_compressed(public, ids=ids, x=recipes / 100.0, elements=np.array(("W", "Re", "Os")))
    np.savez_compressed(sealed, ids=ids, phase=phase_codes, y=hardness)
    with np.load(public, allow_pickle=False) as release, np.load(sealed, allow_pickle=False) as evaluator:
        if (
            set(release.files) != {"ids", "x", "elements"}
            or set(evaluator.files) != {"ids", "phase", "y"}
            or not np.array_equal(release["ids"], evaluator["ids"])
            or not np.array_equal(release["ids"], ids)
            or not np.array_equal(release["x"], recipes / 100.0)
            or not np.array_equal(evaluator["phase"], phase_codes)
            or not np.array_equal(evaluator["y"], hardness)
        ):
            raise ValueError("Release/evaluator file verification failed")
    receipt = {
        "scope": "Data qualification and local input preparation only.",
        "paper": "https://doi.org/10.1038/s41467-025-67301-7",
        "source_url": SOURCE_URL,
        "source_zip_sha256": input_hashes[ZIP_PATH],
        "source_zip_bytes": ZIP_PATH.stat().st_size,
        "source_workbook_member": WORKBOOK_MEMBER,
        "source_workbook_sha256": hashlib.sha256(workbook_data).hexdigest(),
        "source_zip_other_file_count": len(members) - 1,
        "source_zip_ebsd_cpr_count": sum(name.lower().endswith(".cpr") for name in members),
        "mirror_url": MIRROR_URL,
        "mirror_sha256": input_hashes[GRAPHFLA_PATH],
        "mirror_phase_and_target_rowwise_exact_match": True,
        "join_recipe_key": ["W_at_pct", "Re_at_pct", "Os_at_pct"],
        "phase_sheet": "Figure 2a",
        "target_sheet": "Figure 3a",
        "target": {
            "name": "Room-temperature Vickers hardness",
            "temperature_c": 25,
            "unit": "HV",
            "load_kg": 10,
            "dwell_s": 15,
            "direction": "maximize",
        },
        "phase_rows": len(phase_by_recipe),
        "target_rows": len(hardness_by_recipe),
        "joined_rows": len(ids_by_recipe),
        "excluded_target_reference_recipes": [list(key) for key in sorted(PURE_ELEMENT_RECIPES)],
        "nominal_fraction_public_scale": "0..1",
        "phase_code_order": list(PHASES),
        "phase_labels_pub_fig2a": list(PHASE_COLUMNS),
        "complete_xrd_spectra_in_publisher_release": False,
        "assay_timing": (
            "Same completed library patch. Replay reveals phase and hardness only after selection. "
            "Actual per-patch assay timestamps are unavailable."
        ),
        "physical_library_count": 1,
        "independent_same_recipe_lot_repeats_verified": False,
        "geometry": geometry,
        "local_public_npz": {"name": public.name, "sha256": sha256(public)},
        "local_evaluator_npz": {"name": sealed.name, "sha256": sha256(sealed)},
    }
    (ROOT / "source_receipt.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "joined_rows": receipt["joined_rows"],
        "hardness_reference_rows_excluded": len(PURE_ELEMENT_RECIPES),
        "mirror_exact_match": receipt["mirror_phase_and_target_rowwise_exact_match"],
        "geometry": geometry,
        "local_public_npz": receipt["local_public_npz"],
        "local_evaluator_npz": receipt["local_evaluator_npz"],
    }, indent=2))


if __name__ == "__main__":
    main()
