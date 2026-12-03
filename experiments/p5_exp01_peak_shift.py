"""Experiment 01: one local, property-free Synthetic D peak-shift replay."""
import argparse
from importlib.metadata import version
import json
import os
from pathlib import Path
import platform
from shutil import copyfile
import sys

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import numpy as np
from scipy.spatial.distance import cdist
from sklearn.decomposition import PCA
import torch

from p5_peak_shift_spectra import beyond_two, matched_spectra
from p5_phase1_structure import PcaFit, digest, fit, nrmse, write_json
from synthetic_d_pima_clusters import load_maps, read_array

PROJECT = Path(__file__).resolve().parents[1]
ID = "p5-exp01-peak-shift-v1"
MAPS = (719031, 1849067, 3940219, 6077381)
ARMS = ("zero", "shifted")
BUDGETS = (10, 20, 40)
METHODS = ("pca2", "pca8", "pima1")
SOURCE_FILES = (
    "experiments/p5_peak_shift_spectra.py",
    "experiments/p5_exp01_peak_shift.py",
    "experiments/p5_phase1_structure.py",
    "experiments/synthetic_d_pima_clusters.py",
    "experiments/p5-exp01-peak-shift.md",
)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def environment():
    packages = ("numpy", "scipy", "scikit-learn", "torch")
    return {"python": platform.python_version(), **{name: version(name) for name in packages}}


def stage(source, output):
    manifest = read_json(source / "manifest.json")
    common = source / manifest["common"]
    grid = read_array(common, "q", manifest["common_sha256"])
    basis = read_array(common, "fingerprints", manifest["common_sha256"])
    maps = [(k, x, f) for k, form, x, _, f in load_maps(source) if form == "softened"]
    if tuple(row[0] for row in maps) != MAPS:
        raise ValueError("Expected the same four archived maps in reviewed order.")
    training, evaluator, rows = {}, {}, []
    for i, (map_id, x, phase) in enumerate(maps):
        order = np.random.Generator(np.random.PCG64(5101 + i)).permutation(len(x))
        held_out, first, second = order[:44], order[44:84], order[84:124]
        assert len(np.unique(np.r_[held_out, first, second])) == 124
        zero, moved, checks = matched_spectra(x, phase, grid, basis)
        fail = []
        if not checks["zero_shift_identity"]:
            fail.append("Zero-shift template or mixed spectrum failed elementwise identity.")
        if min(checks["max_abs_shift_channels_by_phase"]) < 1:
            fail.append("One or more phases move by less than one channel across the map.")
        if checks["max_area_loss"] > 0.01:
            fail.append("A translated template lost more than 1% of trapezoidal area.")
        rows.append({"id": map_id, "split_seed": 5101 + i, "held_out_ids": held_out.tolist(),
                     "orders": [first.tolist(), second.tolist()], "transformation_checks": checks,
                     "transformation_failures": fail})
        evaluator[f"x_{i}"] = x[held_out]
        evaluator[f"zero_{i}"], evaluator[f"shifted_{i}"] = zero[held_out], moved[held_out]
        for h, ids in enumerate((first, second)):
            training[f"x_{i}_{h}"] = x[ids]
            training[f"zero_{i}_{h}"], training[f"shifted_{i}_{h}"] = zero[ids], moved[ids]

    output.mkdir(parents=True, exist_ok=False)
    for relative in SOURCE_FILES:
        target = output / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        copyfile(PROJECT / relative, target)
    np.savez_compressed(output / "training.npz", **training)
    np.savez_compressed(output / "evaluator.npz", **evaluator)
    write_json(output / "manifest.json", {
        "source_p4_manifest_sha256": digest(source / "manifest.json"),
        "environment": environment(), "maps": rows,
        "training_sha256": digest(output / "training.npz"),
        "evaluator_sha256": digest(output / "evaluator.npz"),
        "program_experiment": 1, "scheduled_pipelines": 144,
        "virtual_training_spectra": 640, "evaluator_spectra": 352,
    })
    files = [*SOURCE_FILES, "training.npz", "evaluator.npz", "manifest.json"]
    cfg = '''[project]
experiment_id = "p5-pima-voi-bo"
framework_version = "0.5.0"

[measurement]
command = ["{python}", "experiments/p5_exp01_peak_shift.py", "{request}", "{response}"]
timeout_seconds = 900
source_files = ''' + json.dumps(files, indent=2) + '''

[mlflow]
tracking_uri = "http://127.0.0.1:5002"
experiment_name = "P5"
'''
    (output / "research-factory.toml").write_text(cfg, encoding="utf-8")
    write_json(output / "charter.json", {
        "schema_version": 2, "charter_id": ID,
        "experiment_id": "p5-pima-voi-bo", "framework_version": "0.5.0",
        "measurement_unit": "replay_block",
        "goal": {"question": "Does composition-dependent diffraction peak displacement increase the small-budget held-out XRD prediction gain of PIMA K=1 over PCA plus ridge at both ranks 2 and 8?",
                 "objective": {"name": "completed_pipelines", "direction": "maximize"}},
        "inputs": {"block": [0, 1]},
        "observations": ["completed_pipelines", "failed_pipelines", "benchmark_pass",
                         "training_spectra_used", "physical_measurements"],
        "initial_dataset": None,
        "budget": {"max_total_measurements": 1, "max_new_measurements": 1},
        "policy": {"type": "fixed_schedule", "seed": 5101, "schedule": [{"block": 0}]},
        "authority": {"execution": "local", "network_access": False,
                      "remote_execution": False, "source_changes": False, "github_writes": False},
    })


def ridge_model(x, spectra, rank):
    pca = PCA(n_components=rank, svd_solver="full").fit(spectra)
    scores = pca.transform(spectra)
    gram = np.exp(-cdist(x, x, "sqeuclidean") / (2 * 0.20**2))
    weights = np.linalg.solve(gram + 0.01 * np.eye(len(x)), scores)
    return PcaFit(pca, x, weights)


def benchmark_gate(manifest, evaluator):
    rows = []
    for i, row in enumerate(manifest["maps"]):
        arm_energy = {}
        for arm in ARMS:
            try:
                arm_energy[arm] = beyond_two(evaluator[f"{arm}_{i}"])
            except ValueError:
                arm_energy[arm] = None
        rows.append({"map": row["id"], "transformation_checks": row["transformation_checks"],
                     "transformation_failures": row["transformation_failures"],
                     "zero_tail": arm_energy["zero"], "shifted_tail": arm_energy["shifted"],
                     "zero_pass": arm_energy["zero"] is not None and arm_energy["zero"] <= 1e-8,
                     "shifted_pass": arm_energy["shifted"] is not None and arm_energy["shifted"] >= 0.05})
    passed = (all(row["zero_pass"] and not row["transformation_failures"] for row in rows)
              and sum(row["shifted_pass"] for row in rows) >= 3)
    return {"pass": passed, "maps": rows}


def run_fits(training, evaluator):
    results = []
    for i, map_id in enumerate(MAPS):
        test_x = evaluator[f"x_{i}"]
        for h in range(2):
            x = training[f"x_{i}_{h}"]
            for arm in ARMS:
                observations = training[f"{arm}_{i}_{h}"]
                for b, n in enumerate(BUDGETS):
                    spectra = observations[:n]
                    shift = spectra.mean(axis=0)
                    scale = float(np.sqrt(np.square(spectra - shift).mean()))
                    seed = 52000 + 100 * i + 10 * h + b
                    for name in METHODS:
                        result = dict(map=map_id, history=h, arm=arm, training_pairs=n, pipeline=name)
                        try:
                            if not np.isfinite(scale) or scale <= 0:
                                raise ValueError("Training spectral RMS must be positive and finite.")
                            scaled = (spectra - shift) / scale
                            fitted = (fit(x[:n], scaled, "pima_k1", seed) if name == "pima1" else
                                      ridge_model(x[:n], scaled, int(name[-1])))
                            _, predicted, _ = fitted.predict(test_x)
                            error = nrmse(shift + scale * predicted, evaluator[f"{arm}_{i}"])
                            if error is None or not np.isfinite(error):
                                raise FloatingPointError("Undefined held-out NRMSE.")
                            result["nrmse"] = error
                        except (FloatingPointError, ValueError, RuntimeError, np.linalg.LinAlgError) as exc:
                            result["error"] = str(exc)
                        results.append(result)
    return results


def decision_metrics(checks, results):
    votes = []
    for item in checks["maps"]:
        m = item["map"]

        def err(arm, method):
            rows = [row.get("nrmse") for row in results if
                    (row["map"], row["arm"], row["pipeline"], row["training_pairs"]) == (m, arm, method, 20)]
            return sum(rows) / 2 if len(rows) == 2 and None not in rows else None

        ranks = []
        for method in ("pca2", "pca8"):
            gains = {}
            for arm in ARMS:
                candidate, reference = err(arm, "pima1"), err(arm, method)
                gains[arm] = 1 - candidate / reference if candidate is not None and reference not in (None, 0) else None
            increase = gains["shifted"] - gains["zero"] if None not in gains.values() else None
            ranks.append({"reference": method, "zero_gain": gains["zero"],
                          "shifted_gain": gains["shifted"], "increase_percentage_points": (
                              100 * increase if increase is not None else None),
                          "pass": None if increase is None else (gains["shifted"] >= 0.10 and increase >= 0.05)})
        votes.append({"map": m, "strength_pass": item["shifted_pass"], "comparisons": ranks,
                      "pass": item["shifted_pass"] and all(row["pass"] is True for row in ranks)})
    return {"votes": votes, "passing_maps": sum(row["pass"] for row in votes),
            "advance": sum(row["pass"] for row in votes) >= 3}


def measure(request_file, response_file):
    request = read_json(request_file)
    if request != {"schema_version": 1, "measurement_id": f"{ID}:1", "inputs": {"block": 0}}:
        raise ValueError("Expected the one reviewed Experiment 01 replay request.")
    manifest = read_json(PROJECT / "manifest.json")
    if manifest["environment"] != environment():
        raise ValueError("Environment versions changed after staging.")
    for name in ("training", "evaluator"):
        if digest(PROJECT / f"{name}.npz") != manifest[f"{name}_sha256"]:
            raise ValueError(f"The staged {name} fixture changed.")
    torch.set_num_threads(1)
    with np.load(PROJECT / "evaluator.npz", allow_pickle=False) as evaluator:
        checks = benchmark_gate(manifest, evaluator)
        if checks["pass"]:
            with np.load(PROJECT / "training.npz", allow_pickle=False) as training:
                results = run_fits(training, evaluator)
            outcome = decision_metrics(checks, results)
        else:
            results, outcome = [], None
    failed = sum("error" in row for row in results)
    write_json(response_file, {
        "measurement_id": request["measurement_id"],
        "benchmark_checks": checks, "pipeline_results": results, "primary_decision": outcome,
        "interpretation": ("propose_independent_replication" if outcome and outcome["advance"] else
                           "stop_peak_shift_line" if outcome else "benchmark_gate_failed"),
        "observations": {"benchmark_pass": int(checks["pass"]), "completed_pipelines": len(results) - failed,
                         "failed_pipelines": failed, "training_spectra_used": 640 if results else 0,
                         "physical_measurements": 0},
    })


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] != "--help":
        measure(Path(sys.argv[1]), Path(sys.argv[2]))
    else:
        parser = argparse.ArgumentParser(description=__doc__)
        sub = parser.add_subparsers(dest="command", required=True).add_parser("stage")
        sub.add_argument("--source", required=True, type=Path)
        sub.add_argument("--output", required=True, type=Path)
        args = parser.parse_args()
        stage(args.source, args.output)
