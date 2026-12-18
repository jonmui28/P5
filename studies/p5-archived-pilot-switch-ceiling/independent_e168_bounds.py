"""Verify E168 hindsight witnesses and independently solve the activation LP's dual."""
import argparse
from fractions import Fraction
import json
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

from independent_e167_audit import ELIGIBLE, digest, load_run, require, read_json
from independent_e167_result import verify_collection


TIMES = ("early_13_20", "assay_40")
SCOPES = {
    "main": ("ablation",),
    "controlled_common": ("ablation", "nominal", "recipe_ei", "swapped"),
    "with_adequate_reassignment": ("ablation", "nominal", "recipe_ei", "swapped"),
}
TOLERANCE = 1e-8


def fractional_vote_limit(values, eligible, target, harm):
    """Dual uses control mixtures, companion penalties, and start-wise slacks."""
    chosen = values[eligible]
    n, k, _ = values.shape
    m = len(chosen)
    # Uniform nonactivation on any excluded start leaves the same denominator.
    a = np.concatenate((chosen[:, :, target]/n, chosen[:, :, 1-target]/n, -np.eye(m)), axis=1)
    cost = np.concatenate((np.zeros(k), np.full(k, harm), np.ones(m)))
    simplex = np.concatenate((np.ones(k), np.zeros(k+m)))
    dual = linprog(cost, A_ub=a if m else None, b_ub=np.zeros(m) if m else None,
                   A_eq=simplex[None,:], b_eq=[1], bounds=(0,None), method="highs-ds")
    require(dual.success and np.isfinite(dual.fun), "independent dual did not establish a bound")
    return float(dual.fun)


def endings(path):
    values=path["regret"]
    return [sum(Fraction(str(i)) for i in values[12:20])/8, Fraction(str(values[-1]))]


def controlled_matrix(trials, comparators):
    gains, eligible = [], []
    for trial in trials:
        arms=trial["arms"]
        measured=endings(arms["measured"])
        gains.append([[a-b for a,b in zip(endings(arms[reference]),measured,strict=True)] for reference in comparators])
        qualifies=0
        for row in trial["trace"]:
            moved,known=row["effective_swap"],row["known_labels"]
            qualifies+=int(moved>=4 and moved*5>=known and row["choices"]["swapped"]!=row["choices"]["measured"])
        eligible.append(qualifies>=5)
    return np.asarray(gains,dtype=float),np.asarray(eligible,dtype=bool)


def verify_scopes(observed, bank, margin, harm, criteria):
    trials=bank["trials"]
    n=len(trials)
    diagnostics=criteria["scope_classifier"]
    require(observed["starts"]==observed["rule_feasible_starts"]==observed["recorded_swap_starts"]==n,
            "E168 excluded a feasible recorded common-history pair")
    source_flags=[any(trace["known_labels"] > 0 for trace in trial["trace"]) for trial in trials]
    require(sum(source_flags)==observed["source_supported_starts"]==observed["jointly_usable_starts"],
            "incorrect paid readout availability counts")
    fallback=np.array([endings(tr["arms"]["recipe_ei"]) for tr in trials],dtype=float).mean(axis=0)
    require(np.allclose(fallback,[observed["shared_fallback_regret"][t] for t in TIMES],rtol=0,atol=1e-9),
            "common E168 fallback mean regret differs")
    require(set(observed["scopes"])==set(SCOPES),"E168 skipped an attribution sensitivity")
    for scope, references in SCOPES.items():
        current=observed["scopes"][scope]
        matrix, adequate=controlled_matrix(trials,references)
        allowed=adequate if scope=="with_adequate_reassignment" else np.ones(n,dtype=bool)
        require(current["comparators"]==list(references) and current["usable_starts"]==int(allowed.sum())
                and observed["adequately_perturbed_starts"]==int(adequate.sum()),
                "E168 controls or adequate pairing support differ")
        for endpoint,timing in enumerate(TIMES):
            result=current["bounds"][timing]
            oracle=fractional_vote_limit(matrix,allowed,endpoint,harm)
            compare=abs(oracle-result["lp_upper_bound"])
            require(compare<1e-7,"primal ceiling differs from independent control-mixture dual")
            criteria["maximum_primal_dual_discrepancy"]=max(compare,criteria["maximum_primal_dual_discrepancy"])
            funded=result["activated_ids"]
            require(len(set(funded))==len(funded) and
                    all(type(index) is int and 0<=index<n and allowed[index] for index in funded),
                    "integer hindsight plan uses duplicate, absent, or technically restricted starts")
            realized=matrix[funded].sum(axis=0)/n
            primary=realized[:,endpoint]
            companion=realized[:,1-endpoint]
            low=float(primary.min())
            require(low<=oracle+TOLERANCE and companion.min()>=-harm-TOLERANCE
                    and abs(low-result["binary_feasible_lower_bound"])<TOLERANCE
                    and np.allclose(primary,result["binary_target_gains"],rtol=0,atol=TOLERANCE)
                    and np.allclose(companion,result["binary_companion_gains"],rtol=0,atol=TOLERANCE),
                    "reported E168 lower-bound witness or companion-harm guard differs")
            if result["lp_upper_bound"]<margin-TOLERANCE:
                label="relaxed_bound_below_practical_margin"
            elif low>=margin-TOLERANCE:
                label="feasible_hindsight_pattern_reaches_practical_margin"
            else:
                label="bounds_leave_practical_opportunity_unresolved"
            require(result["classification"]==label,"E168 practical-margin label differs from its audited bounds")
            distribution=diagnostics.setdefault(scope,{}).setdefault(timing,{})
            distribution[label]=distribution.get(label,0)+1
            criteria["bounds_checked"]+=1
            criteria["integer_witnesses_checked"]+=1


def audit(stage, manifest):
    returned, job = verify_collection(stage,manifest,168)
    require(returned["included_historical_rounds"]==sorted(ELIGIBLE) and returned["pilot_count"]==12
            and returned["practical_gain"]==returned["companion_harm_margin"]==20,
            "E168 changed its exact ordered source inclusion or margins")
    baseline = returned["archives"]
    root=manifest.parent
    criteria={"bounds_checked":0,"integer_witnesses_checked":0,"maximum_primal_dual_discrepancy":0.,
              "scope_classifier":{}}
    examined=set()
    for row in read_json(manifest.read_bytes())["runs"]:
        number=row["experiment"]
        if number not in ELIGIBLE:
            continue
        config, raw, _, _=load_run(root,row,None,{})
        for name, bank in raw["banks"].items():
            identifier=f"{number}:{name}"
            examined.add(identifier)
            provenance=returned["source_artifacts"][identifier]
            starts = [trial["paid"] for trial in bank["trials"]]
            starts_sha=digest(json.dumps(starts,separators=(",",":")).encode())
            require(starts_sha==provenance["ordered_starts_sha256"]
                    and row["campaign_sha256"]==provenance["campaign_sha256"]
                    and row["registration_sha256"]==provenance["registration_sha256"]
                    and config["banks"][name]["family"]==provenance["source_family"],
                    "E168 common-history provenance differs")
            verify_scopes(baseline[identifier],bank,returned["practical_gain"],returned["companion_harm_margin"],criteria)
    require(examined==set(baseline)==set(returned["source_artifacts"]) and len(examined)==42
            and criteria["bounds_checked"]==252, "E168 did not include the complete primary E167 cohort")
    return {"experiment":168,"job_id":job["job_id"],"campaign_sha256":job["raw_result_sha256"],
            "manifest_sha256":digest(manifest.read_bytes()),"cells":len(examined),"checks":criteria}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage",type=Path)
    p.add_argument("manifest",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    a.output.write_text(json.dumps(audit(a.stage,a.manifest),indent=2,allow_nan=False)+"\n",encoding="utf-8")
