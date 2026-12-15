"""Audit and summarize the independent W–Re–Os phase-label replay."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np


ARMS = ("recipe", "phase", "phase_map1", "phase_map2")
MAPS = ARMS[2:]
START_SIZE = 12
STARTS = 12
LIMIT = 40


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def checked_sources(public, sealed, specification):
    for name, path in (("public", public), ("evaluator", sealed)):
        if digest(path) != specification["source_sha256"][name]:
            raise ValueError(f"Checksum failure for {name}.")
    with np.load(public, allow_pickle=False) as data:
        x, ids = data["x"], data["ids"]
    with np.load(sealed, allow_pickle=False) as data:
        np.testing.assert_array_equal(ids, data["ids"])
        y, phase = data["y"], data["phase"]
    if len(ids) != 496 or len(set(ids)) != 496 or not np.isfinite(y).all():
        raise ValueError("Qualified W–Re–Os rows differ from the registered eligible archive.")
    deltas = np.abs(x[:, None] - x).sum(axis=-1)
    return ids, y, phase, np.isclose(deltas, 0.06, rtol=0, atol=1e-10)


def check_tape(paid, donor, label, neighbors):
    donor = np.asarray(donor)
    if sorted(paid) != sorted(donor):
        raise ValueError("Observed phases came from outside the paid history.")
    position = {row: i for i, row in enumerate(paid)}
    permutation = np.array([position[d] for d in donor])
    np.testing.assert_array_equal(permutation[permutation], np.arange(len(paid)))
    moved = donor != paid
    if not neighbors[paid[moved], donor[moved]].all():
        raise ValueError("One or more mapped labels crossed the registered composition radius.")
    return moved, label[donor] != label[paid]


def quality_passes(moved, changed, paid):
    np.testing.assert_array_less(changed, moved + 1)
    return bool(np.median(changed) >= 4 and np.median(changed / paid) >= 0.15)


def audit(public, sealed, registration, result_dir):
    specification = json.loads(registration.read_text(encoding="utf-8"))
    reg_hash = digest(registration)
    ids, y, label, neighbors = checked_sources(public, sealed, specification)
    result_paths = [result_dir / f"start-{i}.json" for i in range(STARTS)]
    if set(result_paths) != set(result_dir.glob("start-*.json")):
        raise ValueError("Collection does not contain all and only the registered result shards.")
    curves = {name: [] for name in ARMS}
    paths = {name: [] for name in ARMS}
    gate = []
    same_history = {name: [] for name in MAPS}
    adaptive_history = {name: [] for name in MAPS}
    same_history_overlap = []
    spectral_positions = 0
    optimum = y.max()
    for index, file in enumerate(result_paths):
        shard = json.loads(file.read_text(encoding="utf-8"))
        if shard["registration_sha256"] != reg_hash or len(shard["starts"]) != 1:
            raise ValueError(f"Registration mismatch in {file.name}.")
        start = specification["starts"][index]
        row = shard["starts"][0]
        if row["index"] != index or row["seed"] != start["seed"] or set(row["arms"]) != set(ARMS):
            raise ValueError(f"Unexpected start or arm list in {file.name}.")

        for name in ARMS:
            arm = row["arms"][name]
            sites = np.asarray(arm["sites"])
            if (len(sites) != LIMIT or len(set(sites)) != LIMIT or sites[:START_SIZE].tolist() != start["sites"]
                    or np.any(sites < 0) or np.any(sites >= len(ids))):
                raise ValueError(f"Invalid counted sites in {file.name}, {name}.")
            np.testing.assert_array_equal(ids[sites], arm["site_ids"])
            regret = optimum - np.maximum.accumulate(y[sites])
            np.testing.assert_allclose(regret, arm["confirmed_regret"], atol=1e-10, rtol=0)
            selected_ei = np.asarray(arm["selected_ei"])
            if len(selected_ei) != LIMIT - START_SIZE or not np.isfinite(selected_ei).all() or np.any(selected_ei < 0):
                raise ValueError(f"Invalid acquisition score tape in {file.name}, {name}.")
            tapes = arm["model_phase_tapes"]
            lot_tapes = arm["model_phase_lot_tapes"]
            receipt_count = 0 if name == "recipe" else LIMIT - START_SIZE
            if len(tapes) != receipt_count or len(lot_tapes) != receipt_count:
                raise ValueError(f"Unexpected number of phase receipts in {file.name}, {name}.")
            cover = []
            for count, (donor, donor_ids) in enumerate(zip(tapes, lot_tapes), start=START_SIZE):
                paid = sites[:count]
                moved, changed = check_tape(paid, donor, label, neighbors)
                np.testing.assert_array_equal(ids[donor], donor_ids)
                if name == "phase" and moved.any():
                    raise ValueError("Intact phase labels were misassigned.")
                if name in MAPS:
                    recorded = arm["realized_map_quality"]["prefixes"][count - START_SIZE]
                    if (recorded["paid"], recorded["moved"], recorded["phase_changed"]) != (
                        count, int(moved.sum()), int(changed.sum())
                    ):
                        raise ValueError("Mapped-path control quality does not match the recorded donors.")
                    cover.append(recorded)
                spectral_positions += count
            if name in MAPS:
                adaptive_history[name].append(cover)
            curves[name].append(regret)
            paths[name].append(sites)

        map_gates = []
        intact = np.asarray(row["arms"]["phase"]["sites"])
        for name in MAPS:
            quality = row["same_intact_history_map_quality"][name]
            prefixes = quality["prefixes"]
            paid = np.arange(START_SIZE, LIMIT)
            np.testing.assert_array_equal([r["paid"] for r in prefixes], paid)
            moved = np.array([r["moved"] for r in prefixes])
            changed = np.array([r["phase_changed"] for r in prefixes])
            for count, prefix in zip(paid, prefixes):
                exchanged, affected = check_tape(intact[:count], prefix["donor_sites"], label, neighbors)
                if (prefix["moved"], prefix["phase_changed"]) != (int(exchanged.sum()), int(affected.sum())):
                    raise ValueError("Same-history control quality does not match the recorded donors.")
            passed = quality_passes(moved, changed, paid)
            if passed != quality["passes_start_relevance_convention"]:
                raise ValueError(f"Map adequacy disagrees with registered thresholds in {file.name}.")
            map_gates.append(passed)
            same_history[name].append(prefixes)
        gate.append(all(map_gates))
        overlaps = row["same_intact_history_map_overlap"]
        np.testing.assert_array_equal([r["paid"] for r in overlaps], np.arange(START_SIZE, LIMIT))
        for record, first, second in zip(overlaps, *(same_history[name][-1] for name in MAPS)):
            a, b = np.asarray(first["donor_sites"]), np.asarray(second["donor_sites"])
            if (record["donors_differ"], record["mapped_phase_codes_differ"]) != (
                int(np.count_nonzero(a != b)), int(np.count_nonzero(label[a] != label[b]))
            ):
                raise ValueError("Same-history map overlap does not match the recorded donors and phases.")
        same_history_overlap.extend(overlaps)

    coverage = {}
    for source, histories in (("same_intact_history", same_history), ("each_maps_adaptive_history", adaptive_history)):
        coverage[source] = {}
        for name, samples in histories.items():
            records = [prefix for sample in samples for prefix in sample]
            counts = {}
            for n in (12, 20, 30, 39):
                rows = [rec for rec in records if rec["paid"] == n]
                paired = sum(rec["moved"] for rec in rows)
                changed = sum(rec["phase_changed"] for rec in rows)
                counts[n] = {
                    "mean_matched_fraction": paired / (n * STARTS),
                    "mean_changed_per_paid": changed / (n * STARTS),
                    "changed_per_matched": changed / paired if paired else None,
                    "mean_distinct_changed_class_pairs": float(np.mean([r["distinct_phase_transitions"] for r in rows])),
                }
            coverage[source][name] = counts

    details = {
        "registration_sha256": reg_hash,
        "result_sha256": {path.name: digest(path) for path in result_paths},
        "candidate_count": len(ids),
        "starts": STARTS,
        "trajectories": STARTS * len(ARMS),
        "observations": STARTS * len(ARMS) * LIMIT,
        "adaptive_choices": STARTS * len(ARMS) * (LIMIT - START_SIZE),
        "paid_phase_positions_audited": spectral_positions,
        "control_adequacy_starts": int(sum(gate)),
        "control_adequacy_met": sum(gate) >= 9,
        "control_coverage": coverage,
        "same_history_map_disagreement": {
            "matched_prefixes_checked": len(same_history_overlap),
            "prefixes_with_different_donors": sum(r["donors_differ"] > 0 for r in same_history_overlap),
            "prefixes_with_different_mapped_phases": sum(r["mapped_phase_codes_differ"] > 0 for r in same_history_overlap),
        },
        "optimum_ids": ids[y == optimum].tolist(),
        "optimum_hv": float(optimum),
        "different_paths_vs_recipe": {
            name: int(np.any(np.asarray(paths[name]) != paths["recipe"], axis=1).sum()) for name in ARMS[1:]
        },
    }
    return {k: np.asarray(v) for k, v in curves.items()}, details


def summarize(curves, details):
    resamples = np.random.default_rng(116115).integers(0, STARTS, size=(20000, STARTS))
    endpoints = {}
    for key, count, measure in (
        ("terminal_40", LIMIT, lambda a: a[:, LIMIT - 1]),
        ("early_13_to_20", 20, lambda a: a[:, 12:20].mean(axis=1)),
    ):
        errors = {k: measure(v) for k, v in curves.items()}
        intact = errors["phase"]
        gains = {
            "over_recipe": errors["recipe"] - intact,
            "over_average_maps": (errors[MAPS[0]] + errors[MAPS[1]]) / 2 - intact,
            "over_map1": errors[MAPS[0]] - intact,
            "over_map2": errors[MAPS[1]] - intact,
        }
        estimates = {}
        for name, values in gains.items():
            draws = values[resamples].mean(axis=1)
            estimates[name] = {
                "mean": float(values.mean()),
                "paired_start_ci95": np.quantile(draws, [0.025, 0.975]).tolist(),
            }
            if name in ("over_recipe", "over_average_maps"):
                estimates[name]["simultaneous_ci95"] = np.quantile(draws, [0.00625, 0.99375]).tolist()
        endpoints[key] = {
            "mean_regret": {k: float(v.mean()) for k, v in errors.items()},
            "exact_optimum_hits": {k: int(np.sum(v[:, count - 1] <= 1e-10)) for k, v in curves.items()},
            "gain": estimates,
            "positive_phase_pairing_supported": bool(details["control_adequacy_met"] and all(
                estimates[k]["simultaneous_ci95"][0] > 0 for k in ("over_recipe", "over_average_maps")
            )),
        }
    return {**details, "units": "HV", "endpoints": endpoints}


def plot(curves, output):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(8.2, 4.5), layout="constrained")
    measurement = np.arange(START_SIZE, LIMIT + 1)
    styles = (
        ("Composition only", curves["recipe"], "#364b71", "-"),
        ("Acquired phase labels", curves["phase"], "#087e72", "-"),
        ("Locally swapped phase labels (two maps, mean)", (curves[MAPS[0]] + curves[MAPS[1]]) / 2, "#975127", "--"),
    )
    ax.axvspan(13, 20, color="#e7edf4", alpha=0.75, zorder=0)
    for label, data, color, style in styles:
        ax.plot(measurement, data.mean(axis=0)[START_SIZE - 1:], color=color, linestyle=style, linewidth=2, label=label)
    ax.set(
        title="W–Re–Os composition search for room-temperature hardness",
        xlabel="Counted hardness measurements",
        ylabel="Mean confirmed regret [HV]",
        xlim=(START_SIZE, LIMIT),
        xticks=[12, 16, 20, 25, 30, 35, 40],
        ylim=(0, None),
    )
    ax.grid(axis="y", color="#d8dbe0", linewidth=0.6)
    ax.legend(frameon=False)
    fig.savefig(output, dpi=170)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("public", "sealed", "registration", "results", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    curves, details = audit(args.public, args.sealed, args.registration, args.results)
    summary = summarize(curves, details)
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    plot(curves, args.output / "campaign_regret.png")
    print(f"Verified {summary['trajectories']} trajectories and {summary['observations']} counted observations.")


if __name__ == "__main__":
    main()
