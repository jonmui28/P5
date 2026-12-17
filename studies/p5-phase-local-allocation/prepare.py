"""Freeze the Sr cohort and assemble the explicitly approved E134 archive projection."""

import argparse
import hashlib
import json
import math
from pathlib import Path
import re

import numpy as np


NOMINAL_QUERY = (
    "https://contribs-api.materialsproject.org/contributions/?project=Multinary_Oxides"
    "&data__elements__A1__exact=Sr&data__elements__A2__exact=Sr"
    "&_fields=id%2Cidentifier%2Cformula%2Cdata.elements%2Cdata.tolerance"
    "&_limit=500&_page=1"
)
OUTCOME_QUERY = NOMINAL_QUERY.replace(
    "data.tolerance&", "data.tolerance%2Cdata.perovskite%2Cdata.dH.decomposition&"
)
NOMINAL_SHA256 = "f5001cd31c0cae68617ef419aca4ef2a7936a439e34f97a19d2aff1ff4d1e6a1"
OUTCOME_SHA256 = "6b8253fb5027d97e10f678fea43d2eaf8b89eb60b709478acfb77eb5a59b9527"
EXPECTED_ROWS = 255
EXPECTED_ELEMENTS = 36
TOLERANCE_SCALE = 0.5


def digest(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")


def read_projection(path, expected):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError(f"source checksum changed: {path.name}")
    data = json.loads(raw)
    rows = data["data"]
    if (
        data["total_count"] != EXPECTED_ROWS
        or data["total_pages"] != 1
        or data["has_more"] is not False
        or len(rows) != EXPECTED_ROWS
    ):
        raise ValueError(f"source pagination or roster changed: {path.name}")
    ids = [row["id"] for row in rows]
    if len(set(ids)) != EXPECTED_ROWS or any(re.fullmatch(r"[0-9a-f]{24}", key) is None for key in ids):
        raise ValueError(f"expected a unique canonical source ID for each row: {path.name}")
    return rows


def scalar(field, unit):
    value = field["value"]
    if field["unit"] != unit or type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError("missing, nonfinite, or differently unitized source scalar")
    return float(value)


def nominal_record(row):
    data = row["data"]
    elements = data["elements"]
    if elements["A1"] != "Sr" or elements["A2"] != "Sr" or elements["B1"] == elements["B2"]:
        raise ValueError("source row violates fixed Sr and distinct equimolar B-site chemistry")
    ordered = [elements["B1"], elements["B2"]]
    if any(re.fullmatch(r"[A-Z][a-z]?", element) is None for element in ordered):
        raise ValueError("source B element identity is malformed")
    return {
        "id": row["id"],
        "identifier": row["identifier"],
        "formula": row["formula"],
        "source_b_order": ordered,
        "b_pair": sorted(ordered),
        "t": scalar(data["tolerance"]["t"], ""),
        "tau": scalar(data["tolerance"]["tau"], ""),
    }


def nominal_geometry(base):
    records = sorted(
        map(nominal_record, read_projection(base / "nominal_source.json", NOMINAL_SHA256)),
        key=lambda row: row["b_pair"],
    )
    if (
        len({tuple(row["b_pair"]) for row in records}) != EXPECTED_ROWS
        or len({row["identifier"] for row in records}) != EXPECTED_ROWS
        or any(not row["formula"] for row in records)
    ):
        raise ValueError("more than one contribution per canonical recipe or malformed formula")
    elements = sorted({element for row in records for element in row["b_pair"]})
    if len(elements) != EXPECTED_ELEMENTS:
        raise ValueError("public element catalog changed")
    cols = {element: index for index, element in enumerate(elements)}
    fractions = np.zeros((EXPECTED_ROWS, EXPECTED_ELEMENTS))
    tolerance = np.array([[row["t"], row["tau"]] for row in records])
    for index, row in enumerate(records):
        fractions[index, [cols[element] for element in row["b_pair"]]] = 0.5
    center = tolerance.mean(axis=0)
    spread = tolerance.std(axis=0)
    if (spread <= 0).any():
        raise ValueError("public tolerance factor has no finite variation")
    features = np.column_stack((fractions, TOLERANCE_SCALE * (tolerance - center) / spread))
    if features.shape != (EXPECTED_ROWS, EXPECTED_ELEMENTS + 2) or not np.isfinite(features).all():
        raise ValueError("the complete public feature matrix is required")
    receipt = {
        "experiment": 134,
        "nominal_query": NOMINAL_QUERY,
        "nominal_source_sha256": NOMINAL_SHA256,
        "nominal_count": len(records),
        "element_catalog": elements,
        "feature_columns": elements + ["goldschmidt_t_scaled", "bartel_tau_scaled"],
        "population_tolerance_center": center.tolist(),
        "population_tolerance_std": spread.tolist(),
        "tolerance_scale": TOLERANCE_SCALE,
        "ordered_records": records,
    }
    return features, receipt


def assemble(base, features, nominal):
    registration = json.loads((base / "registration.json").read_text(encoding="utf-8-sig"))
    if (
        registration["experiment"] != 134
        or registration["nominal_recipe_count"] != EXPECTED_ROWS
        or registration["nominal_metadata_sha256"] != NOMINAL_SHA256
        or registration["source_sha256"] != OUTCOME_SHA256
    ):
        raise ValueError("frozen registration does not authorize this exact source tape")
    raw = read_projection(base / "outcome_source.sealed.json", OUTCOME_SHA256)
    lookup = {row["id"]: row for row in raw}
    records = nominal["ordered_records"]
    if lookup.keys() != {row["id"] for row in records}:
        raise ValueError("outcome projection does not cover the exact frozen recipe IDs")
    if any(nominal_record(lookup[row["id"]]) != row for row in records):
        raise ValueError("outcome projection changed a frozen nominal field")
    labels = np.empty(EXPECTED_ROWS, dtype=np.uint8)
    enthalpy = np.empty(EXPECTED_ROWS)
    for index, row in enumerate(records):
        source = lookup[row["id"]]["data"]
        enthalpy[index] = scalar(source["dH"]["decomposition"], "eV")
        topology = source["perovskite"]
        if topology not in ("Yes", "No"):
            raise ValueError("publisher connectivity must be explicitly Yes or No")
        labels[index] = topology == "Yes"
    path = base / "development.npz"
    np.savez_compressed(
        path,
        x=features,
        y=-1000 * enthalpy,
        structure=labels,
        decomposition_ev_per_atom=enthalpy,
        formula=np.array([row["formula"] for row in records]),
        source_ids=np.array([row["id"] for row in records]),
        nominal_b_pairs=np.array([row["b_pair"] for row in records]),
    )
    write_json(
        base / "input_receipt.json",
        {
            "experiment": 134,
            "source_query": OUTCOME_QUERY,
            "source_sha256": OUTCOME_SHA256,
            "nominal_metadata_sha256": NOMINAL_SHA256,
            "nominal_receipt_sha256": digest(base / "nominal_receipt.json"),
            "development_sha256": digest(path),
            "n_rows": len(records),
            "n_recipe_features": features.shape[1],
            "source_enthalpy_unit": "eV/atom",
            "policy_reward": "negative decomposition enthalpy in meV/atom",
            "network_state": "publisher Yes=1 or No=0 after DFT relaxation",
        },
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("mode", choices=("nominal", "assemble"))
    args = parser.parse_args()
    features, receipt = nominal_geometry(args.base)
    write_json(args.base / "nominal_receipt.json", receipt)
    if args.mode == "assemble":
        assemble(args.base, features, receipt)
    print(f"E134 {args.mode}: {features.shape[0]} pinned rows, {features.shape[1]} nominal features")


if __name__ == "__main__":
    main()
