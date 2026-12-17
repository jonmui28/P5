"""Compute the frozen paired-regret contrasts and the distinct pairing diagnostics."""
import argparse
import json
from pathlib import Path

import numpy as np

from campaign_runner import digest, groups, load_bank, read, require, validate_launch


def curves_and_activity(bank, cfg, y, labels, previous):
    require(bank["optimum"] == float(y.max()) and bank["rows"] == len(y)
            and len(bank["trials"]) == len(previous), "wrong verified evaluator")
    paths = {arm: [] for arm in cfg["arms"]}
    changed = {arm: 0 for arm in cfg["arms"] if arm != "measured"}
    paired, active_starts = 0, 0
    for trial, past in zip(bank["trials"], previous, strict=True):
        require(trial["paid"] == past["paid"] and set(trial["arms"]) == set(paths)
                and trial["arms"]["recipe_ei"] == past["arms"]["recipe_ei"], "pilot or baseline drift")
        for arm, path in trial["arms"].items():
            sites = path["sites"]
            require(len(sites) == len(set(sites)) == 40 and sites[:12] == trial["paid"]
                    and all(type(i) is int and 0 <= i < len(y) for i in sites), "invalid paid path")
            paid_y = y[sites]
            regret = y.max() - np.maximum.accumulate(paid_y)
            require(np.array_equal(path["assays"], paid_y) and np.array_equal(path["regret"], regret),
                    "incorrect confirmed reward or regret")
            paths[arm].append(regret)
        measured = trial["arms"]["measured"]["sites"]
        rows, qualifies = trial["trace"], 0
        require(len(rows) == 28, "missing paired same-history trace")
        for count, row in enumerate(rows, 12):
            paid = measured[:count]
            options = row["choices"]
            recorded = groups(labels[paid], bool(cfg.get("continuous_readout")))
            known = int(np.count_nonzero(recorded >= 0))
            kmax = min(np.count_nonzero(recorded == 0), np.count_nonzero(recorded == 1))
            quotient = max(min(2*k, known - 2*k) for k in range(kmax+1))
            require(row["assays_paid"] == count and row["known_labels"] == known and row["effective_swap"] == quotient
                    and set(options) == set(paths) and options["measured"] == measured[count]
                    and all(type(i) is int and 0 <= i < len(y) and i not in paid for i in options.values()),
                    "invalid same-history or quotient-matching record")
            if cfg.get("online_feedback"):
                feedback = row["feedback"]
                event = float(y[measured[count]] > y[paid].max())
                require(set(feedback) == set(paths) - {"recipe_ei"}, "missing same-history forecast")
                for entry in feedback.values():
                    a, b = entry["p_recipe"], entry["p_structure"]
                    require(0 <= a <= 1 and 0 <= b <= 1 and entry["outcome"] == event
                            and abs(entry["delta"] - ((a-event)**2 - (b-event)**2)) <= 1e-15,
                            "online feedback used an incorrect realized event")
            for arm in changed:
                changed[arm] += options[arm] != options["measured"]
            qualifies += quotient >= 4 and quotient >= .2 * known and options["swapped"] != options["measured"]
        paired += qualifies
        active_starts += qualifies >= 5
    return {arm: np.asarray(value) for arm, value in paths.items()}, {
        "opportunities": 28 * len(previous), "changed_vs_measured": changed,
        "active_swap_steps": paired, "active_swap_starts": active_starts,
        "specificity_control_adequate": active_starts >= int(np.ceil(.75 * len(previous))),
    }


def summarize(curves, cfg, rng, n_banks):
    values = {arm: {"early": c[:,12:20].mean(axis=1), "final": c[:,-1]} for arm, c in curves.items()}
    stats = cfg["inference"]
    n = len(values["recipe_ei"]["final"])
    indices = rng.integers(n, size=(stats["bootstrap_draws"], n))
    tail = stats["familywise_alpha"] / (4 * len(cfg["contrasts"]) * n_banks)
    gains = {}
    for arm, control in cfg["contrasts"]:
        gains[control] = {}
        for period in ("early", "final"):
            delta = values[control][period] - values[arm][period]
            gains[control][period] = {"mean": float(delta.mean()),
                                      "interval": np.quantile(delta[indices].mean(axis=1), [tail, 1-tail]).tolist(),
                                      "positive": int(np.count_nonzero(delta > 0)),
                                      "ties": int(np.count_nonzero(delta == 0))}
    regret = {arm: {"early": float(v["early"].mean()), "final": float(v["final"].mean()),
                    "final_exact": int(np.count_nonzero(v["final"] == 0)),
                    "final_over100": int(np.count_nonzero(v["final"] > 100))} for arm, v in values.items()}
    decisions = {}
    for endpoint, other in (("final", "early"), ("early", "final")):
        decisions[endpoint] = all(
            gains[control][endpoint]["mean"] >= stats["practical_gain_mev_atom"]
            and gains[control][endpoint]["interval"][0] > 0
            and gains[control][other]["interval"][0] >= -stats["harm_margin_mev_atom"]
            for control in cfg["primary"])
    return {"regret": regret, "gains": gains, "decisions": decisions}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("base", type=Path)
    args = p.parse_args()
    base = args.base
    cfg = read(base / "registration.json")
    parsed = read(base / "campaign.json")
    release = validate_launch(base, cfg)
    require(parsed["experiment"] == cfg["experiment"] and parsed["mode"] == "campaign"
            and parsed["bindings"] == release and set(parsed["banks"]) == set(cfg["banks"]),
            "wrong exact campaign or reviewed scope")
    rng = np.random.default_rng(cfg["inference"]["bootstrap_seed"])
    result = {"experiment": cfg["experiment"], "raw_sha256": digest(base / "campaign.json"), "banks": {}}
    for name, binding in cfg["banks"].items():
        _, y, labels, previous = load_bank(base, binding)
        curves, activity = curves_and_activity(parsed["banks"][name], cfg, y, labels, previous)
        result["banks"][name] = {**summarize(curves, cfg, rng, len(cfg["banks"])), "activity": activity}
    (base / "assessment.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(result, separators=(",", ":"), allow_nan=False))


if __name__ == "__main__":
    main()
