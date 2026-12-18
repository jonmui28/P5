"""Verify the final manuscript evidence map against exact published P5 artifacts."""
import argparse
from collections import Counter, defaultdict
import json
from math import ceil
from pathlib import Path
from statistics import median
import subprocess
from zipfile import ZipFile

from independent_e167_audit import digest, read_bytes, read_json, require
from independent_e167_result import verify_collection


PERIODS={"early":"early_13_20","final":"assay_40"}
CONTROLS=("ablation","nominal","recipe_ei","swapped")
ROUNDS=set(range(167,178))


def read_releases(manifest,publication):
    records={}
    checked={}
    entries=read_json(manifest.read_bytes())["reports"]
    require(len(entries)==len(ROUNDS) and {item["experiment"] for item in entries}==ROUNDS,
            "final evidence manifest omits or duplicates an E167–177 result")
    public_index=read_json((publication/"artifacts/manifest.json").read_bytes())
    known={row["path"]:row for row in public_index["archives"]}
    for item in entries:
        number=item["experiment"]
        report=Path(item["report_path"])
        require(report.parent.as_posix()=="experiments" and report.name.startswith(f"{number:04d}-p5-"),
                "invalid numbered public report path")
        arc=item["archive_path"]
        absolute=publication/arc
        sealed=absolute.read_bytes()
        require(arc in known and len(sealed)==known[arc]["bytes"] and
                digest(sealed)==known[arc]["sha256"]==item["archive_sha256"],
                f"E{number} archive digest differs from the publication registry")
        expected_revision=subprocess.check_output(
            ["git","-C",str(publication),"log","-1","--format=%H","--",item["report_path"]],text=True).strip()
        require(expected_revision==item["publication_commit"],f"E{number} public report commit changed")
        slug=report.stem.split("-",1)[1]
        prefix=f"studies/{slug}/"
        with ZipFile(absolute) as source:
            result=source.read(prefix+"campaign.json")
            receipt=source.read(prefix+"execution_receipt.json")
        require(result==read_bytes(manifest.parent,item["path"]) and digest(result)==item["sha256"]
                and digest(receipt)==item["execution_receipt_sha256"],
                f"E{number} final manuscript input files differ from exact published ZIP")
        execution=read_json(receipt)
        jobs=[row for row in execution["jobs"] if row["stage"]=="campaign"]
        require(execution["experiment"]==number and execution["scheduler"]=="Slurm" and len(jobs)==1,
                f"E{number} source does not have its released publication receipt")
        job=jobs[0]
        require(job["job_id"]==item["locust_job_id"] and job["state"]=="COMPLETED" and job["exit_code"]=="0:0"
                and job["raw_result_sha256"]==item["sha256"],"source receipt job or result checksum changed")
        records[number]=read_json(result)
        checked[number]=item
    return records,checked


def validate_sources(rows,source):
    require({i["experiment"] for i in rows}==ROUNDS and len(rows)==len(ROUNDS),
            "wrong number of final traceable report references")
    for row in rows:
        orig=source[row["experiment"]]
        fields=("report_path","publication_commit","archive_path","archive_sha256","execution_receipt_sha256","locust_job_id")
        require(row["result_sha256"]==orig["sha256"] and all(row[key]==orig[key] for key in fields),
                "assembled evidence report lost its exact archived provenance")


def verify_attribution(summary, records, counts):
    source=records[167]
    cells={f"{run['experiment']}:{name}":case
           for run in source["runs"] if run["structure_free_matched_ablation"]
           for name,case in run["banks"].items()}
    require(len(cells)==summary["method_matched_cases"]==42 and summary["archive_rounds"]==19,
            "wrong E167 manuscript denominator")
    for period in PERIODS:
        result=summary["endpoints"][period]
        direct={name for name,cell in cells.items()
                if cell["contrasts"]["measured_vs_ei"][period]["status"]=="practical_gain"}
        uncertain={name for name in direct if cells[name]["contrasts"]["measured_vs_property"][period]["status"]!="practical_gain"}
        require(set(result["plain_ei_practical_gain_cases"])==direct
                and set(result["plain_ei_practical_gain_without_matched_practical_gain"])==uncertain,
                "incorrect claim about matched counterfactuals")
        require(result["matched_property_status_counts"]==dict(Counter(
                cell["contrasts"]["measured_vs_property"][period]["status"] for cell in cells.values()))
                and result["attribution_claim_counts"]==dict(Counter(
                cell["endpoints"][period]["claim"] for cell in cells.values())),
                "wrong range of retrospective attribution results")
        counts["attribution_cases"]+=len(cells)
    for key, sample in summary["fixed_examples"].items():
        result=cells[key]
        require(all(result["contrasts"][label]==value for label,value in sample["comparisons"].items())
                and sample["swap_adequate_starts"]==result["activity"]["active_starts"]
                and sample["source_family"]==result["source_family"] and sample["starts"]==result["starts"],
                "one manuscript example changed its published comparison")
    return cells


def verify_hindsight(summary, reports, cells, counts):
    prior=reports[168]
    for name,scope in summary["scopes"].items():
        for short, period in PERIODS.items():
            policy=lambda case: case["scopes"][name]["bounds"][period]
            expected={key:policy(row) for key,row in prior["archives"].items()}
            found=scope[short]
            feasible={tag:v for tag,v in expected.items() if v["binary_feasible_lower_bound"]>=20-1e-8}
            require(found["status_counts"]==dict(Counter(v["classification"] for v in expected.values()))
                    and set(found["practical_binary_witnesses"])==set(feasible)
                    and found["practical_witness_source_families"]==sorted({cells[x]["source_family"] for x in feasible}),
                    "wrong hindsight status tally or source attribution")
            for tag,datum in found["practical_binary_witnesses"].items():
                prior_result=feasible[tag]
                require((datum["lower"],datum["upper"],datum["activated"],datum["starts"],datum["source_family"],
                         datum["pairing_specificity"])
                        ==(prior_result["binary_feasible_lower_bound"],prior_result["lp_upper_bound"],
                           len(prior_result["activated_ids"]),cells[tag]["starts"],cells[tag]["source_family"],
                           prior_result.get("pairing_specificity")),"hindsight witness changed in manuscript evidence")
            counts["hindsight_case_scopes"]+=len(expected)


def verify_sensitivities(output,reports,counts):
    for short, period in PERIODS.items():
        omission={tag:a["endpoints"][period] for tag,a in reports[169]["archives"].items()
                  if "leave_one" in a["endpoints"][period]}
        summarized=output["influence"]["formerly_practical_cases_only"][short]
        require(set(omission)==set(summarized),"wrong selected influence witnesses")
        for name, sample in summarized.items():
            old=omission[name]
            require(sample["omissions_tested"]==len(old["leave_one"]["omissions"])
                    and all(sample[key]==old["leave_one"][key] for key in sample
                            if key in old["leave_one"])
                    and all(value==old["fixed_witness_concentration"][arm]["top_one_share_of_positive_gain"]
                            for arm,value in sample["top_one_positive_gain_share_by_control"].items()),
                    "source deletion or fixed witness concentration changed")
        counts["retrospective_omissions"]+=sum(t["omissions_tested"] for t in summarized.values())
        for removed, item in output["control_constraints"]["single_constraint_sensitivity"][short].items():
            cases={case:value["endpoints"][period]["relaxations"][removed] for case,value in reports[170]["archives"].items()}
            require(item["certified_restoration_cases"]==[name for name,row in cases.items()
                                                         if row["restores_certified_practical_opportunity"]]
                    and item["largest_certified_opportunity_increase_lower_bound"]==
                    max(row["opportunity_increase_bound"][0] for row in cases.values()),
                    "omitted guard/target sensitivity differs")
            counts["control_relaxation_case_checks"]+=len(cases)
        for row in output["margin_sensitivity"]["counts_by_harm_and_gain_margin"][short]:
            expected=Counter()
            for case in reports[171]["archives"].values():
                tier=next(t for t in case["endpoints"][period]["tiers"]
                          if t["companion_harm_margin"]==row["companion_harm_margin"])
                limit=next(t for t in tier["practical_thresholds"] if t["practical_gain"]==row["practical_gain"])
                expected[limit["classification"]]+=1
            require(row["status_counts"]==dict(expected),"numeric margin-tier counts changed")
            counts["margin_classifications"]+=sum(expected.values())
        quota=output["activation_quota"]["quotas"][short]
        cohort={tag:c["endpoints"][period] for tag,c in reports[172]["archives"].items()}
        for row in quota["tier_status_counts"]:
            status=Counter()
            for tag,case in cohort.items():
                tested=1 if row["cap"]=="one_start" else ceil(row["cap"]*case["full_denominator"])
                tier=next(t for t in case["tiers"] if t["activation_cap"]==tested)
                status[tier["classification"]]+=1
            require(row["status_counts"]==dict(status),"wrong activation fraction classifications")
            counts["quota_tier_classifications"]+=sum(status.values())
        selected={key:{"full_roster_starts":case["full_denominator"],**case["minimum_practical_activation_bound"]}
                  for key,case in cohort.items() if case["minimum_practical_activation_bound"]["smallest_feasible_witness_count"] is not None}
        require(quota["cases_with_a_practical_witness"]==selected,"altered exact activation quota witness groups")


def verify_paper_diagnostics(output,reports,counts):
    pilot=output["paid_pilot_transfer"]
    raw=reports[173]
    require(pilot["fresh_memberships"]==raw["fresh_unique_memberships"]==24 and
            pilot["independent_source_families"]==raw["independent_source_families"]==1
            and pilot["inference"]==raw["inference"],
            "manuscript route comparison overstates disjoint source validation")
    for family, result in pilot["families"].items():
        require(all(value==raw["families"][family][k] for k,value in result.items()),
                "paper routing result differs from E173")
    counts["heldout_policy_pairs"]=len(pilot["families"])
    controls=output["timing"]["positive_point_estimate_case_counts"]
    for arm,status in controls.items():
        expected=Counter()
        for row in reports[174]["results"].values():
            ref=row["controls"][arm]
            for timing,value in list(ref["block_mean_gains"].items())+[("assay_40",ref["assay_40"])]:
                expected[timing]+=value>0
        require(status==dict(expected),"archived timing summary changes exact sign counts")
        counts["timing_control_block_cells"]+=len(expected)
    require(all(case==reports[174]["results"][tag] for tag,case in output["timing"]["predeclared_example_cases"].items()),
            "timing examples changed")
    for period, result in output["headroom"]["endpoints"].items():
        primary=[row["endpoints"][period] for row in reports[175]["results"].values()]
        require(result["diagnosis_counts"]==dict(Counter(row["diagnosis"] for row in primary))
                and result["median_joint_zero_regret_cap"]==median(row["joint_ideal_cap"] for row in primary)
                and result["median_recorded_upper_bound"]==median(row["recorded_lp_upper_bound"] for row in primary),
                "paper headroom median or classification differs")
        counts["headroom_case_endpoints"]+=len(primary)
    require(all(value==output["lineage"][name] for name,value in reports[176]["results"].items())
            and output["lineage"]["exact_scope"]==reports[167]["source_lineage"]
            and output["pairing"]["threshold_groups"]==reports[177]["results"]["threshold_groups"],
            "paper scope weighting or pairing-control tallies differ")


def audit(stage, manifest, publication):
    result,job=verify_collection(stage,manifest,178)
    reports,sources=read_releases(manifest,publication)
    validate_sources(result["reports"],sources)
    counts=Counter()
    cases=verify_attribution(result["attribution"],reports,counts)
    verify_hindsight(result["hindsight_bounds"],reports,cases,counts)
    verify_sensitivities(result,reports,counts)
    verify_paper_diagnostics(result,reports,counts)
    return {"experiment":178,"locust_job":job["job_id"],"campaign_sha256":job["raw_result_sha256"],
            "exact_published_source_reports":len(sources),"matching_publication_commits":len(sources),
            "verification_counts":dict(counts)}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage",type=Path)
    p.add_argument("manifest",type=Path)
    p.add_argument("publication",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    a.output.write_text(json.dumps(audit(a.stage,a.manifest,a.publication),indent=2,allow_nan=False)+"\n",encoding="utf-8")
