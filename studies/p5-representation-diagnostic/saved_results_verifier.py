"""Independent post-seal receipt/selection audit; never fits a GP or PCA."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from scipy.special import ndtr


MODELS = ('composition', 'pca2', 'full_spectrum')
SEEDS = (61001, 61002, 61003)


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def close(actual, expected, message):
    require(np.allclose(actual, expected, rtol=1e-10, atol=1e-12), message)


def array_pin(values):
    values = np.ascontiguousarray(values)
    prefix = json.dumps({'shape': list(values.shape), 'dtype': str(values.dtype)}, sort_keys=True).encode()
    return sha256(prefix+values.tobytes()).hexdigest()


def normalized(rows):
    rows = np.asarray(rows, float)
    require(rows.ndim == 2 and np.isfinite(rows).all() and np.all(rows >= 0), 'Invalid source spectra')
    sums = rows.sum(axis=1, keepdims=True)
    require(np.all(sums > 0), 'Nonpositive source spectral sums')
    return rows/sums


def grid(model):
    result = [dict(composition_length=length, spectral_weight=0., spectral_length_multiplier=None,
                   nugget_variance=nugget) for length in [.15, .35] for nugget in [.01, .1]]
    if model != 'composition':
        result += [dict(composition_length=length, spectral_weight=weight, spectral_length_multiplier=scale,
                        nugget_variance=nugget) for length in [.15, .35] for weight in [.25, 1.]
                   for scale in [.5, 1., 2.] for nugget in [.01, .1]]
    return result


def extended_schedule(x, schedule):
    results = []
    distance = np.sum((x[:, None]-x[None, :])**2, axis=2)
    for first in schedule['initial_by_start']:
        chosen = list(first)
        require(len(chosen) == len(set(chosen)) == 6, 'Initial schedule differs')
        while len(chosen) < 10:
            available = np.array(sorted(set(range(len(x)))-set(chosen)), int)
            chosen.append(int(available[np.argmax(distance[np.ix_(available, chosen)].min(axis=1))]))
        results.append(chosen)
    return results


def inspect_model(metadata, model, train_spectra, train_y):
    """Check saved transform provenance/algebra, without recovering PCA eigenvectors."""
    require(metadata['model'] == model and metadata['training_count'] == len(train_y), 'Model identity differs')
    settings = grid(model)
    cv = metadata['training_only_loo']
    require([item['parameters'] for item in cv] == settings, 'Unregistered hyperparameter grid')
    for item in cv:
        require(len(item['fold_nlpd']) == len(train_y) and np.isfinite(item['fold_nlpd']).all(), 'Fold-score inventory differs')
        close(item['mean_fold_nlpd'], np.mean(item['fold_nlpd']), 'Fold-score mean differs')
    best = int(np.argmin([item['mean_fold_nlpd'] for item in cv]))
    require(metadata['selected_grid_index'] == best and metadata['parameters'] == settings[best], 'Hyperparameter choice differs')
    center = float(train_y.mean())
    scale = max(float(train_y.std()), 1e-8*float(np.max(np.abs(train_y)))) or 1.
    close(metadata['target_location'], center, 'Target location uses other labels')
    close(metadata['target_scale'], scale, 'Target scale uses other labels')
    fold_hashes = metadata['fold_spectral_transform_sha256']
    require(len(fold_hashes) == len(train_y), 'Fold-transform provenance inventory differs')
    if model == 'composition':
        require(metadata['spectral_transform'] is None and all(pin is None for pin in fold_hashes), 'Composition model received spectral transform')
        return
    require(all(isinstance(pin, str) and len(pin) == 64 for pin in fold_hashes), 'Missing fold-transform hashes')
    transform = metadata['spectral_transform']
    require(transform['model'] == model, 'Spectral transform identity differs')
    # Match the saved pipeline's repeated row-only normalization; no fit occurs.
    source = normalized(normalized(train_spectra))
    origin = np.asarray(transform['origin'], float)
    close(origin, source.mean(axis=0), 'Spectral origin uses nontraining rows')
    represented = source-origin
    if model == 'pca2':
        basis = np.asarray(transform['basis'], float)
        require(basis.shape == (2, source.shape[1]), 'PCA basis shape differs')
        close(basis@basis.T, np.eye(2), 'Saved PCA basis is not orthonormal')
        require(all(row[np.argmax(np.abs(row))] >= 0 for row in basis), 'PCA sign convention differs')
        represented = represented@basis.T
    else:
        require(transform['basis'] == [], 'Full-spectrum model contains a truncating basis')
    delta = represented[:, None]-represented[None, :]
    distances = np.sqrt(np.sum(delta**2, axis=2))[np.triu_indices(len(source), 1)]
    positive = distances[distances > 1e-14]
    expected_scale = float(np.median(positive)) if len(positive) else 1.
    close(transform['distance_scale'], expected_scale, 'Spectral distance scale uses other rows')
    require(transform['distance_scale_degenerate'] == (len(positive) == 0), 'Distance degeneracy flag differs')


def independent_gates(rows):
    primary = [row for row in rows if row['training_count'] == 10]
    by_key = {(r['dataset'], r['case_index'], r['model']): r for r in primary}
    def contrast(name, comparator):
        full = sorted([r for r in primary if r['dataset'] == name and r['model'] == 'full_spectrum'], key=lambda r: r['case_index'])
        differences = [(r, by_key[(name, r['case_index'], comparator)]) for r in full]
        return (float(np.mean([a['normalized_selected_candidate_gap']-b['normalized_selected_candidate_gap'] for a, b in differences])),
                float(np.mean([a['realized_improvement']-b['realized_improvement'] for a, b in differences])))
    clean = {f'synthetic-{seed}-clean': {comp: contrast(f'synthetic-{seed}-clean', comp)
             for comp in ('composition', 'pca2')} for seed in SEEDS}
    directions = {name: all(gap < 0 and gain > 0 for gap, gain in contrasts.values()) for name, contrasts in clean.items()}
    aggregate = {comp: (float(np.mean([values[comp][0] for values in clean.values()])),
                        float(np.mean([values[comp][1] for values in clean.values()]))) for comp in ('composition', 'pca2')}
    synthetic = all(gap <= -.01 and gain > 0 for gap, gain in aggregate.values()) and sum(directions.values()) >= 2
    measured = {comp: contrast('measured-feco-coercivity', comp) for comp in ('composition', 'pca2')}
    transfer = all(gap <= -.01 and gain > 0 for gap, gain in measured.values())
    return {'synthetic_mechanism_gate': bool(synthetic), 'measured_single_archive_engineering_gate': bool(transfer),
            'recommendation_to_consider_further_design': bool(synthetic and transfer),
            'clean_direction_per_seed': directions, 'clean_equal_seed_contrasts': aggregate,
            'measured_contrasts': measured, 'automatic_bo_escalation': False}


def verify(output, frozen, input_paths, certificate, *, expected_candidates=921, expected_cases=32):
    output, frozen, certificate = Path(output).resolve(), Path(frozen), Path(certificate)
    require(not certificate.exists(), 'Preserve existing audit certificate')
    require(not certificate.resolve().is_relative_to(output), 'Audit certificate must remain outside immutable output')
    config = read(frozen/'config.json')
    for name, expected in config['inputs_sha256'].items():
        require(name in input_paths and digest(input_paths[name]) == expected, 'Input source hash differs: '+name)
    manifest = read(output/'artifact_manifest.json')
    require(manifest['config_sha256'] == digest(frozen/'config.json'), 'Config binding differs')
    require(manifest['input_sha256'] == config['inputs_sha256'], 'Manifest input inventory differs')
    require(manifest['implementation_sha256'] == config['implementation_sha256'], 'Implementation pins differ')
    for name, item in manifest['artifacts'].items():
        path = (output/name).resolve()
        require(path.is_relative_to(output) and digest(path) == item['sha256'], 'Output artifact hash differs: '+name)
    require({p.relative_to(output).as_posix() for p in output.rglob('*') if p.is_file()}
            == set(manifest['artifacts']) | {'artifact_manifest.json', 'execution_environment.json'}, 'Output file inventory differs')
    def arrays(path, keys):
        with np.load(path, allow_pickle=False) as data:
            return {key: data[key] for key in keys}
    public = arrays(input_paths['data/candidates.npz'], ['composition'])
    x = public['composition']
    require(x.shape == (expected_candidates, 3), 'Candidate geometry shape differs')
    sources = {}
    for seed in SEEDS:
        for condition in ('clean', 'leading_signal'):
            values = arrays(input_paths[f'data/seed-{seed}/{condition}/assay_store.npz'], ['xrd_observed', 'y_observed'])
            sources[f'synthetic-{seed}-{condition}'] = (normalized(values['xrd_observed']), values['y_observed'])
    measured = arrays(input_paths['data/FeCoNi_coercivity_921.npz'], ['x2', 'x1', 'y'])
    require(np.array_equal(measured['x2'], x), 'Measured/synthetic geometry differs')
    sources['measured-feco-coercivity'] = (normalized(measured['x1']), measured['y'])
    schedule = extended_schedule(x, read(input_paths['data/e52_geometry_and_pairing_plan.json']))
    require(len(schedule) == expected_cases, 'Case schedule count differs')
    require(read(output/'nested_case_schedule.json')['planned_by_case'] == schedule, 'Saved nested schedule differs')
    diagnostics = read(output/'diagnostics.json')
    seal_path = output/'global_predictions_seal_before_truth.json'
    seal_sha = digest(seal_path)
    require(diagnostics['global_pretruth_seal_sha256'] == seal_sha, 'Global seal hash differs')
    seal = read(seal_path)
    require(len(seal['packets']) == len(sources)*expected_cases*2, 'Packet inventory differs')
    original_rows = read(output/'records.json')
    row_lookup = {(r['dataset'], r['case_index'], r['training_count'], r['model']): r for r in original_rows}
    require(len(row_lookup) == len(original_rows) == len(seal['packets'])*3, 'Scored row keys differ')
    independently_scored = []
    packet_keys = set()
    for index in seal['packets']:
        dataset, case, count = index['dataset'], index['case_index'], index['training_count']
        require(dataset in sources and 0 <= case < expected_cases and count in (6, 10), 'Packet case identity differs')
        require((dataset, case, count) not in packet_keys, 'Duplicate packet case')
        packet_keys.add((dataset, case, count))
        paths = {}
        for kind in ('packet', 'metadata'):
            path = (output/index[kind]).resolve()
            require(path.is_relative_to(output) and digest(path) == index[kind+'_sha256'], 'Global packet/metadata pin differs')
            paths[kind] = path
        metadata = read(paths['metadata'])
        with np.load(paths['packet'], allow_pickle=False) as archive:
            saved = {key: archive[key] for key in archive.files}
        planned = schedule[case]
        training = np.array(planned[:count], int)
        eligible = np.array(sorted(set(range(len(x)))-set(planned)), int)
        require(metadata['dataset'] == dataset and metadata['case_index'] == case and metadata['training_count'] == count
                and metadata['training_indices'] == training.tolist() and metadata['planned_training_union'] == planned,
                'Metadata case identity differs')
        require(np.array_equal(saved['training_indices'], training) and np.array_equal(saved['planned_training_union'], planned)
                and np.array_equal(saved['eligible_indices'], eligible), 'Training/common eligible identities differ')
        spectra, y = sources[dataset]
        train_y = y[training]
        require(metadata['training_target_sha256'] == array_pin(train_y) and metadata['training_spectra_sha256'] == array_pin(spectra[training]), 'Training source provenance differs')
        require(metadata['oracle_candidate_spectra_sha256'] == array_pin(spectra[eligible]) and metadata['oracle_spectra_unpaid'] is True, 'Oracle spectrum provenance differs')
        close(metadata['incumbent'], train_y.max(), 'Incumbent uses other labels')
        for model in MODELS:
            model_info = metadata['models'][model]
            inspect_model(model_info, model, spectra[training], train_y)
            ei = saved[model+'_ei']
            require(ei.shape == (len(eligible),) and np.isfinite(ei).all(), 'EI vector differs')
            mean = saved[model+'_mean']; latent = saved[model+'_latent_variance']
            observation = saved[model+'_observation_variance']
            require(all(v.shape == (len(eligible),) and np.isfinite(v).all() for v in (mean, latent, observation))
                    and np.all(latent >= 0) and np.all(observation >= 0), 'Prediction moment schema differs')
            close(observation, latent+model_info['target_scale']**2*model_info['parameters']['nugget_variance'], 'Observation/latent variance distinction differs')
            sd = np.sqrt(latent); delta = mean-float(train_y.max())
            z = np.divide(delta, sd, out=np.zeros_like(delta), where=sd > 0)
            expected_ei = np.maximum(np.where(sd > 0, delta*ndtr(z)+sd*np.exp(-.5*z*z)/np.sqrt(2*np.pi), np.maximum(delta, 0)), 0)
            close(ei, expected_ei, 'Saved analytic Gaussian EI differs')
            selected = int(eligible[np.argmax(ei)])
            require(selected == model_info['selected_candidate'], 'EI stable argmax differs')
            record = row_lookup[(dataset, case, count, model)]
            require(record['selected_candidate'] == selected and record['global_pretruth_seal_sha256'] == seal_sha, 'Selected/scored identity differs')
            value, incumbent = float(y[selected]), float(train_y.max())
            gap = float(y[eligible].max()-value)
            improvement = max(value-incumbent, 0.)
            opportunity = max(float(y[eligible].max())-incumbent, 0.)-improvement
            span = float(np.ptp(y))
            expected = dict(selected_property=value, incumbent=incumbent, selected_candidate_gap=gap,
                normalized_selected_candidate_gap=gap/span, realized_improvement=improvement,
                normalized_realized_improvement=improvement/span, opportunity_regret=opportunity,
                normalized_opportunity_regret=opportunity/span,
                post_assay_best_observed_regret=float(y.max()-max(incumbent, value)))
            for metric, expected_value in expected.items():
                close(record[metric], expected_value, 'Selected-label metric differs: '+metric)
            independently_scored.append(record | expected)
    gates = independent_gates(independently_scored)
    reported = diagnostics['preregistered_decision_gate']
    for key in ('synthetic_mechanism_gate', 'measured_single_archive_engineering_gate',
                'recommendation_to_consider_further_design', 'clean_direction_per_seed', 'automatic_bo_escalation'):
        require(reported[key] == gates[key], 'Independent decision gate differs: '+key)
    result = {'status': 'pass', 'checked_at_utc': datetime.now(timezone.utc).isoformat(),
              'verifier_sha256': digest(__file__), 'global_predictions_seal_sha256': seal_sha,
              'verified_packet_count': len(packet_keys), 'verified_model_cases': len(independently_scored),
              'independently_recomputed_gates': gates, 'model_refits': 0, 'pca_refits': 0,
              'limits': 'Checks saved provenance, transform algebra, choices and outcomes; does not refit GP/PCA or re-estimate CV predictions. Fold-transform hashes are checked as provenance, not reconstructed fits.'}
    certificate.write_text(json.dumps(result, indent=2, allow_nan=False)+'\n', encoding='utf-8')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', required=True)
    parser.add_argument('--frozen', required=True)
    parser.add_argument('--synthetic-root', required=True)
    parser.add_argument('--measured-source', required=True)
    parser.add_argument('--certificate', required=True)
    args = parser.parse_args()
    frozen = Path(args.frozen)
    config = read(frozen/'config.json')
    locations = {name: (Path(args.measured_source) if name == 'data/FeCoNi_coercivity_921.npz'
                  else frozen/name if name == config['schedule_path']
                  else Path(args.synthetic_root)/name.removeprefix('data/')) for name in config['inputs_sha256']}
    result = verify(args.output, frozen, locations, args.certificate)
    print(json.dumps({'status': result['status'], 'verified_model_cases': result['verified_model_cases']}))
