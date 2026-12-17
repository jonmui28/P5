"""Check the full geometry-only E144 tape and count potential initial support."""

import argparse
from collections import Counter
import json
from pathlib import Path

import numpy as np

from frozen_independent_audit import need, read, sha


CALLS = {-1: "unknown", 0: "bcc", 1: "fcc"}


def inspect(base):
    registration = base / "registration.json"
    settings = read(registration)
    review = base / "PLAN_REVIEW.md"
    receipt = base / "geometry_classification_receipt.json"
    raw = read(receipt)
    tape = base / "geometry_phase_labels.evaluator.npz"
    bindings = {"registration_sha256": sha(registration), "plan_review_sha256": sha(review),
                "geometry_tape_sha256": sha(tape)}
    need(all(raw[key] == value for key, value in bindings.items()) and raw["experiment"] == 144
         and raw["formation_energy_values_accessed"] is False and raw["archive_parent_order"] == ["bcc", "fcc"]
         and raw["source_sha256"] == settings["source_sha256"]
         and raw["nominal_inputs_sha256"] == settings["nominal_inputs_sha256"]
         and raw["phase_geometry_sha256"] == settings["phase_geometry_sha256"],
         "geometry-only stage does not bind the independent plan")
    with np.load(tape, allow_pickle=False) as data:
        need(set(data.files) == {"initial", "relaxed"}, "geometry tape exposes other outcome columns")
        initial, relaxed = data["initial"], data["relaxed"]
    need(initial.shape == relaxed.shape == (settings["n_rows"], 2)
         and np.isin(initial, [-1, 0, 1]).all() and np.isin(relaxed, [-1, 0, 1]).all(),
         "invalid local coordination labels or counts")
    joint = dict(Counter(f"{CALLS[one]} / {CALLS[two]}" for one, two in relaxed))
    agreement = {"bcc": int((initial[:, 0] == 0).sum()), "fcc": int((initial[:, 1] == 1).sum())}
    resolved = np.logical_or(np.all(relaxed == [0, 1], axis=1), np.all(relaxed == [1, 0], axis=1))
    need(raw["initial_agreement_counts"] == agreement and raw["relaxed_pair_geometry_counts_bcc_start_first"] == joint
         and raw["n_pairs_with_two_distinct_classified_geometries"] == int(resolved.sum()),
         "geometry-only receipt does not reproduce from the exact tape")
    panel = read(base / "geometry_preflight.json")
    need(panel["panels_sha256"] == settings["panels_sha256"], "wrong fixed panel")
    potential = {}
    for key, paths in panel["starts"].items():
        known = [int(resolved[path].sum()) for path in paths]
        # Four raw moves require two swaps, and at least eight labels after quotienting a global name flip.
        potential[key] = {"recognized_count_histogram": dict(sorted(Counter(known).items())),
                          "at_least_eight_resolved_recipes": sum(count >= 8 for count in known)}
    return {"experiment": 144, **bindings, "geometry_classification_receipt_sha256": sha(receipt),
            "source_records": int(initial.size), "initial_classified_as_nominal": agreement,
            "relaxed_pair_calls": joint, "distinct_pair_recipes": int(resolved.sum()),
            "potential_initial_support": potential, "formation_energy_values_accessed": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    args = parser.parse_args()
    report = inspect(args.base)
    (args.base / "independent_geometry_audit.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report))
