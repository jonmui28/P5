"""Re-derive E170–172 ceiling sensitivities without using the producer's model."""
import argparse
from collections import Counter
import json
from math import ceil
from pathlib import Path

import numpy as np

from independent_archive_ceiling import CONTROLS, WINDOWS, read_scopes, solve_dual, verify_integer_witness
from independent_e167_audit import require
from independent_e167_result import verify_collection
from independent_e169_influence import PARENT_SHA, near, practical_class


MODE={170:"constraints",171:"margins",172:"activation-cap"}
PRACTICAL_GRID=[5,10,15,20,30,40]
HARM_GRID=[0,5,10,20,40,None]
FRACTIONS=[.10,.25,.50,.75,1.]


def verify_bound(row, scope, endpoint, harm=20, target=CONTROLS, guards=CONTROLS, max_active=None):
    n=len(scope.starts)
    eligible=np.ones(n,dtype=bool)
    lower,_,_=verify_integer_witness(scope.gains,target,endpoint,eligible,row["activated_ids"],
                                     harm,max_active,guard_controls=guards)
    upper=solve_dual(scope.gains,eligible,target,endpoint,harm,max_active,guard_controls=guards)
    witness=scope.gains[row["activated_ids"]].sum(axis=0)/n
    require(near(lower,row["binary_feasible_lower_bound"]) and near(upper,row["lp_upper_bound"])
            and upper>=lower-1e-8, "independent LP dual or feasible binary witness differs")
    for time,key in ((endpoint,"binary_target_gains"),(1-endpoint,"binary_companion_gains")):
        require(all(near(row[key][arm],witness[i,time]) for i,arm in enumerate(CONTROLS)),
                "guard or target means differ from recorded raw paired path")
    return lower,upper


def add(tally,key, lower,upper, threshold=20):
    tally.setdefault(key,Counter())[practical_class(lower,upper,threshold)]+=1


def independent_drops():
    specs={"drop_all_companion_guards":(CONTROLS,())}
    for name in CONTROLS:
        reduced=tuple(arm for arm in CONTROLS if arm!=name)
        specs[f"drop_target_{name}"]=(reduced,CONTROLS)
        specs[f"drop_companion_{name}"]=(CONTROLS,reduced)
    return specs


def verify_drops(row, scope, endpoint, tally, restoration):
    n=len(scope.starts)
    require(row["full_denominator"]==row["shared_feasible_starts"]==n,"wrong control comparison denominator")
    full=verify_bound(row["full_roster"],scope,endpoint)
    require(row["full_roster"]["classification"]==practical_class(*full,20),"wrong full controlled class")
    add(tally,f"{WINDOWS[endpoint]}:full",*full)
    specifications=independent_drops()
    require(set(row["relaxations"])==set(specifications),"wrong E170 exclusion list")
    for label,(target,guards) in specifications.items():
        got=row["relaxations"][label]
        require(got["target_controls"]==list(target) and got["companion_controls"]==list(guards),
                "wrong controls omitted from E170 LP")
        values=verify_bound(got,scope,endpoint,target=target,guards=guards)
        require(values[0]>=full[0]-1e-8 and values[1]>=full[1]-1e-8,"removing a constraint reduced the opportunity")
        change=[max(0.,values[0]-full[1]), max(0.,values[0]-full[1],values[1]-full[0])]
        restored=full[1]<20-1e-8 and values[0]>=20-1e-8
        require(np.allclose(got["opportunity_increase_bound"],change,atol=1e-8,rtol=0)
                and got["classification"]==practical_class(*values,20)
                and got["restores_certified_practical_opportunity"]==restored,
                "reported interval change or restoration differs")
        add(tally,f"{WINDOWS[endpoint]}:{label}",*values)
        if restored:
            restoration.append({"case":scope.identifier,"source":scope.family,"endpoint":WINDOWS[endpoint],"omitted":label})
    return 1+len(specifications)


def verify_margins(row,scope,endpoint,tally):
    require(row["full_denominator"]==len(scope.starts)
            and [tier["companion_harm_margin"] for tier in row["tiers"]]==HARM_GRID,
            "wrong E171 predeclared companion window grid")
    prior=(-np.inf,-np.inf)
    for tier,h in zip(row["tiers"],HARM_GRID,strict=True):
        value=verify_bound(tier,scope,endpoint,h)
        require(all(a>=b-1e-8 for a,b in zip(value,prior,strict=True)),"widening companion harm reduced a bound")
        require([row["practical_gain"] for row in tier["practical_thresholds"]]==PRACTICAL_GRID,
                "wrong E171 practical thresholds")
        for threshold,row in zip(PRACTICAL_GRID,tier["practical_thresholds"],strict=True):
            require(row["classification"]==practical_class(*value,threshold),"reported E171 threshold class differs")
            add(tally,f"{WINDOWS[endpoint]}:harm={h}:practical={threshold}",*value,threshold)
        prior=value
    return len(HARM_GRID)


def verify_caps(row,scope,endpoint,tally,restoration):
    n=len(scope.starts)
    possible=set()
    excluded=set()
    caps=sorted({0,1,*[ceil(n*x) for x in FRACTIONS]})
    require(row["full_denominator"]==n and [tier["activation_cap"] for tier in row["tiers"]]==caps,
            "wrong E172 full denominator or frozen quota roster")
    last=(-np.inf,-np.inf)
    for cap,tier in zip(caps,row["tiers"],strict=True):
        both=verify_bound(tier,scope,endpoint,max_active=cap)
        require(near(tier["cap_fraction_of_roster"],cap/n) and tier["classification"]==practical_class(*both,20)
                and all(a>=b-1e-8 for a,b in zip(both,last,strict=True)),
                "E172 cap fraction, class or monotonicity differs")
        if both[1]<20-1e-8:
            excluded.add(cap)
        if both[0]>=20-1e-8:
            possible.add(len(tier["activated_ids"]))
        last=both
    implied=n in excluded
    bound={"minimum_cap_not_excluded":None if implied else max(excluded,default=-1)+1,
           "smallest_feasible_witness_count":min(possible,default=None),
           "unrestricted_bound_rules_out_practical_opportunity":implied}
    require(row["minimum_practical_activation_bound"]==bound,"wrong support-size interval")
    for name,cap in (("one",1),("ten_percent",ceil(n*.10)),("quarter",ceil(n*.25)),
                     ("half",ceil(n*.50)),("three_quarters",ceil(n*.75)),("all",n)):
        tier=next(item for item in row["tiers"] if item["activation_cap"]==cap)
        add(tally,f"{WINDOWS[endpoint]}:{name}",tier["binary_feasible_lower_bound"],tier["lp_upper_bound"])
    if bound["smallest_feasible_witness_count"] is not None:
        restoration.append({"case":scope.identifier,"source":scope.family,"endpoint":WINDOWS[endpoint],**bound})
    return len(caps)


def audit(stage,manifest,n):
    observed,job=verify_collection(stage,manifest,n)
    exact=read_scopes(manifest)
    require(observed["mode"]==MODE[n] and set(observed["archives"])==set(exact)
            and observed["settings"]["published_e168_campaign_sha256"]==PARENT_SHA
            and observed["settings"]["practical_gain"]==observed["settings"]["companion_harm_margin"]==20
            and observed["settings"]["pilot_count"]==12,"sensitivity report differs from the frozen protocol")
    totals={}
    restore=[]
    checks=0
    for name,scope in exact.items():
        bank=observed["archives"][name]
        require(bank["starts"]==len(scope.starts) and bank["matched_source"]["source_family"]==scope.family
                and bank["adequate_swap_starts"]==int(scope.pairing_adequate.sum())
                and bank["source_supported_starts"]==int(scope.source_supported.sum()),"archived source or availability differs")
        for endpoint,label in enumerate(WINDOWS):
            row=bank["endpoints"][label]
            if n==170:
                checks+=verify_drops(row,scope,endpoint,totals,restore)
            elif n==171:
                checks+=verify_margins(row,scope,endpoint,totals)
            else:
                checks+=verify_caps(row,scope,endpoint,totals,restore)
    require(checks=={170:840,171:504,172:588}[n],"unexpected independent LP/feasible witness denominator")
    return {"experiment":n,"locust_job":job["job_id"],"campaign_sha256":job["raw_result_sha256"],
            "scope_count":len(exact),"verified_dual_and_binary_bounds":checks,
            "classification_counts":totals,"restored_or_supported_cases":restore}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage",type=Path)
    p.add_argument("manifest",type=Path)
    p.add_argument("experiment",type=int,choices=MODE)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    a.output.write_text(json.dumps(audit(a.stage,a.manifest,a.experiment),indent=2,allow_nan=False)+"\n",encoding="utf-8")
