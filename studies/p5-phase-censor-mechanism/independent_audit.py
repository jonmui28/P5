"""Independent E145 equality-only and upper-censored trajectory audit."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from frozen_independent_audit import Public, check, decide, laplace, max_policy, need, rank, read, recipe_fit, sha


ARMS = ("recipe_ei", "nominal_phase", "masked_censored", "masked_equality", "measured_censored", "measured_equality")
PAIR_NAMES = (("masked_censored", "masked_equality"), ("measured_censored", "measured_equality"))
HISTORICAL = {"recipe_ei": "recipe_ei", "nominal_phase": "nominal_phase",
              "masked_censored": "masked_vec", "measured_censored": "measured_phase"}
ENDS = ("early", "final")
COMPARISONS = (*PAIR_NAMES, *((arm, control) for arm in ARMS[2:] for control in ARMS[:2]))


def exact_posterior(covariance, cross, y, assigned):
    """Closed-form independent Gaussian update on assigned winners only."""
    if not assigned.any():
        return np.zeros(cross.shape[1]), np.ones(cross.shape[1])
    system = covariance[np.ix_(assigned, assigned)] + 0.1 * np.eye(int(assigned.sum()))
    connection = cross[assigned]
    mean = connection.T @ np.linalg.solve(system, y[assigned])
    sd2 = 1 - np.sum(connection * np.linalg.solve(system, connection), axis=0)
    return mean, np.sqrt(np.maximum(sd2, 1e-12))


def select(model, paid, paid_y, labels, plan, censor):
    order = np.argsort(paid)
    reward = paid_y[order]
    reward = (reward - reward.mean()) / max(reward.std(), 1e-9)
    query = np.setdiff1d(np.arange(len(model.x)), paid)
    kernels = tuple(model.kernels(paid[order], query))
    _, recipe_ei, weights = recipe_fit(kernels, reward)
    label = labels[order]
    valid = label >= 0
    if not valid.any():
        return int(query[rank(query, recipe_ei)[0]]), recipe_ei
    branch_fit = laplace if censor else exact_posterior
    improvements = []
    for base, crosses in kernels:
        k, cross = base[np.ix_(valid, valid)], crosses[valid]
        a, b = [branch_fit(k, cross, reward[valid], label[valid] == code) for code in (0,1)]
        _, ei = max_policy(a, b, reward.max())
        improvements.append(ei)
    num_known = int(valid.sum())
    blend = num_known / (num_known + plan["phase"]["blend_count"])
    ensemble = (1-blend)*recipe_ei + blend*(weights @ improvements)
    return int(query[rank(query, ensemble)[0]]), ensemble


def data_for(folder, entries):
    paths = {}
    for key, item in entries.items():
        chosen = folder / item["file"]
        need(chosen.resolve().parent == folder.resolve() and sha(chosen) == item["sha256"],
             f"unsealed E145 archive member {key}")
        paths[key] = chosen
    fields = ("x", "composition", "vec")
    with np.load(paths["nominal"], allow_pickle=False) as public, np.load(paths["evaluation"], allow_pickle=False) as private:
        need(set(private.files) == {*fields, "y", "structure"}
             and all(np.array_equal(public[key], private[key]) for key in fields),
             "unexpected side information or nominal feature mismatch")
        public_geometry = Public(*(public[key] for key in fields))
        y, labels = private["y"], private["structure"]
    return public_geometry, y, labels, read(paths["settings"]), read(paths["campaign"]), read(paths["gate"])


def verify_parent_bank(name, bank, configured, folder):
    model, y, label, settings, parent, gate = bank
    info = configured["parent_eligibility"][name]
    eligibility = folder / f"{name}_parent_receipt.json"
    need(sha(eligibility) == info["parent_receipt_sha256"], "candidate bank not in signed source provenance")
    receipt = read(eligibility)
    need(receipt["files"] == configured["banks"][name] and receipt["qualifying_endpoints"] == info["qualifying_endpoints"],
         "bank artifact list or eligibility changed")
    qualified = [k for k in ENDS if all(value[k] >= receipt["headroom_margin_mev_atom"]
                 for value in gate["baseline_regret"].values())]
    need(gate["continues"] is True and qualified == gate["qualifying_endpoints"] == info["qualifying_endpoints"],
         "source parent no longer has a qualifying paired baseline")
    starts = model.starts(settings)
    digest = hashlib.sha256(json.dumps(starts, separators=(",", ":")).encode()).hexdigest()
    need(digest == settings["panels_sha256"] == receipt["parent_panels_sha256"], "independent paid schedule mismatch")
    reserved = starts[settings["starts"]:]
    need(reserved == [trial["paid"] for trial in parent["trials"]] and len(y) == settings["nominal_recipe_count"]
         and np.isfinite(y).all() and np.isin(label, [-1,0,1]).all(), "invalid exact parent population")
    return reserved


def verify_paths(model, reward, labels, plan, published, actual, starts):
    first, total = plan["counts"]["start"], plan["counts"]["total"]
    arm_curves = {arm: [] for arm in ARMS}
    changed = {arm: 0 for arm, _ in PAIR_NAMES}
    need(actual["rows"] == len(reward) and actual["optimum"] == reward.max()
         and actual["matched_published_paths"] == 4 * len(starts)
         and [row["paid"] for row in actual["trials"]] == starts,
         "bank result did not restore parent size, optimum or reserved panel")
    public_label = model.vector >= np.median(model.vector)
    for i, (trial, historical) in enumerate(zip(actual["trials"], published["trials"]), 1):
        need(set(trial["arms"]) == set(ARMS) and set(trial["same_history"]) == set(changed), "wrong E145 arm set")
        for arm, inherited in HISTORICAL.items():
            need(trial["arms"][arm] == historical["arms"][inherited], f"loss of historical parity {arm}/{i}")
        for arm in ARMS:
            path = trial["arms"][arm]
            choice = np.array(path["sites"])
            need(len(choice) == len(set(choice)) == total and choice[:first].tolist() == trial["paid"]
                 and choice.min() >= 0 and choice.max() < len(reward), "invalid counted paid path")
            values = reward[choice]
            regret = reward.max() - np.maximum.accumulate(values)
            need(np.array_equal(path["regret"], regret) and np.array_equal(path["assays"], values),
                 "incorrect confirmed regret or reward")
            arm_curves[arm].append(regret)
            if arm in changed:
                need([row["count"] for row in trial["same_history"][arm]] == list(range(first,total)),
                     "wrong same-prefix opportunities")
            for count in range(first,total):
                tape = choice[:count]
                paid_y = values[:count]
                if arm in ARMS[:2]:
                    candidate, _ = decide(model, tape, paid_y, None, arm, plan)
                else:
                    phase = labels[tape]
                    if arm.startswith("masked"):
                        phase = np.where(phase >= 0, public_label[tape], -1)
                    candidate, _ = select(model, tape, paid_y, phase, plan, arm.endswith("_censored"))
                    if arm in changed:
                        comparator, _ = select(model, tape, paid_y, phase, plan, False)
                        observed = trial["same_history"][arm][count-first]
                        check({"count": count, "recognized": int(sum(phase >= 0)),
                               "censored_site": candidate, "equality_site": comparator}, observed,
                              f"same-prefix {arm}/{i}/{count+1}")
                        changed[arm] += candidate != comparator
                need(candidate == choice[count], f"different independent {arm}/{i} choice at assay {count+1}: "
                                                f"{candidate} != {choice[count]}")
    return {arm: np.asarray(curve) for arm, curve in arm_curves.items()}, changed


def inference(curves, plan, config, order):
    lo, hi = plan["counts"]["early"]
    data = {arm: {"early": paths[:,lo-1:hi].mean(axis=1), "final": paths[:, -1]} for arm, paths in curves.items()}
    prior = config["inference"]
    n = len(next(iter(curves.values())))
    draws = np.random.default_rng(prior["bootstrap_seed"] + order).integers(n, size=(prior["bootstrap_draws"],n))
    tail = prior["familywise_alpha"] / (2*config["paired_contrast_endpoint_count"])
    result = {}
    for a,b in COMPARISONS:
        result[f"{a}_vs_{b}"] = {}
        for label in ENDS:
            gain = data[b][label] - data[a][label]
            result[f"{a}_vs_{b}"][label] = {"mean": float(gain.mean()),
                "interval": np.quantile(gain[draws].mean(axis=1), [tail,1-tail]).tolist()}
    report = {arm: {**{k: float(v.mean()) for k,v in values.items()}, "exact": int(sum(values["final"] == 0)),
                    "over100": int(sum(values["final"] > 100))} for arm, values in data.items()}
    return report, result


def fabricated():
    from worker import attribution, frozen, propose, run

    rng = np.random.default_rng(145)
    fractions = rng.dirichlet([4, 3, 2], size=56)
    x = np.pad(fractions, ((0,0),(0,1)))
    x[28:, 2], x[28:, 3] = 0, x[28:,2].copy()
    valence = x @ np.array([3, 4, 5, 6])
    prod = frozen.Geometry(x, x, valence, np.arange(112).reshape(56,2))
    model = Public(x, x, valence)
    y = rng.normal(size=len(x))
    phases = rng.choice([-1,0,1], size=len(x))
    plan = {"seed": 145, "starts":2, "phase":{"blend_count":6}, "counts":{"start":12,"early":[13,15],"total":16}}
    reserved = model.starts(plan)[2:]
    source = {"trials": [{"paid": row, "arms": {arm: attribution.replay(
        arm, prod, row, y, phases if arm in {"masked_vec","measured_phase"} else None,plan)
        for arm in HISTORICAL.values()}} for row in reserved]}
    actual = run(prod,y,phases,plan,source)
    verify_paths(model,y,phases,plan,source,actual,reserved)
    k = np.array([[1.,.3],[.3,1.]])
    y2 = np.array([.8,-.4])
    for assigned in (np.array([False,False]),np.array([True,False]),np.array([True,True])):
        test = exact_posterior(k,k,y2,assigned)
        expected = (np.zeros(len(y2)),np.ones(len(y2))) if not assigned.any() else frozen.censored_fit(
            k[np.ix_(assigned,assigned)],k[assigned],y2[assigned],np.ones(int(assigned.sum()),dtype=bool))
        np.testing.assert_allclose(test,expected,atol=1e-10,rtol=0)
    paid = np.asarray(reserved[0])
    only_phase = np.zeros(len(paid), dtype=int)
    for use_censor in (False, True):
        first, curve = select(model, paid, y[paid], only_phase, plan, use_censor)
        second, converse = select(model, paid, y[paid], 1-only_phase, plan, use_censor)
        worker_first, worker_curve = propose(prod, paid, y[paid], only_phase, plan["phase"]["blend_count"],
                                             censored=use_censor)
        need(first == second == worker_first, "absent alternate class changed with label-name inversion")
        np.testing.assert_allclose(curve, converse, atol=1e-12, rtol=0)
        np.testing.assert_allclose(curve, worker_curve, atol=2e-9, rtol=0)
    print("Fabricated audit verified twelve paths, same-history proposals, exact equality, and absent-class symmetry")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("base", type=Path)
    cli.add_argument("mode", choices=("fabricated","campaign"))
    args = cli.parse_args()
    if args.mode == "fabricated":
        fabricated()
        return
    folder = args.base
    conf_path = folder / "registration.json"
    conf = read(conf_path)
    raw_path = folder / "campaign.json"
    raw = read(raw_path)
    official = read(folder / "assessment.json")
    need(sha(folder / "frozen_independent_audit.py") == "66d5795d94c009d5bf4c86350bcd209dd0f3770f5264da5eb8bc20c556e0b777",
         "independent likelihood routines differ from sealed previous implementation")
    links = {"experiment":145,"registration_sha256":sha(conf_path),"worker_sha256":sha(folder/"worker.py"),
             "plan_review_sha256":sha(folder/"PLAN_REVIEW.md")}
    need(all(raw[key] == value == official[key] for key,value in links.items()) and official["raw_campaign_sha256"] == sha(raw_path)
         and links == read(folder / "launch_receipt.json") and list(raw["banks"]) == list(conf["banks"]),
         "exact scheduler artifact differs from reviewed E145 bank or seal")
    need(conf["paired_contrast_endpoint_count"] == len(COMPARISONS)*len(ENDS)*len(conf["banks"]), "multiplicity denominator differs")
    results = {**links, "raw_campaign_sha256": sha(raw_path), "banks": {}}
    for index, (name, entries) in enumerate(conf["banks"].items()):
        bank = data_for(folder, entries)
        model,y,labels,p,parent,_ = bank
        starts = verify_parent_bank(name,bank,conf,folder)
        curves,activation = verify_paths(model,y,labels,p,parent,raw["banks"][name],starts)
        means,gains = inference(curves,p,conf,index)
        checked = {"rows":len(y),"starts":p["starts"],"regret":means,"gains":gains,"changed_same_history_choices":activation,
                   "opportunities":p["starts"]*(p["counts"]["total"]-p["counts"]["start"])}
        check(checked,official["banks"][name],"independent complete regression outcome")
        results["banks"][name] = {**checked,"matched_parent_paths":4*len(starts),"new_fully_reconstructed_paths":2*len(starts),
                                  "reconstructed_same_history_proposals":2*checked["opportunities"]}
    destination = folder / "independent_campaign_audit.json"
    destination.write_text(json.dumps(results,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    print(destination.name)


if __name__ == "__main__":
    main()
