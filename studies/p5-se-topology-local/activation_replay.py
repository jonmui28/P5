"""Audit paid structural activation under E135's separately registered replay."""

import argparse
from pathlib import Path

import numpy as np

import analyze as audit
import worker


MODE = "descriptive_activation_replay"


def verify_addendum(base):
    addendum_file = base / "activation_registration.json"
    addendum = audit.read(addendum_file)
    parent = base / "registration.json"
    settings = audit.read(parent)
    headroom = base / "headroom.json"
    gate_file = base / "headroom_gate.json"
    input_receipt = base / "input_receipt.json"
    dataset = base / "development.npz"
    fingerprints = {
        "parent_registration_sha256": audit.digest(parent),
        "parent_headroom_sha256": audit.digest(headroom),
        "parent_headroom_gate_sha256": audit.digest(gate_file),
        "input_receipt_sha256": audit.digest(input_receipt),
        "dataset_sha256": audit.digest(dataset),
        "frozen_worker_sha256": audit.digest(base / "worker.py"),
        "analyzer_sha256": audit.digest(base / "analyze.py"),
        "nominal_metadata_sha256": settings["nominal_metadata_sha256"],
        "support_receipt_sha256": settings["support_receipt_sha256"],
        "geometry_schedule_sha256": settings["geometry_schedule_sha256"],
        "source_sha256": settings["source_sha256"],
    }
    audit.require(settings["experiment"] == addendum["experiment"] == 135 and addendum["mode"] == MODE,
                  "unexpected activation addendum scope")
    audit.require(all(addendum.get(key) == value for key, value in fingerprints.items()),
                  "activation addendum does not match the original frozen experiment and archive")
    binding = {"experiment": 135, "dataset_sha256": fingerprints["dataset_sha256"],
               "registration_sha256": fingerprints["parent_registration_sha256"],
               "worker_sha256": fingerprints["frozen_worker_sha256"]}
    audit.check_source_receipt(base, settings, audit.read(input_receipt), binding)
    gate = audit.read(gate_file)
    audit.require(gate.get("continues") is False and gate.get("qualifying_endpoints") == [],
                  "exploratory activation replay is specific to the original failed headroom gate")
    return settings, binding, fingerprints, gate, audit.digest(addendum_file)


def replay_activation(base):
    settings, binding, fingerprints, gate, addendum_hash = verify_addendum(base)
    dataset = base / "development.npz"
    with np.load(dataset, allow_pickle=False) as bank:
        x = bank["x"]
        geometry = worker.Geometry(x)
        initial, reserve = audit.checked_start_panels(geometry, settings)
        y = bank["y"]
    audit.require(y.shape == (settings["nominal_recipe_count"],) and np.isfinite(y).all(),
                  "incomplete target roster")
    original = audit.read(base / "headroom.json")
    curves = audit.audit_paths(original, "headroom", initial, worker.ARMS[:2], settings, binding, geometry, y, None)
    reconstructed = {**binding, "headroom_sha256": fingerprints["parent_headroom_sha256"],
                     **audit.assess_headroom(original, curves, settings)}
    audit.require(gate == reconstructed and not reconstructed["continues"],
                  "the original failed headroom decision could not be independently reproduced")

    with np.load(dataset, allow_pickle=False) as bank:
        structure = bank["structure"]
    audit.require(structure.shape == y.shape and np.isin(structure, (0, 1)).all(),
                  "invalid paired archived topology labels")
    frozen = worker.run(x, y, structure, settings, "campaign")
    frozen.update(binding)
    curves = audit.audit_paths(frozen, "campaign", reserve, worker.ARMS, settings, binding, geometry, y, structure)
    endpoints = audit.get_endpoints(curves, settings)
    rotation = audit.pairing_summary(frozen["trials"], settings)
    del rotation["adequate"]

    context = {"experiment": 135, "mode": MODE, "interpretation": "Exploratory finite-bank activation audit.",
               "original_confirmatory_status": "Closed by the original baseline headroom rule.",
               "activation_registration_sha256": addendum_hash, **fingerprints}
    summary = {
        **context,
        "original_headroom_regret": gate["baseline_regret"],
        "reserved_starts": len(reserve), "replay_trajectories": len(reserve) * len(worker.ARMS),
        "activation": audit.activation_summary(frozen["trials"], structure, settings),
        "rotation": rotation,
        "descriptive_endpoint_regret": audit.means(endpoints),
        "descriptive_paired_regret_gains": audit.as_paired_gains(endpoints, settings),
        "outcome_scope": {"source_doi": settings["source_doi"], "cohort": settings["source_scope"],
                          "target": settings["target"], "structure": settings["structure_scope"]},
    }
    raw_file = base / "activation_campaign.json"
    audit.write(raw_file, {**context, "frozen_replay": frozen})
    summary["activation_campaign_sha256"] = audit.digest(raw_file)
    audit.write(base / "activation_summary.json", summary)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    args = parser.parse_args()
    summary = replay_activation(args.base)
    active = summary["activation"]["all"]["intact_active_slots"]
    print(f"Audited {summary['replay_trajectories']} descriptive trajectories and {active} active local slots.")


if __name__ == "__main__":
    main()
