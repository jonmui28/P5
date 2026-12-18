"""Verify archived-witness concentration and deletion sensitivity against the raw paths."""
import argparse
from collections import Counter
import json
from math import isclose
from pathlib import Path

import numpy as np

from independent_archive_ceiling import CONTROLS, WINDOWS, read_scopes, solve_dual, verify_integer_witness
from independent_e167_audit import digest, read_json, require
from independent_e167_result import verify_collection


PARENT_SHA = "5317c40a46999f3217c0a73a843946751d635874e37cf51064631ed97a904f0a"


def near(x,y):
    return isclose(x,y,rel_tol=0,abs_tol=1e-7)


def practical_class(lower,upper,margin):
    if upper < margin-1e-8:
        return "relaxed_bound_below_practical_margin"
    if lower >= margin-1e-8:
        return "feasible_binary_pattern_reaches_practical_margin"
    return "bounds_leave_practical_opportunity_unresolved"


def verify_bound(value, gain, labels, endpoint, harm, margin):
    selected=[labels.index(i) for i in value["activated_ids"]]
    feasible=np.ones(len(gain),dtype=bool)
    lower, target, guard=verify_integer_witness(gain,CONTROLS,endpoint,feasible,selected,harm)
    upper=solve_dual(gain,feasible,CONTROLS,endpoint,harm)
    require(near(lower,value["binary_feasible_lower_bound"]) and near(upper,value["lp_upper_bound"])
            and lower<=upper+1e-8,"binary witness or relaxed dual bound differs")
    for key, actual in (("binary_target_gains",target),("binary_companion_gains",guard)):
        written=value[key]
        if isinstance(written,dict):
            written=[written[name] for name in CONTROLS]
        require(np.allclose(actual,written,atol=1e-8,rtol=0),"recorded binary gain vector differs")
    require(value["classification"]==practical_class(lower,upper,margin),"incorrect practical-gain label")
    return lower,upper,selected


def verify_concentration(result, effects):
    require(set(result)==set(CONTROLS),"concentration skips a controlled contrast")
    for i, arm in enumerate(CONTROLS):
        values=effects[:,i]
        sorted_positive=sorted((v for v in values if v>0),reverse=True)
        fields=result[arm]
        require(fields["positive_starts"]==len(sorted_positive)
                and fields["negative_starts"]==sum(v<0 for v in values)
                and near(fields["net_gain_mev_atom_sum"],sum(values)),
                "concentration uses the wrong signed gain mass")
        mass=sum(sorted_positive)
        for k, key in ((1,"top_one_share_of_positive_gain"),(3,"top_three_share_of_positive_gain")):
            require(near(fields[key],sum(sorted_positive[:k])/mass) if mass else fields[key] is None,
                    "reported positive-share concentration differs")
        key="effective_positive_starts"
        require(near(fields[key],mass**2/sum(v*v for v in sorted_positive)) if mass else fields[key] is None,
                "effective positive starts differ from archived gain shares")


def deletion_check(scope, current, lower, upper, selected, endpoint, harm, margin):
    labels=list(range(len(scope.gains)))
    n=len(labels)
    require(len(current["omissions"])==n and current["remaining_denominator"]==n-1,
            "wrong E169 leave-one-start-out denominator")
    outcome=Counter()
    for drop, row in enumerate(current["omissions"]):
        keep=[i for i in labels if i!=drop]
        held=[i for i in selected if i!=drop]
        recalculated=scope.gains[held].sum(axis=0)/(n-1)
        fixed_lower=float(recalculated[:,endpoint].min())
        fixed_safe=bool(recalculated[:,1-endpoint].min()>=-harm-1e-8)
        practical=fixed_safe and fixed_lower>=margin-1e-8
        require(row["omitted_id"]==drop and row["denominator"]==n-1 and row["selected_in_fixed_pattern"]==(drop in selected)
                and near(row["fixed_binary_gain"],fixed_lower) and
                near(row["fixed_binary_gain_with_original_denominator"],fixed_lower*(n-1)/n)
                and row["fixed_pattern_still_companion_safe"]==fixed_safe
                and row["fixed_pattern_reaches_practical_margin"]==practical,
                "fixed deletion or denied activation differs from raw paired gains")
        require(all(near(row["fixed_target_gains"][arm],recalculated[j,endpoint])
                    and near(row["fixed_companion_gains"][arm],recalculated[j,1-endpoint])
                    for j,arm in enumerate(CONTROLS)),"fixed deletion gain vector differs")
        omitted=row["omitted_actual_target_gains_when_activated"]
        require((omit_expected:=drop in selected) == (omitted is not None),"wrong omitted activated contribution flag")
        if omit_expected:
            require(all(near(omitted[arm],scope.gains[drop,j,endpoint])
                        for j,arm in enumerate(CONTROLS)),"omitted active gain does not match exact outcome")
        lo,hi,_=verify_bound(row["reoptimized"],scope.gains[keep],keep,endpoint,harm,margin)
        require(np.allclose([lo-upper,hi-lower],row["reoptimized_change_bound_vs_full"],atol=1e-7,rtol=0),
                "gain-change bound is inconsistent with its two underlying bounds")
        outcome["fixed"]+=practical
        outcome["deletions"]+=1
        outcome[practical_class(lo,hi,margin)]+=1
    require(current["fixed_witness_remains_practical_count"]==outcome["fixed"] and
            current["reoptimized_feasible_practical_count"]==outcome["feasible_binary_pattern_reaches_practical_margin"]
            and current["reoptimized_below_practical_count"]==outcome["relaxed_bound_below_practical_margin"],
            "omission-window count does not match its independent results")
    return outcome


def audit(stage, manifest, prior):
    output,job=verify_collection(stage,manifest,169)
    expected=read_scopes(manifest)
    prior_bytes=prior.read_bytes()
    require(digest(prior_bytes)==PARENT_SHA==output["settings"]["published_e168_campaign_sha256"],
            "E169 prior output follows a different archived result")
    e168=read_json(prior_bytes)
    practical=output["settings"]["practical_gain"]
    harm=output["settings"]["companion_harm_margin"]
    require(output["mode"]=="influence" and output["settings"]["pilot_count"]==12 and practical==harm==20
            and tuple(output["settings"]["comparators"])==CONTROLS and set(output["archives"])==set(expected),
            "E169 scope, margins or method changed")
    totals=Counter()
    followups={}
    for key,scope in expected.items():
        cell=output["archives"][key]
        require(cell["starts"]==len(scope.starts) and cell["matched_source"]["source_family"]==scope.family
                and cell["adequate_swap_starts"]==int(scope.pairing_adequate.sum())
                and cell["source_supported_starts"]==int(scope.source_supported.sum()),
                "E169 source or availability unsupported")
        for endpoint,timing in enumerate(WINDOWS):
            found=cell["endpoints"][timing]
            lower,upper,witness=verify_bound(found["full_roster"],scope.gains,list(range(len(scope.starts))),endpoint,harm,practical)
            predecessor=e168["archives"][key]["scopes"]["controlled_common"]["bounds"][timing]
            require(near(upper,predecessor["lp_upper_bound"]),"E168 full upper bound changed in E169")
            verify_concentration(found["fixed_witness_concentration"],scope.gains[witness,:,endpoint])
            favorable=predecessor["binary_feasible_lower_bound"]>=practical-1e-8
            require(("leave_one" in found)==favorable,"followup cohort differs from the prior archived favorable case")
            totals["verified_full_bounds"]+=1
            if favorable:
                summary=deletion_check(scope,found["leave_one"],lower,upper,witness,endpoint,harm,practical)
                followups[f"{key}:{timing}"]=dict(summary)
                totals.update(summary)
    require(totals["verified_full_bounds"]==84 and len(followups)==15,"wrong number of full and followup bounds")
    return {"experiment":169,"job_id":job["job_id"],"campaign_sha256":job["raw_result_sha256"],
            "independent_counts":dict(totals),"verified_followups":followups}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage",type=Path)
    p.add_argument("manifest",type=Path)
    p.add_argument("prior",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    a.output.write_text(json.dumps(audit(a.stage,a.manifest,a.prior),indent=2,allow_nan=False)+"\n",encoding="utf-8")
