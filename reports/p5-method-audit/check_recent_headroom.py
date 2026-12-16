"""Verify measured endpoint headroom from saved E125–E127 paths."""

import hashlib
import json
import sys
from pathlib import Path

import numpy as np


CASES = ("crmno_a_700", "bacus_a_300")
REPLAYS = {
    125: ("p5-e125-frozen-pima", {"EI": ("composition_context", "pima")}),
    126: ("p5-e126-xrd-upper-tail", {"EI": ("composition_context", "xrd_tail")}),
    127: ("p5-e127-soft-xrd-covariance", {
        "EI": ("ei_recipe", "ei_xrd"), "Thompson": ("ts_recipe", "ts_xrd"),
    }),
}
PINNED = "7634b66b95bd2de55bd5a6d876b01e5eaead1354a97ed374a06ba4d00adc832d"


def checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_case(folder, case, bank):
    position = CASES.index(case)
    initial, y = (bank[f"{case}_{key}"] for key in ("starts", "y"))
    rows = []
    for part in range(4 * position, 4 * position + 4):
        path = folder / "collected" / "results" / f"part-{part}.json"
        assert path.with_suffix(".sha256").read_text().split()[0] == checksum(path)
        document = json.loads(path.read_text(encoding="utf-8"))
        assert (document["case"], document["part"]) == (case, part)
        rows.extend(document["trials"])
    assert len(rows) == len(initial) == 24
    result, ids = {}, {}
    for index, row in enumerate(rows):
        assert row["trial"] == index
        for arm, path in row["paths"].items():
            paid = np.asarray(path["sites"], dtype=int)
            assert len(paid) == len(np.unique(paid)) == 40
            np.testing.assert_array_equal(paid[:12], initial[index])
            np.testing.assert_array_equal(path["assayed"], y[paid])
            result.setdefault(arm, []).append(y.max() - np.maximum.accumulate(y[paid]))
            ids.setdefault(arm, []).append(paid)
    return {arm: np.asarray(values) for arm, values in result.items()}, ids


def measurement_summary(a):
    return float(a[:, 12:20].mean()), float(a[:, -1].mean()), int((a[:, -1] == 0).sum())


def main():
    root = Path(sys.argv[1])
    common = root / REPLAYS[125][0] / "inputs.npz"
    assert checksum(common) == PINNED
    print("experiment\tcase\tacquisition\trecipe_arm\txrd_arm\tearly_recipe_eV\tfinal_recipe_eV\t"
          "early_gain_eV\tfinal_gain_eV\trecipe_optimum_at_40_of_24\tfinal_margin_0.05_possible")
    baseline = {}
    with np.load(common, allow_pickle=False) as bank:
        for number, (directory, methods) in REPLAYS.items():
            folder = root / directory
            assert checksum(folder / "inputs.npz") == PINNED
            for case in CASES:
                scores, paths = load_case(folder, case, bank)
                for method, (recipe, xrd) in methods.items():
                    if method == "EI":
                        if case in baseline:
                            np.testing.assert_array_equal(paths[recipe], baseline[case])
                        baseline[case] = paths[recipe]
                    early, final, hits = measurement_summary(scores[recipe])
                    start_gain, stop_gain, _ = measurement_summary(scores[recipe] - scores[xrd])
                    print(f"{number}\t{case}\t{method}\t{recipe}\t{xrd}\t{early:.9f}\t{final:.9f}\t"
                          f"{start_gain:.9f}\t{stop_gain:.9f}\t{hits}\t{final >= .05}")


if __name__ == "__main__":
    main()
