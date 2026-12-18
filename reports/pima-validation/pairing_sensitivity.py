"""Post-run sensitivity of the holdout diagnostics to training XRD reassignment."""

import json

import numpy as np
import torch

from validate import HERE, inspect_encoder, load_inputs, load_worker, metrics


def main():
    torch.set_num_threads(1)
    encoder, worker, _ = load_worker()
    x, spectra, _, ids, _, phases, _ = load_inputs()
    positions = {int(site): i for i, site in enumerate(ids)}
    rows = json.loads((HERE / "representation_results.json").read_text(encoding="utf-8"))
    result = []
    for row in rows:
        if row["draw"] == 3:
            continue
        train = np.array([positions[site] for site in row["train_ids"]])
        test = np.array([positions[site] for site in row["test_ids"]])
        rotated = spectra.copy()
        rotated[train], donor, moved = worker.shuffle(x[train], np.zeros(len(train), dtype=int), spectra[train])
        assert not np.any(donor == np.arange(len(train)))
        paired, student, pair_recon, comp_recon = inspect_encoder(encoder, x, rotated, train, row["seed"], test)
        n = len(train)
        phase_train, phase_test = phases[train], phases[test]
        result.append({
            "seed": row["seed"], "moved_fraction": moved,
            "paired": metrics(paired[:n], paired[n:], phase_train, phase_test, pair_recon, spectra[test]),
            "composition": metrics(student[train], student[test], phase_train, phase_test, comp_recon, spectra[test]),
            "intact_paired": row["paired"], "intact_composition": row["composition"],
        })
    (HERE / "pairing_sensitivity_results.json").write_text(json.dumps(result, indent=2, allow_nan=False), encoding="utf-8")
    for name in ("intact_paired", "paired", "intact_composition", "composition"):
        print(name, {metric: np.mean([row[name][metric] for row in result], axis=0).tolist()
                     for metric in ("spectral_rmse", "phase_mae")})


if __name__ == "__main__":
    main()
