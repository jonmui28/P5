"""Verify E174–177 from archived regret paths, prior bounds, and source lineage."""
import argparse
from collections import Counter, defaultdict
import json
from math import isclose
from pathlib import Path
from statistics import mean

import numpy as np

from independent_archive_ceiling import CONTROLS, read_scopes
from independent_e167_audit import ELIGIBLE, digest, load_run, read_json, require
from independent_e167_result import verify_collection


MODE={174:"timing",175:"headroom",176:"lineage",177:"pairing"}
PERIODS=("early","final")
BLOCKS=(("13–20",12,20),("21–28",20,28),("29–36",28,36),("37–40",36,40))
PINS={167:"9a1936d58fd4508c26d1ac28e998cea826d380c08654b901de2425f9a27bec74",
      168:"5317c40a46999f3217c0a73a843946751d635874e37cf51064631ed97a904f0a"}


def near(a,b):
    return isclose(a,b,rel_tol=0,abs_tol=1e-8)


def original(root, manifest):
    runs={}
    for row in read_json(manifest.read_bytes())["runs"]:
        if row["experiment"] in ELIGIBLE:
            reg,raw,_,_=load_run(root,row,None,{})
            runs[row["experiment"]]=(reg,raw)
    return runs


def timing(scope, found, archive, tallies):
    require(found["source_family"]==scope.family and found["starts"]==len(scope.starts)
            and set(found["controls"])==set(CONTROLS),"wrong timing archive contrast scope")
    for arm in CONTROLS:
        differences=[[a-b for a,b in zip(row["arms"][arm]["regret"],row["arms"]["measured"]["regret"],strict=True)]
                     for row in archive["trials"]]
        report=found["controls"][arm]
        require(set(report["block_mean_gains"])=={label for label,_,_ in BLOCKS},"wrong timing block roster")
        early=[mean(row[12:20]) for row in differences]
        final=[row[-1] for row in differences]
        for label,lo,hi in BLOCKS:
            require(near(mean(mean(row[lo:hi]) for row in differences),report["block_mean_gains"][label]),
                    "reported timing mean does not match archived regret")
        sign=(sum(x>0 and y>0 for x,y in zip(early,final,strict=True)),
              sum(x*y<0 for x,y in zip(early,final,strict=True)))
        require(near(mean(final),report["assay_40"]) and sign==
                (report["positive_early_and_terminal_starts"],report["nonzero_early_terminal_sign_changes"]),
                "wrong terminal mean or within-start sign comparison")
        tallies["distinct_case_control_timing_checks"]+=1
        tallies[f"positive_at_both_{arm}"]+=sign[0]
        tallies[f"sign_changes_{arm}"]+=sign[1]


def headroom(scope,found,archive,e168,tallies):
    require(found["source_family"]==scope.family,"wrong headline-headroom lineage grouping")
    for i,period in enumerate(PERIODS):
        physical={}
        for arm in CONTROLS:
            regrets=[tr["arms"][arm]["regret"] for tr in archive["trials"]]
            physical[arm]=mean(mean(row[12:20]) if i==0 else row[-1] for row in regrets)
        cap=min(physical.values())
        bound=e168["scopes"]["controlled_common"]["bounds"][("early_13_20","assay_40")[i]]
        label=("no_headroom_even_with_zero_regret" if cap<20 else
               "headroom_exists_but_recorded_continuations_insufficient" if bound["lp_upper_bound"]<20 else
               "hindsight_continuation_meets_point_threshold" if bound["binary_feasible_lower_bound"]>=20 else
               "bounds_bracket_practical_threshold")
        datum=found["endpoints"][period]
        require(near(cap,datum["joint_ideal_cap"]) and bound["lp_upper_bound"]<=cap+1e-7
                and near(bound["lp_upper_bound"],datum["recorded_lp_upper_bound"])
                and label==datum["diagnosis"]
                and all(near(x,datum["perfect_zero_regret_gain_caps_by_control"][arm]) for arm,x in physical.items()),
                "ideal zero-regret cap or recorded-path headroom comparison differs")
        tallies[f"{period}:{label}"]+=1


def compare_summary(scopes, e167, figure):
    for endpoint,period in enumerate(PERIODS):
        expectation = {"ordinary_ei": mean(mean(scope.gains[:,2,endpoint]) for scope in scopes),
                       "matched_property": mean(mean(scope.gains[:,0,endpoint]) for scope in scopes)}
        for arm, value in expectation.items():
            require(near(value,figure[period][arm]),"source-weighted descriptive gain differs")
        count=sum(e167[scope.identifier]["contrasts"]["measured_vs_ei"][period]["status"]=="practical_gain"
                  for scope in scopes)
        require(count==figure[period]["practical_plain_ei_gains"],"source-weighted positive-case count differs")


def lineage(scopes, found, e167, tallies):
    grouping=defaultdict(list)
    for scope in scopes.values():
        grouping[scope.family].append(scope)
    require(found["count_by_family"]=={name:len(rows) for name,rows in grouping.items()},
            "number of archive cases in each exact lineage differs")
    compare_summary(list(scopes.values()),e167,found["case_weighted_descriptive"])
    for family, members in grouping.items():
        compare_summary(members,e167,found["each_family"][family])
        compare_summary([s for s in scopes.values() if s.family!=family],e167,
                        found["leave_one_lineage_out_descriptive"][family])
    for period in PERIODS:
        for arm in ("ordinary_ei","matched_property"):
            expected=mean(row[period][arm] for row in found["each_family"].values())
            require(near(expected,found["lineage_weighted_descriptive"][period][arm]),
                    "equal-lineage descriptive total is incorrectly weighted")
    tallies["source_families_verified"]=len(grouping)
    tallies["leave_one_lineage_descriptions_verified"]=len(grouping)


def pairing(scopes, found, prior, archived, tallies):
    groups=defaultdict(list)
    for name,scope in scopes.items():
        bank=archived[scope.experiment][1]["banks"][scope.bank]
        counts=[0,0]
        for trial in bank["trials"]:
            for row in trial["trace"]:
                changed=row["choices"]["swapped"]!=row["choices"]["measured"]
                opportunity=row["effective_swap"]>=4 and row["effective_swap"]*5>=row["known_labels"]
                counts[int(row["assays_paid"]>=20)]+=changed and opportunity
        adequate=int(scope.pairing_adequate.sum())
        label="adequate" if adequate*4>=3*len(scope.starts) else "limited"
        group={"adequate_starts":adequate,"starts":len(scope.starts),"original_activity_status":label,
               "source_family":scope.family,"qualifying_steps_early":counts[0],"qualifying_steps_later":counts[1],
               "all_steps_early":8*len(scope.starts),"all_steps_later":20*len(scope.starts)}
        require(found["cases"][name]==group,"raw same-history pairing counts differ")
        groups[label].append(name)
    for label,cases in groups.items():
        reported=found["threshold_groups"][label]
        require(reported["cases"]==len(cases),"wrong adequate/limited bank counts")
        for period in PERIODS:
            matched,swap=Counter(),Counter()
            ruled_out,headroom=0,0
            for name in cases:
                saved=prior[name]
                c=saved["contrasts"]["measured_vs_property"][period]
                s=saved["contrasts"]["measured_vs_swapped"][period]
                matched[c["status"]]+=1
                swap[s["status"]]+=1
                ruled_out+=c["interval"][1]<20
                headroom+=c["interval"][1]<20 and saved["regret"]["ablation"][period]["mean"]>=20
            require(reported["by_endpoint"][period]=={"matched_outcomes":dict(matched),"swap_outcomes":dict(swap),
                    "matched_upper_limit_below_margin":ruled_out,"headroom_and_matched_upper_below_margin":headroom},
                    "wrong stratified activity vs actual adjusted effect count")
            tallies[f"{label}:{period}:headroom_and_excludes"]=headroom
    tallies.update({f"{label}_cases":len(cases) for label,cases in groups.items()})


def audit(stage,manifest,number):
    result,job=verify_collection(stage,manifest,number)
    refs={}
    for code,wanted in PINS.items():
        payload=(stage/f"published_e{code}.json").read_bytes()
        require(digest(payload)==wanted==result["reference_sha256"][str(code)],
                "prior published benchmark output checksum changed")
        refs[code]=read_json(payload)
    scopes=read_scopes(manifest)
    archived=original(manifest.parent,manifest)
    priors={f"{run['experiment']}:{name}":cell
            for run in refs[167]["runs"] if run["structure_free_matched_ablation"]
            for name,cell in run["banks"].items()}
    require(len(scopes)==result["primary_cases"]==42 and set(scopes)==set(priors)==set(refs[168]["archives"])
            and result["mode"]==MODE[number],"paper sensitivity reuses the wrong fixed cohort")
    tallies=Counter()
    report=result["results"]
    if number in (174,175):
        require(set(report)==set(scopes),"missing or extra source-bank cases")
        for name,scope in scopes.items():
            raw=archived[scope.experiment][1]["banks"][scope.bank]
            if number==174:
                timing(scope,report[name],raw,tallies)
            else:
                headroom(scope,report[name],raw,refs[168]["archives"][name],tallies)
    elif number==176:
        lineage(scopes,report,priors,tallies)
    else:
        pairing(scopes,report,priors,archived,tallies)
    return {"experiment":number,"locust_job":job["job_id"],"campaign_sha256":job["raw_result_sha256"],
            "archived_scopes_verified":len(scopes),"independent_checks":dict(tallies)}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage",type=Path)
    p.add_argument("manifest",type=Path)
    p.add_argument("experiment",type=int,choices=MODE)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    a.output.write_text(json.dumps(audit(a.stage,a.manifest,a.experiment),indent=2,allow_nan=False)+"\n",encoding="utf-8")
