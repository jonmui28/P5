"""Report already-scored diagnostics; no fitting, generation or new selection."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    output = HERE / 'result/output'
    diagnostics = json.loads((output / 'diagnostics.json').read_text())
    summary = json.loads((output / 'summary.json').read_text())
    audit = json.loads((HERE / 'final_audit.json').read_text())
    if not audit['all_checks_pass']:
        raise ValueError('Passing final source/resource audit required.')
    gate = diagnostics['preregistered_decision_gate']
    lines = ['# Representation and candidate-selection findings', '',
        f"Locust job {audit['job_id']} completed. All {len(audit['checks'])} final source, input, output and resource checks passed.", '',
        'The registered synthetic mechanism and measured transfer gates both '
        'failed. Retaining all channels did not consistently improve the single '
        'candidate selected by the tested small-sample GP. This does not support '
        'a compression-only rescue or escalation to a paid BO campaign under '
        'this protocol. It does not establish that spectra lack useful information.', '',
        '## Saved E54 audit', '',
        'The saved audit reproduced all 160 original selected outcomes without refitting. '
        'Oracle spectral scores improved EI top-decile recall from 0.383 to 0.437, '
        'while mean selected improvement fell from 0.745 to 0.319 mT. '
        'Selected mean errors remained negative in aggregate; broad overoptimism '
        'was not established. This motivated selected-one outcomes as the new primary endpoint.', '',
        '## Registered primary gates', '',
        f"- Clean/nonleading synthetic mechanism gate: **{gate['synthetic_mechanism_gate']}**.",
        f"- Reused measured FeCoNi transfer gate: **{gate['measured_single_archive_engineering_gate']}**.",
        f"- Both gates support considering a further design: **{gate['recommendation_to_consider_further_design']}**.",
        '- Automatic BO escalation: **False**.', '',
        'At ten training labels, the full-spectrum model must beat both composition '
        'and two-PC models by at least 0.01 of target range in eligible selection gap, '
        'and improve mean realized improvement. The synthetic gate additionally '
        'requires favorable directions in at least two of three source-dependent '
        'clean seeds. These are descriptive engineering flags, not significance tests.', '',
        '## Ten-label primary comparisons', '',
        'Negative gap deltas and positive realized-improvement gains favor the full-spectrum model. '
        'The gap is measured against the best eligible candidate without clipping '
        'at the incumbent. Improvements are clipped at zero relative to the observed incumbent.', '',
        '| Dataset | Comparator | Selection-gap delta (% target range) | Realized-improvement gain (native units) |',
        '|---|---|---:|---:|']
    for name, cells in summary.items():
        for comparison in ['composition', 'pca2']:
            item = cells['10']['contrasts']['full_spectrum-minus-' + comparison]
            lines.append(f"| {name} | {comparison} | {100*item['normalized_selected_candidate_gap']['mean']:+.3f}% | {item['realized_improvement']['mean']:+.6f} |")
    lines += ['', 'Native units are dimensionless synthetic units for generated datasets '
              'and mT for measured coercivity. Raw differences across those units are not pooled.', '',
              'Clean equal-seed aggregate contrasts:', '',
              '```json', json.dumps(gate['clean_equal_seed_weight_aggregate_contrasts'], indent=2), '```', '',
              '## Six-label secondary comparisons', '',
              '| Dataset | Comparator | Selection-gap delta (% target range) | Realized-improvement gain (native units) |',
              '|---|---|---:|---:|']
    for name, cells in summary.items():
        for comparison in ['composition', 'pca2']:
            item = cells['6']['contrasts']['full_spectrum-minus-' + comparison]
            lines.append(f"| {name} | {comparison} | {100*item['normalized_selected_candidate_gap']['mean']:+.3f}% | {item['realized_improvement']['mean']:+.6f} |")
    measured_means = summary['measured-feco-coercivity']['10']['means']
    clean_names = [name for name in summary if name.startswith('synthetic-') and name.endswith('-clean')]
    prediction_gains = sum(summary[name]['10']['means']['full_spectrum']['heldout_rmse'] < summary[name]['10']['means']['pca2']['heldout_rmse'] for name in clean_names)
    lines += ['', '## Prediction versus chosen-one outcomes', '',
              f'The full-spectrum model has lower average RMSE than two PCs in {prediction_gains}/{len(clean_names)} '
              'clean synthetic seeds at ten labels. On the measured archive, RMSE is '
              f"{measured_means['full_spectrum']['heldout_rmse']:.4f} mT with full spectra, "
              f"{measured_means['pca2']['heldout_rmse']:.4f} mT with two PCs, and "
              f"{measured_means['composition']['heldout_rmse']:.4f} mT with composition alone. "
              'These prediction gains did not satisfy the selected-one benefit gates.', '',
              'The measured endpoints are mixed: full spectra slightly improve realized '
              'improvement against composition while worsening average eligible selection gap; '
              'against two PCs the small gap gain accompanies lower realized improvement. '
              'This is mathematically consistent because improvement is clipped at each '
              'case\'s incumbent while selection gap is not. A failed combined gate is '
              'not a claim of worse performance on every metric.', '',
              '## What this study establishes', '',
              'All three predictors use a new common dimension-generic GP family. '
              'Its two-PC arm shares a representation type with historical P5, '
              'but does not reproduce the earlier mixture/function-network model. '
              'All transforms and hyperparameter choices use training data only, '
              'including within leave-one-out tuning folds. All selections are '
              'globally sealed before held-out scoring.', '',
              'All eligible candidate spectra are unpaid oracle information. This '
              'isolates representation under the tested model; it is not an '
              'operational missing-spectrum policy or matched-cost BO result. '
              'No full BO episode, new physical assay or independent material '
              'library was produced. The three synthetic seeds and all starts '
              'depend on the same reused FeCoNi source. Synthetic property maps '
              'remain assumptions, and measured label noise/costs are unknown.', '',
              'A negative result does not prove that spectra contain no useful '
              'information: sample size, kernel/regularization and target '
              'assumptions remain possible limitations. A positive synthetic '
              'result alone does not establish measured-data utility.', '',
              '## Artifacts', '',
              '- `e54-saved-audit/E54_RANKING_AUDIT.md`: original-model audit.',
              '- `DESIGN.md` and `review_approval.json`: frozen protocol and source review.',
              '- `result/output/diagnostics.json`: registered gates and integrity checks.',
              '- `result/output/summary.json`: all predictive, ranking and chosen-one summaries.',
              '- `result/output/records.json`: all 1,344 model-case results.',
              '- `result/output/global_predictions_seal_before_truth.json`: sealed case packets.',
              '- `final_audit.json`: exact source/input/output and terminal resource checks.', '']
    (HERE / 'FINDINGS.md').write_text('\n'.join(lines), encoding='utf-8')


if __name__ == '__main__':
    main()
