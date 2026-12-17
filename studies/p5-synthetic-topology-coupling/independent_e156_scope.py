"""Independent reconstruction of E156's paired topology maps and fixed nominal starts."""
import argparse
from pathlib import Path
import json

import numpy as np
from scipy.spatial.distance import pdist, squareform

from independent_series_audit import completed_campaign, read, require, sha


NOMINAL_SHA = "4d91a664ac1d18ec2e822fdd82ed8278e490c820f2084287ea196b288eea9b29"
SOURCE_STARTS_SHA = "2cddffbbcb5a927d31b5e5786fd3d3f34846b60c8fa6d55ed1be2af94238ba5d"
SEEDS = (15620261221, 15620261222, 15620261223)
N_ROWS, N_STARTS = 351, 8


def verify_panel_rows(config, report, features):
    require(config.get("synthetic") and config["new_scope"] and config["nominal_sha256"] == NOMINAL_SHA
            and config["paired_seed"] in SEEDS and config["evaluator_condition"] in ("null", "shared")
            and report["experiment"] == 156 and report["mode"] == "panels"
            and report["nominal_rows"] == config["rows"] == len(features) == N_ROWS
            and report["source_panel_sha256"] == SOURCE_STARTS_SHA,
            "synthetic starts differ from the fixed AFLOW nominal design")
    trials = report["trials"]
    require(len(trials) == config["starts"] == N_STARTS
            and all(set(row) == {"paid"} and len(row["paid"]) == len(set(row["paid"])) == 12
                    and all(type(i) is int and 0 <= i < N_ROWS for i in row["paid"]) for row in trials),
            "wrong fixed synthetic panel size, order, or indices")
    return trials


def matrices(x):
    distances = pdist(x)
    median = float(np.median(distances))
    roots = []
    for scale in (0.5, 1.5):
        r = squareform(distances) / (scale * median / np.sqrt(5))
        covariance = (1 + r + r**2 / 3) * np.exp(-r)
        covariance += 1e-10 * np.eye(len(x))
        covariance /= 1 + 1e-10
        roots.append(np.linalg.cholesky(covariance))
    return median, roots


def recompute(roots, seed):
    draws = [np.random.default_rng(child).standard_normal(len(roots[0]))
             for child in np.random.SeedSequence(seed).spawn(4)]
    p, t, u, e = draws
    readout = roots[1] @ t
    private = (np.sqrt(.75) * roots[0]) @ p
    independent_long = roots[1] @ u
    return (readout + .5 * e >= 0).astype(np.int8), {
        "null": 100 * private + 50 * independent_long, "shared": 100 * private + 50 * readout,
    }


def verify_generated_campaign(stage):
    cfg = read(stage / "registration.json")
    completed_campaign(stage, cfg["experiment"])
    public = stage / "aflow_dd_nominal.npz"
    source_panels = stage / "aflow_dd_parent.json"
    receipt = read(stage / "synthetic_topology_receipt.json")
    require(sha(public) == NOMINAL_SHA and sha(source_panels) == SOURCE_STARTS_SHA
            and receipt["public_nominal_sha256"] == NOMINAL_SHA
            and receipt["public_parent_file_sha256"] == SOURCE_STARTS_SHA
            and receipt["generator_sha256"] == sha(stage / "stage_synthetic_topology.py")
            and not receipt["numerical_archived_fields_read"],
            "synthetic generation diverged from the review-sealed public inputs")
    manifest = stage / receipt["manifest_file"]
    require(sha(manifest) == receipt["manifest_sha256"] and read(manifest) == cfg["banks"],
            "registration differs from the exact generated bank manifest")
    require(sha(stage / "GENERATION_REVIEW.md") == receipt["generation_review_sha256"],
            "generation receipt differs from the approved synthesis recipe")
    with np.load(public, allow_pickle=False) as tape:
        x = tape["x"]
    median, roots = matrices(x)
    require(abs(receipt["nominal_median_distance"] - median) < 1e-12,
            "the generated kernel scale differs from independent nominal distances")
    expected_panels = read(source_panels)["trials"][:N_STARTS]
    max_error, banks = 0., []
    for bank, options in cfg["banks"].items():
        seed = options["paired_seed"]
        family = f"synthetic_{1 + SEEDS.index(seed):02d}"
        variant = options["evaluator_condition"]
        require(bank == f"{family}_{variant}" and options["family"] == family
                and receipt["maps"][family]["seed"] == seed, "wrong paired map ID or seed")
        panels = stage / options["parent_file"]
        require(sha(panels) == options["parent_sha256"] == receipt["fixed_panels_sha256"]
                and verify_panel_rows(options, read(panels), x) == expected_panels,
                "generated starts differ from the exact eight prefixed AFLOW nominal panels")
        expected_labels, expected_y = recompute(roots, seed)
        path = stage / options["evaluation_file"]
        require(sha(path) == options["evaluation_sha256"], "synthetic evaluation tape changed")
        with np.load(path, allow_pickle=False) as tape:
            require(set(tape.files) == {"y", "phase"} and np.array_equal(expected_labels, tape["phase"]),
                    "independently reconstructed phases or allowed fields differ")
            error = float(np.max(np.abs(tape["y"] - expected_y[variant])))
            require(error < 1e-9, "independently reconstructed synthetic reward differs")
            max_error = max(error, max_error)
        banks.append(bank)
    require(len(banks) == 2 * len(SEEDS) and len(set(banks)) == len(banks),
            "a registered latent field is missing a null or shared counterpart")
    return {"paired_maps": len(SEEDS), "synthesized_banks": len(banks), "max_abs_reward_difference": max_error}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", type=Path)
    args = parser.parse_args()
    print(json.dumps(verify_generated_campaign(args.stage)))
