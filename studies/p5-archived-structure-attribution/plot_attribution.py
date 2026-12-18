"""Show the benchmark's incremental structural gains against the ordinary EI gains."""

from collections import defaultdict
import json
from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


COLORS = {
    "aflow": ("AFLOW", "#245b93"),
    "li": ("Li and FCC alloys", "#b34c35"),
    "bare_morelock_musgrave": ("Selenium oxides", "#3a7c56"),
    "castelli_oxynitride": ("Castelli oxynitrides", "#835c9b"),
    "nykiel_strachan_max": ("MAX carbides", "#a86b10"),
}


def experiment_points(document, endpoint):
    values = defaultdict(list)
    for run in document["runs"]:
        if not run["structure_free_matched_ablation"]:
            continue
        for name, case in run["banks"].items():
            contrasts = case["contrasts"]
            values[case["source_family"]].append((
                run["experiment"], name, contrasts["measured_vs_ei"][endpoint]["mean"],
                contrasts["measured_vs_property"][endpoint]["mean"],
            ))
    return values


def main(source, target):
    result = json.loads(Path(source).read_bytes())
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 5.2), layout="constrained")
    for axis, endpoint, title in zip(axes, ("early", "final"), ("Assays 13–20", "Assay 40"), strict=True):
        axis.set_title(title, loc="left", fontweight="semibold", fontsize=13)
        points = experiment_points(result, endpoint)
        for family, (label, color) in COLORS.items():
            group = points[family]
            axis.scatter([p[2] for p in group], [p[3] for p in group], label=label,
                         s=38, color=color, edgecolor="white", linewidth=.65, alpha=.9, zorder=3)
        xmin, xmax = axis.get_xlim()
        ymin, ymax = axis.get_ylim()
        axis.axhline(0, color="#576473", linewidth=.9, zorder=1)
        axis.axvline(0, color="#576473", linewidth=.9, zorder=1)
        axis.axhline(20, color="#929ca7", linewidth=.8, linestyle="--", zorder=1)
        identity_lo, identity_hi = max(xmin, ymin), min(xmax, ymax)
        axis.plot([identity_lo, identity_hi], [identity_lo, identity_hi], color="#b4bcc4", linestyle=":", zorder=1)
        axis.set(xlabel="Gain over standard composition EI", xlim=(xmin, xmax), ylim=(ymin, ymax))
        axis.grid(linewidth=.4, alpha=.25)
        axis.spines[["top", "right"]].set_visible(False)
        if endpoint == "final":
            for n, name, x, y in points["aflow"]:
                if (n, name) in {(162, "aflow"), (164, "aflow_full_holdout")}:
                    axis.annotate(f"E{n}", (x, y), xytext=(-3, 8), textcoords="offset points",
                                  ha="right", fontsize=9, color="#245b93")
    axes[0].set_ylabel("Gain over matched property-only policy")
    fig.suptitle("Adding structure and changing the optimizer can give different gains",
                 fontsize=15, fontweight="semibold")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncol=5, frameon=False, fontsize=9)
    fig.savefig(target, dpi=190, facecolor="white")


if __name__ == "__main__":
    main(*sys.argv[1:])
