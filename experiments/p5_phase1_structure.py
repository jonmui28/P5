"""Stage and run the fixed-schedule property-free P5 Phase 1 replay."""
import argparse
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations
import json
import math
import os
from pathlib import Path
import sys

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import numpy as np
from scipy.spatial.distance import cdist, pdist
from scipy.stats import spearmanr
from sklearn.decomposition import PCA
from sklearn.metrics import adjusted_rand_score
import torch
from torch import nn

if __package__:
    from .synthetic_d_pima_clusters import load_maps, split_indices
else:
    from synthetic_d_pima_clusters import load_maps, split_indices

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "runs" / "input" / "p5-phase1-structure-v1"
CHARTER = "p5-phase1-structure-v1"
CHECKPOINTS = (10, 20, 40)
SEEDS = (11, 23, 37)
MAP_IDS = (719031, 1849067, 3940219, 6077381)
PIPELINES_PER_BLOCK = len(CHECKPOINTS) * (1 + 2 * len(SEEDS))
METHODS = ("pca", "pima_k1", "pima_k3")
STRATA = ("all", "coexistence")


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def stage(source, output):
    datasets = [(key, x, s, f) for key, variant, x, s, f in load_maps(source) if variant == "softened"]
    if tuple(row[0] for row in datasets) != MAP_IDS:
        raise ValueError("The four P4 phase maps must appear in the reviewed order.")
    training = {}
    evaluator = {}
    blocks = []
    for i, (key, x, xrd, fractions) in enumerate(datasets):
        training_pool, held_out = split_indices(len(x))
        if x.shape != (177, 3) or xrd.shape != (177, 281) or len(held_out) != 44:
            raise ValueError("Unexpected Synthetic D shape or evaluation split.")
        order = np.random.default_rng(701 + i).permutation(training_pool)[:80].reshape(2, 40)
        if len(np.unique(order)) != 80 or np.intersect1d(order, held_out).size:
            raise ValueError("Sampling orders must be disjoint from each other and the evaluator.")
        evaluator[f"x_{key}"], evaluator[f"s_{key}"] = x[held_out], xrd[held_out]
        evaluator[f"f_{key}"], evaluator[f"ids_{key}"] = fractions[held_out], held_out
        for history, ids in enumerate(order):
            block = len(blocks)
            training[f"x_{block}"], training[f"s_{block}"] = x[ids], xrd[ids]
            blocks.append({"block": block, "map": key, "history": history,
                           "seed": 701 + i, "train_ids": ids.tolist(), "held_out_ids": held_out.tolist()})
    output.mkdir(parents=True, exist_ok=False)
    np.savez_compressed(output / "training.npz", **training)
    np.savez_compressed(output / "evaluator.npz", **evaluator)
    write_json(output / "manifest.json", {
        "source_manifest_sha256": digest(source / "manifest.json"),
        "training_sha256": digest(output / "training.npz"),
        "evaluator_sha256": digest(output / "evaluator.npz"),
        "blocks": blocks,
        "checkpoints": CHECKPOINTS,
        "model_seeds": SEEDS,
        "distinct_training_spectra": 320,
        "distinct_evaluator_spectra": 176,
    })


def mlp(in_size, out_size):
    return nn.Sequential(nn.Linear(in_size, 64), nn.SiLU(), nn.Linear(64, 64),
                         nn.SiLU(), nn.Linear(64, out_size))


def encode(model, x):
    mu, logvar = model(x).chunk(2, dim=-1)
    return mu, logvar.clamp(-7, 2)


class Pima(nn.Module):
    def __init__(self, channels, components):
        super().__init__()
        self.components = components
        self.x_encoder, self.s_encoder = mlp(3, 4), mlp(channels, 4)
        self.x_decoder, self.s_decoder = mlp(2, 3), mlp(2, channels)
        angles = 2 * math.pi * torch.arange(components) / components
        centers = (torch.stack((angles.cos(), angles.sin()), dim=1)
                   if components > 1 else torch.zeros(1, 2))
        learn_prior = components > 1
        self.centers = nn.Parameter(centers, requires_grad=learn_prior)
        self.logvars = nn.Parameter(torch.zeros(components, 2), requires_grad=learn_prior)
        self.logits = nn.Parameter(torch.zeros(components), requires_grad=learn_prior)

    def paired(self, x, s):
        x_mu, x_logvar = encode(self.x_encoder, x)
        s_mu, s_logvar = encode(self.s_encoder, s)
        px, ps = (-x_logvar).exp(), (-s_logvar).exp()
        precision = px + ps
        return (px * x_mu + ps * s_mu) / precision, -precision.log()

    def component_scores(self, z):
        logvars = self.logvars.clamp(-7, 2)
        squared_error = (z[:, None, :] - self.centers).square()
        component_logp = -0.5 * (math.log(2 * math.pi) + logvars
                                 + squared_error * (-logvars).exp()).sum(dim=-1)
        return self.logits.log_softmax(dim=0) + component_logp

    def loss(self, x, s):
        mu, logvar = self.paired(x, s)
        noise = torch.randn_like(mu)
        z = mu + noise * (0.5 * logvar).exp()
        logq = -0.5 * (math.log(2 * math.pi) + logvar + noise.square()).sum(dim=-1)
        logp = self.component_scores(z).logsumexp(dim=1)
        return ((self.x_decoder(z) - x).square().mean()
                + (self.s_decoder(z) - s).square().mean() + 0.01 * (logq - logp).mean())


@dataclass
class PcaFit:
    pca: PCA
    train_x: np.ndarray
    coefficients: np.ndarray

    def predict(self, x, spectra=None):
        if spectra is None:
            weights = np.exp(-cdist(x, self.train_x, "sqeuclidean") / (2 * 0.20**2))
            z = weights @ self.coefficients
        else:
            z = self.pca.transform(spectra)
        return z, self.pca.inverse_transform(z), None


@dataclass
class PimaFit:
    model: Pima
    student: nn.Module

    @torch.no_grad()
    def predict(self, x, spectra=None):
        x_tensor = torch.as_tensor(x, dtype=torch.float32)
        if spectra is None:
            z, _ = encode(self.student, x_tensor)
        else:
            s_tensor = torch.as_tensor(spectra, dtype=torch.float32)
            z, _ = self.model.paired(x_tensor, s_tensor)
        decoded = self.model.s_decoder(z)
        labels = self.model.component_scores(z).argmax(dim=1) if self.model.components > 1 else None
        return z.numpy(), decoded.numpy(), labels.tolist() if labels is not None else None


def optimize(model, loss):
    opt = torch.optim.Adam(model.parameters(), lr=0.001)
    for _ in range(500):
        opt.zero_grad(set_to_none=True)
        value = loss()
        if not torch.isfinite(value):
            raise FloatingPointError("Nonfinite PIMA or distillation loss.")
        value.backward()
        opt.step()


def fit(x, s, method, seed):
    if method == "pca":
        pca = PCA(n_components=2, svd_solver="full").fit(s)
        z = pca.transform(s)
        kernel = np.exp(-cdist(x, x, "sqeuclidean") / (2 * 0.20**2))
        coefficients = np.linalg.solve(kernel + 0.01 * np.eye(len(x)), z)
        return PcaFit(pca, x, coefficients)
    torch.manual_seed(seed)
    x_tensor, s_tensor = (torch.as_tensor(a, dtype=torch.float32) for a in (x, s))
    model = Pima(s.shape[1], components=1 if method == "pima_k1" else 3)
    optimize(model, lambda: model.loss(x_tensor, s_tensor))
    with torch.no_grad():
        teacher_mu, teacher_lv = model.paired(x_tensor, s_tensor)
    student = mlp(3, 4)
    student.load_state_dict(model.x_encoder.state_dict())

    def student_loss():
        mu, lv = encode(student, x_tensor)
        return 0.5 * (lv - teacher_lv - 1 + (teacher_lv.exp()
                      + (mu - teacher_mu).square()) * (-lv).exp()).sum(dim=-1).mean()

    optimize(student, student_loss)
    return PimaFit(model.eval(), student.eval())


def geometry(z, truth):
    if len(z) < 8:
        return None
    a, b = pdist(z), pdist(truth)
    if np.ptp(a) == 0 or np.ptp(b) == 0:
        return None
    return float(spearmanr(a, b).statistic)


def nrmse(prediction, truth):
    weight = np.linalg.norm(truth)
    if not weight:
        return None
    return float(np.linalg.norm(prediction - truth) / weight)


def score_view(z, prediction, labels, x, spectra, phase):
    mixed = np.flatnonzero(phase.max(axis=1) <= 0.65)
    groups = (np.arange(len(x)), mixed)
    truth_labels = phase.argmax(axis=1)
    result = {}
    for name, ids in zip(STRATA, groups):
        scored = {
            "rows": int(len(ids)),
            "nrmse": nrmse(prediction[ids], spectra[ids]) if len(ids) >= 8 else None,
            "geometry": geometry(z[ids], phase[ids]),
            "composition_geometry": geometry(x[ids], phase[ids]),
        }
        if labels is not None:
            observed, expected = np.asarray(labels)[ids], truth_labels[ids]
            scored.update(cluster_counts=np.bincount(observed, minlength=3).tolist(),
                          phase_counts=np.bincount(expected, minlength=3).tolist(),
                          external_ari=float(adjusted_rand_score(expected, observed)) if len(ids) >= 8 else None)
        result[name] = scored
    if labels is not None:
        result["labels"] = labels
    return result


def run_block(block, input_folder):
    torch.set_num_threads(1)
    manifest = json.loads((input_folder / "manifest.json").read_text(encoding="utf-8"))
    info = manifest["blocks"][block]
    if info["block"] != block:
        raise ValueError("Block does not match the frozen manifest.")
    source = input_folder / "training.npz"
    if digest(source) != manifest["training_sha256"]:
        raise ValueError("Training file differs from the staged manifest.")
    with np.load(source, allow_pickle=False) as archive:
        training_x, training_s = archive[f"x_{block}"], archive[f"s_{block}"]
    checked = []
    pipelines = []
    # Fit every pipeline using only its training prefix before opening the evaluator.
    for n in CHECKPOINTS:
        x, s = training_x[:n], training_s[:n]
        shift = s.mean(axis=0)
        scale = np.sqrt(np.square(s - shift).mean())
        checked.append((n, shift))
        for method in METHODS:
            for seed in (None,) if method == "pca" else SEEDS:
                record = {"checkpoint": n, "method": method, "seed": seed}
                try:
                    if not np.isfinite(scale) or scale <= 0:
                        raise ValueError("Zero or nonfinite training spectral RMS.")
                    model = fit(x, (s - shift) / scale, method, seed)
                except (FloatingPointError, ValueError, RuntimeError, np.linalg.LinAlgError) as exc:
                    record["fit_error"] = str(exc)
                    model = None
                pipelines.append((record, model, shift, scale))

    evaluator_file = input_folder / "evaluator.npz"
    if digest(evaluator_file) != manifest["evaluator_sha256"]:
        raise ValueError("Evaluator file differs from the staged manifest.")
    key = info["map"]
    with np.load(evaluator_file, allow_pickle=False) as evaluation:
        x, s, f, ids = (evaluation[f"{name}_{key}"] for name in ("x", "s", "f", "ids"))
    if ids.tolist() != info["held_out_ids"] or len(ids) != 44:
        raise ValueError("Evaluator rows differ from the frozen manifest.")
    records = []
    for record, model, shift, scale in pipelines:
        if model is not None:
            views = ("query", "paired") if record["checkpoint"] == 40 else ("query",)
            for view in views:
                spectra = (s - shift) / scale if view == "paired" else None
                z, prediction, labels = model.predict(x, spectra)
                if not np.isfinite(z).all() or not np.isfinite(prediction).all():
                    record["fit_error"] = "Nonfinite held-out prediction."
                    break
                record[view] = score_view(z, shift + scale * prediction, labels, x, s, f)
        records.append(record)
    baselines = {
        str(n): score_view(x, np.broadcast_to(shift, s.shape), None, x, s, f)
        for n, shift in checked
    }
    failed = sum("fit_error" in row for row in records)
    return {
        "block": info,
        "fits": records,
        "mean_spectrum": baselines,
        "observations": {
            "completed_pipelines": PIPELINES_PER_BLOCK - failed,
            "failed_pipelines": failed,
            "virtual_training_spectra": len(training_x),
            "physical_measurements": 0,
        },
    }


def measure(request_path, response_path):
    request = json.loads(request_path.read_text(encoding="utf-8"))
    block = request["inputs"]["block"]
    if request["schema_version"] != 1 or type(block) is not int or not 0 <= block < 8:
        raise ValueError("Expected one of the eight integer Phase 1 blocks.")
    if request["measurement_id"] != f"{CHARTER}:{block+1}":
        raise ValueError("Measurement ID must match the charter's fixed block order.")
    response = run_block(block, INPUT)
    response["measurement_id"] = request["measurement_id"]
    write_json(response_path, response)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("p4_fixture_dir", type=Path)
    parser.add_argument("--output", type=Path, default=INPUT)
    parsed = parser.parse_args()
    stage(parsed.p4_fixture_dir, parsed.output)
