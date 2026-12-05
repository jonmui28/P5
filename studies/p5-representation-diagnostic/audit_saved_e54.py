"""Post-hoc ranking audit of sealed E54 vectors: no model fits or policy runs."""
from hashlib import sha256
from io import BytesIO
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.stats import rankdata


SOURCE_SHA = '868eb94a5e7a55be736e30076217c8b0d06a455068a95c2233860d9a8131cf16'
RESPONSE_SHA = '5137d0fdd8641da3920c8db7c910b795a7bccd0a6c10aee81bcafd25f674d1ad'
SELECTORS = ['composition_ei', 'mixed_forecast_ei', 'mixed_oracle_ei',
             'nonlinear_forecast_ei', 'nonlinear_oracle_ei']


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def checked(base, commit, pins):
    root = Path(base).resolve()
    target = (root/commit['file']).resolve()
    if not target.is_relative_to(root) or digest(target) != commit['sha256']:
        raise ValueError('Saved constituent path/hash differs: '+commit['file'])
    pins[commit['file']] = commit['sha256']
    return target


def top_weights(score, k):
    """Fractional membership gives exactly k selections under uniform cutoff ties."""
    values = np.asarray(score, float)
    if values.ndim != 1 or not np.isfinite(values).all() or not 1 <= k <= len(values):
        raise ValueError('Invalid finite ranking vector/top-k size.')
    threshold = np.sort(values)[-k]
    above = values > threshold
    tied = values == threshold
    weights = above.astype(float)
    weights[tied] = (k-int(above.sum()))/int(tied.sum())
    return weights


def rank_correlation(left, right):
    a, b = rankdata(left), rankdata(right)
    if np.std(a) == 0 or np.std(b) == 0:
        return None
    return float(np.corrcoef(a, b)[0, 1])


def ranking_metrics(mean, variance, ei, ranking, truth, incumbent, selected):
    mean, variance, ei, ranking, truth = [np.asarray(v, float) for v in (mean, variance, ei, ranking, truth)]
    n = len(truth)
    if (n < 2 or any(v.shape != (n,) or not np.isfinite(v).all() for v in (mean, variance, ei, ranking, truth))
            or np.any(variance < -1e-10) or not 0 <= selected < n):
        raise ValueError('Invalid saved ranking vectors.')
    if int(np.argmax(ranking)) != selected:
        raise ValueError('Committed selected candidate differs from saved stable argmax.')
    improvement = np.maximum(truth-incumbent, 0.)
    selected_y = float(truth[selected]); realized = float(improvement[selected])
    k = int(np.ceil(.10*n))
    true_top = top_weights(truth, k)
    rank = rankdata(-truth, method='average')
    greedy = int(np.argmax(mean))
    max_ids = truth == truth.max()
    max_ranking = float(np.max(ranking))
    near = np.abs(ranking-max_ranking) <= 1e-12*max(1., float(np.max(np.abs(ranking))))
    result = {
        'eligible_count': n, 'top_decile_k': k, 'strict_improver_count': int(np.sum(truth > incumbent)),
        'selected_value': selected_y, 'selected_realized_improvement': realized,
        'available_improvement': float(improvement.max()),
        'selected_opportunity_regret': float(improvement.max()-realized),
        'selected_true_midrank': float(rank[selected]),
        'selected_true_midrank_percentile': float(1-(rank[selected]-1)/(n-1)),
        'selected_mean_error': float(mean[selected]-selected_y),
        'selected_predicted_mean_improvement': float(max(mean[selected]-incumbent, 0.)),
        'selected_raw_ei': float(ei[selected]),
        'selected_ei_minus_realized_improvement': float(ei[selected]-realized),
        'selected_predictive_sd': float(np.sqrt(max(variance[selected], 0.))),
        'greedy_mean_position': greedy,
        'greedy_mean_realized_improvement': float(improvement[greedy]),
        'greedy_mean_opportunity_regret': float(improvement.max()-improvement[greedy]),
        'exact_ei_argmax_tie_count': int(np.sum(ranking == max_ranking)),
        'near_ei_argmax_count_relative_1e_12': int(near.sum()),
        'positive_improvement_exists': bool(np.any(improvement > 0)),
    }
    for name, scores in [('ei', ranking), ('mean', mean)]:
        weights = top_weights(scores, k)
        ranks = rankdata(-scores, method='average')
        result[name+'_top_decile_recall_fractional_ties'] = float(np.dot(weights, true_top)/k)
        result[name+'_spearman_vs_property'] = rank_correlation(scores, truth)
        result[name+'_spearman_vs_realized_improvement'] = rank_correlation(scores, improvement)
        result[name+'_true_best_mean_predicted_midrank'] = float(ranks[max_ids].mean())
    return result


def describe(values):
    valid = [v for v in values if v is not None]
    if not valid:
        return {'valid_cases': 0, 'mean': None, 'median': None}
    array = np.asarray(valid, float)
    return {'valid_cases': len(array), 'mean': float(array.mean()), 'median': float(np.median(array)),
            'minimum': float(array.min()), 'maximum': float(array.max())}


def run(step_dir, source_npz, output_dir):
    base, output = Path(step_dir), Path(output_dir)
    if output.exists():
        raise ValueError('Preserve prior audit; output already exists.')
    response_path = base/'response.json'
    if digest(response_path) != RESPONSE_SHA:
        raise ValueError('E54 response differs from its completed observation certificate.')
    response = read(response_path)
    decision = response['primary_decision']
    if (decision['source_archive_sha256'] != SOURCE_SHA or decision['target_units'] != 'mT'
            or decision['selectors'] != SELECTORS or decision['dependent_starting_cases'] != 32
            or not decision['all_global_seals_verified']):
        raise ValueError('E54 identity or completed seal record differs.')
    pins = {'response.json': RESPONSE_SHA}
    metadata = read(checked(base, response['metadata_commit'], pins))
    choices = read(checked(base, response['acquisition_commit'], pins))['cases']
    histories = read(checked(base, response['history_commit'], pins))
    checked(base, response['decision_commit'], pins)
    for name in ['initial_query_log', 'oracle_grant_log', 'global_choice_seal', 'global_history_seal',
                 'postseal_diagnostics', 'e52_reference_check']:
        checked(base, metadata[name], pins)
    if set(choices) != {str(i) for i in range(32)} or len(histories) != 160 or len(response['rows']) != 160:
        raise ValueError('E54 case/selector inventory differs.')
    # All these labels are the same previously scored E54 archive. No source XRD,
    # composition or new truth is decoded; this is post-commit evaluator scoring.
    raw = Path(source_npz).read_bytes()
    if sha256(raw).hexdigest() != SOURCE_SHA:
        raise ValueError('Existing E54 evaluation archive fingerprint differs.')
    with np.load(BytesIO(raw), allow_pickle=False) as archive:
        truth = np.asarray(archive['y'], dtype=float)
    if truth.shape != (921,) or not np.isfinite(truth).all():
        raise ValueError('Saved evaluation labels malformed.')
    rows = []
    for start in range(32):
        case = choices[str(start)]
        public = read(checked(base, case['initial_model'], pins))
        checked(base, case['forecast_packet'], pins)
        packet_path = checked(base, case['prediction_packet'], pins)
        initial = np.asarray(case['initial'], int)
        if (initial.shape != (6,) or len(np.unique(initial)) != 6
                or public['start'] != start or public['initial'] != initial.tolist()
                or public['initial_y'] != truth[initial].tolist()):
            raise ValueError('E54 initial observation identity differs.')
        with np.load(packet_path, allow_pickle=False) as saved:
            packet = {key: saved[key] for key in ['selector_names', 'eligible_indices', 'predictive_mean',
                      'predictive_variance', 'ei_scores', 'ranking_scores', 'action_costs', 'incumbent']}
        ids = packet['eligible_indices']
        incumbent = float(packet['incumbent'])
        if (packet['selector_names'].tolist() != SELECTORS or ids.tolist() != sorted(set(range(921))-set(initial))
                or incumbent != float(truth[initial].max()) or packet['ei_scores'].shape != (5, 915)
                or not np.array_equal(packet['ranking_scores'], packet['ei_scores']/packet['action_costs'][:, None])):
            raise ValueError('E54 eligible order, incumbent, selectors or saved scores differ.')
        for index, selector in enumerate(SELECTORS):
            selected_id = case['choices'][selector]['candidate']
            position = int(np.flatnonzero(ids == selected_id)[0])
            matches = [r for r in histories if r['start'] == start and r['selector'] == selector]
            scored = [r for r in response['rows'] if r['start'] == start and r['selector'] == selector]
            if len(matches) != 1 or len(scored) != 1:
                raise ValueError('E54 history/response keys are duplicated or missing.')
            history, old = matches[0], scored[0]
            if (history['selected_candidate'] != selected_id or old['selected_candidate'] != selected_id
                    or history['records'] != old['records'] or history['initial'] != initial.tolist()
                    or len(history['records']) != 7):
                raise ValueError('E54 selected/initial histories differ.')
            for record in history['records']:
                if record['values'][0] != float(truth[record['candidate']]):
                    raise ValueError('E54 saved receipt differs from post-seal evaluation labels.')
            metrics = ranking_metrics(packet['predictive_mean'][index], packet['predictive_variance'][index],
                                      packet['ei_scores'][index], packet['ranking_scores'][index],
                                      truth[ids], incumbent, position)
            expected_regret = float(truth.max()-max(incumbent, truth[selected_id]))
            if (abs(expected_regret-old['confirmed_regret_property_units']) > 1e-12
                    or abs(metrics['selected_realized_improvement']-old['observed_improvement_property_units']) > 1e-12):
                raise ValueError('E54 post-hoc reproduction differs from official outcome.')
            metrics['greedy_mean_candidate'] = int(ids[metrics.pop('greedy_mean_position')])
            rows.append({'start': start, 'selector': selector, 'selected_candidate': selected_id,
                         'initial_incumbent': incumbent, 'confirmed_regret': expected_regret, **metrics})
    excluded = {'start', 'selector', 'selected_candidate', 'greedy_mean_candidate'}
    summaries = {selector: {key: describe([row[key] for row in rows if row['selector'] == selector])
                           for key in rows[0] if key not in excluded} for selector in SELECTORS}
    paired = {}
    for label, forecast, oracle in [('main', 'mixed_forecast_ei', 'mixed_oracle_ei'),
                                    ('secondary_nonlinear', 'nonlinear_forecast_ei', 'nonlinear_oracle_ei')]:
        left = [r for r in rows if r['selector'] == forecast]
        right = [r for r in rows if r['selector'] == oracle]
        metrics = {}
        for key in rows[0]:
            if key in excluded:
                continue
            differences = [None if a[key] is None or b[key] is None else float(b[key])-float(a[key])
                           for a, b in zip(left, right)]
            metrics[key] = describe(differences)
            valid = np.asarray([v for v in differences if v is not None], float)
            metrics[key].update({'negative': int(np.sum(valid < -1e-12)), 'zero_tolerance_1e_12': int(np.sum(np.abs(valid) <= 1e-12)),
                                 'positive': int(np.sum(valid > 1e-12))})
        paired[label] = {'contrast': 'oracle minus forecast', 'metrics': metrics}
    report = {'schema_version': 'e54_saved_ranking_audit_v1', 'scientific_starts_added': 0,
              'model_fits': 0, 'source_archive_sha256': SOURCE_SHA, 'input_sha256': pins,
              'audit_source_sha256': digest(__file__), 'case_count': 32, 'selector_count': 5,
              'case_selector_count': len(rows), 'selector_summary': summaries, 'paired_contrasts': paired,
              'cases': rows, 'definitions': {
                  'ties': 'Exact stored-value ties use average ranks. Top-k cutoff ties use fractional uniform membership summing to k; recall is sum(predicted_membership*true_membership)/k. Original EI stable argmax preserved; near-ties separately reported.',
                  'ranking': 'Use sealed EI/cost ranking vectors directly; never reconstruct mixture EI from Gaussian moments. Cost is constant over candidates within each selector.',
                  'top_decile': 'ceil(0.10*eligible_count), using archived property values for scoring only',
                  'overoptimism': 'selected posterior mean minus selected archived value; EI minus realized improvement is a descriptive expectation-versus-one-realization difference, not a proper calibration score',
                  'opportunity_regret': 'maximum eligible positive improvement minus selected positive improvement',
                  'spearman': 'Average exact-tie ranks; undefined constant-vector correlations are null and excluded, with valid counts reported',
              }, 'limits': 'Post-hoc descriptive scoring of 32 dependent starts on one reused FeCoNi archive. Actual candidate spectra are unpaid oracle information in oracle selectors. Shadow mean choices are scoring-only, not executed policies. No significance claims, new physical truth, refits, outcome-driven retuning or independent physical validation.'}
    output.mkdir(parents=True)
    (output/'audit.json').write_text(json.dumps(report, indent=2, allow_nan=False)+'\n', encoding='utf-8')
    write_markdown(report, output/'E54_RANKING_AUDIT.md')
    return report


def write_markdown(report, path):
    lines = ['# Saved E54 ranking audit', '', 'Read-only post-hoc audit of 32 dependent starting cases; no model fits or scientific starts.', '',
             '| Selector | Mean regret (mT) | Mean selected true rank | EI top-decile recall | Mean top-decile recall | Selected mean error (mT) | EI minus realized improvement (mT) |',
             '|---|---:|---:|---:|---:|---:|---:|']
    for selector, summary in report['selector_summary'].items():
        keys = ['confirmed_regret', 'selected_true_midrank', 'ei_top_decile_recall_fractional_ties',
                'mean_top_decile_recall_fractional_ties', 'selected_mean_error', 'selected_ei_minus_realized_improvement']
        lines.append('| '+selector+' | '+' | '.join(f"{summary[key]['mean']:.4f}" for key in keys)+' |')
    lines += ['', 'Main oracle-minus-forecast paired descriptive differences:', '']
    for key in ['confirmed_regret', 'selected_true_midrank', 'ei_top_decile_recall_fractional_ties',
                'mean_top_decile_recall_fractional_ties', 'selected_mean_error', 'selected_ei_minus_realized_improvement']:
        item = report['paired_contrasts']['main']['metrics'][key]
        lines.append(f"- {key}: mean {item['mean']:+.6f}; negative / tied / positive cases {item['negative']} / {item['zero_tolerance_1e_12']} / {item['positive']}.")
    lines += ['', 'All official selected improvements and regrets reproduce from the pinned existing archive labels. Every packet, initial-model commitment, global choice/history seal and referenced metadata log is hash-verified before scoring.', '',
              'Exact ties use average ranks; top-decile cutoff ties receive fractional membership. Original selected candidates are preserved. EI is read from the sealed vectors, not reconstructed from saved moment approximations. Full per-case metrics and source hashes are in `audit.json`.', '',
              report['limits'], '']
    path.write_text('\n'.join(lines), encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--step', required=True)
    parser.add_argument('--source', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    result = run(args.step, args.source, args.output)
    print(json.dumps({'cases': result['case_count'], 'case_selectors': result['case_selector_count'], 'model_fits': 0}))
