"""Recover E135's frozen public roster, seal exact outcomes, and assemble the tape."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import math
from pathlib import Path
import re
from subprocess import check_output
from urllib.parse import urlencode
from zipfile import ZipFile, ZipInfo

import numpy as np


API = "https://contribs-api.materialsproject.org/contributions/?"
PROJECT = "Multinary_Oxides"
EXPERIMENT = 135
COUNT = 136
NOMINAL_SHA256 = "1da1ecc2da02336a2758aa1c2561b46060d4fbe6f3d3098d0ab37b30339b476a"
ROSTER_SHA256 = "4b162e8bc4e12dc3001743db16ebe41a7d4289a6b8284108e0369b29aadc6355"
OUTCOME_FIELDS = "id,identifier,formula,data.elements,data.oxidation,data.tolerance,data.perovskite,data.dH.decomposition"
PAGE_SIZE = 48


def sha(body):
    return hashlib.sha256(body).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def canonical(obj):
    return json.dumps(obj, separators=(",", ":")).encode()


def write(path, obj):
    path.write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")


def fetch(url):
    if not url.startswith(API):
        raise ValueError("unexpected public source endpoint")
    return check_output(["curl.exe", "-fsSL", "--retry", "2", "--max-time", "30", url])


def source_scalar(field, unit):
    value = field["value"]
    if field["unit"] != unit or type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError("source scalar missing, nonfinite or differently unitized")
    return float(value)


def key(row):
    source = row["data"]
    a1, a2, b1, b2 = (source["elements"][site] for site in ("A1", "A2", "B1", "B2"))
    if a1 != a2 or b1 == b2 or "Se" not in (b1, b2):
        return None
    se = "B1" if b1 == "Se" else "B2"
    if source_scalar(source["oxidation"][se], "") != 4:
        return None
    return (a1, *sorted((b1, b2)))


def freeze_nominal(base):
    source_path = base / "nominal_receipt.json"
    body = source_path.read_bytes()
    if sha(body) != NOMINAL_SHA256:
        raise ValueError("nominal support-census receipt differs from the frozen bytes")
    frozen = json.loads(body)
    pages = frozen["nominal_source_pages"]
    with ThreadPoolExecutor(max_workers=3) as pool:
        blobs = list(pool.map(fetch, [page["query"] for page in pages]))
    records = {}
    for requested, raw in zip(pages, blobs):
        if len(raw) != requested["bytes"] or sha(raw) != requested["sha256"]:
            raise ValueError("publisher nominal page changed")
        rows = json.loads(raw)["data"]
        if len(rows) != requested["rows"]:
            raise ValueError("publisher nominal page is incomplete")
        for row in rows:
            if set(row["data"]) != {"elements", "oxidation", "tolerance"}:
                raise ValueError("publisher nominal schema changed")
            qualifying = key(row)
            if qualifying is None:
                continue
            if qualifying in records:
                raise ValueError("duplicate canonical recipe in qualified source")
            records[qualifying] = row
    rows = [row for _, row in sorted(records.items())]
    assert_roster(rows)
    write(base / "nominal_roster.json", rows)
    return rows


def assert_roster(rows):
    keys = [key(row) for row in rows]
    ids = [row["id"] for row in rows]
    if (len(rows) != COUNT or None in keys or sorted(set(keys)) != keys or len(set(ids)) != COUNT
            or any(re.fullmatch(r"[0-9a-f]{24}", identifier) is None for identifier in ids)):
        raise ValueError("invalid exact E135 nominal roster")
    if sha(canonical(list(zip(keys, ids)))) != ROSTER_SHA256:
        raise ValueError("admitted contribution IDs differ from the frozen E134 census")


def read_nominal(base):
    if sha((base / "nominal_receipt.json").read_bytes()) != NOMINAL_SHA256:
        raise ValueError("nominal receipt changed")
    rows = read(base / "nominal_roster.json")
    assert_roster(rows)
    return rows


def outcome_queries(rows):
    ids = [row["id"] for row in rows]
    for chunk, start in enumerate(range(0, COUNT, PAGE_SIZE), 1):
        members = ids[start:start + PAGE_SIZE]
        search = {"project": PROJECT, "id__in": ",".join(members), "_fields": OUTCOME_FIELDS,
                  "_limit": PAGE_SIZE, "_sort": "id", "page": 1}
        yield f"page-{chunk:02d}.json", API + urlencode(search), members


def seal(base, rows):
    archive = base / "source_outcomes.sealed.zip"
    metadata = []
    with ZipFile(archive, "w") as package:
        for name, query, members in outcome_queries(rows):
            content = fetch(query)
            package.writestr(ZipInfo(name), content)
            metadata.append({"member": name, "query": query, "admitted_rows": len(members),
                             "bytes": len(content), "sha256": sha(content)})
    receipt = {"experiment": EXPERIMENT, "source_sha256": sha(archive.read_bytes()),
               "nominal_metadata_sha256": NOMINAL_SHA256, "nominal_roster_sha256": ROSTER_SHA256,
               "nominal_roster_file_sha256": sha((base / "nominal_roster.json").read_bytes()), "pages": metadata}
    write(base / "source_outcome_receipt.json", receipt)
    return receipt


def build_geometry(rows):
    keys = [key(row) for row in rows]
    av = sorted({record[0] for record in keys})
    bv = sorted({atom for record in keys for atom in record[1:]})
    a = np.array([[float(record[0] == atom) for atom in av] for record in keys])
    b = np.array([[0.5 * float(atom in record[1:]) for atom in bv] for record in keys])
    tolerance = np.array([[source_scalar(row["data"]["tolerance"][q], "") for q in ("t", "tau")] for row in rows])
    scale = tolerance.std(axis=0)
    if (scale == 0).any() or (len(av), len(bv)) != (18, 25):
        raise ValueError("unexpected public recipe geometry")
    x = np.column_stack((a, b, 0.5 * (tolerance - tolerance.mean(axis=0)) / scale))
    fields = [f"A_{atom}" for atom in av] + [f"B_{atom}" for atom in bv] + ["goldschmidt_t_scaled", "bartel_tau_scaled"]
    return x, fields


def source_outcomes(base, receipt, rows):
    sealed_path = base / "source_outcomes.sealed.zip"
    if sha(sealed_path.read_bytes()) != receipt["source_sha256"]:
        raise ValueError("sealed data checksum does not match the source receipt")
    queries = list(outcome_queries(rows))
    with ZipFile(sealed_path) as package:
        if package.namelist() != [q[0] for q in queries] or len(receipt["pages"]) != len(queries):
            raise ValueError("sealed source bundle has unexpected pages")
        by_id = {}
        for planned, registered in zip(queries, receipt["pages"]):
            name, query, members = planned
            content = package.read(name)
            if (registered["member"] != name or registered["query"] != query or registered["admitted_rows"] != len(members)
                    or registered["bytes"] != len(content) or registered["sha256"] != sha(content)):
                raise ValueError("publisher outcome page or metadata differs from the sealed source receipt")
            response = json.loads(content)
            page_rows = response["data"]
            if (response["has_more"] is not False or response["total_pages"] != 1 or response["total_count"] != len(members)
                    or len(page_rows) != len(members) or {r["id"] for r in page_rows} != set(members)):
                raise ValueError("publisher did not return exactly the expected source IDs")
            by_id.update({row["id"]: row for row in page_rows})
    y, state = [], []
    for nominal in rows:
        matching = by_id[nominal["id"]]
        measurements = matching["data"].copy()
        label = measurements.pop("perovskite")
        enthalpy = source_scalar(measurements.pop("dH")["decomposition"], "eV")
        if {**matching, "data": measurements} != nominal or label not in ("Yes", "No"):
            raise ValueError("source nominal metadata changed or the state label is invalid")
        state.append(label == "Yes")
        y.append(enthalpy)
    structure = np.array(state, dtype=np.uint8)
    if int(structure.sum()) != 116:
        raise ValueError("network-state count differs from the previous exact cohort census")
    return np.array(y), structure


def assemble(base, rows):
    reg = read(base / "registration.json")
    source_receipt = read(base / "source_outcome_receipt.json")
    if (reg["experiment"] != EXPERIMENT or reg["nominal_recipe_count"] != COUNT
            or reg["nominal_metadata_sha256"] != NOMINAL_SHA256
            or reg["source_sha256"] != source_receipt["source_sha256"]
            or source_receipt["nominal_roster_sha256"] != ROSTER_SHA256
            or source_receipt["nominal_roster_file_sha256"] != sha((base / "nominal_roster.json").read_bytes())):
        raise ValueError("registered input bindings do not match the frozen cohort")
    x, columns = build_geometry(rows)
    energy, structure = source_outcomes(base, source_receipt, rows)
    development = base / "development.npz"
    np.savez_compressed(development, x=x, y=-1000.0 * energy, structure=structure,
                        decomposition_ev_per_atom=energy, formula=np.array([row["formula"] for row in rows]),
                        source_ids=np.array([row["id"] for row in rows]), nominal_keys=np.array([key(row) for row in rows]))
    write(base / "input_receipt.json", {
        "experiment": EXPERIMENT, "source_sha256": source_receipt["source_sha256"],
        "nominal_metadata_sha256": NOMINAL_SHA256, "nominal_roster_sha256": ROSTER_SHA256,
        "development_sha256": sha(development.read_bytes()), "n_rows": len(rows), "n_recipe_features": x.shape[1],
        "nominal_feature_columns": columns, "target": "negative signed decomposition enthalpy in meV/atom",
        "structure": "same-row published perovskite network retention, Yes=1/No=0",
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("mode", choices=("nominal", "seal", "assemble"))
    args = parser.parse_args()
    if args.mode == "nominal":
        rows = freeze_nominal(args.base)
    else:
        rows = read_nominal(args.base)
    if args.mode == "seal":
        receipt = seal(args.base, rows)
        print(f"sealed source SHA-256 {receipt['source_sha256']}")
    elif args.mode == "assemble":
        assemble(args.base, rows)
    print(f"E135 {args.mode}: {len(rows)} frozen public recipes")


if __name__ == "__main__":
    main()
