"""Check manipulation and scan semantics on disjoint calibration families."""

from itertools import product
import json
from pathlib import Path

import numpy as np

from generator import CALIBRATION_SEEDS, _read_codes, public_geometry, world


HERE = Path(__file__).resolve().parent
CELLS = tuple(product((0, 1), repeat=2))
FIELDS = (
    "objective_sd", "phase_positive_rate", "decoded_positive_rate", "readout_accuracy",
    "null_readout_accuracy", "latent_aligned_residual_correlation",
    "readout_aligned_residual_correlation", "latent_neighbor_residual_correlation",
    "readout_neighbor_residual_correlation", "latent_neighbor_phase_agreement",
    "readout_neighbor_phase_agreement",
)


def main():
    nominal = public_geometry()
    with np.load(HERE.parent / "p5-wreos-intake" / "public_nominal_recipes.npz", allow_pickle=False) as source:
        np.testing.assert_array_equal(nominal, source["x"])
    regimes = {cell: [] for cell in CELLS}
    for seed in CALIBRATION_SEEDS:
        target = None
        for cell in CELLS:
            include = seed == CALIBRATION_SEEDS[0] and cell == (1, 1)
            sample = world(seed, cell, include_spectra=include)
            np.testing.assert_array_equal(nominal, sample["x"])
            if target is None:
                target = sample["y"]
            else:
                np.testing.assert_array_equal(target, sample["y"])
            assert np.isfinite(sample["y"]).all()
            for key in ("signal", "phase", "null_signal", "null_phase"):
                assert sample[key].shape == (496,) and np.isin(sample[key], (0, 1)).all()
            if include:
                assert sample["spectra"].shape == sample["null_spectra"].shape == (496, 8282)
                np.testing.assert_array_equal(_read_codes(sample["spectra"], sample["theta"]), sample["signal"])
                np.testing.assert_array_equal(
                    _read_codes(sample["null_spectra"], sample["theta"]), sample["null_signal"]
                )
            regimes[cell].append(sample["world_manifest"])

    means = {}
    for cell, samples in regimes.items():
        means[cell] = {}
        for field in FIELDS:
            values = [sample[field] for sample in samples if sample[field] is not None]
            means[cell][field] = {"mean": float(np.mean(values)) if values else None, "n": len(values)}
    display = {"-".join(map(str, cell)): summary for cell, summary in means.items()}
    receipt = {
        "scope": "Disjoint generator calibration checks only. No BO or registered family outcomes.",
        "calibration_seeds": list(CALIBRATION_SEEDS),
        "common_nominal_geometry": "496 archived W/Re/Os nominal recipes only",
        "targets_shared_exactly_across_cells": True,
        "checks": ["raw scan replay of fixed decoder", "shape, binary-code, and finite-target checks"],
        "cell_order": ["relevance", "transport"],
        "means": display,
    }
    (HERE / "generator_smoke_receipt.json").write_text(
        json.dumps(receipt, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "cell_keys": list(display),
        "decoded_accuracy": [round(item["readout_accuracy"]["mean"], 3) for item in means.values()],
        "site_alignment": [round(item["readout_aligned_residual_correlation"]["mean"], 3) for item in means.values()],
        "neighbor_alignment": [round(item["readout_neighbor_residual_correlation"]["mean"], 3) for item in means.values()],
        "neighbor_agreement": [round(item["readout_neighbor_phase_agreement"]["mean"], 3) for item in means.values()],
    }, indent=2))


if __name__ == "__main__":
    main()
