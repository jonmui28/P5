"""Assemble traceable, paper-ready results from the eleven sealed P5 reports."""

import argparse
from collections import Counter, defaultdict
import hashlib
import json
from math import ceil
from pathlib import Path, PurePosixPath
import re
from statistics import median


NUMBERS = tuple(range(167, 178))
ENDPOINTS = {"early": "early_13_20", "final": "assay_40"}
MODES = {169: "influence", 170: "constraints", 171: "margins", 172: "activation-cap",
         174: "timing", 175: "headroom", 176: "lineage", 177: "pairing"}
EXAMPLES = ("153:aflow", "159:aflow", "162:aflow", "164:aflow_full_holdout",
            "165:aflow_full_holdout", "166:aflow_full_holdout")
PAIRED = ("measured_vs_ei", "property_vs_ei", "measured_vs_property", "measured_vs_nominal", "measured_vs_swapped")
CONTROLS = ("ablation", "nominal", "recipe_ei", "swapped")
MARGIN = 20
SOURCE_FIELDS = {
    167: "runs[].banks, source_family_summary, source_lineage, inference",
    168: "archives[].scopes[].bounds, source_artifacts",
    169: "archives[].endpoints[].leave_one, fixed_witness_concentration",
    170: "archives[].endpoints[].relaxations[].restores_certified_practical_opportunity",
    171: "settings.practical_gain_grid, settings.companion_harm_grid, archives[].endpoints[].tiers",
    172: "settings.cap_fractions, archives[].endpoints[].tiers, minimum_practical_activation_bound",
    173: "families[].measured_pilot_gain_vs, routing_diagnostics, hindsight_gain_vs_matched_property",
    174: "results[].controls[].block_mean_gains, assay_40, nonzero_early_terminal_sign_changes",
    175: "results[].endpoints[].diagnosis, joint_ideal_cap, recorded_lp_upper_bound",
    176: "results.count_by_family, each_family, case_weighted_descriptive, lineage_weighted_descriptive, leave_one_lineage_out_descriptive",
    177: "results.threshold_groups, results.cases[].original_activity_status",
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def load_reports(path):
    manifest_bytes = path.read_bytes()
    manifest = json.loads(manifest_bytes)
    entries = manifest["reports"]
    require(manifest["schema_version"] == 1 and tuple(sorted(item["experiment"] for item in entries)) == NUMBERS,
            "manifest must list exactly E167 through E177 once")
    base = path.parent.resolve()
    records, sources = {}, {}
    for item in entries:
        n = item["experiment"]
        location = (base / item["path"]).resolve()
        slug = item["slug"].removeprefix("p5-")
        expected_report = PurePosixPath("experiments", f"{n:04d}-p5-{slug}.md")
        expected_archive = PurePosixPath("artifacts", f"p5-experiment-{n:04d}-p5-{slug}.zip")
        require(location.is_relative_to(base) and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug) and
                PurePosixPath(item["report_path"]) == expected_report and
                re.fullmatch(r"[0-9a-f]{40}", item["publication_commit"]), "invalid report provenance")
        archive_sha = item.get("archive_sha256")
        receipt_sha = item.get("execution_receipt_sha256")
        job = item.get("locust_job_id")
        require(item.get("archive_path") == expected_archive.as_posix() and
                all(isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value)
                    for value in (archive_sha, receipt_sha)) and
                isinstance(job, str) and re.fullmatch(r"[1-9][0-9]*", job),
                f"invalid archive or Locust execution provenance for E{n}")
        data = location.read_bytes()
        require(sha(data) == item["sha256"], f"changed sealed E{n} machine result")
        record = json.loads(data)
        # The pilot worker has no number in its payload, so its schema is verified below.
        require(record.get("experiment", n if n == 173 else None) == n and
                (n not in MODES or record["mode"] == MODES[n]), f"wrong exact E{n} report")
        records[n] = record
        sources[n] = {"experiment": n, "slug": slug, "report_path": expected_report.as_posix(),
                      "publication_commit": item["publication_commit"], "result_sha256": item["sha256"],
                      "archive_path": expected_archive.as_posix(), "archive_sha256": archive_sha,
                      "execution_receipt_sha256": receipt_sha, "locust_job_id": job,
                      "source_fields": SOURCE_FIELDS[n]}
    return records, sources, sha(manifest_bytes)


def validate_scope(records, sources):
    audit = records[167]
    selected = {f"{run['experiment']}:{name}": case for run in audit["runs"]
                if run["structure_free_matched_ablation"] for name, case in run["banks"].items()}
    require(len(selected) == 42 and set(EXAMPLES) <= set(selected), "E167's 42 method-matched cases changed")
    counts = Counter(case["source_family"] for case in selected.values())
    common = audit["input_manifest_sha256"]
    for n in (*range(168, 173), *range(174, 178)):
        require(records[n]["input_manifest_sha256"] == common, f"different frozen benchmark input in E{n}")
    for n in range(168, 173):
        require(set(records[n]["archives"]) == set(selected), f"different case roster in E{n}")
        if n != 168:
            require(records[n]["settings"]["published_e168_campaign_sha256"] == sources[168]["result_sha256"],
                    f"E{n} does not reference the exact E168 result")
    require(set(records[168]["source_artifacts"]) == set(selected), "missing E168 case-level source bindings")
    for tag, case in selected.items():
        provenance = records[168]["source_artifacts"][tag]
        require(provenance["source_family"] == case["source_family"] and
                provenance["evaluation_sha256"] == case["evaluation_sha256"] and
                provenance["ordered_starts_sha256"] == case["ordered_starts_sha256"], f"E168 source differs for {tag}")
    for n in range(174, 178):
        expected = {str(i): sources[i]["result_sha256"] for i in (167, 168)}
        require(records[n]["reference_sha256"] == expected and records[n]["primary_cases"] == len(selected),
                f"E{n} references different source analyses")
    for n, table in ((174, records[174]["results"]), (175, records[175]["results"]),
                     (177, records[177]["results"]["cases"])):
        require(set(table) == set(selected) and all(row["source_family"] == selected[k]["source_family"] for k, row in table.items()),
                f"different case lineage in E{n}")
    require(records[176]["results"]["count_by_family"] == dict(counts), "E176 lineage counts differ from E167")
    pilot = records[173]
    require(pilot["schema_version"] == 1 and pilot["source_family"] == "aflow" and
            pilot["fresh_unique_memberships"] == 24 and pilot["independent_source_families"] == 1 and
            set(pilot["families"]) == {"repeat_avoidance", "supervised_forest"}, "different E173 held-out evaluation")
    return selected


def matched_summary(audit, cases):
    status = {}
    for endpoint in ENDPOINTS:
        ordinary = [key for key, case in cases.items()
                    if case["contrasts"]["measured_vs_ei"][endpoint]["status"] == "practical_gain"]
        status[endpoint] = {"plain_ei_practical_gain_cases": ordinary,
                            "plain_ei_practical_gain_without_matched_practical_gain":
                                [key for key in ordinary if cases[key]["contrasts"]["measured_vs_property"][endpoint]
                                 ["status"] != "practical_gain"],
                            "matched_property_status_counts": dict(Counter(row["contrasts"]["measured_vs_property"]
                                                                              [endpoint]["status"] for row in cases.values())),
                            "attribution_claim_counts": dict(Counter(row["endpoints"][endpoint]["claim"]
                                                                     for row in cases.values()))}
    examples = {name: {"source_family": cases[name]["source_family"], "starts": cases[name]["starts"],
                       "comparisons": {contrast: cases[name]["contrasts"][contrast] for contrast in PAIRED},
                       "swap_adequate_starts": cases[name]["activity"]["active_starts"]}
                for name in EXAMPLES}
    return {"report_refs": [167], "archive_rounds": len(audit["runs"]), "method_matched_cases": len(cases),
            "endpoints": status, "fixed_examples": examples, "original_inference_scope": audit["inference"]["interval_scope"]}


def bound_summary(archive, cases):
    result = {}
    for scope in ("main", "controlled_common", "with_adequate_reassignment"):
        result[scope] = {}
        for endpoint, label in ENDPOINTS.items():
            statuses = Counter()
            witnesses = {}
            for name, row in archive["archives"].items():
                bound = row["scopes"][scope]["bounds"][label]
                statuses[bound["classification"]] += 1
                if bound["binary_feasible_lower_bound"] >= archive["practical_gain"] - 1e-8:
                    witnesses[name] = {"source_family": cases[name]["source_family"], "starts": row["starts"],
                                       "activated": len(bound["activated_ids"]),
                                       "lower": bound["binary_feasible_lower_bound"], "upper": bound["lp_upper_bound"],
                                       "pairing_specificity": bound.get("pairing_specificity")}
            result[scope][endpoint] = {"status_counts": dict(statuses), "practical_binary_witnesses": witnesses,
                                       "practical_witness_source_families": sorted({r["source_family"] for r in witnesses.values()})}
    return {"report_refs": [168], "practical_gain": archive["practical_gain"],
            "companion_harm_margin": archive["companion_harm_margin"], "scopes": result}


def influence_summary(archives):
    rows = {}
    for endpoint, label in ENDPOINTS.items():
        rows[endpoint] = {}
        for tag, case in archives.items():
            cell = case["endpoints"][label]
            if "leave_one" in cell:
                deletion = cell["leave_one"]
                rows[endpoint][tag] = {k: deletion[k] for k in ("remaining_denominator", "fixed_witness_remains_practical_count",
                                          "reoptimized_feasible_practical_count", "reoptimized_below_practical_count")}
                rows[endpoint][tag]["omissions_tested"] = len(deletion["omissions"])
                rows[endpoint][tag]["top_one_positive_gain_share_by_control"] = {
                    arm: cell["fixed_witness_concentration"][arm]["top_one_share_of_positive_gain"] for arm in CONTROLS}
    return {"report_refs": [169], "formerly_practical_cases_only": rows}


def constraint_summary(archives):
    answer = {}
    for endpoint, label in ENDPOINTS.items():
        rows = defaultdict(list)
        for tag, value in archives.items():
            for edit, contrast in value["endpoints"][label]["relaxations"].items():
                rows[edit].append((tag, contrast))
        answer[endpoint] = {edit: {"certified_restoration_cases": [tag for tag, x in vals
                                                                     if x["restores_certified_practical_opportunity"]],
                                  "largest_certified_opportunity_increase_lower_bound": max(x["opportunity_increase_bound"][0]
                                                                                             for _, x in vals)}
                            for edit, vals in sorted(rows.items())}
    return {"report_refs": [170], "single_constraint_sensitivity": answer}


def margin_summary(report):
    grid = report["settings"]["companion_harm_grid"]
    practical = report["settings"]["practical_gain_grid"]
    result = {endpoint: defaultdict(Counter) for endpoint in ENDPOINTS}
    for case in report["archives"].values():
        for endpoint, label in ENDPOINTS.items():
            tiers = case["endpoints"][label]["tiers"]
            require([tier["companion_harm_margin"] for tier in tiers] == grid, "unregistered companion harm grid")
            for tier in tiers:
                thresholds = tier["practical_thresholds"]
                require([item["practical_gain"] for item in thresholds] == practical, "unregistered practical-gain grid")
                for item in thresholds:
                    result[endpoint][(tier["companion_harm_margin"], item["practical_gain"])][item["classification"]] += 1
    return {"report_refs": [171], "counts_by_harm_and_gain_margin": {
        endpoint: [{"companion_harm_margin": harm, "practical_gain": gain, "status_counts": dict(counts)}
                   for (harm, gain), counts in rows.items()] for endpoint, rows in result.items()}}


def quota_summary(report):
    fractions = [0, *report["settings"]["cap_fractions"]]
    rows = {}
    for endpoint, label in ENDPOINTS.items():
        count = {fraction: Counter() for fraction in fractions}
        witnesses = {}
        for tag, case in report["archives"].items():
            cell = case["endpoints"][label]
            n = cell["full_denominator"]
            lookup = {tier["activation_cap"]: tier for tier in cell["tiers"]}
            for fraction in fractions:
                count[fraction][lookup[ceil(fraction * n)]["classification"]] += 1
            count.setdefault("one_start", Counter())[lookup[1]["classification"]] += 1
            witness = cell["minimum_practical_activation_bound"]
            if witness["smallest_feasible_witness_count"] is not None:
                witnesses[tag] = {"full_roster_starts": n, **witness}
        rows[endpoint] = {"tier_status_counts": [{"cap": fraction, "status_counts": dict(values)}
                                                for fraction, values in count.items()],
                          "cases_with_a_practical_witness": witnesses}
    return {"report_refs": [172], "quotas": rows}


def pilot_summary(pilot):
    fields = ("regret_mev_atom", "measured_pilot_gain_vs", "routing_diagnostics", "hindsight_gain_vs_matched_property")
    return {"report_refs": [173], "source_family": pilot["source_family"], "fresh_memberships": pilot["fresh_unique_memberships"],
            "independent_source_families": pilot["independent_source_families"],
            "counts": pilot["counts"], "inference": pilot["inference"],
            "families": {name: {key: row[key] for key in fields} for name, row in pilot["families"].items()}}


def timing_summary(cases):
    counts = {}
    for control in CONTROLS:
        phase = Counter()
        for row in cases.values():
            values = row["controls"][control]
            blocks = values["block_mean_gains"]
            for name, value in (*blocks.items(), ("assay_40", values["assay_40"])):
                phase[name] += int(value > 0)
        counts[control] = dict(phase)
    return {"report_refs": [174], "positive_point_estimate_case_counts": counts,
            "predeclared_example_cases": {tag: cases[tag] for tag in EXAMPLES}}


def headroom_summary(cases):
    summary = {}
    for endpoint in ENDPOINTS:
        diagnosis, cap, opportunity = Counter(), [], []
        for row in cases.values():
            cell = row["endpoints"][endpoint]
            diagnosis[cell["diagnosis"]] += 1
            cap.append(cell["joint_ideal_cap"])
            opportunity.append(cell["recorded_lp_upper_bound"])
        summary[endpoint] = {"diagnosis_counts": dict(diagnosis), "median_joint_zero_regret_cap": median(cap),
                             "median_recorded_upper_bound": median(opportunity)}
    return {"report_refs": [175], "endpoints": summary}


def assemble(reports, sources, manifest_sha):
    cases = validate_scope(reports, sources)
    return {"experiment": 178, "schema_version": 1, "input_manifest_sha256": manifest_sha,
            "reports": [sources[n] for n in NUMBERS], "units": "meV/atom unless specified",
            "practical_reference_margin": MARGIN, "attribution": matched_summary(reports[167], cases),
            "hindsight_bounds": bound_summary(reports[168], cases),
            "influence": influence_summary(reports[169]["archives"]),
            "control_constraints": constraint_summary(reports[170]["archives"]), "margin_sensitivity": margin_summary(reports[171]),
            "activation_quota": quota_summary(reports[172]), "paid_pilot_transfer": pilot_summary(reports[173]),
            "timing": timing_summary(reports[174]["results"]), "headroom": headroom_summary(reports[175]["results"]),
            "lineage": {"report_refs": [167, 176], "exact_scope": reports[167]["source_lineage"],
                        "repeated_starts": {family: {key: row[key] for key in
                                                      ("repeated_trial_rows", "unique_start_memberships_within_exact_evaluators")}
                                            for family, row in reports[167]["source_family_summary"].items()},
                        **reports[176]["results"]},
            "pairing": {"report_refs": [177], "threshold_groups": reports[177]["results"]["threshold_groups"]},
            "interpretation_limits": [
                "The archived campaigns evaluate fixed public calculated property tapes. Inference applies to those materials libraries and starting schemes.",
                "Ordinary EI estimates the total policy change. Structural attribution uses the matched property-only policy, nominal comparator, and active reassignment evidence.",
                "A feasible binary witness gives a lower bound on the optimized hindsight opportunity. The linear relaxation gives a mathematical upper bound on that same archive-specific objective.",
                "Source families and exact pilot memberships recur across methods. The intervals apply within the registered experiment and candidate bank scopes.",
                "The held-out pilot comparison separates fresh starting memberships only. Both method pairs reuse that one AFLOW source and the same 24 fresh memberships.",
                "Adequacy diagnoses whether reassignment changed decisions. Every feasible campaign remains in the denominator. These contrasts support conclusions about the fixed archived comparisons.",
                "A confidence interval that spans meaningful gains and harms leaves the controlled result indeterminate.",
            ]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = assemble(*load_reports(args.manifest))
    with args.output.open("x", encoding="utf-8", newline="\n") as handle:
        json.dump(result, handle, indent=2, ensure_ascii=False, allow_nan=False)
        handle.write("\n")
    print(f"Assembled {len(result['reports'])} exact evidence reports into {args.output.name}.")


if __name__ == "__main__":
    main()
