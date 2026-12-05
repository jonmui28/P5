"""Stage and run the reviewed property-free P5 acquisition comparison."""
import argparse
from pathlib import Path
from shutil import copyfile
import json
import re
import sys

import numpy as np
from scipy.linalg import cho_factor, cho_solve
from scipy.spatial.distance import cdist

from p5_exp02_fresh_forecast import (
    P4_GENERATOR, P4_SHA, digest, environment, gaussian, kernel_forecast,
    phase_generator, read_json, spectra_for, spectrum_errors, write_json,
)

ROOT = Path(__file__).resolve().parents[1]
CHARTER = "p5-exp03-variance-acquisition-v1"
EXP02 = "p5-exp02-fresh-forecast-v1"
MAPS = (8302601, 8302602, 8302603, 8302604)
POLICIES = ("variance", "maximin", "random")
CONTROLS = ("maximin", "random")
STARTS = 2
CHECKPOINTS = (10, 18, 20)
SOURCES = (
    "experiments/p5_exp03_variance_acquisition.py",
    "experiments/p5-exp03-variance-acquisition.md",
    "experiments/p5_exp02_fresh_forecast.py",
    "experiments/p5_phase1_structure.py",
    "experiments/synthetic_d_pima_clusters.py",
)


def shuffled(seed, values):
    return np.random.Generator(np.random.PCG64(seed)).permutation(values)


def frozen_splits(n_rows):
    maps = []
    for i, seed in enumerate(MAPS, 1):
        split_seed = 8310000 + i
        holdout = shuffled(split_seed, n_rows)[:44]
        measured_pool = np.setdiff1d(np.arange(n_rows), holdout)
        starts = []
        for j in range(1, STARTS + 1):
            block = 10 * i + j
            start_ids = shuffled(8320000 + block, measured_pool)[:10]
            eligible = np.setdiff1d(measured_pool, start_ids)
            starts.append({
                "start": j, "start_seed": 8320000 + block, "initial_rows": start_ids.tolist(),
                "integration_rows": eligible.tolist(), "random_seed": 8330000 + block,
                "tie_seed": 8340000 + block,
            })
        maps.append({"phase_seed": seed, "split_seed": split_seed, "test_rows": holdout.tolist(),
                     "starts": starts})
    return maps


def seed_audit(workspace):
    audit, old_split_uses = {}, []
    pattern = re.compile(r"(?<![0-9A-Za-z])(?:" + "|".join(map(str, MAPS)) + r")(?![0-9A-Za-z])")

    def inspect(value, fields, name):
        if isinstance(value, dict):
            for key, item in value.items():
                inspect(item, (*fields, key), name)
        elif isinstance(value, list):
            for i, item in enumerate(value):
                inspect(item, (*fields, str(i)), name)
        elif isinstance(value, (str, int)) and pattern.search(str(value)):
            if fields[-1] == "split_seed" and name == f"P5/runs/_program/{EXP02}/manifest.json":
                old_split_uses.append({"manifest": name, "field": ".".join(fields), "pcg64_seed": value})
            else:
                raise ValueError(f"A proposed map seed occurs in {name} at {'.'.join(fields)}.")

    for relative in ("P4/benchmarks", "P5/runs"):
        manifests = sorted((workspace / relative).rglob("*manifest.json"))
        if not manifests:
            raise ValueError(f"No prior manifests found under {relative}.")
        for path in manifests:
            name = path.relative_to(workspace).as_posix()
            inspect(read_json(path), (), name)
            audit[name] = digest(path)
    return audit, old_split_uses


def kernel(a, b, bandwidth):
    return gaussian(cdist(a, b, "sqeuclidean"), bandwidth)


def factor(x, bandwidth, ridge):
    gram = kernel(x, x, bandwidth)
    return cho_factor(gram + ridge * np.eye(len(x)), lower=True)


def gp_mean(x, spectra, test_x, bandwidth, ridge):
    center = spectra.mean(axis=0)
    coefs = cho_solve(factor(x, bandwidth, ridge), spectra - center)
    return center + kernel(test_x, x, bandwidth) @ coefs


def posterior_covariance(grid, measured, prior, bandwidth, ridge):
    cross = kernel(grid, measured, bandwidth)
    return prior - cross @ cho_solve(factor(measured, bandwidth, ridge), cross.T)


def verify_gp_ridge(training_path):
    with np.load(training_path, allow_pickle=False) as cached:
        x, s = (cached[name].astype(np.float64) for name in ("x_0", "s_0"))
    tuning = {}
    cached_preview = kernel_forecast(x[:10], s[:10], x[20:24], tuning)
    bandwidth = tuning["kernel_tuning"]["bandwidth"]
    ridge = tuning["kernel_tuning"]["lambda"]
    if tuning["validation_fits_completed"] != 45:
        raise ValueError("The inherited tuning recipe did not complete 45 validation fits.")
    rows = []
    for n in CHECKPOINTS:
        train_x, test_x = x[:n], x[20:24]
        center = s[:n].mean(axis=0)
        dense_coef = np.linalg.solve(
            kernel(train_x, train_x, bandwidth) + ridge * np.eye(n), s[:n] - center,
        )
        reference = center + kernel(test_x, train_x, bandwidth) @ dense_coef
        prediction = gp_mean(train_x, s[:n], test_x, bandwidth, ridge)
        if n == 10 and not np.allclose(cached_preview, reference, rtol=1e-8, atol=1e-10):
            raise ValueError("Inherited Experiment 02 forecast did not match the ridge reference.")
        if not np.allclose(prediction, reference, rtol=1e-8, atol=1e-10):
            raise ValueError(f"GP mean and direct kernel ridge differed at {n} cached pairs.")
        rows.append({"pairs": n, "max_abs_difference": float(np.max(np.abs(reference - prediction)))})
    return {"cached_training_sha256": digest(training_path), "cached_map": 719031,
            "training_array_keys": ["x_0", "s_0"], "training_pairs_cached": 20,
            "evaluation_compositions_cached": 4, "new_spectra": 0, "validation_fits_cached": 45,
            "bandwidth": bandwidth, "effective_diagonal_at_each_n": ridge, "checks": rows}


def stage(output, proposal):
    prior = ROOT / "runs" / "_program" / EXP02
    prior_state = prior / "runs" / "_campaigns" / EXP02
    approval = read_json(prior_state / "charter.approval.json")
    inherited = (*SOURCES[2:], P4_GENERATOR, "grid_and_basis.npz")
    for relative in inherited:
        if digest(prior / relative) != approval["fingerprints"][f"source:{relative}"]:
            raise ValueError(f"The Experiment 02 approved dependency changed: {relative}.")
    review = read_json(proposal)
    if review["status"] != "ready_for_review" or review["iterations"][-1]["review"]["verdict"] != "ready":
        raise ValueError("Expected the accepted design review.")
    if digest(prior / P4_GENERATOR) != P4_SHA:
        raise ValueError("The archived phase generator changed.")
    audit, old_split_uses = seed_audit(ROOT.parent)
    with np.load(prior / "grid_and_basis.npz", allow_pickle=False) as fixture:
        grid, basis = fixture["composition"], fixture["fingerprints"]
    if grid.shape != (177, 3) or basis.shape != (3, 281):
        raise ValueError("Unexpected Synthetic D shapes.")
    cached_source = ROOT / "runs/input/p5-phase1-structure-v1/training.npz"
    equivalence = verify_gp_ridge(cached_source)

    output.mkdir(parents=True, exist_ok=False)
    for relative in SOURCES[:2]:
        target = output / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        copyfile(ROOT / relative, target)
    for relative in inherited:
        copyfile(prior / relative, output / relative)
    copyfile(proposal, output / "factory-design-review.json")
    write_json(output / "manifest.json", {
        "program_experiment": 3, "maps": frozen_splits(len(grid)), "prior_manifests_searched": audit,
        "prior_split_stream_uses_of_map_seed_values": old_split_uses,
        "environment": environment(), "fixture_sha256": digest(output / "grid_and_basis.npz"),
        "experiment02_recipe_sha256": digest(output / SOURCES[2]),
        "review_sha256": digest(output / "factory-design-review.json"),
        "exp02_approved_charter_sha256": approval["charter_sha256"], "gp_ridge_equivalence": equivalence,
        "kernel_validation_fits": 360, "checkpoint_fits": 56, "variance_scoring_rounds": 80,
        "max_virtual_training_before_caching": 320, "virtual_held_out_spectra": 176,
    })
    files = [*SOURCES, P4_GENERATOR, "grid_and_basis.npz", "manifest.json", "factory-design-review.json"]
    config = """[project]
experiment_id = "p5-pima-voi-bo"
framework_version = "0.5.0"

[measurement]
command = ["{python}", "experiments/p5_exp03_variance_acquisition.py", "{request}", "{response}"]
timeout_seconds = 900
source_files = """ + json.dumps(files, indent=2) + """

[mlflow]
tracking_uri = "http://127.0.0.1:5002"
experiment_name = "P5"
"""
    (output / "research-factory.toml").write_text(config, encoding="utf-8")
    write_json(output / "charter.json", {
        "schema_version": 2, "charter_id": CHARTER,
        "experiment_id": "p5-pima-voi-bo", "framework_version": "0.5.0",
        "measurement_unit": "replay_block",
        "goal": {
            "question": "Can integrated posterior variance reduction match maximin and random XRD forecasting with two fewer measured spectra on fresh Synthetic D maps?",
            "objective": {"name": "completed_checkpoint_fits", "direction": "maximize"},
        },
        "inputs": {"block": [0, 1]},
        "observations": ["completed_checkpoint_fits", "completed_kernel_validation_fits",
                         "completed_variance_scoring_rounds", "virtual_training_events",
                         "unique_training_spectra", "evaluation_spectra", "physical_measurements"],
        "initial_dataset": None,
        "budget": {"max_total_measurements": 1, "max_new_measurements": 1},
        "policy": {"type": "fixed_schedule", "seed": MAPS[0], "schedule": [{"block": 0}]},
        "authority": {"execution": "local", "network_access": False,
                      "remote_execution": False, "source_changes": False, "github_writes": False},
    })


def acquire(policy, candidate_rows, c_grid_index, distance, covariance, ridge, random_order, random_index):
    if policy == "random":
        return int(random_order[random_index]), None
    if policy == "maximin":
        criterion = distance
    else:
        candidate_covariance = covariance[:, c_grid_index]
        denominator = covariance[c_grid_index, c_grid_index] + ridge
        criterion = np.square(candidate_covariance).mean(axis=0) / denominator
    if not np.isfinite(criterion).all():
        raise FloatingPointError(f"The {policy} acquisition scores must be finite.")
    position = int(np.argmax(criterion))
    return int(candidate_rows[position]), float(criterion[position])


def run_trajectories(grid, basis, manifest, phase_map):
    forecasts, blocks, cache = {}, [], {}
    for map_info in manifest["maps"]:
        seed = map_info["phase_seed"]
        test_x = grid[map_info["test_rows"]]
        measured_spectra = cache.setdefault(seed, {})

        def observe(ids):
            missing = [row for row in ids if row not in measured_spectra]
            if missing:
                samples = spectra_for(grid[missing], seed, basis, phase_map)
                measured_spectra.update(zip(missing, samples, strict=True))
            return np.stack([measured_spectra[row] for row in ids])

        for setup in map_info["starts"]:
            initial, integration = setup["initial_rows"], np.asarray(setup["integration_rows"])
            start_s = observe(initial)
            tuning = {}
            prefix = f"map_{seed}_start_{setup['start']}"
            initial_key = f"{prefix}_shared_10"
            forecasts[initial_key] = kernel_forecast(grid[initial], start_s, test_x, tuning)
            bandwidth = tuning["kernel_tuning"]["bandwidth"]
            ridge = tuning["kernel_tuning"]["lambda"]
            reference_x = grid[integration]
            prior = kernel(reference_x, reference_x, bandwidth)
            initial_cov = posterior_covariance(reference_x, grid[initial], prior, bandwidth, ridge)
            tie_order = shuffled(setup["tie_seed"], integration)
            index = {int(row): i for i, row in enumerate(integration)}
            random_order = shuffled(setup["random_seed"], integration)
            arms = []
            for policy in POLICIES:
                ids = initial.copy()
                observations = list(start_s)
                cov = initial_cov
                steps = []
                keys = {"10": initial_key}
                for n in range(11, CHECKPOINTS[-1] + 1):
                    candidates = tie_order[~np.isin(tie_order, ids)]
                    positions = np.array([index[int(row)] for row in candidates])
                    distance = cdist(grid[candidates], grid[ids]).min(axis=1)
                    chosen, score = acquire(policy, candidates, positions, distance, cov,
                                            ridge, random_order, n - 11)
                    chosen_distance = distance[np.flatnonzero(candidates == chosen)[0]]
                    ids.append(chosen)
                    observations.append(observe([chosen])[0])
                    next_cov = posterior_covariance(reference_x, grid[ids], prior, bandwidth, ridge)
                    steps.append({"n": n, "row": chosen, "composition": grid[chosen].tolist(),
                                  "nearest_measured_distance": float(chosen_distance),
                                  "integrated_variance_before": float(cov.diagonal().mean()),
                                  "integrated_variance_after": float(next_cov.diagonal().mean()),
                                  "selection_score": score})
                    cov = next_cov
                    if n in CHECKPOINTS:
                        key = f"{prefix}_{policy}_{n}"
                        forecasts[key] = gp_mean(grid[ids], np.stack(observations), test_x, bandwidth, ridge)
                        keys[str(n)] = key
                arms.append({"policy": policy, "checkpoint_forecasts": keys, "steps": steps})
            blocks.append({"map": seed, "start": setup["start"], "tuning": tuning, "arms": arms})
    if len(forecasts) != manifest["checkpoint_fits"] or not all(
        pred.shape == (44, 281) and np.isfinite(pred).all() for pred in forecasts.values()
    ):
        raise ValueError("Expected finite forecasts for every scheduled checkpoint.")
    return forecasts, blocks, sum(map(len, cache.values()))


def score_blocks(blocks, archive, truth):
    for block in blocks:
        for arm in block["arms"]:
            arm["errors"] = {}
            for n, key in arm["checkpoint_forecasts"].items():
                errors = spectrum_errors(archive[key], truth[block["map"]])
                if not np.isfinite(errors).all():
                    raise FloatingPointError("A held-out forecast error is nonfinite.")
                arm["errors"][n] = {"mean": float(errors.mean()), "per_spectrum": errors.tolist()}


def primary_decision(blocks):
    results = []
    for seed in MAPS:
        starts = [{arm["policy"]: {n: data["mean"] for n, data in arm["errors"].items()}
                   for arm in block["arms"]} for block in blocks if block["map"] == seed]
        if len(starts) != STARTS:
            raise ValueError("Both starts are required for each map vote.")
        means = {policy: {str(n): float(np.mean([start[policy][str(n)] for start in starts]))
                          for n in CHECKPOINTS} for policy in POLICIES}
        if len({means[policy]["10"] for policy in POLICIES}) != 1:
            raise ValueError("The policies must share the initial forecast.")
        active18, active20 = means["variance"]["18"], means["variance"]["20"]
        contrasts = {}
        for control in CONTROLS:
            at18, at20 = means[control]["18"], means[control]["20"]
            start_diffs = [start[control]["18"] - start["variance"]["18"] for start in starts]
            contrasts[control] = {
                "gain_18_vs_18": None if at18 == 0 else 1 - active18 / at18,
                "gain_18_vs_20": None if at20 == 0 else 1 - active18 / at20,
                "gain_20_vs_20": None if at20 == 0 else 1 - active20 / at20,
                "pass_equal_budget": active18 <= 0.95 * at18,
                "pass_two_acquisition_saving": active18 <= at20,
                "paired_error_reduction_by_start_18_vs_18": start_diffs,
                "start_sign_reversal_18_vs_18": min(start_diffs) < 0 < max(start_diffs),
            }
        passes = all(c["pass_equal_budget"] and c["pass_two_acquisition_saving"] for c in contrasts.values())
        results.append({"map": seed, "mean_errors": means, "contrasts": contrasts, "pass": passes})
    total = sum(result["pass"] for result in results)
    return {"maps": results, "passing_maps": total, "advance": total >= 3}


def measure(request_path, response_path):
    request = read_json(request_path)
    expected = {"schema_version": 1, "measurement_id": f"{CHARTER}:1", "inputs": {"block": 0}}
    if request != expected:
        raise ValueError("Expected the single reviewed Experiment 03 request.")
    manifest = read_json(ROOT / "manifest.json")
    if manifest["environment"] != environment():
        raise ValueError("The environment versions differ from the pinned bundle.")
    fixture = ROOT / "grid_and_basis.npz"
    if digest(fixture) != manifest["fixture_sha256"]:
        raise ValueError("The staged composition grid or fingerprints changed.")
    with np.load(fixture, allow_pickle=False) as arrays:
        grid, basis = arrays["composition"], arrays["fingerprints"]
    if frozen_splits(len(grid)) != manifest["maps"]:
        raise ValueError("The staged rows differ from the reviewed seed specification.")
    phase_map = phase_generator(ROOT / P4_GENERATOR)
    forecasts, blocks, unique = run_trajectories(grid, basis, manifest, phase_map)
    frozen = response_path.with_name("forecast_commit.npz")
    np.savez_compressed(frozen, **forecasts)
    forecast_sha = digest(frozen)
    del forecasts

    held_out = {m["phase_seed"]: spectra_for(grid[m["test_rows"]], m["phase_seed"], basis, phase_map)
                for m in manifest["maps"]}
    with np.load(frozen, allow_pickle=False) as archive:
        score_blocks(blocks, archive, held_out)
    validation_fits = sum(b["tuning"]["validation_fits_completed"] for b in blocks)
    variance_rounds = sum(len(arm["steps"]) for b in blocks for arm in b["arms"] if arm["policy"] == "variance")
    training_events = sum(10 + sum(len(arm["steps"]) for arm in b["arms"]) for b in blocks)
    if (validation_fits != manifest["kernel_validation_fits"]
            or variance_rounds != manifest["variance_scoring_rounds"]
            or training_events != manifest["max_virtual_training_before_caching"]):
        raise ValueError("Experiment accounting does not match the reviewed protocol.")
    write_json(response_path, {
        "measurement_id": request["measurement_id"],
        "forecast_commit": {"file": frozen.name, "sha256": forecast_sha},
        "blocks": blocks, "primary_decision": primary_decision(blocks),
        "observations": {
            "completed_checkpoint_fits": manifest["checkpoint_fits"],
            "completed_kernel_validation_fits": validation_fits,
            "completed_variance_scoring_rounds": variance_rounds,
            "virtual_training_events": training_events,
            "unique_training_spectra": unique,
            "evaluation_spectra": sum(len(values) for values in held_out.values()),
            "physical_measurements": 0,
        },
    })


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] != "--help":
        measure(Path(sys.argv[1]), Path(sys.argv[2]))
    else:
        parser = argparse.ArgumentParser(description=__doc__)
        sub = parser.add_subparsers(dest="command", required=True).add_parser("stage")
        sub.add_argument("--output", required=True, type=Path)
        sub.add_argument("--proposal", required=True, type=Path)
        args = parser.parse_args()
        stage(args.output, args.proposal)
