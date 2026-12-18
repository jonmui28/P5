"""Verify the Locust E167 receipt and every reported paired decomposition and interval."""
import argparse
from fractions import Fraction
import json
from math import isclose, ceil
from pathlib import Path

import numpy as np

from independent_e167_audit import ELIGIBLE, digest, load_run, read_json, require


ENDPOINTS = {"early": slice(12,20), "final": slice(39,40)}
PAIRINGS = {"measured_vs_ei": ("recipe_ei","measured"),
            "measured_vs_nominal": ("nominal","measured"),
            "measured_vs_swapped": ("swapped","measured"),
            "property_vs_ei": ("recipe_ei","ablation"),
            "measured_vs_property": ("ablation","measured"),
            "measured_vs_structural_variant": ("ablation","measured")}


def close(a,b):
    return isclose(a,b,rel_tol=0,abs_tol=1e-9)


def quantile(series,q):
    x = (len(series)-1)*q
    floor = int(x)
    fraction = x-floor
    return series[floor]*(1-fraction)+series[ceil(x)]*fraction


def verify_collection(stage, manifest):
    active = read_json((stage/"registration.json").read_bytes())
    launch = (stage/"launch_sha256.txt").read_text(encoding="utf-8-sig").splitlines()
    require(active["experiment"] == 167 and
            f"{digest((stage/'PLAN_REVIEW.md').read_bytes())}  PLAN_REVIEW.md" in launch and
            f"{digest((stage/'registration.json').read_bytes())}  registration.json" in launch,
            "E167 launch differs from exact independent plan or registration")
    for name, expected in active["files"].items():
        require(digest((stage/name).read_bytes()) == expected and f"{expected}  {name}" in launch,
                f"E167 changed filed launch artifact {name}")
    job_receipt = read_json((stage/"execution_receipt.json").read_bytes())
    jobs = [item for item in job_receipt["jobs"] if item["stage"] == "campaign"]
    require(job_receipt["experiment"] == 167 and job_receipt["scheduler"] == "Slurm" and len(jobs) == 1,
            "E167 run is absent from Locust accounting receipt")
    job=jobs[0]
    require(job["state"]=="COMPLETED" and job["exit_code"]=="0:0", "E167 Locust run did not complete")
    payload, log, accounting = ((stage/job[path]).read_bytes()
                                for path in ("raw_result","log","scheduler_receipt"))
    require([digest(item) for item in (payload,log,accounting)] ==
            [job[key] for key in ("raw_result_sha256","log_sha256","scheduler_receipt_sha256")],
            "E167 collected raw/hash receipt mismatch")
    require(f"{digest(payload)}  {job['raw_result']}" in log.decode().splitlines() and
            any(line.startswith(f"{job['job_id']}|COMPLETED|0:0|") for line in accounting.decode().splitlines()),
            "E167 scheduler or server receipt lacks the exact completed checksum")
    output=read_json(payload)
    require(output["experiment"]==167 and output["input_manifest_sha256"]==digest(manifest.read_bytes()),
            "E167 returned result has a different frozen source manifest")
    return output,job


def as_fraction(trial, arm, period):
    curve=trial["arms"][arm]["regret"][period]
    return sum(Fraction(str(value)) for value in curve)/len(curve)


def expected_claim(result, endpoint, margin, harm_margin, primary):
    if not primary:
        return "no_structure_free_matched_counterfactual"
    other = "early" if endpoint == "final" else "final"
    contrasts = result["contrasts"]
    matched = contrasts["measured_vs_property"][endpoint]
    direct = contrasts["measured_vs_ei"][endpoint]
    if matched["mean"] <= -margin and matched["interval"][1] < 0:
        return "controlled_harm_vs_matched_property"
    if direct["mean"] >= margin and direct["interval"][0] > 0:
        safe = min(contrasts[key][other]["interval"][0]
                   for key in ("measured_vs_property","measured_vs_ei")) >= -harm_margin
        controls = min(contrasts[key][endpoint]["interval"][0]
                       for key in ("measured_vs_nominal","measured_vs_swapped")) > 0
        if (matched["mean"] >= margin and matched["interval"][0] > 0 and safe and controls
                and result["activity"]["passes_original_activity_rule"]):
            return "practical_gain_attributed_to_correctly_paired_structure"
        return "gain_vs_ei_with_incremental_structure_unestablished"
    if matched["interval"][0] > -margin and matched["interval"][1] < margin:
        return "matched_effect_within_practical_margin"
    return "indeterminate"


def verify_result(stage,manifest):
    observed,job=verify_collection(stage,manifest)
    configs={e["experiment"]:e for e in read_json(manifest.read_bytes())["runs"]}
    actual={e["experiment"]:e for e in observed["runs"]}
    require(configs.keys()==actual.keys(),"reported studies differ from archived cohort")
    values={"paired_effects_checked":0, "adjusted_intervals_checked":0,"primary_experiment_bank_cases":0,
            "context_experiment_bank_cases":0,"primary_attribution_claims":{}, "paired_comparisons":0}
    for n, entry in configs.items():
        archived,raw,_,_=load_run(manifest.parent,entry,None,{})
        prior=actual[n]
        expected_names=["measured_vs_ei","measured_vs_nominal","measured_vs_swapped"]
        is_eligible=n in ELIGIBLE
        if is_eligible:
            expected_names+=["property_vs_ei","measured_vs_property"]
        else:
            expected_names.append("measured_vs_structural_variant")
        rng=np.random.default_rng(np.random.SeedSequence([16720261218,n]))
        count=len(raw["banks"])*len(expected_names)*2
        require(prior["structure_free_matched_ablation"]==is_eligible and prior["familywise_reported_contrasts"]==count
                and prior["registration_sha256"]==entry["registration_sha256"] and prior["campaign_sha256"]==entry["campaign_sha256"],
                f"wrong scope or interval family on E{n}")
        tail=.05/(2*count)
        for bank in sorted(raw["banks"]):
            trials=raw["banks"][bank]["trials"]
            result=prior["banks"][bank]
            values["primary_experiment_bank_cases" if is_eligible else "context_experiment_bank_cases"]+=1
            require(len(trials)==len(result["paired_starts"])==result["starts"]
                    and result["source_family"]==archived["banks"][bank]["family"]
                    and set(result["contrasts"])==set(expected_names),
                    f"E{n} {bank} wrong archived lineage, scope or arms")
            samples=rng.integers(len(trials),size=(20000,len(trials)))
            for endpoint,slice_at in ENDPOINTS.items():
                inference=archived["inference"]
                verdict=expected_claim(result,endpoint,inference["practical_gain_mev_atom"],
                                       inference["harm_margin_mev_atom"],is_eligible)
                require(result["endpoints"][endpoint]["claim"]==verdict,"reported E167 retrospective verdict differs")
                if is_eligible:
                    claims=values["primary_attribution_claims"]
                    claims[verdict]=claims.get(verdict,0)+1
                for contrast in expected_names:
                    source, target=PAIRINGS[contrast]
                    independent=[]
                    for trial,published in zip(trials,result["paired_starts"],strict=True):
                        require(trial["paid"]==published["paid"],"reported matched start differs")
                        gap=as_fraction(trial,source,slice_at)-as_fraction(trial,target,slice_at)
                        require(gap==Fraction(published["contrasts_decimal_mev_atom"][endpoint][contrast]),
                                f"E{n} {bank} {endpoint} {contrast} differs from exact rational regret")
                        independent.append(gap)
                    content=result["contrasts"][contrast][endpoint]
                    require(close(content["mean"],sum(independent)/len(independent))
                            and content["positive_starts"]==sum(i>0 for i in independent)
                            and content["tied_starts"]==independent.count(0),
                            f"E{n} {bank} {endpoint} {contrast} descriptive counts or mean mismatch")
                    effects=np.array(independent,dtype=float)
                    draws=np.sort(effects[samples].sum(axis=1)/len(trials))
                    require(all(close(found,quantile(draws,q)) for found,q in zip(content["interval"],(tail,1-tail),strict=True)),
                            f"E{n} {bank} {endpoint} {contrast} adjusted bootstrap interval mismatch")
                    values["paired_effects_checked"]+=len(independent)
                    values["adjusted_intervals_checked"]+=1
        values["paired_comparisons"]+=count
    require(values["primary_experiment_bank_cases"]==42 and values["context_experiment_bank_cases"]==12
            and values["adjusted_intervals_checked"]==516,"wrong E167 analytical denominator")
    return {"experiment":167,"job_id":job["job_id"],"campaign_sha256":job["raw_result_sha256"],
            "manifest_sha256":digest(manifest.read_bytes()),"checks":values}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage",type=Path)
    p.add_argument("manifest",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    a.output.write_text(json.dumps(verify_result(a.stage,a.manifest),indent=2,allow_nan=False)+"\n",encoding="utf-8")
