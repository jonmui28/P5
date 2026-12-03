"""Prepare the eight reviewed P5 comparison bundles without simulating spectra."""
import argparse
import json
from pathlib import Path
import re
from shutil import copyfile

import numpy as np

from p5_program_replay import CASES, digest, pair_scale, read_json, split, write_json

ROOT = Path(__file__).resolve().parents[1]
PROGRAM = "p5-structure-eight-v1"
PUBLIC_MANIFEST = ROOT / "programs" / f"{PROGRAM}.json"
ARCHIVE = ROOT / "runs" / "_program_pool" / PROGRAM
GENERATOR_SHA = "cd7471c44f73a03550923b5897034be767f5f6b2d56ff824ade2ed2e031994dd"
P4_COMMON_SHA = "dadb2d791b70445ca97be74d44cd8fe71b425e05826883d8f35d899a020285dd"


def audit(p4, prepared_seeds):
    pattern = re.compile(r"(?<!\d)(?:" + "|".join(map(str, sorted(prepared_seeds))) + r")(?!\d)")
    result = {}
    for folder in (p4 / "benchmarks", ROOT / "runs"):
        for path in sorted(folder.rglob("*manifest.json")):
            if pattern.search(path.read_text(encoding="utf-8-sig")):
                raise ValueError(f"A prospective seed occurs in {path}.")
            result[path.relative_to(folder.parent.parent).as_posix()] = digest(path)
    return result


def stage(p4, review_path):
    review = read_json(review_path)
    if review["status"] != "ready_for_review" or review["review"]["verdict"] != "ready":
        raise ValueError("Expected the accepted three-fingerprint scientific review.")
    if review["design"]["measurement_budget"] != len(CASES):
        raise ValueError("The reviewed budget differs from the staged catalog.")
    if ARCHIVE.exists() or PUBLIC_MANIFEST.exists():
        raise ValueError("Use a fresh program revision for restaging.")
    benchmark = p4 / "benchmarks" / "synthetic-d-transfer"
    archive = benchmark / "runs" / "input" / "common.npz"
    generator = benchmark / "transfer_models.py"
    if digest(generator) != GENERATOR_SHA or digest(archive) != P4_COMMON_SHA:
        raise ValueError("Expected the verified P4 phase generator and shared archive.")
    with np.load(archive, allow_pickle=False) as common:
        grid, basis = common["x2"], common["fingerprints"]
        ids = common["candidate_id"]
    if (grid.shape != (177, 3) or basis.shape != (3, 281)
            or not np.array_equal(ids, np.arange(177)) or len(np.unique(grid, axis=0)) != 177):
        raise ValueError("Expected the archived 177 canonical compositions and three fingerprints.")
    test, pool = split(len(grid))
    if len(test) != 35 or len(pool) != 142:
        raise ValueError("Expected 35 held-out and 142 visible compositions.")
    scale = pair_scale(basis)
    seeds = {500000 + 1000 * s + b for s in range(1, 9) for b in range(1, 25)}
    histories = audit(p4, seeds)
    controls = review["design"]["controls"]
    common_controls = controls[:4] + controls[-2:]
    candidates = []
    for ordinal, case in enumerate(CASES, 1):
        charter_id = f"p5-structure-{ordinal:02d}-{case.slug}-v1"
        bundle = ARCHIVE / charter_id
        experiments = bundle / "experiments"
        experiments.mkdir(parents=True, exist_ok=False)
        worker = experiments / "p5_program_replay.py"
        copyfile(ROOT / "experiments" / worker.name, worker)
        vendor = experiments / "p5_p4_transfer_models.py"
        copyfile(generator, vendor)
        fixture = bundle / "grid_and_basis.npz"
        np.savez_compressed(fixture, composition=grid, fingerprints=basis)
        unique = next(item for item in controls if item.startswith(f"{ordinal}. "))
        protocol = ["# " + case.question, "", unique, "", "## Shared protocol", ""]
        protocol.extend(line for item in common_controls for line in (item, ""))
        protocol.extend(["## Decisions", "", review["design"]["primary_metric"], "",
                         review["design"]["stopping_rule"], ""])
        (bundle / "protocol.md").write_text("\n".join(protocol), encoding="utf-8")
        phase_seeds = list(range(500001 + 1000 * ordinal, 500025 + 1000 * ordinal))
        write_json(bundle / "manifest.json", {
            "case": case.slug, "ordinal": ordinal, "charter_id": charter_id, "phase_seeds": phase_seeds,
            "generator_sha256": GENERATOR_SHA, "p4_common_sha256": P4_COMMON_SHA,
            "design_review_sha256": digest(review_path), "historical_manifest_sha256": histories,
            "grid_and_basis_sha256": digest(fixture), "normalization_scale": scale,
            "holdout_ids": test.tolist(), "eligible_ids": pool.tolist(),
        })
        files = [f"experiments/{worker.name}", f"experiments/{vendor.name}",
                 "manifest.json", "grid_and_basis.npz", "protocol.md"]
        config = """[project]
experiment_id = "p5-pima-voi-bo"
framework_version = "0.5.0"

[measurement]
command = ["{python}", "experiments/p5_program_replay.py", "{request}", "{response}"]
timeout_seconds = 900
source_files = """ + json.dumps(files, indent=2) + """

[mlflow]
tracking_uri = "http://127.0.0.1:5002"
experiment_name = "P5"
"""
        (bundle / "research-factory.toml").write_text(config, encoding="utf-8")
        authority = {"execution": "local", "network_access": False, "remote_execution": False,
                     "source_changes": False, "github_writes": False}
        write_json(bundle / "charter.json", {
            "schema_version": 2, "charter_id": charter_id, "program_id": PROGRAM,
            "experiment_id": "p5-pima-voi-bo", "framework_version": "0.5.0",
            "measurement_unit": "replay_block",
            "goal": {"question": case.question,
                     "objective": {"name": "completed_trajectories", "direction": "maximize"}},
            "inputs": {"block": [0, 1]}, "initial_dataset": None,
            "observations": ["completed_trajectories", "validation_fits", "regression_fits",
                             "virtual_training_events", "unique_training_spectra_by_condition",
                             "heldout_rows_per_condition", "physical_measurements"],
            "budget": {"max_total_measurements": 1, "max_new_measurements": 1},
            "policy": {"type": "fixed_schedule", "seed": phase_seeds[0], "schedule": [{"block": 0}]},
            "authority": authority,
        })
        candidates.append({"directory": bundle.relative_to(ROOT).as_posix(), "charter": "charter.json",
                           "protocol": "protocol.md", **({"requires": ["p5-structure-01-policy-v1"]}
                                                        if ordinal > 1 else {})})
    evidence = ROOT / "programs" / "p5-structure-prior-evidence.json"
    if not evidence.is_file():
        raise ValueError("The verified P5 evidence packet is required.")
    PUBLIC_MANIFEST.parent.mkdir(exist_ok=True)
    write_json(PUBLIC_MANIFEST, {
        "schema_version": 1, "program_id": PROGRAM, "experiment_id": "p5-pima-voi-bo",
        "question": "Which acquisition strategies reduce the number of XRD measurements needed to learn the Synthetic D surface?",
        "max_experiments": 8, "previous_experiments": 2, "approval_scope": "experiment",
        "review_every": 1, "planning_iterations": 3,
        "prior_evidence": evidence.relative_to(ROOT).as_posix(), "candidates": candidates,
    })
    print(PUBLIC_MANIFEST)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--p4", type=Path, required=True)
    parser.add_argument("--review", type=Path, required=True)
    args = parser.parse_args()
    stage(args.p4.resolve(), args.review.resolve())
