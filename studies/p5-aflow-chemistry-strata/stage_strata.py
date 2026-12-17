"""Fix smaller AFLOW pools and their starting IDs using a pre-outcome chemistry census."""
import json
from pathlib import Path

import numpy as np

from campaign_runner import digest, read, require
from scipy.spatial.distance import cdist


def panels(x, seed):
    distances = cdist(x, x)
    members, ordered = set(), []
    for first in np.random.default_rng(seed).permutation(len(x)):
        paid = [int(first)]
        clearance = distances[first].copy()
        clearance[first] = -np.inf
        while len(paid) < 12:
            site = int(np.lexsort((np.arange(len(x)), -np.round(clearance, 12)))[0])
            paid.append(site)
            clearance = np.minimum(clearance, distances[site])
            clearance[paid] = -np.inf
        membership = tuple(sorted(paid))
        if membership not in members:
            members.add(membership)
            ordered.append({"paid": paid})
        if len(ordered) == 24:
            return ordered
    raise ValueError("could not build 24 public maximin starts")


def main():
    root = Path(__file__).resolve().parent
    proof = root / "aflow_nominal_strata.json"
    require(digest(proof) == "4756a6862414e244533014815854348ec3e82f0208c1a8af6c276122ef945081",
            "nominal-only chemistry census changed")
    census = read(proof)
    parent = read(root / "published_banks.json")["aflow"]
    tapes = {}
    for kind in ("nominal", "evaluation"):
        source = root / parent[f"{kind}_file"]
        require(digest(source) == parent[f"{kind}_sha256"], "source bank changed")
        with np.load(source, allow_pickle=False) as bank:
            tapes[kind] = {name: bank[name] for name in bank.files}
    public = tapes["nominal"]
    geometry = root / "aflow_geometry_features.npz"
    expected = read(root / "geometry_features_receipt.json")["banks"]["aflow"]["sha256"]
    require(digest(geometry) == expected, "published-derived geometry changed")
    with np.load(geometry, allow_pickle=False) as bank:
        tapes["structure"] = {name: bank[name] for name in bank.files}
    require(np.array_equal(tapes["structure"]["source_ids"], public["source_ids"]), "misaligned source geometry")
    result = {}
    for stratum, bank_name, count, seed in (("both_d_block", "aflow_dd", 351, 15420261217),
                                            ("d_block_x_main_group", "aflow_dm", 221, 15420261218)):
        rows = np.asarray(census["strata"][stratum]["original_ordinals"], dtype=int)
        require(rows.shape == np.unique(rows).shape == (count,) and (rows >= 0).all()
                and (rows < parent["rows"]).all(), "invalid fixed nominal ordinals")
        options = parent | {"rows": count, "starts": 24, "new_scope": True, "stratum": stratum,
                            "stratum_provenance_sha256": digest(proof), "feature_parent_ordinals": rows.tolist()}
        for kind, data in tapes.items():
            name = f"{bank_name}_{'geometry_features' if kind == 'structure' else kind}.npz"
            file = root / name
            with file.open("xb") as stream:
                np.savez_compressed(stream, **{key: value[rows] for key, value in data.items()})
            options[f"{kind}_file"], options[f"{kind}_sha256"] = file.name, digest(file)
        roster = {"experiment": 146, "mode": "panels", "seed": seed, "nominal_rows": count,
                  "trials": panels(public["x"][rows], seed)}
        file = root / f"{bank_name}_parent.json"
        with file.open("x", encoding="utf-8", newline="\n") as stream:
            json.dump(roster, stream, separators=(",", ":"))
            stream.write("\n")
        options["parent_file"], options["parent_sha256"] = file.name, digest(file)
        result[bank_name] = options
    (root / "aflow_strata_banks.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
