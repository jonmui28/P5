"""Property-free PIMA-style feasibility pilot on the archived Synthetic D phase maps."""
import argparse
import hashlib
import itertools
import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.spatial.distance import pdist
from scipy.stats import spearmanr
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import adjusted_rand_score, r2_score, silhouette_score
from sklearn.mixture import GaussianMixture
import torch
from torch import nn

SEEDS = (11, 23, 37, 53, 71)
TRAIN_FRACTION = 0.75
TEMPERATURE = 4.0
WARMUP = 100
TRAIN_EPOCHS = 500
DISTILL_EPOCHS = 180
KL_WEIGHT = 0.02


def read_array(path, key, expected_hash):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected_hash:
        raise ValueError(f"Unexpected P4 archive digest: {path}")
    with np.load(path, allow_pickle=False) as data:
        return data[key].astype(np.float64)


def load_maps(root):
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    common = root / manifest["common"]
    composition = read_array(common, "x2", manifest["common_sha256"])
    fingerprints = read_array(common, "fingerprints", manifest["common_sha256"])
    seen = set()
    for row in manifest["libraries"]:
        seed = row["phase_seed"]
        if seed in seen:
            continue
        seen.add(seed)
        xrd, phase = (
            read_array(root / row[key], array_key, row["sha256"][row[key]])
            for key, array_key in (("xrd", "x1"), ("phase_truth", "phase_fractions"))
        )
        np.testing.assert_allclose(xrd, phase @ fingerprints, rtol=1e-12, atol=1e-12)
        softened = phase ** (1.0 / TEMPERATURE)
        softened /= softened.sum(axis=1, keepdims=True)
        yield seed, "archived", composition, xrd, phase
        yield seed, "softened", composition, softened @ fingerprints, softened


def network(in_dim, hidden, out_dim):
    return nn.Sequential(nn.Linear(in_dim, hidden), nn.Tanh(), nn.Linear(hidden, out_dim))


class Pima(nn.Module):
    def __init__(self, n_composition, n_channels, components):
        super().__init__()
        self.components = components
        self.composition_encoder = network(n_composition, 32, 4)
        self.xrd_encoder = network(n_channels, 64, 4)
        self.composition_decoder = network(2, 32, n_composition)
        self.xrd_decoder = network(2, 64, n_channels)
        self.logits = nn.Parameter(torch.zeros(components), requires_grad=components > 1)
        self.centres = nn.Parameter(torch.zeros(components, 2), requires_grad=components > 1)
        self.logvars = nn.Parameter(torch.zeros(components, 2), requires_grad=components > 1)

    @staticmethod
    def encode(encoder, x):
        mu, logvar = encoder(x).chunk(2, dim=-1)
        return mu, logvar.clamp(-7, 2)

    def paired(self, comp, xrd):
        comp_mean, comp_logvar = self.encode(self.composition_encoder, comp)
        xrd_mean, xrd_logvar = self.encode(self.xrd_encoder, xrd)
        comp_prec, xrd_prec = (-comp_logvar).exp(), (-xrd_logvar).exp()
        precision = comp_prec + xrd_prec
        return (comp_prec * comp_mean + xrd_prec * xrd_mean) / precision, -precision.log()

    def prior_term(self, mu, logvar, use_mixture):
        if self.components == 1 or not use_mixture:
            return 0.5 * (mu.square() + logvar.exp() - 1 - logvar).sum(dim=-1)
        prior_logvar = self.logvars.clamp(-5, 3)
        kl = 0.5 * (
            prior_logvar - logvar[:, None, :] - 1
            + (logvar.exp()[:, None, :] + (mu[:, None, :] - self.centres).square())
            * (-prior_logvar).exp()
        ).sum(dim=-1)
        # Optimize the categorical factor of q(z,c) analytically at fixed q(z).
        return -torch.logsumexp(self.logits.log_softmax(dim=0) - kl, dim=1)

    def responsibilities(self, mu, logvar):
        if self.components == 1:
            return torch.ones((len(mu), 1))
        prior_logvar = self.logvars.clamp(-5, 3)
        kl = 0.5 * (
            prior_logvar - logvar[:, None, :] - 1
            + (logvar.exp()[:, None, :] + (mu[:, None, :] - self.centres).square())
            * (-prior_logvar).exp()
        ).sum(dim=-1)
        return (self.logits.log_softmax(dim=0) - kl).softmax(dim=1)

    def loss(self, comp, xrd, use_mixture):
        mean, logvar = self.paired(comp, xrd)
        z = mean + torch.randn_like(mean) * (0.5 * logvar).exp()
        return (
            (self.composition_decoder(z) - comp).square().mean()
            + (self.xrd_decoder(z) - xrd).square().mean()
            + KL_WEIGHT * self.prior_term(mean, logvar, use_mixture).mean()
        )

    @torch.no_grad()
    def initialize_mixture(self, comp, xrd, seed):
        mean, logvar = self.paired(comp, xrd)
        labels = KMeans(n_clusters=self.components, n_init=10, random_state=seed).fit_predict(mean.numpy())
        for k in range(self.components):
            members = labels == k
            self.centres[k] = mean[members].mean(dim=0)
            moment = mean[members].var(dim=0, unbiased=False) + logvar[members].exp().mean(dim=0)
            self.logvars[k] = moment.clamp(0.01, 15).log()
            self.logits[k] = math.log(members.mean())


def fit_pima(comp, xrd, train, components, seed):
    torch.manual_seed(seed)
    model = Pima(comp.shape[1], xrd.shape[1], components)
    opt = torch.optim.Adam(model.parameters(), lr=0.003)
    c, s = comp[train], xrd[train]
    for epoch in range(TRAIN_EPOCHS):
        if epoch == WARMUP and components > 1:
            model.initialize_mixture(c, s, seed)
        opt.zero_grad(set_to_none=True)
        loss = model.loss(c, s, epoch >= WARMUP)
        if not torch.isfinite(loss):
            raise ValueError(f"Nonfinite training loss at epoch {epoch}")
        loss.backward()
        opt.step()

    with torch.no_grad():
        joint_mu, joint_lv = model.paired(comp, xrd)
    student = network(comp.shape[1], 32, 4)
    student.load_state_dict(model.composition_encoder.state_dict())
    opt = torch.optim.Adam(student.parameters(), lr=0.003)
    for _ in range(DISTILL_EPOCHS):
        pred_mu, pred_lv = model.encode(student, c)
        loss = 0.5 * (
            pred_lv - joint_lv[train] - 1
            + (joint_lv[train].exp() + (pred_mu - joint_mu[train]).square()) * (-pred_lv).exp()
        ).sum(dim=-1).mean()
        opt.zero_grad(set_to_none=True)
        loss.backward()
        opt.step()

    with torch.no_grad():
        generator = torch.Generator().manual_seed(seed + 1000)
        result = {}
        for view, mu, lv in (
            ("paired", joint_mu, joint_lv),
            ("composition", *model.encode(student, comp)),
        ):
            noise = torch.randn((64, *mu.shape), generator=generator)
            decoded_mean = model.xrd_decoder(mu + noise * (0.5 * lv).exp()).mean(dim=0)
            result[view] = mu.numpy(), model.responsibilities(mu, lv).numpy(), decoded_mean.numpy()
        return result


def split_indices(n):
    indices = np.random.default_rng(20261203).permutation(n)
    cut = round(TRAIN_FRACTION * n)
    return np.sort(indices[:cut]), np.sort(indices[cut:])


def measured_metrics(z, p, predicted_xrd, spectra, phase, train, test):
    phase_probe = np.linalg.lstsq(
        np.column_stack((np.ones(len(train)), z[train])), phase[train], rcond=None
    )[0]
    predicted_phase = np.column_stack((np.ones(len(test)), z[test])) @ phase_probe
    spectral_reference = np.square(spectra[test] - spectra[train].mean(axis=0)).sum()
    labels = p[test].argmax(axis=1)
    membership = np.bincount(labels, minlength=p.shape[1])
    metrics = {
        "phase_distance_spearman": float(spearmanr(pdist(z[test]), pdist(phase[test])).statistic),
        "phase_probe_r2": float(r2_score(phase[test], predicted_phase, multioutput="variance_weighted")),
        "xrd_nrmse": float(np.sqrt(np.square(predicted_xrd[test] - spectra[test]).sum() / spectral_reference)),
    }
    if p.shape[1] > 1:
        confidence = p[test].max(axis=1)
        mixed = phase[test].max(axis=1) <= 0.65
        metrics.update(
            cluster_counts=membership.tolist(),
            occupied=int(np.count_nonzero(membership)),
            silhouette=float(silhouette_score(z[test], labels)) if 1 < len(set(labels)) < len(test) else None,
            median_confidence=float(np.median(confidence)),
            mixed_confidence=float(confidence[mixed].mean()) if mixed.any() else None,
            dominant_phase_ari=float(adjusted_rand_score(phase[test].argmax(axis=1), labels)),
            majority_cluster_fraction=float(membership.max() / len(test)),
        )
    return metrics


def baseline(spectra, comp, train):
    pca = PCA(n_components=2, svd_solver="full").fit(spectra[train])
    z = pca.transform(spectra)
    mixture = GaussianMixture(n_components=3, covariance_type="full", n_init=10,
                              random_state=19, reg_covar=1e-6).fit(z[train])
    # Composition-to-PCA comparator with a fixed RBF ridge model.
    distances = np.square(comp[:, None, :] - comp[None, :, :]).sum(axis=-1)
    kernel = np.exp(-0.5 * distances)
    centre = z[train].mean(axis=0)
    coef = np.linalg.solve(kernel[np.ix_(train, train)] + 0.001 * np.eye(len(train)),
                           z[train] - centre)
    z_comp = centre + kernel[:, train] @ coef
    return {
        "paired": (z, mixture.predict_proba(z), pca.inverse_transform(z)),
        "composition": (z_comp, mixture.predict_proba(z_comp), pca.inverse_transform(z_comp)),
    }


def plot_example(examples, target):
    fg, axes = plt.subplots(2, 3, figsize=(11, 7.2), layout="constrained")
    vertices = np.array([[0, 0], [1, 0], [0.5, np.sqrt(3) / 2]])
    boundary = np.vstack((vertices, vertices[0]))
    colors = np.array([[0.84, 0.20, 0.24], [0.14, 0.61, 0.34], [0.19, 0.39, 0.81]])
    palette = np.array(["#0072B2", "#E69F00", "#CC79A7"])
    for i, name in enumerate(("archived", "softened")):
        phase, z_pair, prob, z_comp = examples[name]
        rgb = phase @ colors
        axes[i, 0].plot(*boundary.T, color="#777777", linewidth=0.7)
        axes[i, 0].scatter(*(phase @ vertices).T, c=palette[prob.argmax(axis=1)], s=23)
        axes[i, 0].set(xlim=(-0.05, 1.05), ylim=(-0.05, 0.92), aspect="equal",
                       title=f"{name.title()} phase fractions\ncolored by assigned cluster")
        for j, (z, label) in enumerate(((z_pair, "Composition + XRD"), (z_comp, "Composition only")), 1):
            axes[i, j].scatter(*z.T, c=rgb, s=25)
            axes[i, j].set(xlabel="Latent coordinate 1", ylabel="Latent coordinate 2", title=label)
    fg.suptitle("Synthetic D | Phase map 719031, seed 11, held-out compositions\n"
                "Latent panels: red, green, and blue blend in proportion to the three true phase fractions")
    fg.savefig(target, dpi=200)
    plt.close(fg)


def pilot(source, out):
    torch.set_num_threads(1)
    out.mkdir(parents=True, exist_ok=False)
    rows, stability, datasets, examples, embeddings = [], [], [], {}, []
    for map_id, condition, x, xrd, phase in load_maps(source):
        train, test = split_indices(len(x))
        x_scaled = (x - x[train].mean(axis=0)) / x[train].std(axis=0)
        channel_mean = xrd[train].mean(axis=0)
        scale = float(np.sqrt(np.square(xrd[train] - channel_mean).mean()))
        s_scaled = (xrd - channel_mean) / scale
        c = torch.tensor(x_scaled, dtype=torch.float32)
        s = torch.tensor(s_scaled, dtype=torch.float32)
        datasets.append({
            "map": map_id, "condition": condition, "train": len(train), "held_out": len(test),
            "median_largest_phase": float(np.median(phase[test].max(axis=1))),
            "fraction_mixed": float(np.mean(phase[test].max(axis=1) <= 0.65)),
            "held_out_indices": test.tolist(),
        })
        predictions = [(0, "PCA + GMM", baseline(s_scaled, x_scaled, train))]
        for seed in SEEDS:
            for k in (1, 3):
                predictions.append((seed, f"PIMA K={k}", fit_pima(c, s, train, k, seed)))
        view_clusters = {"paired": [], "composition": []}
        for seed, method, views in predictions:
            for view, (z, prob, decoded) in views.items():
                results = measured_metrics(z, prob, decoded, s_scaled, phase, train, test)
                rows.append(dict(map=map_id, condition=condition, method=method, seed=seed, view=view, **results))
                if method == "PIMA K=3":
                    view_clusters[view].append(prob[test].argmax(axis=1))
                    if map_id == 719031 and seed == SEEDS[0] and view == "composition":
                        examples[condition] = (
                            phase[test], views["paired"][0][test], views["paired"][1][test], z[test]
                        )
                    for idx in test:
                        embeddings.append({
                            "map": map_id, "condition": condition, "seed": seed, "view": view,
                            "row": int(idx), "z": z[idx].tolist(), "cluster_probabilities": prob[idx].tolist(),
                        })
        for view, labels in view_clusters.items():
            scores = [adjusted_rand_score(a, b) for a, b in itertools.combinations(labels, 2)]
            stability.append(dict(map=map_id, condition=condition, view=view,
                                  mean_pairwise_ari=float(np.mean(scores)), min_pairwise_ari=float(np.min(scores))))
        print(f"Finished phase map {map_id} ({condition})", flush=True)
    spec = dict(seeds=SEEDS, temperature=TEMPERATURE, warmup=WARMUP, train_epochs=TRAIN_EPOCHS,
                distill_epochs=DISTILL_EPOCHS, kl_weight=KL_WEIGHT)
    report = dict(spec=spec, datasets=datasets, scores=rows, stability=stability, embeddings=embeddings)
    (out / "results.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    plot_example(examples, out / "phase-latents.png")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True, help="P4 Synthetic D transfer fixture directory")
    parser.add_argument("--output", type=Path, required=True, help="New local output directory")
    args = parser.parse_args()
    pilot(args.source, args.output)
