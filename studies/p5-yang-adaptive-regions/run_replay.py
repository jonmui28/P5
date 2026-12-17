"""Run E133's headroom and adaptive campaign with the frozen E132 policy."""

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np


BASELINES = ("recipe", "property_regions")
STRUCTURE = "structure_regions"
ROTATED = "rotated_structure_regions"
FROZEN_SETTINGS = (
    "counts", "seed", "screen_starts", "campaign_starts", "starts", "qualification",
    "prior_experiment", "ionic_radius_angstrom", "arms", "graph",
)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, separators=(",", ":"), allow_nan=False) + "\n", encoding="utf-8")


def check_source_registration(path, settings):
    if digest(path) != settings["source_registration_sha256"]:
        raise ValueError("the copied E132 registration differs from the registered source")
    historical = read_json(path)
    if any(settings[key] != historical[key] for key in FROZEN_SETTINGS):
        raise ValueError("E133 changed a frozen E132 policy setting")


def load_policy(path, expected_hash):
    if digest(path) != expected_hash:
        raise ValueError("the E132 policy file differs from the registered frozen worker")
    module_spec = importlib.util.spec_from_file_location("e132_frozen_policy", path)
    policy = importlib.util.module_from_spec(module_spec)
    module_spec.loader.exec_module(policy)
    if policy.ARMS != (*BASELINES, STRUCTURE, ROTATED):
        raise ValueError("the frozen worker has an unexpected policy roster")
    return policy


def archive_inputs(path, mode):
    """Only the authorized campaign stage loads any recorded deformation."""
    with np.load(path, allow_pickle=False) as bank:
        x, y = bank["x"], bank["y"]
        dc = bank["observed_dc"] if mode == "campaign" else None
    return x, y, dc


def baseline_early(trials, optimum, settings):
    low, high = settings["counts"]["early"]
    total = settings["counts"]["total"]
    by_arm = {name: [] for name in BASELINES}
    for trial in trials:
        if set(trial["arms"]) != set(BASELINES):
            raise ValueError("the headroom receipt must contain both non-structure baselines")
        for name in BASELINES:
            path = trial["arms"][name]
            sites, values = path["sites"], np.asarray(path["assays_pp"], dtype=float)
            if (len(sites) != total or len(set(sites)) != total or values.shape != (total,)
                    or not np.isfinite(values).all() or values.max() > optimum
                    or sites[:len(trial["paid"])] != trial["paid"]):
                raise ValueError("invalid paid baseline trajectory")
            regret = optimum - np.maximum.accumulate(values)
            if not np.array_equal(path["regret_pp"], regret):
                raise ValueError("baseline regret does not agree with its confirmed assays")
            by_arm[name].append(float(np.mean(regret[low - 1:high])))
    return {name: float(np.mean(regrets)) for name, regrets in by_arm.items()}


def run_headroom(policy, x, y, settings):
    if y.shape != (len(x),) or not np.isfinite(y).all():
        raise ValueError("expected a complete finite SLME roster")
    geometry = policy.Geometry(x, settings["ionic_radius_angstrom"], settings["graph"])
    starts, _, exclusions = policy.start_panels(geometry.raw_distance, settings)
    total = settings["counts"]["total"]
    optimum = float(y.max())
    trials = []
    for start in starts:
        arms = {name: policy.replay(geometry, start, y, None, name, total) for name in BASELINES}
        trials.append({"paid": start, "arms": arms})
    return {"experiment": settings["experiment"], "mode": "headroom", "development_rows": len(x),
            "optimum_pp": optimum, "excluded_start_counts": exclusions, "trials": trials,
            "baseline_early_regret_pp": baseline_early(trials, optimum, settings)}


def verify_headroom(base, binding, settings):
    headroom_path, gate_path = base / "headroom.json", base / "headroom_gate.json"
    headroom, gate = read_json(headroom_path), read_json(gate_path)
    raw_hash = digest(headroom_path)
    if (headroom.get("mode") != "headroom" or gate.get("continues") is not True
            or gate.get("headroom_sha256") != raw_hash
            or any(item.get(key) != value for item in (headroom, gate) for key, value in binding.items())):
        raise ValueError("campaign requires a reviewed qualifying receipt for this exact headroom replay")

    if len(headroom["trials"]) != settings["screen_starts"]:
        raise ValueError("headroom replay count does not match registration")
    verified = baseline_early(headroom["trials"], headroom["optimum_pp"], settings)
    for name, mean in verified.items():
        if (not np.isclose(mean, headroom["baseline_early_regret_pp"][name], atol=1e-12, rtol=0)
                or not np.isclose(mean, gate["baseline_early_regret_pp"][name], atol=1e-12, rtol=0)
                or mean < settings["headroom_margin_pp"]):
            raise ValueError("both headroom baselines must meet the registered early regret margin")
    return {"headroom_sha256": raw_hash, "headroom_gate_sha256": digest(gate_path)}


def rotation_diagnostics(policy, geometry, path, dc, start_count):
    """Compare control scores on the intact path without altering campaign choices."""
    sites = np.asarray(path["sites"], dtype=int)
    assays = np.asarray(path["assays_pp"], dtype=float)
    diagnostics = []
    for count in range(start_count, len(sites)):
        paid = sites[:count]
        hidden, scores, maps = policy.model_scores(
            geometry, paid, assays[:count], dc[paid], (STRUCTURE, ROTATED), acquisition=True,
        )
        intact_site = int(hidden[np.argmax(scores[STRUCTURE])])
        rotated_site = int(hidden[np.argmax(scores[ROTATED])])
        if intact_site != sites[count]:
            raise RuntimeError("same-history integrity check did not recover the intact campaign choice")
        intact_prob, intact_labels = maps[STRUCTURE]
        rotated_prob, rotated_labels = maps[ROTATED]
        diagnostics.append({"count": count, "paid": paid.tolist(), "intact_site": intact_site,
                            "rotated_site": rotated_site, "choice_changed": intact_site != rotated_site,
                            "label_moved_fraction": float(np.mean(intact_labels != rotated_labels)),
                            "mean_probability_shift": float(np.mean(np.abs(intact_prob - rotated_prob)))})
    return diagnostics


def run_campaign(policy, x, y, dc, settings):
    result = policy.run(x, y, dc, settings, "campaign")
    geometry = policy.Geometry(x, settings["ionic_radius_angstrom"], settings["graph"])
    for trial in result["trials"]:
        trial["rotation"] = rotation_diagnostics(policy, geometry, trial["arms"][STRUCTURE], dc,
                                                  settings["counts"]["start"])
    return result


def fabricated_preflight(policy):
    settings = {"experiment": 133, "counts": {"start": 5, "early": [6, 7], "total": 9}, "starts": 3,
                "screen_starts": 3, "campaign_starts": 3, "seed": 2132,
                "qualification": {"seed": 2130, "starts": 1, "distinct_starts": 1},
                "prior_experiment": {"seed": 2131, "starts": 2}, "headroom_margin_pp": 0.0,
                "graph": {"neighbors": 8, "discount": 0.85, "neutral_mass": 0.05, "region_variance": 0.25},
                "ionic_radius_angstrom": {"Ca": 1.00, "Sr": 1.18, "Ba": 1.35, "Ge": 0.73,
                                         "Sn": 1.15, "Pb": 1.19, "Cl": 1.81, "Br": 1.96, "I": 2.20}}
    rng = np.random.default_rng(450)
    n = 20
    a = np.repeat([[0, 0, 1, 0, 0]], n, axis=0)
    x = np.column_stack((a, rng.dirichlet(np.ones(6), size=n), rng.dirichlet(np.ones(3), size=n)))
    y = rng.uniform(0, 100, size=n)
    dc = rng.uniform(0, 0.05, size=(n, 5))

    with TemporaryDirectory() as staging:
        folder = Path(staging)
        source = folder / "without_structure.npz"
        np.savez(source, x=x, y=y)
        hx, hy, hd = archive_inputs(source, "headroom")
        assert hd is None
        headroom = run_headroom(policy, hx, hy, settings)
        binding = {"experiment": 133, "registration_sha256": "abc", "dataset_sha256": digest(source),
                   "worker_sha256": "def"}
        headroom.update(binding)
        raw_path = folder / "headroom.json"
        gate_path = folder / "headroom_gate.json"
        write_json(raw_path, headroom)
        gate = {**binding, "headroom_sha256": digest(raw_path), "continues": True,
                "baseline_early_regret_pp": headroom["baseline_early_regret_pp"]}
        write_json(gate_path, gate)
        assert verify_headroom(folder, binding, settings)["headroom_gate_sha256"] == digest(gate_path)

        invalid_cases = (({**gate, "continues": False}, settings),
                         ({**gate, "headroom_sha256": "wrong"}, settings),
                         (gate, {**settings, "headroom_margin_pp": 101}))
        for invalid, spec in invalid_cases:
            write_json(gate_path, invalid)
            try:
                verify_headroom(folder, binding, spec)
            except ValueError:
                continue
            raise AssertionError("invalid headroom receipt allowed the campaign")

    original = policy.run(x, y, dc, settings, "campaign")
    campaign = run_campaign(policy, x, y, dc, settings)
    assert len(campaign["trials"]) == settings["campaign_starts"]
    heads = {tuple(sorted(trial["paid"])) for trial in headroom["trials"]}
    for initial, audited in zip(original["trials"], campaign["trials"]):
        assert audited["paid"] == initial["paid"] and audited["arms"] == initial["arms"]
        assert tuple(sorted(audited["paid"])) not in heads
        for entry in audited["rotation"]:
            assert entry["intact_site"] not in entry["paid"] and entry["rotated_site"] not in entry["paid"]

    return {"experiment": settings["experiment"], "fabricated_only": True,
            "frozen_policy_preflight": policy.preflight(), "headroom_without_deformation_file_key": True,
            "frozen_campaign_trajectory_parity": True, "qualifying_receipt_required": True,
            "disjoint_headroom_and_campaign_starts": True, "paid_only_rotation_diagnostics": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("mode", choices=("preflight", "headroom", "campaign"))
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    registration = args.base / "registration.json"
    settings = read_json(registration)
    check_source_registration(args.base / "e132_registration.json", settings)
    frozen_worker = args.base / "worker.py"
    policy = load_policy(frozen_worker, settings["frozen_worker_sha256"])
    if args.mode == "preflight":
        result = fabricated_preflight(policy)
    else:
        archive = args.base / "development.npz"
        binding = {"experiment": settings["experiment"], "registration_sha256": digest(registration),
                   "dataset_sha256": digest(archive), "worker_sha256": digest(frozen_worker)}
        if binding["dataset_sha256"] != settings["dataset_sha256"]:
            raise ValueError("development archive differs from the preregistered dataset")
        headroom = verify_headroom(args.base, binding, settings) if args.mode == "campaign" else {}
        x, y, dc = archive_inputs(archive, args.mode)
        if args.mode == "headroom":
            result = run_headroom(policy, x, y, settings)
        else:
            result = run_campaign(policy, x, y, dc, settings)
        result.update(binding)
        result.update(headroom)
    write_json(args.output, result)


if __name__ == "__main__":
    main()
