"""Audit and summarize the registered 400 °C GPSS trajectories."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.spatial.distance import cdist


ARMS = ("recipe", "whole_pattern", "whole_pattern_map1", "whole_pattern_map2")
MAPS = ARMS[2:]
N_START = 12
N_TRAJECTORIES = 12
LIMIT = 40
MARGIN = 0.10
PUBLIC_SHA256 = "e28b6d6a3e25cf5bf6443f0bdbb4ca5cd0c17c0f79ea722b1ad675832a17d0d0"
PRIVATE_SHA256 = "e736147331e52282faf8011bc1806ab06490951acd1cb216f9cae0ccb67404cb"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def replay_inputs(public, sealed):
    if (digest(public), digest(sealed)) != (PUBLIC_SHA256, PRIVATE_SHA256):
        raise ValueError("Replay source hashes do not match the approved archive.")
    with np.load(public, allow_pickle=False) as data:
        x, full_ids = data["x"], data["ids"]
    with np.load(sealed, allow_pickle=False) as data:
        np.testing.assert_array_equal(full_ids, data["ids"])
        full_values = np.asarray(data["y"], float)
    # The prior frozen public archive encoded 200–500 °C on the unit interval.
    eligible = np.isclose(x[:, -1], (400 - 200) / (500 - 200))
    ids = full_ids[eligible]
    x = x[eligible, :-1]
    y = full_values[eligible]
    if np.unique(x, axis=0).shape[0] != 167 or len(ids) != 167 or not np.isfinite(y).all():
        raise ValueError("Fixed-temperature recipe eligibility does not match registration.")
    x = x / x.sum(axis=1, keepdims=True)
    return ids, y, cdist(np.sqrt(x), np.sqrt(x)) / np.sqrt(2)


def audit(public, sealed, registration, result_dir):
    ids, y, distance = replay_inputs(public, sealed)
    registration_sha = digest(registration)
    registered = json.loads(registration.read_text(encoding="utf-8"))
    starts = registered["starts"]
    expected_paths = [result_dir / f"start-{i}.json" for i in range(N_TRAJECTORIES)]
    if len(starts) != N_TRAJECTORIES or set(result_dir.glob("start-*.json")) != set(expected_paths):
        raise ValueError("Result collection does not cover all and only the registered starts.")

    curves = {arm: [] for arm in ARMS}
    paths = {arm: [] for arm in ARMS}
    diagnostics = []
    mean_distance = {arm: [] for arm in MAPS}
    map_overlap = []
    spectral_positions = 0
    optimum = y.max()
    for index, path in enumerate(expected_paths):
        shard = json.loads(path.read_text(encoding="utf-8"))
        if shard["registration_sha256"] != registration_sha or len(shard["starts"]) != 1:
            raise ValueError(f"Unregistered result shard {path.name}.")
        row = shard["starts"][0]
        init = starts[index]
        if row["index"] != index or row["seed"] != init["seed"] or set(row["arms"]) != set(ARMS):
            raise ValueError(f"Unexpected start receipt {path.name}.")
        diagnostics.append(row["diagnostic"])
        for name in ARMS:
            arm = row["arms"][name]
            sites = np.asarray(arm["sites"])
            if (len(sites) != LIMIT or len(set(sites)) != LIMIT or np.any(sites < 0)
                    or np.any(sites >= len(ids)) or sites[:N_START].tolist() != init["sites"]):
                raise ValueError(f"Invalid trajectory for start {index}, arm {name}.")
            np.testing.assert_array_equal(ids[sites], arm["site_ids"])
            regret = optimum - np.maximum.accumulate(y[sites])
            np.testing.assert_allclose(regret, arm["confirmed_regret"], atol=1e-12, rtol=0)
            scores = np.asarray(arm["selected_ei"])
            if len(scores) != LIMIT - N_START or not np.isfinite(scores).all() or np.any(scores < 0):
                raise ValueError(f"Missing or invalid acquisition scores in {path.name}, {name}.")
            tapes, lot_tapes = arm["model_spectrum_tapes"], arm["model_spectrum_lot_tapes"]
            expected_tapes = 0 if name == "recipe" else LIMIT - N_START
            if len(tapes) != expected_tapes or len(lot_tapes) != expected_tapes:
                raise ValueError(f"Invalid number of model-input receipts in {path.name}, {name}.")

            for count, (tape, lot_ids) in enumerate(zip(tapes, lot_tapes), start=N_START):
                paid = sites[:count]
                if sorted(tape) != sorted(paid):
                    raise ValueError(f"A model used an uncharged spectrum in {path.name}, {name}.")
                np.testing.assert_array_equal(ids[tape], lot_ids)
                if name == "whole_pattern":
                    np.testing.assert_array_equal(tape, paid)
                else:
                    if np.any(np.asarray(tape) == paid):
                        raise ValueError(f"A paid-spectrum control has a fixed point in {path.name}, {name}.")
                    mean_distance[name].append(float(distance[paid, tape].mean()))
                spectral_positions += len(tape)
            curves[name].append(regret)
            paths[name].append(sites)
        first, second = [row["arms"][name]["model_spectrum_tapes"][0] for name in MAPS]
        map_overlap.append(float(np.mean(np.asarray(first) == second)))

    details = {
        "registration_sha256": registration_sha,
        "result_sha256": {p.name: digest(p) for p in expected_paths},
        "cohort_size": len(ids),
        "starts": len(starts),
        "paths": len(starts) * len(ARMS),
        "choice_count": len(starts) * len(ARMS) * (LIMIT - N_START),
        "observation_count": len(starts) * len(ARMS) * LIMIT,
        "paid_spectrum_positions_audited": spectral_positions,
        "maps_mean_donor_hellinger_by_step_median": {
            name: float(np.median(values)) for name, values in mean_distance.items()
        },
        "shared_start_maps_mean_donor_overlap": float(np.mean(map_overlap)),
        "shared_start_maps_identical": sum(v == 1 for v in map_overlap),
        "optimum_lot_ids": ids[y == optimum].tolist(),
        "optimum_log10_s_per_cm": float(optimum),
        "held_out_spectrum_transfer_diagnostics": diagnostics,
        "different_paths_vs_recipe": {
            name: int(np.any(np.asarray(paths[name]) != paths["recipe"], axis=1).sum()) for name in ARMS[1:]
        },
    }
    return {name: np.asarray(curve) for name, curve in curves.items()}, details


def gain_interval(paired, resamples, simultaneous):
    tail = 0.00625 if simultaneous else 0.025
    return np.quantile(paired[resamples].mean(axis=1), [tail, 1 - tail]).tolist()


def summarize(curves, details):
    resamples = np.random.default_rng(115115).integers(0, N_TRAJECTORIES, size=(20000, N_TRAJECTORIES))
    endpoints = {}
    for label, measure, end in (
        ("terminal_40", lambda a: a[:, LIMIT - 1], LIMIT),
        ("early_13_to_20", lambda a: a[:, 12:20].mean(axis=1), 20),
    ):
        errors = {name: measure(values) for name, values in curves.items()}
        intact = errors["whole_pattern"]
        gains = {
            "over_recipe": errors["recipe"] - intact,
            "over_average_maps": (errors[MAPS[0]] + errors[MAPS[1]]) / 2 - intact,
            "over_map1": errors[MAPS[0]] - intact,
            "over_map2": errors[MAPS[1]] - intact,
        }
        estimates = {
            name: {"mean": float(values.mean()), "paired_start_ci95": gain_interval(values, resamples, False)}
            for name, values in gains.items()
        }
        for name in ("over_recipe", "over_average_maps"):
            estimates[name]["simultaneous_ci95"] = gain_interval(gains[name], resamples, True)
        direct = estimates["over_recipe"]["simultaneous_ci95"]
        pairing = estimates["over_average_maps"]["simultaneous_ci95"]
        if direct[0] > MARGIN and pairing[0] > 0:
            decision = "supported"
        elif direct[1] < MARGIN or pairing[1] <= 0:
            decision = "excluded"
        else:
            decision = "unresolved"
        endpoints[label] = {
            "mean_regret": {name: float(values.mean()) for name, values in errors.items()},
            "optimum_hits": {name: int(np.sum(values[:, end - 1] <= 1e-12)) for name, values in curves.items()},
            "within_practical_margin_hits": {name: int(np.sum(values[:, end - 1] <= MARGIN)) for name, values in curves.items()},
            "gain": estimates,
            "joint_practical_criterion": decision,
        }
    return {**details, "units": "log10(S/cm)", "practical_margin": MARGIN, "endpoints": endpoints}


def plot(curves, output):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(8.2, 4.5), layout="constrained")
    measurement = np.arange(N_START, LIMIT + 1)
    styles = (
        ("Composition only", curves["recipe"], "#364b71", "-"),
        ("Whole-pattern XRD", curves["whole_pattern"], "#087e72", "-"),
        ("Locally shuffled XRD (two maps, mean)", (curves[MAPS[0]] + curves[MAPS[1]]) / 2, "#975127", "--"),
    )
    ax.axvspan(13, 20, color="#e7edf4", alpha=0.75, zorder=0)
    for label, data, color, style in styles:
        ax.plot(measurement, data.mean(axis=0)[N_START - 1:], color=color, linestyle=style, linewidth=2, label=label)
    ax.set(
        title="GPSS composition search at 400 °C",
        xlabel="Counted property measurements",
        ylabel="Mean confirmed regret [log₁₀(S/cm)]",
        xlim=(N_START, LIMIT),
        xticks=[12, 16, 20, 25, 30, 35, 40],
        ylim=(0, None),
    )
    ax.grid(axis="y", color="#d8dbe0", linewidth=0.6)
    ax.legend(frameon=False)
    fig.savefig(output, dpi=170)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("public", type=Path)
    parser.add_argument("sealed", type=Path)
    parser.add_argument("registration", type=Path)
    parser.add_argument("results", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    curves, details = audit(args.public, args.sealed, args.registration, args.results)
    summary = summarize(curves, details)
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    plot(curves, args.output / "campaign_regret.png")
    print(f"Verified {summary['paths']} trajectories and {summary['observation_count']} matched observations.")


if __name__ == "__main__":
    main()
