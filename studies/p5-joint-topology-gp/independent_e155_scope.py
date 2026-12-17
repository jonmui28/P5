"""Verify E155's single-record roster and paid starts against the public E136 archive."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import re
from zipfile import ZipFile

import numpy as np

from independent_series_audit import completed_campaign, read, require, sha


PUBLISHED = "214a01585bee0bd058387a52c9f616a3d6b9a3693dd1a6ed5a2cf93fe6a5883b"
PREFIX = "studies/p5-mixed-se-topology-local/"
ROWS, STARTS = 3526, 24


def verify_panel_rows(config, panels, features):
    require(config.get("single_record") and config["new_scope"] and config["publication_number"] == 136
            and config["publication_zip_sha256"] == PUBLISHED and panels["experiment"] == 136
            and panels["mode"] == "panels" and panels["nominal_rows"] == config["rows"] == len(features) == ROWS,
            "restricted replay differs from the E136 single-record roster")
    trials = panels["trials"]
    paid = [row["paid"] for row in trials]
    require(len(paid) == len({tuple(sorted(row)) for row in paid}) == config["starts"] == STARTS
            and all(set(row) == {"paid"} for row in trials)
            and all(len(row) == len(set(row)) == 12 and all(type(i) is int and 0 <= i < ROWS for i in row)
                    for row in paid), "invalid reserved E136 recipe starts")
    return trials


def receipt_files(bundle, receipt, names):
    files = {name: bundle.read(PREFIX + name) for name in names}
    require(all(hashlib.sha256(body).hexdigest() == receipt["source_member_sha256"][name]
                for name, body in files.items()), "extracted E136 public member differs")
    return files


def verify_source(stage, archive, registration, allow_observations=False):
    config = registration["banks"]["se"]
    receipt_path = stage / config["source_receipt_file"]
    require(sha(archive) == PUBLISHED and sha(receipt_path) == config["source_receipt_sha256"],
            "E136 archive or stage source receipt differs")
    if allow_observations:
        completed_campaign(stage, registration["experiment"])
    receipt = read(receipt_path)
    require(receipt["source_archive_sha256"] == PUBLISHED, "receipt does not identify the exact E136 archive")
    for kind in ("nominal", "evaluation", "parent"):
        name = config[f"{kind}_file"]
        require(sha(stage / name) == config[f"{kind}_sha256"] == receipt["prepared_file_sha256"][name],
                f"E155 source tape changed for {kind}")
    with ZipFile(archive) as bundle:
        files = receipt_files(bundle, receipt, ("nominal_roster.json", "development.npz", "campaign.json"))
    rows = json.loads(files["nominal_roster.json"])
    ids = [row["id"] for row in rows]
    require(len(ids) == len(set(ids)) == ROWS and all(re.fullmatch("[0-9a-f]{24}", tag) for tag in ids),
            "missing or ambiguous E136 one-record archive identifiers")
    element_keys, t = [], []
    for row in rows:
        points = row["data"]
        first = sorted([points["elements"]["A1"], points["elements"]["A2"]])
        second = sorted([points["elements"]["B1"], points["elements"]["B2"]])
        require(len(set(first + second)) == 4 and "Se" in second, "invalid published selenium recipe")
        element_keys.append(first + second)
        t.append(points["tolerance"]["t"]["value"])
    panel_path = stage / config["parent_file"]
    nominal_path = stage / config["nominal_file"]
    with np.load(nominal_path, allow_pickle=False) as sealed, np.load(io.BytesIO(files["development.npz"]),
                                                                   allow_pickle=False) as archived:
        sizes = (len({value for row in element_keys for value in row[:2]}),
                 len({value for row in element_keys for value in row[2:]}))
        require(sizes == (37, 36) and np.array_equal(sealed["x"], archived["x"])
                and np.array_equal(sealed["source_ids"], archived["source_ids"])
                and np.array_equal(sealed["source_ids"], ids)
                and np.array_equal(archived["nominal_keys"], element_keys)
                and np.array_equal(sealed["composition"], sealed["x"][:, :73] / 2)
                and np.allclose(sealed["vec"], -np.abs(np.asarray(t) - 1), rtol=0, atol=1e-12),
                "prepared E155 nominal geometry differs from the published E136 recipes")
        panels = verify_panel_rows(config, read(panel_path), sealed["x"])
        if allow_observations:
            with np.load(stage / config["evaluation_file"], allow_pickle=False) as echo:
                require(set(echo.files) == {"y", "phase"} and np.array_equal(echo["y"], archived["y"])
                        and np.array_equal(echo["phase"], archived["structure"]),
                        "verified E155 evaluated rewards or paid topology differ from public source")
    source = json.loads(files["campaign.json"])
    require(source["experiment"] == 136 and source["development_rows"] == ROWS
            and panels == [{"paid": item["paid"]} for item in source["trials"]],
            "prepared paid prefixes differ from the archived E136 ordered start list")
    return {"nominal_rows": ROWS, "matched_paid_starts": len(panels), "evaluated_source_verified": allow_observations}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", type=Path)
    parser.add_argument("archive", type=Path)
    parser.add_argument("registry", type=Path)
    parser.add_argument("--verified-campaign", action="store_true")
    args = parser.parse_args()
    print(json.dumps(verify_source(args.stage, args.archive, read(args.registry), args.verified_campaign)))
