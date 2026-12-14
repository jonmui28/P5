"""Plot the counted-start results from the sealed diagnostic summary."""

import json
from pathlib import Path
import sys

import matplotlib.pyplot as plt


def main():
    base = Path(sys.argv[1])
    data = json.loads((base / "transfer_summary.json").read_text(encoding="utf-8"))
    e114 = data["e114_profiles"]["means"]
    author = data["author_refinement_sensitivity"]["means"]
    entries = [
        ("Recipe-only baseline", e114["recipe_mae"], "#355b7d"),
        ("E114 templates · recipe forecast", e114["transfer_mae"], "#a65336"),
        ("E114 templates · own XRD", e114["own_scan_mae"], "#a65336"),
        ("Author refinement · recipe forecast", author["transfer_mae"], "#00796b"),
        ("Author refinement · own XRD", author["own_scan_mae"], "#00796b"),
    ]
    fig, ax = plt.subplots(figsize=(9.2, 3.4), layout="constrained")
    ax.axvline(e114["recipe_mae"], color="#8b98a6", linestyle=":", linewidth=1.2)
    for pos, (_, value, color) in enumerate(entries):
        ax.scatter(value, pos, color=color, s=48, zorder=3)
        ax.text(value + 0.004, pos, f"{value:.3f}", va="center", fontsize=9, color="#233446")
    ax.set_yticks(range(len(entries)), labels=[x[0] for x in entries], fontsize=9)
    ax.invert_yaxis()
    ax.set(xlim=(0.885, 1.105), xlabel="Mean absolute conductivity prediction error, log₁₀(S/cm)",
           title="Counted GPSS starting samples · held-out recipe neighborhoods")
    ax.grid(axis="x", color="#d9e0e7")
    ax.set_axisbelow(True)
    fig.savefig(base / "counted_start_audit.png", dpi=180)


if __name__ == "__main__":
    main()
