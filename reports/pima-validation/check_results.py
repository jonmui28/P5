"""Recompute the reported regret directly from the pinned public assays."""

import json
from math import isclose, log10
from pathlib import Path
from statistics import mean


HERE = Path(__file__).resolve().parent
ARMS = ("composition", "pca", "pima", "pima_rotated")


def main():
    results = json.loads((HERE / "results.json").read_text(encoding="utf-8"))
    index = json.loads((HERE / "gpss_dataset.json").read_text(encoding="utf-8"))
    y = {
        row["sample_index"]: log10(row["ionic_conductivity_room_temperature (S/cm)"])
        for row in index if row["synthesis_temperature"] == 400
    }
    optimum = max(y.values())
    starts = set()
    confirmation = {arm: {"early": [], "terminal": []} for arm in ARMS}
    for row in results["campaigns"]:
        match = tuple(row["start_ids"])
        assert len(match) == 12 and match not in starts
        starts.add(match)
        assert row["moved_fraction"] > 0 and row["pima_kernel_rms_shift"] > 0
        for arm in ARMS:
            path = row[arm]["path_ids"]
            assert len(set(path)) == len(path) == 40 and tuple(path[:12]) == match
            values = [y[site] for site in path]
            scores = {"early": mean(optimum - max(values[:n]) for n in range(13, 21)),
                      "terminal": optimum - max(values)}
            for endpoint, value in scores.items():
                assert isclose(row[arm][endpoint], value, abs_tol=1e-12)
                confirmation[arm][endpoint].append(value)
    assert len(starts) == 24
    for arm in ARMS:
        for endpoint in ("early", "terminal"):
            expected = mean(confirmation[arm][endpoint])
            assert isclose(results["summary"]["mean_regret"][arm][endpoint], expected, abs_tol=1e-12)

    rows = json.loads((HERE / "representation_results.json").read_text(encoding="utf-8"))
    all_test = []
    for split in range(5):
        fold = [row for row in rows if row["fold"] == split]
        assert len(fold) == 4
        test = fold[0]["test_ids"]
        all_test.extend(test)
        for row in fold:
            assert row["test_ids"] == test and set(test).isdisjoint(row["train_ids"])
        print(f"Fold {split + 1}, 12 pairs: " + ", ".join(
            f"{model} spinel MAE {mean(row[model]['phase_mae'][0] for row in fold[:3]):.4f}"
            for model in ("mean", "paired", "composition", "pca")
        ))
    assert len(set(all_test)) == len(all_test) == len(y)
    print("PASS: five disjoint held-out sets and independent regret reconstruction for 96 campaigns")


if __name__ == "__main__":
    main()
