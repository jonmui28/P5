"""Summarize matched factorial replays and the frozen 12-sample policy rule."""

import numpy as np


CELLS = ("s0_t0", "s0_t1", "s1_t0", "s1_t1")
ARMS = ("recipe", "structure", "structure_independent", "structure_local_map")
PRIMARY_WINDOW = "terminal_40"
EARLY_WINDOW = "early_13_to_20"
PRACTICAL_MARGIN = 0.05
BOOTSTRAP_SEED = 117115
BOOTSTRAP_DRAWS = 24000
MULTIPLE_TAIL = 0.05 / (2 * 8)


def bootstrap_indices(n, seed):
    return np.random.default_rng(seed).integers(0, n, size=(BOOTSTRAP_DRAWS, n))


def contrast(values, sample, simultaneous=False):
    tail = MULTIPLE_TAIL if simultaneous else 0.025
    estimate = {
        "mean": float(values.mean()),
        "interval": np.quantile(values[sample].mean(axis=1), [tail, 1 - tail]).tolist(),
    }
    return estimate


def summarize(curves, scores, eligible):
    """Axes are independent matched family, cell, arm, and counted observation."""
    family_count = curves.shape[0]
    if (curves.shape != (family_count, 4, 4, 40) or scores.shape != (family_count, 4)
            or eligible.shape != scores.shape):
        raise ValueError("Expected one 40-observation curve per registered arm/cell and one score per family/cell.")
    if family_count != 64 or not np.isfinite(curves).all() or not np.isfinite(scores).all():
        raise ValueError("Expected complete finite data from all 64 registered matched families.")
    sample = bootstrap_indices(family_count, BOOTSTRAP_SEED)
    out_of_design = slice(32, None)
    sample_rule = bootstrap_indices(family_count - 32, BOOTSTRAP_SEED + 1)
    positive_score = eligible & (scores > 0)
    result = {
        "units": "family target standard deviations",
        "direct_practical_margin": PRACTICAL_MARGIN,
        "independent_families": family_count,
        "held_out_rule_families": family_count - 32,
        "mean_confirmed_regret_curves": {
            cell: {arm: curves[:, i, j].mean(axis=0).tolist() for j, arm in enumerate(ARMS)}
            for i, cell in enumerate(CELLS)
        },
        "early_score_mean": {cell: float(scores[:, i].mean()) for i, cell in enumerate(CELLS)},
        "held_out_eligible_families_by_cell": {
            cell: int(eligible[out_of_design, i].sum()) for i, cell in enumerate(CELLS)
        },
        "endpoints": {},
    }
    for endpoint, horizon, values in (
        (PRIMARY_WINDOW, 40, curves[:, :, :, 39]),
        (EARLY_WINDOW, 20, curves[:, :, :, 12:20].mean(axis=-1)),
    ):
        recipe, structure, independent, local = (values[:, :, j] for j in range(4))
        direct = recipe - structure
        paired = independent - structure
        distance_control = local - structure
        confirmatory = {
            "high_high_direct": direct[:, 3],
            "high_high_pairing": paired[:, 3],
            "transfer_difference_at_high_relevance": paired[:, 3] - paired[:, 2],
            "relevance_difference_at_high_transfer": paired[:, 3] - paired[:, 1],
        }
        estimates = {name: contrast(v, sample, simultaneous=True) for name, v in confirmatory.items()}
        direct_ci = estimates["high_high_direct"]["interval"]
        paired_ci = estimates["high_high_pairing"]["interval"]
        if direct_ci[0] > PRACTICAL_MARGIN and paired_ci[0] > 0:
            decision = "supported"
        elif direct_ci[1] < PRACTICAL_MARGIN or paired_ci[1] <= 0:
            decision = "excluded"
        else:
            decision = "unresolved"
        joint_factors = decision == "supported" and all(
            estimates[k]["interval"][0] > 0 for k in (
                "transfer_difference_at_high_relevance", "relevance_difference_at_high_transfer"
            )
        )
        held_scores = positive_score[out_of_design]
        gated = np.where(held_scores, structure[out_of_design], recipe[out_of_design])
        gain_over_recipe = recipe[out_of_design] - gated
        gain_over_structure = structure[out_of_design] - gated
        result["endpoints"][endpoint] = {
            "cells": {
                cell: {
                    "mean_regret": {arm: float(values[:, i, j].mean()) for j, arm in enumerate(ARMS)},
                    "true_optimum_hits": {
                        arm: int((curves[:, i, j, horizon - 1] <= 1e-12).sum()) for j, arm in enumerate(ARMS)
                    },
                    "gains_pointwise": {
                        "over_recipe": contrast(direct[:, i], sample),
                        "over_independent": contrast(paired[:, i], sample),
                        "over_local_map": contrast(distance_control[:, i], sample),
                    },
                }
                for i, cell in enumerate(CELLS)
            },
            "registered_simultaneous": estimates,
            "high_high_practical_result": decision,
            "both_factors_supported": bool(joint_factors),
            "held_out_rule": {
                "structure_uses_by_cell": {cell: int(held_scores[:, i].sum()) for i, cell in enumerate(CELLS)},
                "equal_cell_gain_over_always_recipe": contrast(gain_over_recipe.mean(axis=1), sample_rule),
                "equal_cell_gain_over_always_structure": contrast(gain_over_structure.mean(axis=1), sample_rule),
                "selection_is_descriptive": True,
            },
        }
    return result


def plot(curves, output):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    figure, grid = plt.subplots(2, 2, figsize=(10.5, 6.8), sharex=True, sharey=True, layout="constrained")
    observation = np.arange(12, 41)
    styles = (
        ("Composition only", "#364b71", "-"),
        ("Acquired structure", "#087e72", "-"),
        ("Independent structure control", "#975127", "--"),
        ("Locally shuffled structure", "#766a88", ":"),
    )
    for i, (ax, title) in enumerate(zip(grid.flat, (
        "Low relevance · Low transfer", "Low relevance · High transfer",
        "High relevance · Low transfer", "High relevance · High transfer",
    ))):
        ax.axvspan(13, 20, color="#e7edf4", alpha=0.65, zorder=0)
        for j, (label, color, line) in enumerate(styles):
            ax.plot(observation, curves[:, i, j, 11:].mean(axis=0), color=color,
                    linestyle=line, linewidth=1.7, label=label)
        ax.set(title=title, xlim=(12, 40), ylim=(0, None), xticks=[12, 20, 30, 40])
        ax.grid(axis="y", color="#d8dbe0", linewidth=0.6)
    grid[0, 1].legend(frameon=False, fontsize=8)
    figure.supxlabel("Counted property measurements")
    figure.supylabel("Mean confirmed regret [target SD]")
    figure.savefig(output, dpi=170)
    plt.close(figure)
