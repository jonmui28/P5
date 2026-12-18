"""Exercise the E178 report joins using fabricated evidence only."""

from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import paper_evidence as evidence


SOURCE = "fixture-source"
COMMON = "c" * 64
GOOD = "feasible_binary_pattern_reaches_practical_margin"
LOW = "relaxed_bound_below_practical_margin"


def encoded(value):
    return (json.dumps(value, sort_keys=True) + "\n").encode()


def case_167():
    return {"source_family": SOURCE, "starts": 24, "evaluation_sha256": "a" * 64,
            "ordered_starts_sha256": "b" * 64, "activity": {"active_starts": 20},
            "contrasts": {key: {endpoint: {"mean": 25 if key == "measured_vs_ei" else 0,
                                          "status": "practical_gain" if key == "measured_vs_ei"
                                          else "within_practical_margin"} for endpoint in evidence.ENDPOINTS}
                          for key in evidence.PAIRED},
            "endpoints": {endpoint: {"claim": "gain_vs_ei_with_incremental_structure_unestablished"}
                          for endpoint in evidence.ENDPOINTS}}


def study(n, **data):
    return {"experiment": n, "input_manifest_sha256": COMMON, **data}


def write_manifest(root):
    tags = (*evidence.EXAMPLES, *(f"160:made_up_{i:02d}" for i in range(36)))
    selected = {int(tag.split(":")[0]): {} for tag in tags}
    for tag in tags:
        n, name = tag.split(":")
        selected[int(n)][name] = case_167()
    audit = study(167, runs=[{"experiment": n, "banks": banks, "structure_free_matched_ablation": True}
                             for n, banks in selected.items()], inference={"interval_scope": "fixture"},
                  source_lineage={}, source_family_summary={SOURCE: {"repeated_trial_rows": 1008,
                                                                     "unique_start_memberships_within_exact_evaluators": 24}})
    bound = {"classification": GOOD, "binary_feasible_lower_bound": 21, "lp_upper_bound": 25, "activated_ids": [7, 8]}
    scopes = ("main", "controlled_common", "with_adequate_reassignment")
    raw = study(168, practical_gain=20, companion_harm_margin=20,
                archives={tag: {"starts": 24, "scopes": {scope: {"bounds": {key: bound for key in evidence.ENDPOINTS.values()}}
                                                                      for scope in scopes}} for tag in tags},
                source_artifacts={tag: {"source_family": SOURCE, "evaluation_sha256": "a" * 64,
                                        "ordered_starts_sha256": "b" * 64} for tag in tags})
    hashes = {str(n): evidence.sha(encoded(report)) for n, report in ((167, audit), (168, raw))}

    def sensitivity(n, mode, endpoints, **settings):
        return study(n, mode=mode, settings={"published_e168_campaign_sha256": hashes["168"], **settings},
                     archives={tag: {"endpoints": {key: deepcopy(endpoints) for key in evidence.ENDPOINTS.values()}}
                               for tag in tags})

    influence = sensitivity(169, "influence", {
        "leave_one": {"remaining_denominator": 23, "fixed_witness_remains_practical_count": 24,
                      "reoptimized_feasible_practical_count": 24, "reoptimized_below_practical_count": 0, "omissions": [1] * 24},
        "fixed_witness_concentration": {arm: {"top_one_share_of_positive_gain": 0.5} for arm in evidence.CONTROLS}})
    constraints = sensitivity(170, "constraints", {"relaxations": {"drop_target_recipe_ei": {
        "opportunity_increase_bound": [2, 5], "restores_certified_practical_opportunity": False}}})
    margins = sensitivity(171, "margins", {"tiers": [
        {"companion_harm_margin": harm, "practical_thresholds": [{"practical_gain": practical, "classification": GOOD}
                                                               for practical in [5, 20]]} for harm in [20, None]]},
                          companion_harm_grid=[20, None], practical_gain_grid=[5, 20])
    quotas = sensitivity(172, "activation-cap", {"full_denominator": 24, "tiers": [
        {"activation_cap": cap, "classification": GOOD if cap == 24 else LOW} for cap in [0, 1, 6, 24]],
        "minimum_practical_activation_bound": {"smallest_feasible_witness_count": 8}}, cap_fractions=[0.25, 1])
    pilot = {"schema_version": 1, "source_family": "aflow", "fresh_unique_memberships": 24,
             "independent_source_families": 1, "counts": {"start": 12}, "inference": {},
             "families": {name: {"regret_mev_atom": {}, "measured_pilot_gain_vs": {}, "routing_diagnostics": {},
                                 "hindsight_gain_vs_matched_property": {}, "paired_endpoints_mev_atom": [7]}
                          for name in ("repeat_avoidance", "supervised_forest")}}

    def metric(n, mode, results):
        return study(n, mode=mode, primary_cases=42, reference_sha256=hashes, results=results)

    timing = metric(174, "timing", {tag: {"source_family": SOURCE, "controls":
                    {arm: {"block_mean_gains": {"13–20": 1}, "assay_40": -1} for arm in evidence.CONTROLS}}
                                    for tag in tags})
    headroom = metric(175, "headroom", {tag: {"source_family": SOURCE, "endpoints":
                      {key: {"diagnosis": "fixture_headroom", "joint_ideal_cap": 32, "recorded_lp_upper_bound": 4}
                       for key in evidence.ENDPOINTS}} for tag in tags})
    lineage = metric(176, "lineage", {"count_by_family": {SOURCE: 42}})
    pairing = metric(177, "pairing", {"cases": {tag: {"source_family": SOURCE} for tag in tags}, "threshold_groups": {}})
    manifest = []
    for n, data in zip(evidence.NUMBERS, (audit, raw, influence, constraints, margins, quotas, pilot,
                                       timing, headroom, lineage, pairing), strict=True):
        target = root / f"fixture{n}.json"
        target.write_bytes(encoded(data))
        manifest.append({"experiment": n, "slug": f"evidence-fixture-{n}", "path": target.name,
                         "sha256": evidence.sha(encoded(data)), "report_path": f"experiments/{n:04d}-p5-evidence-fixture-{n}.md",
                         "publication_commit": f"{n:040x}",
                         "archive_path": f"artifacts/p5-experiment-{n:04d}-p5-evidence-fixture-{n}.zip",
                         "archive_sha256": f"{n:064x}", "execution_receipt_sha256": f"{2 * n:064x}",
                         "locust_job_id": str(193000 + n)})
    path = root / "paper_evidence_manifest.json"
    path.write_bytes(encoded({"schema_version": 1, "reports": manifest}))
    return path


def main():
    with TemporaryDirectory() as directory:
        root = Path(directory)
        manifest = write_manifest(root)
        worker_inputs = evidence.load_reports(manifest)
        report = evidence.assemble(*worker_inputs)
        assert len(report["reports"]) == 11 and report["experiment"] == 178
        original = manifest.read_bytes()
        for packaged, provenance in zip(report["reports"], json.loads(original)["reports"], strict=True):
            for field in ("archive_path", "archive_sha256", "execution_receipt_sha256", "locust_job_id"):
                assert packaged[field] == provenance[field]
        assert report["attribution"]["method_matched_cases"] == 42
        assert len(report["attribution"]["endpoints"]["final"]["plain_ei_practical_gain_without_matched_practical_gain"]) == 42
        assert report["headroom"]["endpoints"]["early"]["diagnosis_counts"] == {"fixture_headroom": 42}
        assert report["activation_quota"]["quotas"]["early"]["tier_status_counts"][-1]["status_counts"] == {LOW: 42}
        assert report["timing"]["positive_point_estimate_case_counts"]["recipe_ei"] == {"13–20": 42, "assay_40": 0}
        assert "paired_endpoints_mev_atom" not in report["paid_pilot_transfer"]["families"]["repeat_avoidance"]
        wrong_ref = deepcopy(worker_inputs[0])
        wrong_ref[169]["settings"]["published_e168_campaign_sha256"] = "f" * 64
        try:
            evidence.assemble(wrong_ref, *worker_inputs[1:])
        except ValueError as error:
            assert "exact E168 result" in str(error)
        else:
            raise AssertionError("a changed parent result must fail")
        for field, bad in (("archive_path", "artifacts/other.zip"), ("archive_sha256", "A" * 64),
                           ("execution_receipt_sha256", None), ("locust_job_id", "193167.1")):
            changed = json.loads(original)
            if bad is None:
                changed["reports"][0].pop(field)
            else:
                changed["reports"][0][field] = bad
            manifest.write_bytes(encoded(changed))
            try:
                evidence.load_reports(manifest)
            except ValueError as error:
                assert "archive or Locust execution provenance for E167" in str(error)
            else:
                raise AssertionError(f"invalid {field} must fail")
        manifest.write_bytes(original)
        (root / "fixture177.json").write_text("{}")
        try:
            evidence.load_reports(manifest)
        except ValueError as error:
            assert "sealed E177" in str(error)
        else:
            raise AssertionError("a changed source hash must fail")
    print("E178 fabricated checks passed for all evidence joins, summaries, lineage and tamper detection.")


if __name__ == "__main__":
    main()
