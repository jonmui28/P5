"""Verify hindsight bounds against explicit enumeration of invented campaign branches."""

from itertools import product
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np

import benchmark_attribution as prior
from benchmark_ceiling import ENDPOINTS, active_bounds, assess


def branch(early, final, offset, pilot=12):
    return {"sites": [*range(pilot), *range(offset, offset + 40 - pilot)],
            "regret": [100.] * pilot + [early] * (20 - pilot) + [final] * 20}


def row(identifier, first, second, swapped_gain, **flags):
    active = {"measured": branch(50, 20, 200), "recipe_ei": branch(50 + first, 20, 300),
              "ablation": branch(50 + second, 20, 400), "swapped": branch(50 + swapped_gain, 20, 500)}
    return {"id": identifier, "rule_feasible": True, "source_supported": True, "swap_adequate": True,
            "fallback": branch(60, 26, 100), "active": active} | flags


def evaluate(rows, **settings):
    spec = {"pilot_count": 12, "comparators": ["recipe_ei", "ablation"], "practical_gain": .75,
            "archives": {"fixture": rows}} | settings
    return assess(spec)["archives"]["fixture"]


def exact_binary(gain, allowed, target, harm):
    values = []
    for flags in product((False, True), repeat=len(allowed)):
        activated = np.asarray(flags)
        if np.any(activated & ~allowed):
            continue
        means = gain[activated].sum(axis=0) / len(allowed)
        if means[:, 1 - target].min() >= -harm:
            values.append(means[:, target].min())
    return max(values)


def simulated_trace(active):
    n = 0 if active else 1
    paid = list(range(n * 50, n * 50 + 12))
    recipe_values = {"recipe_ei": (70, 24), "measured": (40 + 5 * n, 20), "ablation": (55 + 5 * n, 20),
                     "nominal": (60, 20), "swapped": (60 - 18 * n, 20)}
    arms = {}
    for i, name in enumerate(prior.ARMS):
        path = branch(*recipe_values[name], 100 * (i + 1) + 50 * n)
        path["sites"][:12] = paid
        path["assays"] = [1000. - regret for regret in path["regret"]]
        arms[name] = path
    trace = []
    for count in range(12, 40):
        chosen = arms["measured"]["sites"][count]
        decisions = dict.fromkeys(prior.ARMS, chosen)
        if active:
            decisions["swapped"] = arms["swapped"]["sites"][count]
        trace.append({"assays_paid": count, "choices": decisions, "known_labels": 12 if active else 0,
                      "effective_swap": 4 if active else 0})
    return {"paid": paid, "arms": arms, "trace": trace}


def check_manifest_cli():
    script = Path(__file__).with_name("benchmark_ceiling.py").resolve()
    trials = [simulated_trace(True), simulated_trace(False)]
    runs = []
    with TemporaryDirectory() as scratch:
        root = Path(scratch)
        for number in prior.SCOPE:
            method, ablation, limitation = prior.CONTROLS[number]
            entry = {"experiment": number}
            if limitation is None:
                scope = {"rows": 1000, "starts": 2, "family": "aflow", "nominal_sha256": "private-fixture",
                         "evaluation_sha256": "private-fixture"}
                registration = {"experiment": number, "counts": prior.COUNTS, "arms": prior.ARMS, "method": method,
                                "ablation_method": ablation, "runner_sha256": "fixture-runner",
                                "strategy_sha256": "fixture-strategy", "banks": {"aflow": scope},
                                "inference": {"practical_gain_mev_atom": 20, "harm_margin_mev_atom": 20}}
                reg_bytes = json.dumps(registration).encode()
                campaign = {"experiment": number, "mode": "campaign",
                            "bindings": {"registration_sha256": prior.digest(reg_bytes), "worker_sha256": "fixture-runner",
                                         "strategy_sha256": "fixture-strategy"},
                            "banks": {"aflow": {"rows": 1000, "optimum": 1000., "trials": trials}}}
                for kind, data in (("registration", reg_bytes), ("campaign", json.dumps(campaign).encode())):
                    filename = f"{number}_{kind}.json"
                    (root / filename).write_bytes(data)
                    entry[kind] = filename
                    entry[f"{kind}_sha256"] = prior.digest(data)
                entry["archive_sha256"] = "fixture-archive"
            runs.append(entry)
        manifest = root / "benchmark_inputs.json"
        output = root / "campaign.json"
        manifest.write_text(json.dumps({"schema_version": 1, "runs": runs, "excluded": {"156": "synthetic fixture"}}),
                            encoding="utf-8")
        subprocess.run([sys.executable, "-B", str(script), str(manifest), str(output)], check=True)
        result = json.loads(output.read_bytes())
    assert result["experiment"] == 168 and set(result["excluded"]) == {"147", "148", "149", "150", "156"}
    assert len(result["included_historical_rounds"]) == len(result["archives"]) == 15
    snapshot = result["archives"]["151:aflow"]
    assert snapshot["source_supported_starts"] == 1 and snapshot["rule_feasible_starts"] == 2
    assert snapshot["inadequate_swap_on_usable_ids"] == [1]
    assert not snapshot["passes_e167_bank_activity_rule"]
    assert snapshot["shared_fallback_regret"] == dict(zip(ENDPOINTS, [70., 24.], strict=True))
    primary = snapshot["scopes"]["main"]
    assert primary["comparators"] == ["ablation"] and primary["usable_starts"] == 2
    np.testing.assert_allclose(primary["bounds"][ENDPOINTS[0]]["binary_feasible_lower_bound"], 15.)
    controlled_scope = snapshot["scopes"]["controlled_common"]
    assert controlled_scope["comparators"] == ["ablation", "nominal", "recipe_ei", "swapped"]
    controlled = controlled_scope["bounds"][ENDPOINTS[0]]
    np.testing.assert_allclose(controlled["binary_feasible_lower_bound"], 8.5)
    np.testing.assert_allclose(controlled["lp_upper_bound"], 115 / 12)
    assert controlled["pairing_specificity"] == "unresolved_control_activity"
    restricted = snapshot["scopes"]["with_adequate_reassignment"]
    assert restricted["usable_starts"] == 1
    np.testing.assert_allclose(restricted["bounds"][ENDPOINTS[0]]["binary_feasible_lower_bound"], 7.5)


def main():
    cases = [row("a", 10, -10, 2), row("b", -4, 8, 3, swap_adequate=False),
             row("fallback-only", 60, 70, 80, rule_feasible=False, active={})]
    snapshot = evaluate(cases)
    main = snapshot["scopes"]["main"]["bounds"][ENDPOINTS[0]]
    secondary = snapshot["scopes"]["with_adequate_reassignment"]["bounds"][ENDPOINTS[0]]
    np.testing.assert_allclose(main["lp_upper_bound"], 2 / 3)
    assert main["binary_feasible_lower_bound"] == 0. and main["lp_fractional_activations"] == 1
    assert main["classification"] == "relaxed_bound_below_practical_margin"
    assert secondary["lp_upper_bound"] == 0.
    assert snapshot["rule_feasible_starts"] == 2 and snapshot["source_supported_starts"] == 3
    assert snapshot["inadequate_swap_on_usable_ids"] == ["b"]
    assert snapshot["shared_fallback_regret"] == dict(zip(ENDPOINTS, [60., 26.], strict=True))

    main_without_fallback = evaluate(cases[:2])["scopes"]["main"]["bounds"][ENDPOINTS[0]]
    np.testing.assert_allclose(main_without_fallback["lp_upper_bound"], 1.)
    assert main_without_fallback["classification"] == "bounds_leave_practical_opportunity_unresolved"
    disagreement = np.array([[[30., -40.]]])
    with_harm = active_bounds(disagreement, np.array([True]), [0], 0, 20., 1.)
    np.testing.assert_allclose(with_harm["lp_upper_bound"], 15.)
    assert with_harm["binary_feasible_lower_bound"] == 0.

    rng = np.random.default_rng(168)
    gain = rng.integers(-40, 40, size=(6, 3, 2)).astype(float)
    allowed = np.array([True, False, True, True, True, True])
    for target in range(2):
        result = active_bounds(gain, allowed, list(range(6)), target, 5., 2.)
        np.testing.assert_allclose(result["binary_feasible_lower_bound"], exact_binary(gain, allowed, target, 5.))
        assert result["lp_upper_bound"] >= result["binary_feasible_lower_bound"]
        assert 1 not in result["activated_ids"]
    assert assess({"pilot_count": 20, "comparators": ["recipe_ei"], "archives": {"late": [{
        "id": 1, "rule_feasible": True, "source_supported": True, "swap_adequate": False,
        "fallback": branch(75, 50, 300, 20),
        "active": {"measured": branch(60, 30, 200, 20), "recipe_ei": branch(80, 40, 400, 20)},
    }]}})["archives"]["late"]["scopes"]["main"]["bounds"][ENDPOINTS[0]]["lp_upper_bound"] == 0.

    binding_recipe = row("recipe-better", -10, 30, 30)
    binding_recipe["active"]["nominal"] = branch(80, 20, 600)
    dominated = evaluate([binding_recipe], comparators=["ablation"], controlled_comparators=["nominal", "recipe_ei"])
    assert dominated["scopes"]["main"]["bounds"][ENDPOINTS[0]]["binary_feasible_lower_bound"] == 30.
    assert dominated["scopes"]["controlled_common"]["bounds"][ENDPOINTS[0]]["lp_upper_bound"] == 0.

    broken = row("misaligned", 10, 20, 30)
    broken["active"]["ablation"]["sites"][3] = 999
    try:
        evaluate([broken])
    except ValueError as error:
        assert "paid history" in str(error)
    else:
        raise AssertionError("mismatched common pilot should fail")
    check_manifest_cli()
    print("Matched prefixes, native endpoints, LP relaxation, binary enumeration, and fallback accounting verified.")


if __name__ == "__main__":
    main()
