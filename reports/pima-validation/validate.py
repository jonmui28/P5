"""Validate the archived E125 encoder on the public fixed-temperature GPSS bank."""

import hashlib
from io import BytesIO
import json
import os
from pathlib import Path
import sys
from unittest.mock import patch
from zipfile import ZipFile

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import numpy as np
from sklearn.decomposition import PCA
from sklearn.linear_model import Ridge
from sklearn.model_selection import GroupKFold
import torch


HERE = Path(__file__).resolve().parent
DEFAULT_ARCHIVES = HERE.parents[2] / "Agentic-Research-Workspace" / "P5" / "artifacts"
ARCHIVES = Path(os.environ.get("P5_PIMA_ARCHIVES", DEFAULT_ARCHIVES)).resolve()
PHASES = ("spinel (Fd-3m)", "LiCl (Fm-3m)")


def load_worker():
    path = ARCHIVES / "p5-experiment-0125-p5-frozen-property-free-pima.zip"
    destination = HERE / "archived_e125"
    destination.mkdir(exist_ok=True)
    with ZipFile(path) as source:
        for name in ("worker.py", "encoder.py"):
            payload = source.read(f"studies/p5-frozen-property-free-pima/{name}")
            (destination / name).write_bytes(payload)
    sys.path.insert(0, str(destination))
    import encoder
    import worker

    return encoder, worker, hashlib.sha256(path.read_bytes()).hexdigest()


def load_inputs():
    path = ARCHIVES / "p5-experiment-0108-gpss-long-horizon-xrd-replay.zip"
    with ZipFile(path) as source:
        raw = source.read("ARCHIVED_GPSS_INPUT.npz")
    metadata = (HERE / "gpss_dataset.json").read_bytes()
    assert hashlib.sha256(metadata).hexdigest() == (
        "07590a714a214e87bc00371d98d6f68e0115111b28c1f31175cfb9fbe1448d97"
    )
    rows = sorted(json.loads(metadata), key=lambda row: row["sample_index"])
    selected = [row for row in rows if row["synthesis_temperature"] == 400]
    ids = np.array([row["sample_index"] for row in selected])
    with np.load(BytesIO(raw), allow_pickle=False) as bank:
        np.testing.assert_array_equal(bank["site_ids"][ids], ids)
        assert len(ids) == len(np.unique(bank["formula_group"][ids])) == 167
        x = bank["x"][ids, :-1]
        counts = bank["xrd_counts"][ids].astype(np.float64)
        y = bank["ionic_conductivity_s_cm"][ids]
    np.testing.assert_array_equal(y, [row["ionic_conductivity_room_temperature (S/cm)"] for row in selected])
    bounds = np.arange(0, counts.shape[1], 8)
    widths = np.diff(np.r_[bounds, counts.shape[1]])
    binned = np.add.reduceat(counts, bounds, axis=1) / widths
    spectra = np.sign(binned) * np.sqrt(abs(binned) / np.sum(abs(binned), axis=1, keepdims=True))
    batches = np.array([
        f"batch-{row['batch_number']}" if row["batch_number"] is not None else f"unknown-{row['sample_index']}"
        for row in selected
    ])
    phases = np.array([
        [row["xrd_analysis_result"]["weight_fractions_of_each_phases"].get(key, 0.0) for key in PHASES]
        for row in selected
    ])
    assert np.all(np.isfinite(phases)) and np.all((phases >= 0) & (phases <= 1))
    return x, spectra, np.log10(y), ids, batches, phases, hashlib.sha256(raw).hexdigest()


def inspect_encoder(encoder, x, spectra, train, seed, test):
    models = []
    fit = encoder._optimize

    def capture(model, objective):
        fit(model, objective)
        models.append(model)

    with patch.object(encoder, "_optimize", capture):
        student = encoder.encode_pima(x, spectra[train], train, seed)
    model, _ = models
    centroid = spectra[train].mean(axis=0)
    scale = np.sqrt(np.square(spectra[train] - centroid).mean())
    with torch.no_grad():
        paired, _ = model.paired(
            torch.as_tensor(x[np.r_[train, test]], dtype=torch.float32),
            torch.as_tensor((spectra[np.r_[train, test]] - centroid) / scale, dtype=torch.float32),
        )
        student_test = torch.as_tensor(student[test], dtype=torch.float32)
        paired_recon = model.spectrum_decoder(paired[len(train):]).numpy() * scale + centroid
        student_recon = model.spectrum_decoder(student_test).numpy() * scale + centroid
    return paired.numpy(), student, paired_recon, student_recon


def check_fusion(encoder):
    with torch.random.fork_rng(devices=[]), torch.no_grad():
        torch.manual_seed(50217)
        model = encoder._PairedPima(4, 9)
        x, s = torch.randn(7, 4), torch.randn(7, 9)
        mean, logvar = model.paired(x, s)
        for row, (recipe, scan) in enumerate(zip(x, s, strict=True)):
            mx, lx = encoder._moments(model.recipe_encoder, recipe)
            ms, ls = encoder._moments(model.spectrum_encoder, scan)
            cov_x, cov_s = np.diag(np.exp(lx.numpy())), np.diag(np.exp(ls.numpy()))
            precision_x, precision_s = np.linalg.inv(cov_x), np.linalg.inv(cov_s)
            cov = np.linalg.inv(precision_x + precision_s)
            expected = cov @ (precision_x @ mx.numpy() + precision_s @ ms.numpy())
            np.testing.assert_allclose(mean[row], expected, atol=1e-6)
            np.testing.assert_allclose(logvar[row].exp(), np.diag(cov), atol=1e-6)


def metrics(train_z, test_z, train_phase, test_phase, reconstruction, truth):
    center = train_z.mean(axis=0)
    width = np.maximum(train_z.std(axis=0), 1e-6)
    fitted = Ridge(alpha=1).fit((train_z - center) / width, train_phase)
    phase_estimate = np.clip(fitted.predict((test_z - center) / width), 0, 1)
    return {
        "spectral_rmse": float(np.sqrt(np.square(reconstruction - truth).mean())),
        "phase_mae": np.abs(phase_estimate - test_phase).mean(axis=0).tolist(),
    }


def diagnostics(encoder, x, spectra, batches, phases, ids):
    result = []
    for fold, (pool, test) in enumerate(GroupKFold(5).split(x, groups=batches)):
        for draw in range(4):
            seed = 18100 + 10 * fold + draw
            rng = np.random.default_rng(seed)
            train = np.sort(rng.choice(pool, 12, replace=False)) if draw < 3 else pool
            paired, student, pair_recon, comp_recon = inspect_encoder(encoder, x, spectra, train, seed, test)
            pca = PCA(2, svd_solver="full").fit(spectra[train])
            pc_train, pc_test = pca.transform(spectra[train]), pca.transform(spectra[test])
            truth = spectra[test]
            n = len(train)
            phase_train, phase_test = phases[train], phases[test]
            means = np.broadcast_to(spectra[train].mean(axis=0), truth.shape)
            row = {
                "fold": fold, "draw": draw, "seed": seed, "train_size": n,
                "train_ids": ids[train].tolist(), "test_ids": ids[test].tolist(),
                "mean": metrics(np.zeros((n, 1)), np.zeros((len(test), 1)), phase_train, phase_test, means, truth),
                "paired": metrics(paired[:n], paired[n:], phase_train, phase_test, pair_recon, truth),
                "composition": metrics(student[train], student[test], phase_train, phase_test, comp_recon, truth),
                "pca": metrics(pc_train, pc_test, phase_train, phase_test, pca.inverse_transform(pc_test), truth),
            }
            result.append(row)
        print(f"Representation fold {fold + 1}/5 complete", flush=True)
    return result


def campaigns(worker, x, spectra, y, ids):
    result = []
    for draw in range(24):
        seed = 18300 + draw
        start = np.sort(np.random.default_rng(seed).choice(len(x), 12, replace=False))
        all_models, info = worker.freeze(x, spectra, np.zeros(len(x), dtype=int), start, seed)
        row = {"seed": seed, "start_ids": ids[start].tolist(), "moved_fraction": info["moved_fraction"],
               "pima_kernel_rms_shift": info["pima_kernel_rms_shift"]}
        for key in ("composition", "pca", "pima", "pima_rotated"):
            comparator = all_models["pima_rotated"] if key == "pima" else None
            path = worker.replay(all_models[key], start.tolist(), y, comparator)
            regret = y.max() - np.maximum.accumulate(path["assayed"])
            row[key] = {"early": float(regret[12:20].mean()), "terminal": float(regret[-1]),
                        "path_ids": ids[path["sites"]].tolist(), "same_history_changes": sum(path["same_tape_control_diff"])}
        result.append(row)
        if (draw + 1) % 6 == 0:
            print(f"Campaign start {draw + 1}/24 complete", flush=True)
    return result


def describe(phase_results, campaign_results):
    summary = {}
    for size, include in (("12", lambda row: row["draw"] < 3), ("full", lambda row: row["draw"] == 3)):
        rows = [row for row in phase_results if include(row)]
        summary[size] = {
            name: {metric: np.mean([row[name][metric] for row in rows], axis=0).tolist()
                   for metric in ("spectral_rmse", "phase_mae")}
            for name in ("mean", "paired", "composition", "pca")
        }
    arms = ("composition", "pca", "pima", "pima_rotated")
    horizons = ("early", "terminal")
    summary["mean_regret"] = {
        arm: {k: float(np.mean([row[arm][k] for row in campaign_results])) for k in horizons}
        for arm in arms
    }
    n = len(campaign_results)
    draws = np.random.default_rng(18340).integers(n, size=(30000, n))
    tail = 0.05 / (2 * 6)
    summary["gain_over_control"] = {}
    for arm in arms:
        if arm == "pima":
            continue
        summary["gain_over_control"][arm] = {}
        for k in horizons:
            gain = np.array([row[arm][k] - row["pima"][k] for row in campaign_results])
            summary["gain_over_control"][arm][k] = {
                "mean": float(gain.mean()),
                "familywise_95_interval": np.quantile(gain[draws].mean(axis=1), [tail, 1 - tail]).tolist(),
            }
    summary["changed_same_history_choices"] = sum(row["pima"]["same_history_changes"] for row in campaign_results)
    return summary


def main():
    torch.set_num_threads(1)
    encoder, worker, encoder_archive = load_worker()
    check_fusion(encoder)
    worker.preflight()
    print("Archived E125 preflight and independent Gaussian fusion check passed", flush=True)
    x, spectra, y, ids, batches, phases, data_sha = load_inputs()
    phase_results = diagnostics(encoder, x, spectra, batches, phases, ids)
    (HERE / "representation_results.json").write_text(json.dumps(phase_results, indent=2, allow_nan=False), encoding="utf-8")
    campaign_results = campaigns(worker, x, spectra, y, ids)
    result = {
        "phase_order": PHASES, "encoder_archive_sha256": encoder_archive, "raw_bank_sha256": data_sha,
        "summary": describe(phase_results, campaign_results), "campaigns": campaign_results,
    }
    (HERE / "results.json").write_text(json.dumps(result, indent=2, allow_nan=False), encoding="utf-8")
    print(json.dumps(result["summary"], indent=2), flush=True)


if __name__ == "__main__":
    main()
