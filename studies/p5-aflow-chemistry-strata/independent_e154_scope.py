"""Reconstruct the AFLOW chemistry restrictions using only the published nominal roster."""
import argparse
import hashlib
import io
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from scipy.spatial.distance import pdist, squareform

from independent_series_audit import read, require, sha


SCOPES = {"both_d_block": (351, 15420261217), "d_block_x_main_group": (221, 15420261218)}
CENSUS = "4756a6862414e244533014815854348ec3e82f0208c1a8af6c276122ef945081"
PUBLISHED = "2204802f3fdef6f18d863bd05d5d48a24c0c86c029b2f4563df7e767df858d47"


def verify_panel_rows(config, report, x):
    count, seed = SCOPES[config["stratum"]]
    require(config["new_scope"] and config["stratum_provenance_sha256"] == CENSUS
            and report["experiment"] == 146 and report["mode"] == "panels"
            and report["nominal_rows"] == config["rows"] == len(x) == count and report["seed"] == seed,
            "restricted starts differ from the declared chemistry-only design")
    distances = squareform(pdist(x))
    observed = set()
    start_rows = []
    for initial in np.random.default_rng(seed).permutation(count):
        paid = [int(initial)]
        while len(paid) < 12:
            remaining = np.setdiff1d(np.arange(count), paid)
            minimums = np.round(distances[np.ix_(remaining, paid)].min(axis=1), 12)
            paid.append(int(remaining[np.argmax(minimums)]))
        distinct = tuple(sorted(paid))
        if distinct not in observed:
            observed.add(distinct)
            start_rows.append({"paid": paid})
        if len(start_rows) == 24:
            break
    require(start_rows == report["trials"] and len(start_rows) == config["starts"] == 24,
            "published restricted starts differ from independent nominal maximin reconstruction")
    return start_rows


def archive_member(bundle, name, expected):
    paths = [path for path in bundle.namelist() if path.rsplit("/", 1)[-1] == name]
    payloads = [bundle.read(path) for path in paths]
    matches = [payload for payload in payloads if hashlib.sha256(payload).hexdigest() == expected]
    require(len(matches) == 1, f"cannot uniquely identify the exact published digest for {name}")
    return matches[0]


def verify_groups(stage, archive, banks, census_file):
    require(sha(census_file) == CENSUS and sha(archive) == PUBLISHED, "changed AFLOW publication or nominal census")
    census = read(census_file)
    members = census["nominal_archive_members_sha256"]
    with ZipFile(archive) as bundle:
        roster = json.loads(archive_member(bundle, "nominal_roster.json", members["nominal_roster.json"]))
        source = archive_member(bundle, "nominal.npz", members["nominal.npz"])
    d_block, main_group = (set(census[key]) for key in ("d_block", "specified_main_group"))
    require(d_block.isdisjoint(main_group), "element lists overlap")
    classification = {key: [] for key in SCOPES}
    for n, recipe in enumerate(roster):
        elements = set(recipe["elements"])
        require(len(elements) == 2, "source nominal row is not a paired binary")
        if elements <= d_block:
            classification["both_d_block"].append(n)
        if len(elements & d_block) == 1 and len(elements & main_group) == 1:
            classification["d_block_x_main_group"].append(n)
    result = {}
    with np.load(io.BytesIO(source), allow_pickle=False) as whole:
        for bank, options in banks.items():
            stratum = options["stratum"]
            group = census["strata"][stratum]
            indices = classification[stratum]
            require(indices == group["original_ordinals"] == options["feature_parent_ordinals"]
                    and len(indices) == group["recipes"] == SCOPES[stratum][0],
                    f"{bank}: restricted original ordinals differ from independent chemistry classification")
            branch_ids = [[branch["auid"] for branch in roster[i]["branches"]] for i in indices]
            require(branch_ids == group["ordered_branch_source_ids"],
                    f"{bank}: source branch IDs changed within the fixed chemistry subset")
            path = stage / options["nominal_file"]
            require(sha(path) == options["nominal_sha256"], f"{bank}: changed restricted nominal tape")
            with np.load(path, allow_pickle=False) as local:
                require(set(whole.files) == set(local.files)
                        and all(np.array_equal(whole[field][indices], local[field]) for field in local.files),
                        f"{bank}: restricted nominal rows differ from the existing published tape")
                starts = verify_panel_rows(options, read(stage / options["parent_file"]), local["x"])
            result[bank] = {"stratum": stratum, "nominal_rows": len(indices), "matched_maximin_starts": len(starts)}
    require({row["stratum"] for row in result.values()} == SCOPES.keys(), "missing or duplicated chemistry scope")
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage", type=Path)
    p.add_argument("archived_zip", type=Path)
    p.add_argument("registry", type=Path)
    p.add_argument("census", type=Path)
    args = p.parse_args()
    configuration = read(args.registry)
    print(json.dumps(verify_groups(args.stage, args.archived_zip, configuration.get("banks", configuration),
                                   args.census), sort_keys=True))
