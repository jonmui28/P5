"""Experiment 65: report independently audited SAVED outputs; no draws or fits."""
from hashlib import sha256
import json
from pathlib import Path
import numpy as np

SOURCE_DIR = Path(__file__).resolve().parent
HERE = SOURCE_DIR.parent if SOURCE_DIR.name == 'reporting_source' else SOURCE_DIR
MAX_SCIENCE_LIBRARIES_BY_IO = 32
POLICY = {'id': 'allpool64-k16-fine2048', 'coarse_fantasies': 64,
    'refinement_candidates': 16, 'fine_fantasies': 2048, 'mean_slots': 8,
    'optimistic_slots': 6, 'paired_SE_multiplier': 2., 'SE_reference': 'coarse_mean_leader',
    'anchors': ['current_EI_max', 'global_legitimate_receipt_IVR_max'],
    'tie_policy': 'lowest_global_ID', 'fill': 'coarse_mean_order',
    'terminal_boundary': 'exact_all_eligible_EI', 'tail': 'all_eligible_full_remaining_to20',
    'return_semantics': 'RB_final_expected_confirmed_best'}
DIAGNOSTIC_CONTRASTS = (
    ('refined24_minus_572', 'Refined old24 - old production (W - 572)'),
    ('416_minus_refined24', 'Historical reference - refined old24 (416 - W)'),
    ('416_minus_572', 'Historical reference - old production (416 - 572)'),
)
ARMS = ("composition_ei", "joint_near_ei", "composition_rollout", "joint_near_rollout")
LABELS = ("Composition EI", "Near structure + EI", "Composition repaired rollout", "Near structure + repaired rollout")
CONTRASTS = (
    ("joint_near_rollout-minus-composition_rollout", "A: Near rollout - composition rollout", -.05),
    ("joint_near_rollout-minus-joint_near_ei", "B: Near rollout - Near EI", -.05),
    ("policy_information_interaction", "J: Structure-by-planning interaction", 0.),
)
OUTCOMES = {
    "resource_rejected_before_development": "predev_resource_stop",
    "numerical_nonpass": "numerical_nonpass",
    "rehearsal_not_started_time_budget": "fake_rehearsal_admission_stop",
    "rehearsal_resource_nonpass": "fake_rehearsal_resource_nonpass",
    "pass": "validation_pass_science_pending",
}


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def verify_policy(value):
    if value != POLICY:
        raise ValueError('Saved policy differs from the registered coarse/refinement factory.')


def diagnostic_report():
    """Describe saved development evidence, never classify favorable effects as a gate."""
    audit, final = audits('diagnostic')
    summary = read(HERE / 'diagnostic_result' / 'output' / 'diagnostic_summary.json')
    if (audit.get('status') != 'pass' or summary.get('completed') is not True
            or summary.get('all_fixed_looks_completed') is not True
            or summary.get('all_structural_checks_pass') is not True
            or summary.get('new_scientific_fields_generated') != 0):
        raise ValueError('Diagnostic requires complete independently verified integrity, not a favorable effect.')
    verify_policy(summary.get('production_policy_frozen_before_diagnostic'))
    looks = summary['looks']
    if [row['fantasies'] for row in looks] != [16384, 65536, 262144]:
        raise ValueError('All three fixed diagnostic prefixes required.')
    for look in looks:
        if set(look['contrasts']) != {key for key, _ in DIAGNOSTIC_CONTRASTS}:
            raise ValueError('All three diagnostic contrasts required.')
        for row in look['contrasts'].values():
            bounds = row['approximate_simultaneous_interval']
            if (not np.isfinite([row['mean'], row['SE'], *bounds]).all()
                    or bounds[0] > bounds[1] or row['independent_pairs'] * 2 != look['fantasies']):
                raise ValueError('Invalid saved diagnostic interval/pair count.')
        a, b, total = [look['contrasts'][key]['mean'] for key, _ in DIAGNOSTIC_CONTRASTS]
        if not np.isclose(a+b, total, rtol=1e-10, atol=1e-12):
            raise ValueError('Saved diagnostic utility decomposition does not close.')
    nominee = summary['independently_refined_old24_nominee']
    lines = ['# Experiment 65: saved-state candidate-selection diagnostic', '',
        'Locust diagnostic job {} has independently verified integrity. All three fixed prefixes completed. '
        'No new scientific dataset field or full optimization episode was generated.'.format(final['job_id']), '',
        'On the unchanged E64 composition-only EI history at count12, independent F16384 refinement '
        'over all24 old shortlist actions nominated W={}. The original nominee is572; historical '
        'reference416 was outside that shortlist. W was frozen before separate paired validation.'.format(nominee), '',
        'These are expected full-remaining-eight-experiment utilities through count20, with EI continuation '
        'and final Rao–Blackwell integration. They are development/numerical evidence, not isolated-step '
        'optimizer-performance metrics or a fresh validation certificate.', '',
        '| Validation worlds | Contrast (positive favors first action) | Mean utility difference | Approximate simultaneous interval |',
        '|---:|---|---:|---|']
    for look in looks:
        for key, label in DIAGNOSTIC_CONTRASTS:
            row = look['contrasts'][key]; lower, upper = row['approximate_simultaneous_interval']
            lines.append('| {} | {} | {:+.8f} | [{:+.8f}, {:+.8f}] |'.format(
                look['fantasies'], label, row['mean'], lower, upper))
    lines += ['', 'Uncertainty uses independent antithetic-pair differences and two-sided Student-t '
        'Bonferroni adjustment across3 contrasts ×3 looks. All looks were computed without favorable '
        'stopping. The third contrast is the sum of the first two, not independent replication.', '',
        'A positive W−572 is consistent with improved simulation selection within the old set. '
        'A positive416−W is consistent with additional coverage value. Both nominees are finite '
        'Monte Carlo approximations: this does not prove that no old24 action could suffice, or '
        'uniquely identify the cause. Intervals spanning zero remain unresolved. No favorable diagnostic gate exists.', '',
        'The single repaired production policy was frozen prospectively: all eligible candidates '
        'receive coarseF64 screening; a deterministic16-action mean/paired-difference-SE/EI/IVR union '
        'receives independent fineF2048 refinement. No forced416 action, changed world or result-driven '
        'repair is permitted. Fresh ten-context validation remains necessary.', '',
        'Audit scope is the prospectively retained raw antithetic-pair paths, all moment statistics, '
        'producing full-block hashes and pair-loss tapes. Unretained branch arithmetic is source/hash-bound; '
        'this is not exhaustive independent replay of all worlds. E64 records remain untouched.', '',
        '![Saved diagnostic differences and all registered looks](diagnostic_results.png)', '']
    save('DIAGNOSTIC_FINDINGS.md', '\n'.join(lines))
    plot_diagnostic(looks)
    public = {'job_id': final['job_id'], 'status': 'integrity_complete_no_favorable_gate',
        'saved_state_sha256': summary['saved_state_sha256'], 'refined_old24_nominee': nominee,
        'old_production_nominee': summary['old_production_nominee'],
        'historical_reference_nominee': summary['historical_reference_nominee'],
        'looks': looks, 'figure': 'diagnostic_results.png', 'new_scientific_fields': 0,
        'conclusion': 'Development-only finite-approximation decomposition; no efficacy or repair certification.'}
    return {'summary': summary, 'audit': audit, 'final': final, 'public': public}


def repair_resource_report(diagnostic):
    receipt = read(HERE / 'repair_resource_admission.json')
    if (receipt.get('status') != 'not_admitted' or receipt.get('policy_id') != POLICY['id']
            or not receipt.get('reason')
            or receipt.get('diagnostic_audit_sha256') != sha256((HERE / 'diagnostic_audit.json').read_bytes()).hexdigest()
            or receipt.get('validation_resource_profile_sha256') != sha256((HERE / 'validation_resource_profile.json').read_bytes()).hexdigest()):
        raise ValueError('Resource-only terminal outcome needs an explicit source-bound rejection receipt.')
    if (HERE / 'validation_final_audit.json').exists() or (HERE / 'science_final_audit.json').exists():
        raise ValueError('Diagnostic-only resource stop contradicts a completed later-stage audit.')
    profile = read(HERE / 'validation_resource_profile.json')
    storage = read(HERE / 'STORAGE_PROFILE.json')
    raw_cap = storage['maximum_raw_output_mib'] * 1024**2
    zip_cap = storage['maximum_returned_zip_mib'] * 1024**2
    raw_bound = profile['output_upper_bound_bytes']; zip_bound = profile['zip_upper_bound_bytes']
    fixture = profile.get('entropy_ZIP_fixture', {})
    zip_stop = zip_bound > zip_cap
    conclusion = ('The diagnostic completed with verified integrity. The repaired policy was not '
        'admitted because its prospective evidence ZIP estimate exceeded the unchanged archive cap. '
        'No fresh validation context or scientific episode ran. This is an evidence-packaging limit, '
        'not a hardware failure or a test of method efficacy.' if zip_stop else
        'The diagnostic completed with verified integrity, but the repaired policy was not admitted '
        'by its prospective time/I/O proof. No fresh validation context or scientific episode ran. '
        'This is feasibility evidence, not an optimizer efficacy failure.')
    lines = ['# Experiment 65: repair resource stop', '', conclusion, '',
        'Recorded reason: ' + receipt['reason'], '',
        '| Retained evidence admission | Bytes | Unchanged cap, bytes |', '|---|---:|---:|',
        '| Literal raw-output bound | {:,} | {:,} |'.format(raw_bound, raw_cap),
        '| Representative coupled ZIP estimate, before final10% cushion | {} | {:,} |'.format(
            format(fixture['empirical_sum_bytes'], ',') if fixture.get('empirical_sum_bytes') is not None else 'not recorded', zip_cap),
        '| Padded prospective ZIP estimate | {:,} | {:,} |'.format(zip_bound, zip_cap), '',
        'The raw bound fits; the prospective compressed estimate does not. The ZIP values are a '
        'source-identical coupled-fixture estimate with padding, not the size of a completed validation '
        'archive or a formal compression guarantee. No archive cap, padding, policy, encoding, retained '
        'evidence layout, seed or numerical tolerance was relaxed after seeing this result.', '',
        'The saved-state diagnostic nominated W={}. At the final registered262144-world prefix:'.format(
            diagnostic['summary']['independently_refined_old24_nominee']), '',
        '| Conditional full-horizon utility contrast | Mean | Approximate simultaneous interval |', '|---|---:|---|']
    for key, label in DIAGNOSTIC_CONTRASTS:
        row = diagnostic['summary']['looks'][-1]['contrasts'][key]
        lo, hi = row['approximate_simultaneous_interval']
        lines.append('| {} | {:+.8f} | [{:+.8f}, {:+.8f}] |'.format(label, row['mean'], lo, hi))
    lines += ['', 'The within-old24 improvement W−572 remains uncertain. Historical416 beats the '
        'independently refined nominee W, but this does not prove that every old24 action is inadequate '
        'or uniquely separate candidate coverage from sampling error. Neither W nor416 is a certified '
        'true optimizer. These are development-only expected remaining-eight-experiment utilities, '
        'not twenty-experiment optimizer-performance results.', '',
        '![Saved diagnostic contrasts at all three registered prefixes](diagnostic_results.png)', '',
        'See DIAGNOSTIC_FINDINGS.md for all prefixes and the audit scope. The repaired all-domain '
        'screening policy did not reach fresh validation, so it remains uncertified. This study gives '
        'no new dataset-condition, structural-information-benefit or physical-transfer conclusion. '
        'No further repair, replacement job or scientific campaign follows automatically.', '']
    save('FINDINGS.md', '\n'.join(lines))
    public = {'experiment_number': 65, 'status': 'repair_resource_stop', 'conclusion': conclusion,
        'diagnostic': diagnostic['public'], 'validation_job_id': None, 'science_job_id': None,
        'scientific_episodes': 0, 'numerical_contexts_recorded': 0, 'resource_admission_receipt': receipt,
        'evidence_admission': {'raw_bound_bytes': raw_bound, 'raw_cap_bytes': raw_cap,
            'coupled_ZIP_estimate_bytes': fixture.get('empirical_sum_bytes'),
            'padded_ZIP_estimate_bytes': zip_bound, 'ZIP_cap_bytes': zip_cap,
            'prospective_estimate_not_completed_validation_archive': True},
        'figure': 'diagnostic_results.png'}
    save_public(public)
    return public


def plot_diagnostic(looks):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 3, figsize=(13.4, 4.8), layout='constrained')
    titles = ('Within old24: W - 572', 'Reference vs refined: 416 - W', 'Total reference gap: 416 - 572')
    for ax, (key, _), title in zip(axes, DIAGNOSTIC_CONTRASTS, titles):
        for i, look in enumerate(looks):
            row = look['contrasts'][key]; lo, hi = row['approximate_simultaneous_interval']
            ax.hlines(i, lo, hi, color='#2474b5', lw=2)
            ax.plot(row['mean'], i, 'o', color='#2474b5')
        ax.axvline(0, color='#777777', lw=1)
        ax.set(yticks=range(3), yticklabels=[format(row['fantasies'], ',') for row in looks],
            xlabel='Expected terminal utility difference', ylabel='Validation worlds', title=title)
        ax.invert_yaxis(); ax.grid(alpha=.2)
    fig.suptitle('Experiment 65: saved-state development diagnostic — not optimization efficacy')
    fig.savefig(HERE / 'diagnostic_results.png', dpi=170); plt.close(fig)


def save(name, text):
    (HERE / name).write_text(text, encoding="utf-8")


def save_public(value):
    save("public_summary.json", json.dumps(value, indent=2, allow_nan=False) + "\n")


def inside(root, relative):
    root = Path(root).resolve()
    path = (root / relative).resolve()
    if not path.is_relative_to(root):
        raise ValueError("Saved evidence path leaves its audited artifact tree.")
    return path


def audits(stage):
    final = read(HERE / (stage + "_final_audit.json"))
    audit = read(HERE / (stage + "_audit.json"))
    if final.get("all_checks_pass") is not True or not final.get("job_id"):
        raise ValueError("Complete source/artifact/scheduler integrity audit and job identity required.")
    if stage == "science":
        if audit.get("status") != "pass":
            raise ValueError("Complete independent scientific audit required.")
    elif audit.get("status") == "not_passed":
        if audit.get("audit_integrity_verified") is not True:
            raise ValueError("A legitimate numerical/resource nonpass still requires verified integrity.")
    elif audit.get("status") != "pass":
        raise ValueError("Independent validation outcome must be pass or audited not_passed.")
    return audit, final


def validation_outcome(summary):
    """Pure classification, including pre-DEV stops with NO state files."""
    for key in ("fixed_fantasies", "fixed_production_fantasies", "chosen_fantasies", "production_fantasies"):
        if summary.get(key) is not None and int(summary[key]) != 2048:
            raise ValueError("Not the registered fixed coarse-F64/fine-F2048 repair experiment.")
    if summary.get("max_science_libraries_by_io", MAX_SCIENCE_LIBRARIES_BY_IO) != MAX_SCIENCE_LIBRARIES_BY_IO:
        raise ValueError("Saved I/O cap differs from the prospective 32-library admission limit.")
    if summary.get("chosen_library_count") not in (None, MAX_SCIENCE_LIBRARIES_BY_IO):
        raise ValueError("Cohort contradicts the prospective combined-I/O exclusion of 64.")
    verify_policy(summary.get("production_policy"))
    phase = summary.get("phase1_status")
    if phase not in OUTCOMES:
        raise ValueError("Missing/unknown Experiment 65 phase1_status: " + str(phase))
    numeric = summary.get("all_numerical_checks_pass") is True
    resource = summary.get("full_rehearsal_all_resource_checks_pass",
                           summary.get("full_fake_rehearsal_passed")) is True
    if phase == "resource_rejected_before_development" and (
            summary.get("development") or summary.get("heldout")):
        raise ValueError("Pre-DEV resource stop contradicts recorded numerical states.")
    if phase == "numerical_nonpass" and numeric:
        raise ValueError("Numerical stop contradicts complete numerical pass.")
    if phase in ("rehearsal_not_started_time_budget", "rehearsal_resource_nonpass", "pass") and not numeric:
        raise ValueError("Fake-rehearsal stage requires a preceding numerical pass.")
    if phase == "pass" and (summary.get("chosen_library_count") != MAX_SCIENCE_LIBRARIES_BY_IO
                           or not resource or len(summary.get("development", [])) != 2
                           or len(summary.get("heldout", [])) != 8):
        raise ValueError("Pass requires all ten checks and a complete resource rehearsal.")
    return OUTCOMES[phase]


def numerical_rows(root, summary):
    rows = []
    for group in ("development", "heldout"):
        for item in summary.get(group, []):
            path = inside(root, item["path"])
            if item.get("sha256") and sha256(path.read_bytes()).hexdigest() != item["sha256"]:
                raise ValueError("Committed numerical state changed.")
            state = read(path)
            certificates = state.get("certifications", {})
            first = certificates.get("2048", certificates.get(2048))
            looks = state.get("looks", [])
            final = looks[-1].get("comparisons", {}) if looks else {}
            value = first or final.get("2048", final.get(2048))
            nomination = read(path.parent / "nominees_before_validation.json")
            verify_policy(state.get("production_policy", nomination.get("production_policy")))
            fine_candidates = nomination["production_fine_candidates"]
            if len(fine_candidates) != 16 or len(set(fine_candidates)) != 16:
                raise ValueError("Production refinement set must have exactly 16 unique actions.")
            nominee = state.get("production_nominees", {}).get("2048")
            reference = state.get("reference_nominee")
            rows.append({"set": group, "model": state["model"], "observed_count": state["observed_count"],
                         "history": "rollout" if "rollout" in item["path"].lower() else "EI",
                         "certified": first is not None, "certificate_or_final_look": value,
                         "production_candidate": nominee, "reference_candidate": reference,
                         "reference_in_production_shortlist": reference in fine_candidates,
                         "look_history": looks,
                         "path": item["path"]})
    return rows


def unrecorded_contexts(rows):
    expected = [("development", model, "EI", 6) for model in ("composition", "near")]
    expected += [("heldout", model, "EI", count) for count in (6, 12, 18)
                 for model in ("composition", "near")]
    expected += [("heldout", model, "rollout", 12) for model in ("composition", "near")]
    present = {(row["set"], row["model"], row["history"], row["observed_count"]) for row in rows}
    return [{"set": group, "model": model, "history": history, "observed_count": count}
            for group, model, history, count in expected if (group, model, history, count) not in present]


def literal_history_events(history):
    """Read unchanged receipts; full decision expansion belongs to the frozen audit."""
    events = history.get("events")
    if (not isinstance(events, list) or len(events) < 6
            or any(not isinstance(event, dict) or "observed_y" not in event for event in events)):
        raise ValueError("Saved scientific history requires literal acquired-property receipts.")
    storage = history.get("decision_payload_storage")
    if storage is None:
        return events, "expanded_history_v0"
    if (storage.get("format") != "canonical_prequery_jsonl_v1"
            or storage.get("line_indexing") != "1-based"):
        raise ValueError("Unsupported declared decision-payload storage format.")
    references = history.get("decisions")
    if (not isinstance(references, list) or any(not isinstance(row, dict) for row in references)
            or len(references) != storage.get("line_count")
            or [row.get("evidence_line_1based") for row in references] != list(range(1, len(references)+1))):
        raise ValueError("Saved decision references do not match the declared canonical line inventory.")
    return events, storage["format"]


def number(value, digits=6):
    return "not recorded" if value is None else format(float(value), "." + str(digits) + "f")


def failed_context_detail(row):
    value = row["certificate_or_final_look"]
    text = ("The failed context was {} {}-history {} at observed count {} ({} experiments remaining). "
            "Production nominated {} and the independent reference nominated {}. At {} validation worlds "
            "({} independent antithetic pairs), mean reference-minus-production full-horizon utility "
            "was {:.8f}, standard error {:.8f}, and the adjusted upper bound {:.8f}, above 0.01. "
            "This is failure to certify the tolerance; a numerical nonpass alone is not proof of "
            "a true deficit exceeding it.").format(row["set"], row["history"], row["model"], row["observed_count"],
                20-row["observed_count"], row["production_candidate"], row["reference_candidate"],
                value["fantasies"], value["independent_pairs"], value["mean_reference_minus_production"],
                value["standard_error"], value["upper"])
    if row["reference_in_production_shortlist"] is False:
        text += (" The reference candidate was absent from the 16-action production refinement set, despite "
                 "all eligible candidates receiving coarse screening. The fixed refinement filter "
                 "excluded it. This implicates filtering, but does not uniquely distinguish coarse "
                 "sampling error, the refinement heuristic, or fine selection error.")
    if row["model"] == "composition":
        text += " This composition-only failure does not show that structural information is harmful."
    return text


def validation_conclusion(outcome, summary):
    if outcome == "predev_resource_stop":
        return ("The 32-library cohort did not pass the registered target-only/combined-job resource admission. "
                "The workflow stopped before DEV; no scientific comparison was launched.")
    if outcome == "numerical_nonpass":
        location = "held-out" if summary.get("heldout") else "DEV preflight"
        return ("The fixed coarse-F64/fine-F2048 repair did not complete the " + location + " numerical gates. "
                "This is numerical approximation evidence, not a twenty-experiment optimizer result.")
    if outcome == "fake_rehearsal_admission_stop":
        return ("Numerical checks passed, but the live remaining-time gate did not admit the entire "
                "same-job fake cohort. No scientific comparison was launched.")
    if outcome == "fake_rehearsal_resource_nonpass":
        return ("Numerical checks passed, but the same-job target full fake cohort did not satisfy "
                "its resource/completeness gates. No scientific comparison was launched.")
    return ("All ten fixed coarse-F64/fine-F2048 repair numerical checks and the complete target fake resource rehearsal "
            "passed. Scientific comparison is pending; this is not optimization-efficacy evidence.")


def versioned_delivery():
    """Read reviewed versioned admission metadata; no compression experiment."""
    original = HERE / 'validation_resource_profile.json'
    original_hash = sha256(original.read_bytes()).hexdigest()
    if original_hash != '125e7e0969041acff436a03ce09063c0dad597c5c11a034c7f90c4ff68cbd886':
        raise ValueError('Original whole128MiB admission must remain byte-identical.')
    old = read(original)
    config = read(HERE / 'validation_config.json'); binding = config['stage_binding']
    profile_path = inside(HERE, binding['resource_profile_path'])
    if sha256(profile_path.read_bytes()).hexdigest() != binding['resource_profile_sha256']:
        raise ValueError('Amended proof differs from reviewed stage configuration.')
    profile = read(profile_path)
    expected = {'archive_format': 'p5_bounded_result_parts_v1',
        'maximum_part_zip_bytes': 128*1024**2, 'max_aggregate_zip_bytes': 256*1024**2,
        'maximum_parts': 5, 'logical_group_bytes': 64*1024**2,
        'inner_rehearsal_max_zip_bytes': 256*1024**2}
    if any(profile.get(key) != value for key, value in expected.items()):
        raise ValueError('Stage delivery bounds differ from the prospective amendment.')
    if old['all_resource_checks_pass'] is not False or profile['all_resource_checks_pass'] is not True:
        raise ValueError('Original nonpass/new admission must remain separate outcomes.')
    return {'original_whole128MiB_admission': 'nonpass', 'original_proof_sha256': original_hash,
        'original_padded_ZIP_estimate_bytes': old['zip_upper_bound_bytes'],
        'amended_proof_sha256': binding['resource_profile_sha256'],
        'amended_aggregate_ZIP_estimate_bytes': profile['zip_upper_bound_bytes'],
        'new_admission': 'prospective_pass_not_scientific_success',
        'HOME_floor_MiB': 384, 'raw_cap_MiB': 256, **expected}


def delivery_paragraph(delivery):
    return ('Delivery chronology: original whole128MiB admission remains NONPASS (padded estimate '
        '{:,}bytes). Before fresh contexts a separately reviewed delivery-only amendment allowed '
        'at most5 parts, each<=128MiB and aggregate<=256MiB, logical groups<=64MiB and HOME '
        'headroom384MiB. The amended estimate{:,}bytes includes the registered multipart metadata '
        'allowance. Actual part/aggregate/inventory guards still apply. Inner rehearsal ZIP bound '
        'is256MiB; raw256MiB/RSS12GiB, policy, seeds, cohort, compute caps and0.01 tolerance are '
        'unchanged. This is prospective transport admission, not a retrospective pass or scientific '
        'result. The exact two-file I/O/lineage whitelist preserves the original diagnostic producer; '
        'six runtime files remain byte-identical. See STORAGE_AMENDMENT.md and versioned receipts.').format(
            delivery['original_padded_ZIP_estimate_bytes'], delivery['amended_aggregate_ZIP_estimate_bytes'])


def recorded_delivery(audit, phase):
    binding = audit.get('independent_delivery_audit')
    if phase == 'validation' and not binding:
        raise ValueError('Validation report requires its independently audited complete delivery.')
    if not binding:
        return None
    path = inside(HERE, binding['file'])
    if sha256(path.read_bytes()).hexdigest() != binding['sha256']:
        raise ValueError('Independent delivery certificate changed.')
    receipt = read(path); parts = receipt['parts']
    if (receipt.get('status') != 'pass' or receipt.get('all_delivery_checks_pass') is not True
            or receipt.get('phase') != phase or len(parts) > 5 or len(parts) < 1
            or any(part['bytes'] > 128*1024**2 for part in parts)
            or sum(part['bytes'] for part in parts) != receipt['aggregate_returned_zip_bytes']
            or receipt['aggregate_returned_zip_bytes'] > 256*1024**2):
        raise ValueError('Saved actual delivery contradicts the reviewed bounds.')
    return {'certificate_file': binding['file'], 'certificate_sha256': binding['sha256'],
        'parts': parts, 'aggregate_returned_zip_bytes': receipt['aggregate_returned_zip_bytes'],
        'logical_files': receipt['logical_files']}


def validation_report():
    audit, final = audits("validation")
    delivery = versioned_delivery()
    actual_delivery = recorded_delivery(audit, 'validation')
    root = HERE / "validation_result" / "output"
    summary = read(root / "validation_summary.json")
    if summary.get("completed") is not True:
        raise ValueError("A complete recorded validation-stage outcome is required.")
    outcome = validation_outcome(summary)
    passed = outcome == "validation_pass_science_pending"
    if passed != (audit["status"] == "pass"):
        raise ValueError("Independent audit contradicts saved stage-one outcome.")
    cohort = summary.get("chosen_library_count")
    if cohort is not None and cohort != MAX_SCIENCE_LIBRARIES_BY_IO:
        raise ValueError("Cohort must respect the prospective 32-library I/O admission.")
    rows = numerical_rows(root, summary)
    unrecorded = unrecorded_contexts(rows)
    rehearsal = None
    if summary.get("full_rehearsal_file"):
        path = inside(root, summary["full_rehearsal_file"])
        if summary.get("full_rehearsal_sha256") and sha256(path.read_bytes()).hexdigest() != summary["full_rehearsal_sha256"]:
            raise ValueError("Same-job fake-rehearsal proof changed.")
        rehearsal = read(path)
    if passed and (cohort != MAX_SCIENCE_LIBRARIES_BY_IO or not rehearsal
                   or rehearsal.get("all_resource_checks_pass") is not True
                   or rehearsal.get("complete_full_cohort_rehearsal") is not True
                   or rehearsal.get("library_count") != cohort
                   or rehearsal.get("fantasies") != 2048
                   or rehearsal.get("completed_episodes") != 4 * cohort):
        raise ValueError("Complete exact-cohort same-policy fake-rehearsal proof required.")
    conclusion = validation_conclusion(outcome, summary)
    checkpoint_label = outcome.replace('_', ' ').upper()
    if passed and (HERE / 'science_final_audit.json').exists():
        _, science_final = audits('science')
        checkpoint_label = 'HISTORICAL VALIDATION CHECKPOINT PASSED; SUBSEQUENT SCIENCE COMPLETED'
        conclusion = ('All ten fixed coarse-F64/fine-F2048 numerical checks and the complete target '
            'fake resource rehearsal passed at the historical validation checkpoint. Subsequent '
            'scientific job{} completed with its independent audit and final integrity checks. '
            'See FINDINGS.md for the scientific results. Validation/rehearsal itself is not '
            'optimization-efficacy evidence.').format(science_final['job_id'])
    lines = [
        "# Experiment 65: target-only fixed coarse-F64/fine-F2048 repair validation", "",
        "Locust job {} completed the reviewed combined stage. Audited outcome: **{}**.".format(
            final["job_id"], checkpoint_label), "", conclusion, "",
        "The all-domain coarse-F64/16-action fine-F2048 repair was fixed prospectively. DEV is a first preflight gate, not tuning or an efficacy "
        "screen. All fields are fresh; Experiment 64's failed gates remain unchanged.", "",
        delivery_paragraph(delivery), "",
        "Before DEV or formal approval, 64 libraries were excluded by the prospective combined-output "
        "I/O bound: it exceeded the unchanged 256-MiB raw cap;32 remained the only admissible cohort. "
        "This is not a 64-library runtime, local-timing, numerical-accuracy or efficacy result. "
        "The delivery amendment is prospective and versioned above.", "",
        "Resource admission uses Locust target timings AND the prospective combined-I/O proof. "
        "Before DEV, the only admissible 32-library cohort "
        "must pass P(L)=120+1.25*L*sum(four eight-copy service times)<=6600 seconds AND the "
        "conservative combined-job estimate<=12000 seconds. No local timing prerequisite or "
        "post-outcome cohort change is allowed.", "",
        "Saved sealed cohort: **{}**. Stop reason: **{}**.".format(
            cohort if cohort is not None else "none", summary.get("stop_reason", "not recorded")), "",
    ]
    profile_alias_count = 0
    profile_deduplication = None
    if summary.get("resource_profile_file"):
        profile = read(inside(root, summary["resource_profile_file"]))
        profile_alias_count = len(profile.get("artifact_aliases", []))
        profile_deduplication = profile.get("deduplication")
        if profile_alias_count and profile_deduplication != "equal_bytes_only_unique_data_retained":
            raise ValueError("Unknown declared timing-profile content-alias layout.")
        by_f = profile.get("by_fidelity", {})
        projections = by_f.get("2048", by_f.get(2048, {})).get("projected_science_seconds", {})
        decisions = summary.get("target_cohort_admission", {})
        lines += ["| Cohort | Target P(L), seconds | Combined maximum-work estimate, seconds | I/O admission | Overall admitted |",
                  "|---:|---:|---:|---|---|"]
        for size in (64, 32):
            decision = decisions.get(str(size), decisions.get(size, {}))
            value = decision.get("projected_rehearsal_seconds",
                                 projections.get(str(size), projections.get(size)))
            admitted = decision.get("eligible")
            io_allowed = size <= MAX_SCIENCE_LIBRARIES_BY_IO
            if not io_allowed and admitted is True:
                raise ValueError("Saved decision admits the prospectively I/O-excluded 64 cohort.")
            overall = ("no (prospective I/O exclusion)" if not io_allowed else
                       ("not recorded" if admitted is None else ("yes" if admitted else "no")))
            lines.append("| {} | {} | {} | {} | {} |".format(
                size, number(value, 2), number(decision.get("combined_worst_case_seconds"), 2),
                "eligible subject to saved proof" if io_allowed else "excluded prospectively: combined I/O bound",
                overall))
        lines += ["", "The target projection is only one admission condition; the saved seal and audit "
                  "also check the remaining numerical-work budget and reserve. The 64 row remains "
                  "I/O-excluded even if its target runtime would fit.", ""]
    lines += [
        "Each context uses independent all-domain F512 broad nomination, F4096 fine nomination on "
        "top 16 union all 16 production-refinement candidates, and separate paired validation. The loss tolerance "
        "is 0.01 native units. Three looks at 16384/65536/262144 worlds use Student-t Bonferroni "
        "adjustment across **all ten contexts times three looks**. Independent antithetic-pair "
        "averages are the uncertainty units; only complete registered prefixes can certify a pass.", "",
        "| Set / history | Model / count | First certificate, or final look (worlds) | Mean reference loss | Adjusted upper | Certified |",
        "|---|---|---:|---:|---:|---|",
    ]
    for row in rows:
        value = row["certificate_or_final_look"] or {}
        worlds = value.get("fantasies")
        lines.append("| {} / {} | {} / {} | {} | {} | {} | {} |".format(
            row["set"], row["history"], row["model"], row["observed_count"],
            "identity" if worlds == 0 else (worlds if worlds is not None else "not recorded"),
            number(value.get("mean_reference_minus_production")), number(value.get("upper")),
            "yes" if row["certified"] else "no"))
    if not rows:
        lines.append("| No numerical context recorded | - | - | - | - | - |")
    lines += [
        "",
        "Recorded contexts: {}/10 (DEV {}/2; held out {}/8). Missing contexts are not passes. "
        "The table preserves first certifications and actual final nonpasses.".format(
            len(rows), len(summary.get("development", [])), len(summary.get("heldout", []))), "",
        "Unrecorded contexts: " + ("; ".join("{set}/{history}/{model}/{observed_count}".format(**item)
                                            for item in unrecorded) if unrecorded else "none") + ".",
        "These are missing screen records, not a claim that every underlying fake field was unopened.", "",
        "The fantasy objective retains all twenty experiments: simulate receipts through count 19, then "
        "integrate the final assay as incumbent+maxEI. Every actual scientific episode still "
        "performs its twentieth synthesis/property assay.", "",
    ]
    if rehearsal:
        lines += ["Same-job target fake rehearsal: resource pass **{}**; complete episodes **{}**; "
                  "wall **{} seconds**. It must match the pre-DEV cohort and same-source repaired policy, "
                  "finish within 6600 seconds and the 12600-second total phase-one cap. Fake episodes "
                  "are resource evidence, not scientific efficacy replications.".format(
                      rehearsal.get("all_resource_checks_pass") is True,
                      rehearsal.get("completed_episodes", "not recorded"),
                      number(rehearsal.get("elapsed_seconds"), 2)), ""]
    else:
        lines += ["No completed full-cohort fake-rehearsal proof was recorded.", ""]
    lines += ["Actual independently audited return: {} physical ZIP parts, totaling{:,}bytes, "
        "reconstructing{:,} logical files. This measured return is smaller than the original "
        "conservative whole-archive estimate. It does not retrospectively change that prospective "
        "128MiB admission nonpass or prove the multipart amendment was necessary for these realized "
        "bytes. The original single-archive delivery was never attempted.".format(
            len(actual_delivery['parts']), actual_delivery['aggregate_returned_zip_bytes'],
            actual_delivery['logical_files']), ""]
    lines += [
        "The reference is finite and approximate. Passing finite contexts does not establish "
        "exhaustive action optimality or uniform policy accuracy. A resource stop, numerical nonpass "
        "or fake-rehearsal failure provides no new full-episode efficacy, physical-transfer or "
        "information-ceiling conclusion. No automatic retry or follow-on follows.", "",
        "Where histories are present, complete pre-query payloads are stored once in canonical JSONL, "
        "with 1-based line/hash references in history.decisions. Literal history.events are unchanged. "
        "The independent audit reconstructs and checks the full commitments; this saved-only report "
        "reads receipts/statistics without importing scientific runtime. No declared stored evidence is dropped. E65 retains raw antithetic-pair paths, all moments, producing full-block hashes and pair-loss tapes; other branch arithmetic is source/hash-bound, not independently replayed exhaustively. "
        "ZIP estimates remain empirical; the actual reviewed multipart hard caps apply.", "",
        "Audit provenance: DIAGNOSTIC_AUDITOR_CORRECTION.md and VALIDATION_AUDITOR_CORRECTION.md "
        "preserve original failed auditor attempts, exact metadata/literal adapter corrections, "
        "regressions and final certificates. No producer output, policy, statistical rule or "
        "threshold was changed to obtain those audit passes. Any certificate-export additions "
        "are metadata only and retain the original successful certificate lineage.", "",
        "The timing profile declares {} exact-byte aliases. Its logical path/content-hash inventory "
        "is independently reconstructible; relative children resolve from original logical episode "
        "directories, not physical canonical parents. This profile-only aliasing does not replace "
        "the scientific/full-fake receipt files or remove unique elapsed summaries.".format(profile_alias_count), "",
        "Evidence: validation_audit.json, validation_final_audit.json, frozen_validation/, saved "
        "validation_summary.json, cohort seal, pair-loss tapes, retained audited fantasy blocks "
        "and any full-rehearsal proof named in that summary.", "",
    ]
    failures = [row for row in rows if not row["certified"]]
    if failures:
        lines += ["Saved failed-context detail", "", failed_context_detail(failures[-1]), ""]
    figure = plot_validation(rows)
    if figure:
        lines += ["![Saved numerical gates and first-certification prefixes](" + figure + ")", "",
                  "This figure displays saved numerical-certification statistics only, not optimization "
                  "performance curves or a new scientific endpoint.", ""]
    save("VALIDATION_FINDINGS.md", "\n".join(lines))
    public = {
        "experiment_number": 65, "status": outcome, "validation_job_id": final["job_id"],
        "science_job_id": None, "fine_fantasies": 2048, "coarse_fantasies": 64, "target_only_resource_eligibility": True,
        "scientific_jobs_started": 0,
        "worker_elapsed_seconds": summary.get("elapsed_seconds"),
        "delivery_version_history": delivery,
        "actual_independently_audited_delivery": actual_delivery,
        "max_science_libraries_by_io": MAX_SCIENCE_LIBRARIES_BY_IO,
        "64_library_exclusion_reason": "prospective_combined_IO_bound_not_runtime_or_accuracy",
        "decision_payload_storage_protocol": "canonical_prequery_jsonl_v1",
        "target_profile_equal_byte_alias_count": profile_alias_count,
        "target_profile_deduplication": profile_deduplication,
        "sealed_libraries": cohort, "scientific_episodes": 0, "episodes": 0,
        "numerical_contexts_recorded": len(rows), "heldout_contexts_recorded": len(summary.get("heldout", [])),
        "all_numerical_checks_pass": summary.get("all_numerical_checks_pass") is True,
        "full_fake_rehearsal_passed": summary.get("full_rehearsal_all_resource_checks_pass",
                                                summary.get("full_fake_rehearsal_passed")) is True,
        "stop_reason": summary.get("stop_reason"), "conclusion": conclusion,
        "independent_validation_outcome": audit["status"], "numerical_contexts": rows,
        "unrecorded_numerical_contexts": unrecorded,
        "figure": figure,
        "failed_context": failures[-1] if failures else None,
        "failure_interpretation": failed_context_detail(failures[-1]) if failures else None,
        "target_cohort_admission": summary.get("target_cohort_admission", {}),
    }
    return {"summary": summary, "audit": audit, "final": final, "outcome": outcome,
            "conclusion": conclusion, "public": public}


def primary_outcomes(primary):
    rows = primary.get("contrasts", {})
    if set(rows) != {key for key, _, _ in CONTRASTS}:
        raise ValueError("All three registered scientific comparisons required.")
    if (primary.get("primary_family_size") != 3 or primary.get("bootstrap_seed") != 2026120703
            or primary.get("practical_delta") != .05
            or not np.allclose(primary.get("approximate_simultaneous_quantiles", []),
                               [1/120, 119/120], rtol=0, atol=1e-15)):
        raise ValueError("Scientific family/seed/quantiles differ from Experiment 65.")
    effects = []
    for key, _, threshold in CONTRASTS:
        row = rows[key]; bounds = np.asarray(row["approximate_simultaneous_interval"], float)
        if (bounds.shape != (2,) or not np.isfinite(bounds).all() or bounds[0] > bounds[1]
                or not np.isfinite(row["mean"]) or row.get("registered_threshold") != threshold):
            raise ValueError("Invalid saved interval/threshold.")
        supported = bool(bounds[1] < threshold)
        if row.get("registered_effect_supported") is not supported:
            raise ValueError("Effect flag contradicts saved bounds.")
        effects.append(supported)
    combined = effects[0] and effects[1]; interaction = effects[2]; specific = combined and interaction
    if (primary.get("both_registered_worthwhile_effects_supported") is not combined
            or primary.get("policy_information_interaction_supported") is not interaction
            or primary.get("ei_specific_interaction_supported") is not specific):
        raise ValueError("Combined/interaction claim flags contradict their gates.")
    return combined, interaction, specific


def baseline_deltas(arms):
    means = {arm: float(arms[arm]["mean_terminal_confirmed_simple_regret"]) for arm in ARMS}
    if not all(np.isfinite(value) for value in means.values()):
        raise ValueError("Saved four-arm means must be finite.")
    return {arm + "-minus-composition_ei": means[arm] - means["composition_ei"]
            for arm in ARMS if arm != "composition_ei"}


def scientific_conclusion(combined, interaction, near_rollout_minus_composition_ei=None):
    if combined and interaction:
        text = ("Both registered worthwhile comparisons passed, and the negative policy-by-structure "
                "interaction passed. This supports the specified combined gain and additional "
                "EI-specific structural increment within this mechanism.")
    elif combined:
        text = ("Both registered worthwhile comparisons passed. The interaction did not establish "
                "the additional EI-specific structural increment; only the combined claim is supported.")
    elif interaction:
        text = ("The worthwhile combined claim was not established. The negative interaction passed, "
                "but interaction alone does not establish worthwhile Near-rollout performance.")
    else:
        text = ("The worthwhile combined claim and additional EI-specific interaction claim were not "
            "established at the registered count-20 endpoint.")
    if near_rollout_minus_composition_ei is not None and near_rollout_minus_composition_ei > 0:
        text += (" However, Near rollout minus composition EI is {:+.6f}: composition EI has lower "
                 "mean terminal regret. This does not show best-baseline superiority or justify adoption.").format(
                     near_rollout_minus_composition_ei)
    return text


def load_science():
    audit, final = audits("science"); root = HERE / "science_result" / "output"
    config = read(HERE / "frozen_science" / "science_config.json")
    records = read(root / "records.json"); summary = read(root / "summary.json")
    primary = read(root / "primary_contrasts.json")
    if (config.get("library_count") != MAX_SCIENCE_LIBRARIES_BY_IO or len(records) != config["expected_episodes"]
            or len(records) != 4*config["library_count"] or config.get("pool_size") != 702
            or config["stage_binding"].get("chosen_fantasies") != 2048):
        raise ValueError("Incomplete/mismatched registered scientific cohort.")
    verify_policy(config.get("production_policy", config.get("settings", {}).get("production_policy")))
    seeds = {row["library_seed"] for row in records}
    if len(seeds) != config["library_count"]:
        raise ValueError("Independent-library count differs from configuration.")
    for arm in ARMS:
        rows = [row for row in records if row["arm"] == arm]
        if len(rows) != len(seeds) or {row["library_seed"] for row in rows} != seeds:
            raise ValueError("Every library needs exactly one episode of every arm.")
    return root, final, config, records, summary, primary, primary_outcomes(primary)


def science_report(validation):
    if validation["outcome"] != "validation_pass_science_pending":
        raise ValueError("Science report requires complete preceding validation/rehearsal pass.")
    root, final, config, records, summary, primary, effects = load_science()
    actual_science_delivery = recorded_delivery(read(HERE / 'science_audit.json'), 'science')
    combined, interaction, specific = effects
    baseline = baseline_deltas(summary["arms"])
    conclusion = scientific_conclusion(combined, interaction,
        baseline["joint_near_rollout-minus-composition_ei"])
    arm_table = []; curves = {arm: [] for arm in ARMS}; optimum_regions = {}; initial_optima = {}
    history_storage_formats = set()
    for arm, label in zip(ARMS, LABELS):
        rows = [row for row in records if row["arm"] == arm]
        mean = summary["arms"][arm]["mean_terminal_confirmed_simple_regret"]
        values = [row["terminal_confirmed_simple_regret"] for row in rows]
        if not np.isclose(mean, np.mean(values), rtol=1e-12, atol=1e-12):
            raise ValueError("Saved arm mean contradicts records.")
        arm_table.append("| {} | {:.6f} | {}/{} |".format(
            label, mean, sum(value == 0. for value in values), len(rows)))
        for row in rows:
            trajectory = read(inside(root, row["trajectory_file"]))
            curve = np.asarray([item["confirmed_simple_regret"] for item in trajectory], float)
            if (len(curve) != 20 or not np.isfinite(curve).all()
                    or not np.isclose(curve[-1], row["terminal_confirmed_simple_regret"])):
                raise ValueError("Complete twenty-count saved trajectories required.")
            curves[arm].append(curve); seed = row["library_seed"]
            if seed not in optimum_regions:
                # Existing audited evaluator array only: no scientific redraw/fitting.
                with np.load(inside(root, row["evaluator_field_file"]), allow_pickle=False) as archive:
                    target = archive["y"]
                optimum_regions[seed] = "A" if int(np.argmax(target)) < 351 else "B"
                history = read(inside(root, row["history_file"]))
                events, storage_format = literal_history_events(history)
                history_storage_formats.add(storage_format)
                initial_optima[seed] = max(event["observed_y"] for event in events[:6]) == float(target.max())
    lowest = min(ARMS, key=lambda arm: summary['arms'][arm]['mean_terminal_confirmed_simple_regret'])
    lowest_label = LABELS[ARMS.index(lowest)]
    lines = [
        "# Experiment 65: full-budget planning and structural information", "",
        "Combined validation/rehearsal job {} was followed by scientific job {}. The study completed "
        "{} full episodes across {} independent generated libraries and 702 candidates, with the repaired coarse-F64/fine-F2048 policy. Each episode performed twenty distinct synthesis/property experiments including "
        "six common initialization experiments.".format(
            validation["final"]["job_id"], final["job_id"], len(records), config["library_count"]),
        "The 32-library size was fixed by prospective combined-I/O bounds before outcomes; 64 was "
        "excluded by output volume, not by target timing or accuracy.",
        delivery_paragraph(validation["public"]["delivery_version_history"]),
        "Validation's actual independently audited return was{:,}bytes across{} parts. The original "
        "128MiB estimate nonpass remains preserved; a smaller realized return does not convert "
        "that historical prospective decision into a pass.".format(
            validation["public"]["actual_independently_audited_delivery"]["aggregate_returned_zip_bytes"],
            len(validation["public"]["actual_independently_audited_delivery"]["parts"])),
        "", "**" + conclusion + "**", "",
        "{} had the lowest observed mean terminal regret. That ordering is descriptive; it does "
        "not establish worthwhile benefit, an EI-specific interaction or superiority to every "
        "baseline.".format(lowest_label), "",
        "| Policy | Mean terminal confirmed simple regret | Finite-pool optima found |",
        "|---|---:|---:|", *arm_table, "",
        "The endpoint is R=max(Y_pool)-max(Y_acquired_after20), lower better. A/B require upper<-0.05; "
        "J requires upper<0. The worthwhile combined claim requires A AND B; the additional "
        "EI-specific structural increment requires A AND B AND J.", "",
        "Saved whole-library paired bootstrap intervals use 20000 shared resamples, linear percentile "
        "limits 1/120 and 119/120, and Bonferroni-adjusted approximate simultaneous 95% coverage for "
        "the **three-comparison family**. This report performs no bootstrap resampling.", "",
        "| Registered comparison | Mean | Approximate simultaneous interval | Threshold | Supported |",
        "|---|---:|---|---:|---|",
    ]
    for key, label, threshold in CONTRASTS:
        row = primary["contrasts"][key]; lower, upper = row["approximate_simultaneous_interval"]
        lines.append("| {} | {:.6f} | [{:.6f}, {:.6f}] | {:.2f} | {} |".format(
            label, row["mean"], lower, upper, threshold,
            "yes" if row["registered_effect_supported"] else "no"))
    unresolved_practical = [key for key, _, threshold in CONTRASTS[:2]
        if primary['contrasts'][key]['approximate_simultaneous_interval'][0] < threshold
        < primary['contrasts'][key]['approximate_simultaneous_interval'][1]]
    if len(unresolved_practical) == 2:
        lines += ['', 'Both practical-effect intervals span the registered−0.05 threshold: neither '
            'worthwhile gain is established or excluded. Their uncertainty also spans zero. The '
            'interaction interval spans zero, so the study does not establish that EI specifically '
            'fails to exploit structure.', '']
    lines += ["", "Descriptive baseline context (saved arm-mean differences, not additional primary gates):", "",
              "| Difference from composition EI | Mean regret difference |", "|---|---:|"]
    for key, value in baseline.items():
        lines.append("| {} | {:+.6f} |".format(key, value))
    lines += [
        "",
        "J=(Near rollout-composition rollout)-(Near EI-composition EI). Negative J alone does not "
        "show worthwhile Near-rollout performance or superiority to the best baseline; harm in "
        "another arm can produce it. Even all gates passing is a registered policy interaction, "
        "not a unique causal explanation. Interpret all four absolute results and curves.", "",
        "An interval spanning its threshold leaves that claim unresolved. Crossing zero is not "
        "equivalence; the 0.05 engineering threshold is not calibrated physical benefit. No earlier "
        "favorable checkpoint rescues count 20.", "",
        "The actual pool optimum is in A for {} libraries and B for {}; all were retained. {}/{} unique "
        "initial contexts already contained it. Arms and simulated futures do not increase the "
        "independent scientific sample count.".format(
            sum(v == "A" for v in optimum_regions.values()), sum(v == "B" for v in optimum_regions.values()),
            sum(initial_optima.values()), len(initial_optima)), "",
        "![Experiment 65 complete curves and three terminal comparisons](planning_results.png)", "",
        "Complete count curves are secondary. All arms share exact realized Y and the correct known "
        "property prior; structure arrives only after committing each counted material. No unselected "
        "actual Y/S enters planning. Target-only admission and the same-job full fake proof are in "
        "VALIDATION_FINDINGS.md.", "",
        "This noiseless scalar-information Gaussian mechanism has a fixed mean gap, geometry, start "
        "and known hyperparameters. It does not establish universal dataset conditions, raw-spectrum "
        "encoder performance or physical XRD transfer. Negative approximate rollout does not provide "
        "an information-theoretic ceiling. Do not claim best-baseline superiority if Near rollout "
        "loses to composition EI. Experiment 64 and older failed gates remain unchanged.", "",
        "The result informs a proposed next dataset-condition question, not automatic execution. "
        "No extra cohort, changed threshold, economics study or additional job follows.", "",
        "Auditor provenance is retained in DIAGNOSTIC_AUDITOR_CORRECTION.md, "
        "VALIDATION_AUDITOR_CORRECTION.md, VALIDATION_CERTIFICATE_POLICY_EXPORT.md and the final independent certificates. Original failed "
        "auditor receipts, exact adapter/export corrections and unaugmented successful certificates "
        "remain preserved. These reporting/metadata corrections changed no experiment, recorded "
        "observation, acquisition, seed, statistical rule or scientific threshold.", "",
        "Commitment storage is lossless: original full pre-query JSONL payloads are retained once, "
        "and history decisions reference their 1-based line and hash. Receipt events remain literal. "
        "The frozen independent audit checks expansion/roundtrip and all source hashes; this report "
        "does not resolve commitments into a new model or redraw any field. The 32-library cap and "
        "raw hard cap remains unchanged; the separate prospective multipart amendment is recorded "
        "above rather than attributed to lossless deduplication.", "",
        "Exact-byte aliases are confined to the earlier timing-profile evidence, with logical "
        "inventory and hashes checked by the independent audit. The scientific/full-fake episode "
        "trees are not byte-aliased; their decision payload references are the separate lossless "
        "canonical-JSONL layout.", "",
        "Evidence: frozen_validation/, frozen_science/, both independent audits and final "
        "source/artifact/scheduler audits, and complete saved records, histories, trajectories, "
        "source innovations and the retained raw-pair fantasy witnesses. Full-block hashes do not constitute independent arithmetic replay of every branch.", "",
    ]
    if actual_science_delivery:
        lines += ['Actual scientific delivery: {} independently audited ZIP parts, {:,} aggregate '
            'bytes, reconstructing{:,} logical files. Delivery integrity is separate from the '
            'scientific effect gates above.'.format(len(actual_science_delivery['parts']),
                actual_science_delivery['aggregate_returned_zip_bytes'], actual_science_delivery['logical_files']), '']
    save("FINDINGS.md", "\n".join(lines)); plot_results(curves, primary)
    public = {
        "experiment_number": 65, "status": "science_complete",
        "validation_job_id": validation["final"]["job_id"], "science_job_id": final["job_id"],
        "episodes": len(records), "scientific_episodes": len(records), "libraries": config["library_count"],
        "fine_fantasies": 2048, "coarse_fantasies": 64, "target_only_resource_eligibility": True, "conclusion": conclusion,
        "delivery_version_history": validation["public"]["delivery_version_history"],
        "actual_validation_delivery": validation["public"]["actual_independently_audited_delivery"],
        "actual_science_delivery": actual_science_delivery,
        "max_science_libraries_by_io": MAX_SCIENCE_LIBRARIES_BY_IO,
        "64_library_exclusion_reason": "prospective_combined_IO_bound_not_runtime_or_accuracy",
        "decision_payload_storage_protocol": "canonical_prequery_jsonl_v1",
        "observed_history_storage_formats": sorted(history_storage_formats),
        "target_profile_equal_byte_alias_count": validation["public"].get("target_profile_equal_byte_alias_count", 0),
        "scientific_history_byte_aliasing": False,
        "worthwhile_combined_claim_supported": combined,
        "negative_policy_information_interaction_supported": interaction,
        "EI_specific_structural_increment_supported": specific,
        "primary_comparison_family_size": 3, "bootstrap_quantiles": [1/120, 119/120],
        "practical_delta_native": .05, "arms": summary["arms"], "primary_contrasts": primary["contrasts"],
        "descriptive_baseline_mean_differences": baseline,
        "initial_optimum_contexts": int(sum(initial_optima.values())),
        "optimum_region_counts": {region: sum(v == region for v in optimum_regions.values()) for region in ("A", "B")},
        "figure": "planning_results.png",
        "inference_scope": "Conditional known-prior Gaussian mechanism; no universal or physical-transfer claim.",
    }
    save_public(public); return public


def plot_validation(rows):
    """Plot saved certification means/upper bounds; never optimizer trajectories."""
    visible = [row for row in rows if row.get("certificate_or_final_look")]
    if not visible:
        return None
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(13.4, 5.4), layout="constrained")
    labels = []
    for index, row in enumerate(visible):
        value = row["certificate_or_final_look"]
        color = "#26735e" if row["certified"] else "#b16a26"
        axes[0].hlines(index, value["mean_reference_minus_production"], value["upper"], color=color, lw=2)
        axes[0].plot(value["mean_reference_minus_production"], index, "o", color=color)
        axes[0].plot(value["upper"], index, "|", color=color, ms=12, mew=2)
        labels.append("{} {} / {} / count {}".format(
            "DEV" if row["set"] == "development" else "Held out", row["history"],
            "Comp" if row["model"] == "composition" else "Near", row["observed_count"]))
    axes[0].axvline(.01, color="#b33d3d", ls="--", label="Pass requires upper <=0.01")
    axes[0].axvline(0, color="#888888", lw=.7)
    axes[0].set(yticks=range(len(labels)), yticklabels=labels,
                xlabel="Reference - production expected terminal utility",
                title="Recorded gates: {}/10\nDot: mean; cap: adjusted upper bound".format(len(visible)))
    axes[0].invert_yaxis(); axes[0].legend(fontsize=8); axes[0].grid(alpha=.2)
    failures = [row for row in visible if not row["certified"]]
    if failures:
        failed = failures[-1]
        values = [look["comparisons"].get("2048", look["comparisons"].get(2048))
                  for look in failed["look_history"]]
        worlds = [value["fantasies"] for value in values]
        axes[1].plot(worlds, [value["mean_reference_minus_production"] for value in values],
                     "o-", color="#b16a26", label="Saved mean loss")
        axes[1].plot(worlds, [value["upper"] for value in values], "s-", color="#6b568c",
                     label="Saved adjusted upper")
        axes[1].axhline(.01, color="#b33d3d", ls="--", label="0.01 numerical tolerance")
        axes[1].set_xscale("log", base=2)
        axes[1].set_xticks(worlds, [format(value, ",") for value in worlds])
        axes[1].set(xlabel="Validation worlds (independent pairs = worlds/2)",
                    ylabel="Reference - production expected terminal utility",
                    title="Held-out {} at count {}\nRegistered validation prefixes".format(
                        failed["model"], failed["observed_count"]))
        axes[1].legend(fontsize=8); axes[1].grid(alpha=.2)
    else:
        axes[1].axis("off")
        axes[1].text(.05, .5, "No failed recorded numerical context.\nThese are certification checks, not BO results.",
                     transform=axes[1].transAxes)
    fig.suptitle("Experiment 65: saved numerical fidelity only - no optimization-performance result", fontsize=11)
    name = "validation_results.png"
    fig.savefig(HERE / name, dpi=170); plt.close(fig)
    return name


def plot_results(curves, primary):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(13.4, 5.1), layout="constrained")
    for arm, label, color in zip(ARMS, LABELS, ("#343434", "#30836b", "#9c6b36", "#2474b5")):
        axes[0].plot(np.arange(1, 21), np.mean(curves[arm], axis=0), label=label, color=color, lw=2)
    axes[0].set(xlabel="Synthesis/property experiment count", ylabel="Mean confirmed simple regret",
                xlim=(1, 20), title="Experiment 65: complete episodes")
    axes[0].legend(fontsize=8); axes[0].grid(alpha=.2)
    axes[1].axvline(0, color="#666666", lw=1)
    labels = []
    for index, (key, label, threshold) in enumerate(CONTRASTS):
        row = primary["contrasts"][key]; lo, hi = row["approximate_simultaneous_interval"]
        axes[1].hlines(index, lo, hi, color="#2474b5", lw=2)
        axes[1].plot(row["mean"], index, "o", color="#2474b5")
        axes[1].plot([threshold, threshold], [index-.23, index+.23], color="#b34b40", lw=2,
                     label="Row's registered threshold" if index == 0 else None)
        labels.append(label)
    axes[1].set(yticks=range(3), yticklabels=labels, xlabel="Terminal regret contrast",
                title="Three registered count-20 comparisons\nThresholds: A/B=-0.05; J=0")
    axes[1].invert_yaxis(); axes[1].legend(fontsize=8); axes[1].grid(alpha=.2)
    fig.savefig(HERE / "planning_results.png", dpi=170); plt.close(fig)


def interim_report(validation):
    title = ("Experiment 65: validation passed, science pending"
             if validation["outcome"] == "validation_pass_science_pending"
             else "Experiment 65: stopped before scientific comparison")
    text = "# " + title + "\n\n" + validation["conclusion"] + "\n\n"
    text += "Locust validation job {} has a completed integrity audit and independently verified numerical outcome.\n\n".format(
        validation["final"]["job_id"])
    text += ("See VALIDATION_FINDINGS.md for audited gate outcomes, recorded and unrun contexts, "
             "target-only admission and any same-job full fake proof. ")
    text += ("The scientific comparison is pending, with zero completed scientific episodes. "
             if validation["outcome"] == "validation_pass_science_pending" else
             "The bounded workflow ended before the scientific comparison. ")
    text += "No efficacy conclusion, automatic retry or follow-on experiment follows.\n"
    text += "\n" + delivery_paragraph(validation["public"]["delivery_version_history"]) + "\n"
    summary = validation["summary"]
    if validation["public"].get("failure_interpretation"):
        text += "\n" + validation["public"]["failure_interpretation"] + "\n"
    text += "\nRecorded checks: DEV {}/2 and held out {}/8; {} later contexts are unrecorded.\n".format(
        len(summary.get("development", [])), len(summary.get("heldout", [])),
        len(validation["public"]["unrecorded_numerical_contexts"]))
    admission = summary.get("target_cohort_admission", {}).get("32", {})
    if admission:
        text += ("\nThe selected 32-library target projection was {:.2f} seconds and the combined-job "
                 "estimate {:.2f} seconds; its resource admission passed. The separate 64-library "
                 "candidate remained prospectively I/O-excluded, not rejected by this numerical result.\n").format(
                     admission["projected_rehearsal_seconds"], admission["combined_worst_case_seconds"])
    if validation["public"].get("figure"):
        text += "\n![Saved numerical certification checks](" + validation["public"]["figure"] + ")\n\n"
        text += "This is a saved numerical-gate figure, not policy-performance curves.\n"
    save("FINDINGS.md", text); save_public(validation["public"]); return validation["public"]


def main():
    diagnostic = diagnostic_report()
    if (HERE / "repair_resource_admission.json").exists():
        result = repair_resource_report(diagnostic)
        print(json.dumps({"experiment_number": 65, "status": result["status"]}))
        return
    if not (HERE / "validation_final_audit.json").exists():
        print(json.dumps({"experiment_number": 65, "status": "diagnostic_complete_validation_pending"}))
        return
    pending_summary = read(HERE / 'validation_result' / 'output' / 'validation_summary.json')
    if pending_summary.get('phase1_status') == 'pass' and not (HERE / 'science_final_audit.json').exists():
        print(json.dumps({'experiment_number': 65, 'status': 'validation_pass_science_pending',
            'final_reports_written': False}))
        return
    validation = validation_report()
    validation["public"]["diagnostic"] = diagnostic["public"]
    result = (science_report(validation) if (HERE / "science_final_audit.json").exists()
              else interim_report(validation))
    result["diagnostic"] = diagnostic["public"]
    save_public(result)
    print(json.dumps({"experiment_number": 65, "status": result["status"],
                      "validation_job_id": result["validation_job_id"],
                      "science_job_id": result.get("science_job_id")}, allow_nan=False))


if __name__ == "__main__":
    main()
