"""Stage or run the reviewed property-free fresh-map forecast comparison."""
import argparse
from importlib.metadata import version
from pathlib import Path
from shutil import copyfile
import importlib.util
import json
import os
import platform
import re
import sys

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import numpy as np
from scipy.spatial.distance import cdist, pdist
import torch

from p5_phase1_structure import digest, fit, write_json

PROJECT = Path(__file__).resolve().parents[1]
CHARTER = "p5-exp02-fresh-forecast-v1"
MAPS = (8202601, 8202602, 8202603, 8202604)
BUDGETS = (10, 20)
METHODS = ("pima_k1", "pca", "kernel_ridge")
HISTORIES = 2
SPECTRA_PER_HISTORY = 20
TEST_ROWS = 44
PIMA_SEED = 1701
MULTIPLIERS = (0.5, 1.0, 2.0)
PENALTIES = (0.0001, 0.01, 0.1)
FOLDS = 5
MARGIN = 0.05
REQUIRED_MAPS = 3
FINAL_FITS = len(MAPS) * HISTORIES * len(BUDGETS) * len(METHODS)
VALIDATION_FITS = len(MAPS) * HISTORIES * len(BUDGETS) * len(MULTIPLIERS) * len(PENALTIES) * FOLDS
P4_GENERATOR = "experiments/p5_exp02_p4_transfer_models.py"
P4_SHA = "cd7471c44f73a03550923b5897034be767f5f6b2d56ff824ade2ed2e031994dd"
PHASE1_SHA = "e7ffecb2ceaf28e1c53eb4dee777babff2cf6fa367dde0dc26687815cba6cd85"
SOURCE_FILES = (
    "experiments/p5_exp02_fresh_forecast.py",
    "experiments/p5_phase1_structure.py",
    "experiments/synthetic_d_pima_clusters.py",
    "experiments/p5-exp02-fresh-forecast.md",
)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def environment():
    packages = ("numpy", "scipy", "scikit-learn", "torch")
    return {"python": platform.python_version(), **{name: version(name) for name in packages}}


def phase_generator(path):
    if digest(path) != P4_SHA:
        raise ValueError("The P4 phase generator differs from the reviewed source.")
    spec = importlib.util.spec_from_file_location("p4_transfer_models", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.phase_map


def audit_fresh_seeds(p4, p5):
    seeds = re.compile(r"(?<!\d)(?:" + "|".join(map(str, MAPS)) + r")(?!\d)")
    audit = {}
    for name, root, folder in (("P4", p4, "benchmarks"), ("P5", p5, "runs")):
        paths = sorted((root / folder).rglob("*manifest.json"))
        if not paths:
            raise ValueError(f"No prior manifests found under {name}/{folder}.")
        for path in paths:
            relative = f"{name}/{path.relative_to(root).as_posix()}"
            if seeds.search(path.read_text(encoding="utf-8")):
                raise ValueError(f"A proposed fresh seed occurs in {relative}.")
            audit[relative] = digest(path)
    return audit


def stage(p4, output):
    audit = audit_fresh_seeds(p4, PROJECT)
    bench = p4 / "benchmarks" / "synthetic-d-transfer"
    generator = bench / "transfer_models.py"
    if digest(generator) != P4_SHA:
        raise ValueError("The local P4 generator does not match the reviewed source.")
    phase1 = PROJECT / "experiments" / "p5_phase1_structure.py"
    if digest(phase1) != PHASE1_SHA:
        raise ValueError("The Phase 1 fit recipe does not match the frozen source.")
    common_folder = bench / "runs" / "input"
    common_manifest = read_json(common_folder / "manifest.json")
    common = common_folder / common_manifest["common"]
    if digest(common) != common_manifest["common_sha256"]:
        raise ValueError("The P4 Synthetic D shared input does not match its manifest.")
    with np.load(common, allow_pickle=False) as archive:
        x, basis = archive["x2"], archive["fingerprints"]
        candidate_ids = archive["candidate_id"]
    if (x.shape != (177, 3) or basis.shape != (3, 281)
            or not np.array_equal(candidate_ids, np.arange(177))
            or not np.allclose(x.sum(axis=1), 1) or not np.isfinite(basis).all()):
        raise ValueError("Unexpected Synthetic D grid, order, or fingerprint basis.")

    splits = []
    for seed in MAPS:
        split_seed = seed + 100000
        order = np.random.Generator(np.random.PCG64(split_seed)).permutation(len(x))
        splits.append({
            "phase_seed": seed,
            "split_seed": split_seed,
            "test_rows": order[:44].tolist(),
            "training_histories": [order[44:64].tolist(), order[64:84].tolist()],
        })

    output.mkdir(parents=True, exist_ok=False)
    for relative in SOURCE_FILES:
        target = output / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        copyfile(PROJECT / relative, target)
    copyfile(generator, output / P4_GENERATOR)
    fixture = output / "grid_and_basis.npz"
    np.savez_compressed(fixture, composition=x, fingerprints=basis)
    write_json(output / "manifest.json", {
        "program_experiment": 2,
        "maps": splits,
        "p4_prior_manifest_sha256": digest(common_folder / "manifest.json"),
        "p4_common_sha256": digest(common),
        "p4_generator_last_change_commit": "56113703ce469e065e2def6626b0a661a610c259",
        "p4_generator_sha256": P4_SHA,
        "phase1_recipe_sha256": PHASE1_SHA,
        "prior_manifests_searched": audit,
        "environment": environment(),
        "grid_and_basis_sha256": digest(fixture),
        "scheduled_pipelines": FINAL_FITS,
        "scheduled_kernel_validation_fits": VALIDATION_FITS,
    })
    files = [*SOURCE_FILES, P4_GENERATOR, fixture.name, "manifest.json"]
    cfg = """[project]
experiment_id = "p5-pima-voi-bo"
framework_version = "0.5.0"

[measurement]
command = ["{python}", "experiments/p5_exp02_fresh_forecast.py", "{request}", "{response}"]
timeout_seconds = 900
source_files = """ + json.dumps(files, indent=2) + """

[mlflow]
tracking_uri = "http://127.0.0.1:5002"
experiment_name = "P5"
"""
    (output / "research-factory.toml").write_text(cfg, encoding="utf-8")
    write_json(output / "charter.json", {
        "schema_version": 2, "charter_id": CHARTER,
        "experiment_id": "p5-pima-voi-bo", "framework_version": "0.5.0",
        "measurement_unit": "replay_block",
        "goal": {
            "question": "Does PIMA K=1 improve composition-only small-budget XRD forecasting on fresh softened Synthetic D maps against both frozen PCA plus ridge and tuned direct kernel ridge?",
            "objective": {"name": "completed_pipelines", "direction": "maximize"},
        },
        "inputs": {"block": [0, 1]},
        "observations": [
            "completed_pipelines", "failed_pipelines", "completed_kernel_validation_fits",
            "training_spectra_used", "evaluation_spectra_used", "physical_measurements",
        ],
        "initial_dataset": None,
        "budget": {"max_total_measurements": 1, "max_new_measurements": 1},
        "policy": {"type": "fixed_schedule", "seed": 8202601, "schedule": [{"block": 0}]},
        "authority": {"execution": "local", "network_access": False,
                      "remote_execution": False, "source_changes": False, "github_writes": False},
    })


def spectra_for(x, seed, basis, phase_map):
    softened = phase_map(x, seed) ** 0.25
    spectra = (softened / softened.sum(axis=1, keepdims=True)) @ basis
    if not np.isfinite(spectra).all() or np.any(np.linalg.norm(spectra, axis=1) <= 0):
        raise ValueError(f"The generator produced unusable spectra on map {seed}.")
    return spectra


def gaussian(squared_distance, bandwidth):
    return np.exp(-squared_distance / (2 * bandwidth ** 2))


def bandwidth_unit(x):
    distances = pdist(x)
    positive = distances[distances > 0]
    if not len(positive):
        raise ValueError("Kernel ridge requires distinct training compositions.")
    return float(np.median(positive))


def spectrum_errors(prediction, target):
    return np.linalg.norm(prediction - target, axis=1) / np.linalg.norm(target, axis=1)


def kernel_forecast(x, spectra, evaluation_x, record):
    cv_error = {(m, penalty): [] for m in MULTIPLIERS for penalty in PENALTIES}
    record["validation_fits_completed"] = 0
    assignments = np.arange(len(x)) % FOLDS
    for fold in range(FOLDS):
        valid = assignments == fold
        train_x, validation_x = x[~valid], x[valid]
        train_s, validation_s = spectra[~valid], spectra[valid]
        center = train_s.mean(axis=0)
        unit = bandwidth_unit(train_x)
        identity = np.eye(len(train_x))
        gram_distance = cdist(train_x, train_x, "sqeuclidean")
        validation_distance = cdist(validation_x, train_x, "sqeuclidean")
        for multiplier in MULTIPLIERS:
            gram = gaussian(gram_distance, unit * multiplier)
            cross = gaussian(validation_distance, unit * multiplier)
            for penalty in PENALTIES:
                coef = np.linalg.solve(gram + penalty * identity, train_s - center)
                errors = spectrum_errors(center + cross @ coef, validation_s)
                if not np.isfinite(errors).all():
                    raise FloatingPointError("Nonfinite training-fold kernel validation error.")
                cv_error[multiplier, penalty].extend(errors.tolist())
                record["validation_fits_completed"] += 1

    mean_errors = {params: float(np.mean(errors)) for params, errors in cv_error.items()}
    multiplier, penalty = min(mean_errors, key=lambda p: (mean_errors[p], -p[1], -p[0]))
    bandwidth = bandwidth_unit(x) * multiplier
    center = spectra.mean(axis=0)
    gram = gaussian(cdist(x, x, "sqeuclidean"), bandwidth)
    cross = gaussian(cdist(evaluation_x, x, "sqeuclidean"), bandwidth)
    coefficients = np.linalg.solve(gram + penalty * np.eye(len(x)), spectra - center)
    record["kernel_tuning"] = {
        "multiplier": multiplier, "bandwidth": bandwidth, "lambda": penalty,
        "candidates": [{"multiplier": m, "lambda": l, "mean_error": error}
                       for (m, l), error in mean_errors.items()],
    }
    return center + cross @ coefficients


def train_forecasts(grid, basis, splits, phase_map):
    records, forecasts = [], {}
    for split in splits:
        seed = split["phase_seed"]
        test_x = grid[split["test_rows"]]
        for history, ids in enumerate(split["training_histories"]):
            x = grid[ids]
            s = spectra_for(x, seed, basis, phase_map)
            for n in BUDGETS:
                train_x, spectra = x[:n], s[:n]
                center = spectra.mean(axis=0)
                scale = np.sqrt(np.square(spectra - center).mean())
                for method in METHODS:
                    key = f"map_{seed}_history_{history}_pairs_{n}_{method}"
                    record = {"map": seed, "history": history, "training_pairs": n,
                              "pipeline": method, "forecast_key": key}
                    try:
                        if method == "kernel_ridge":
                            prediction = kernel_forecast(train_x, spectra, test_x, record)
                        else:
                            if not np.isfinite(scale) or scale <= 0:
                                raise ValueError("Training spectral RMS must be positive and finite.")
                            fitted = fit(train_x, (spectra - center) / scale, method,
                                         PIMA_SEED if method == "pima_k1" else None)
                            _, normalized, _ = fitted.predict(test_x)
                            prediction = center + scale * normalized
                        if prediction.shape != (TEST_ROWS, basis.shape[1]) or not np.isfinite(prediction).all():
                            raise FloatingPointError("The forecast has invalid dimensions or values.")
                        forecasts[key] = prediction
                    except (FloatingPointError, ValueError, RuntimeError, np.linalg.LinAlgError) as exc:
                        record["error"] = str(exc)
                    records.append(record)
    return records, forecasts


def decide(records):
    means = {}
    for seed in MAPS:
        for n in BUDGETS:
            for method in METHODS:
                errors = [row.get("mean_spectrum_error") for row in records
                          if (row["map"], row["training_pairs"], row["pipeline"]) == (seed, n, method)]
                means[seed, n, method] = (
                    float(np.mean(errors)) if len(errors) == HISTORIES and None not in errors else None
                )

    def gain(candidate, reference):
        if candidate is None or reference in (None, 0):
            return None
        return 1 - candidate / reference

    def passes(value):
        return value is not None and value >= MARGIN

    maps = []
    for seed in MAPS:
        budgets = {}
        for n in BUDGETS:
            errors = {method: means[seed, n, method] for method in METHODS}
            budgets[str(n)] = {
                "mean_errors": errors,
                "pima_vs_pca_gain": gain(errors["pima_k1"], errors["pca"]),
                "pima_vs_kernel_gain": gain(errors["pima_k1"], errors["kernel_ridge"]),
                "kernel_vs_pca_gain": gain(errors["kernel_ridge"], errors["pca"]),
            }
        maps.append({
            "map": seed, "budgets": budgets,
            "pima_pass": all(passes(row["pima_vs_pca_gain"]) and passes(row["pima_vs_kernel_gain"])
                             for row in budgets.values()),
            "kernel_pass": all(passes(row["kernel_vs_pca_gain"]) for row in budgets.values()),
        })
    n_pima = sum(row["pima_pass"] for row in maps)
    n_kernel = sum(row["kernel_pass"] for row in maps)
    missing_gains = any(row[name] is None for m in maps for row in m["budgets"].values()
                        for name in ("pima_vs_pca_gain", "pima_vs_kernel_gain", "kernel_vs_pca_gain"))
    if missing_gains:
        decision = "incomplete_comparison"
    elif n_pima >= REQUIRED_MAPS:
        decision = "propose_property_free_neural_ablation"
    elif n_kernel >= REQUIRED_MAPS:
        decision = "carry_forward_direct_kernel_ridge"
    else:
        decision = "retain_frozen_pca_ridge"
    return {"decision": decision, "pima_passing_maps": n_pima,
            "kernel_passing_maps": n_kernel, "maps": maps}


def measure(request_path, response_path):
    request = read_json(request_path)
    expected = {"schema_version": 1, "measurement_id": f"{CHARTER}:1", "inputs": {"block": 0}}
    if request != expected:
        raise ValueError("Expected the single reviewed Experiment 02 request.")
    manifest = read_json(PROJECT / "manifest.json")
    if manifest["environment"] != environment():
        raise ValueError("Environment versions changed since staging.")
    fixture = PROJECT / "grid_and_basis.npz"
    if digest(fixture) != manifest["grid_and_basis_sha256"]:
        raise ValueError("The staged grid or basis changed.")
    if digest(PROJECT / "experiments" / "p5_phase1_structure.py") != PHASE1_SHA:
        raise ValueError("The frozen Phase 1 fit recipe changed.")
    splits = manifest["maps"]
    if tuple(row["phase_seed"] for row in splits) != MAPS:
        raise ValueError("Unexpected map seeds in the staged fixture.")
    torch.set_num_threads(1)
    phase_map = phase_generator(PROJECT / P4_GENERATOR)
    with np.load(fixture, allow_pickle=False) as archive:
        grid, basis = archive["composition"], archive["fingerprints"]

    records, forecasts = train_forecasts(grid, basis, splits, phase_map)
    frozen = response_path.with_name("forecast_commit.npz")
    np.savez_compressed(frozen, **forecasts)
    forecast_sha = digest(frozen)
    del forecasts

    evaluation = {row["phase_seed"]: spectra_for(grid[row["test_rows"]], row["phase_seed"], basis, phase_map)
                  for row in splits}
    with np.load(frozen, allow_pickle=False) as committed:
        for record in records:
            if "error" in record:
                continue
            errors = spectrum_errors(committed[record["forecast_key"]], evaluation[record["map"]])
            if not np.isfinite(errors).all():
                record["error"] = "Nonfinite held-out spectrum error."
                continue
            record["mean_spectrum_error"] = float(errors.mean())
            record["individual_spectrum_errors"] = errors.tolist()
    failed = sum("error" in record for record in records)
    write_json(response_path, {
        "measurement_id": request["measurement_id"],
        "forecast_commit": {"file": frozen.name, "sha256": forecast_sha},
        "pipeline_results": records,
        "primary_decision": decide(records),
        "observations": {
            "completed_pipelines": len(records) - failed,
            "failed_pipelines": failed,
            "completed_kernel_validation_fits": sum(record.get("validation_fits_completed", 0)
                                                    for record in records),
            "training_spectra_used": len(MAPS) * HISTORIES * SPECTRA_PER_HISTORY,
            "evaluation_spectra_used": len(MAPS) * TEST_ROWS,
            "physical_measurements": 0,
        },
    })


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] != "--help":
        measure(Path(sys.argv[1]), Path(sys.argv[2]))
    else:
        parser = argparse.ArgumentParser(description=__doc__)
        stage_parser = parser.add_subparsers(dest="command", required=True).add_parser("stage")
        stage_parser.add_argument("--p4", required=True, type=Path)
        stage_parser.add_argument("--output", required=True, type=Path)
        args = parser.parse_args()
        stage(args.p4, args.output)
