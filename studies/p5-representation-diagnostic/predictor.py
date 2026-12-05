"""Training-only, dimension-generic GP representation diagnostic.

These are oracle-observed-feature predictors, not the historical two-score
network or an operational missing-spectrum policy. Hyperparameters are chosen
by leave-one-out density with every fold's transforms fitted anew.
"""
from dataclasses import dataclass

import numpy as np
from scipy.linalg import cho_factor, cho_solve
from scipy.spatial.distance import cdist, pdist
from scipy.special import ndtr


MODELS = ('composition', 'pca2', 'full_spectrum')
GRID = {'composition_lengths': [.15, .35], 'spectral_length_multipliers': [.5, 1., 2.],
        'spectral_weights': [0., .25, 1.], 'nugget_variances': [.01, .1]}


def numeric(value, name):
    array = np.asarray(value)
    if array.dtype.kind not in 'iuf' or not np.isfinite(array).all():
        raise ValueError(name+' must be finite real numeric values.')
    return np.asarray(array, dtype=float)


def normalize_spectra(scans):
    scans = numeric(scans, 'Spectra')
    if scans.ndim != 2 or np.any(scans < 0):
        raise ValueError('Spectra must be a nonnegative matrix.')
    total = scans.sum(axis=1, keepdims=True)
    if not np.isfinite(total).all() or np.any(total <= 0):
        raise ValueError('Spectral rows require positive finite sums.')
    return scans/total


def target_transform(y):
    y = numeric(y, 'Training target')
    if y.ndim != 1 or len(y) < 3:
        raise ValueError('Three or more training targets required.')
    location = float(y.mean()); raw_std = float(y.std())
    magnitude = float(np.max(np.abs(y)))
    floor = 1e-8*magnitude
    scale = max(raw_std, floor)
    zero_fallback = scale == 0.
    if zero_fallback:
        scale = 1.
    return location, scale, {'raw_target_std': raw_std, 'relative_target_scale_floor': floor,
        'target_scale_floor_bound': raw_std < floor, 'all_zero_target_scale_fallback': zero_fallback}


@dataclass
class SpectralTransform:
    model: str
    origin: np.ndarray
    basis: np.ndarray
    distance_scale: float
    distance_scale_degenerate: bool

    def apply(self, spectra):
        spectra = normalize_spectra(spectra)
        if spectra.shape[1] != len(self.origin):
            raise ValueError('Spectral channel count differs.')
        result = spectra-self.origin
        if self.model == 'pca2':
            result = result@self.basis.T
        return result/self.distance_scale

    def summary(self):
        return {'model': self.model, 'origin': self.origin.tolist(), 'basis': self.basis.tolist(),
            'distance_scale': self.distance_scale,
            'distance_scale_degenerate': self.distance_scale_degenerate,
            'fit_scope': 'Current training spectra only; no candidate/source/generator PCA'}


def fit_spectral_transform(training_spectra, model):
    if model not in ('pca2', 'full_spectrum'):
        raise ValueError('Unknown spectral representation.')
    spectra = normalize_spectra(training_spectra)
    if len(spectra) < 3:
        raise ValueError('Insufficient training spectra.')
    origin = spectra.mean(axis=0)
    centered = spectra-origin
    basis = np.empty((0, spectra.shape[1]))
    if model == 'pca2':
        _, _, basis = np.linalg.svd(centered, full_matrices=False)
        basis = basis[:2].copy()
        for row in basis:
            if row[np.argmax(np.abs(row))] < 0:
                row *= -1
        centered = centered@basis.T
    distances = pdist(centered)
    positive = distances[distances > 1e-14]
    degenerate = len(positive) == 0
    distance_scale = 1. if degenerate else float(np.median(positive))
    return SpectralTransform(model, origin, basis, distance_scale, degenerate)


def matern52(first, second, length):
    radius = np.sqrt(5)*cdist(first, second)/length
    return (1+radius+radius**2/3)*np.exp(-radius)


def kernel(first_x, second_x, first_spectral, second_spectral, parameters):
    result = matern52(first_x, second_x, parameters['composition_length'])
    weight = parameters['spectral_weight']
    if weight:
        if first_spectral is None or second_spectral is None:
            raise ValueError('Spectral kernel requires explicit observed features.')
        distance = cdist(first_spectral, second_spectral)
        result += weight*np.exp(-.5*(distance/parameters['spectral_length_multiplier'])**2)
    return result


def parameter_grid(model):
    result = []
    for length in GRID['composition_lengths']:
        for nugget in GRID['nugget_variances']:
            result.append({'composition_length': length, 'spectral_weight': 0.,
                           'spectral_length_multiplier': None, 'nugget_variance': nugget})
    if model != 'composition':
        for length in GRID['composition_lengths']:
            for weight in GRID['spectral_weights']:
                if weight == 0:
                    continue
                for spectral_length in GRID['spectral_length_multipliers']:
                    for nugget in GRID['nugget_variances']:
                        result.append({'composition_length': length, 'spectral_weight': weight,
                                       'spectral_length_multiplier': spectral_length,
                                       'nugget_variance': nugget})
    return result


def normal_ei(mean, variance, incumbent):
    mean = numeric(mean, 'Predictive mean'); variance = numeric(variance, 'Predictive variance')
    if mean.shape != variance.shape or np.any(variance < 0):
        raise ValueError('Invalid predictive variance.')
    sd = np.sqrt(variance); delta = mean-float(incumbent)
    z = np.divide(delta, sd, out=np.zeros_like(delta), where=sd > 0)
    return np.maximum(np.where(sd > 0, delta*ndtr(z)+sd*np.exp(-.5*z*z)/np.sqrt(2*np.pi), np.maximum(delta, 0.)), 0.)


def choose_ei(eligible, ei):
    eligible = np.asarray(eligible)
    ei = numeric(ei, 'EI')
    if (eligible.ndim != 1 or eligible.dtype.kind not in 'iu' or len(eligible) == 0
            or not np.all(np.diff(eligible) > 0) or ei.shape != eligible.shape or np.any(ei < -1e-12)):
        raise ValueError('Eligible IDs must be increasing and EI must be aligned.')
    # np.argmax returns first maximum: exact ties go to the lowest archive row.
    return int(eligible[np.argmax(ei)])


def _conditioned_predict(train_x, train_z, test_x, test_z, y, parameters):
    location, scale, scaling = target_transform(y)
    normalized = (y-location)/scale
    train_kernel = kernel(train_x, train_x, train_z, train_z, parameters)
    factor = cho_factor(train_kernel+parameters['nugget_variance']*np.eye(len(y)), lower=True)
    cross = kernel(test_x, train_x, test_z, train_z, parameters)
    alpha = cho_solve(factor, normalized)
    mean = location+scale*(cross@alpha)
    unit_variance = 1+parameters['spectral_weight']-np.sum(cross*cho_solve(factor, cross.T).T, axis=1)
    if np.min(unit_variance) < -1e-8:
        raise ValueError('Materially negative GP variance.')
    latent_variance = scale**2*np.maximum(unit_variance, 0.)
    observed_variance = latent_variance+scale**2*parameters['nugget_variance']
    return mean, latent_variance, observed_variance, location, scale, scaling


def cross_validation_records(training_x, training_spectra, training_y, model):
    """Explicit leave-one-out folds; transformation/scaling are rebuilt per fold."""
    n = len(training_y)
    folds = []
    for omitted in range(n):
        keep = np.arange(n) != omitted
        transform = None
        train_z = test_z = None
        if model != 'composition':
            transform = fit_spectral_transform(training_spectra[keep], model)
            train_z = transform.apply(training_spectra[keep])
            test_z = transform.apply(training_spectra[omitted:omitted+1])
        folds.append({'train_x': training_x[keep], 'test_x': training_x[omitted:omitted+1],
                      'train_z': train_z, 'test_z': test_z,
                      'train_y': training_y[keep], 'omitted_y': float(training_y[omitted]),
                      'transform': None if transform is None else transform.summary()})
    choices = []
    for parameters in parameter_grid(model):
        scores = []
        for fold in folds:
            mean, _, variance, _, _, _ = _conditioned_predict(fold['train_x'], fold['train_z'], fold['test_x'], fold['test_z'], fold['train_y'], parameters)
            value = float(.5*(np.log(2*np.pi*variance[0])+(fold['omitted_y']-mean[0])**2/variance[0]))
            scores.append(value)
        choices.append({'parameters': parameters, 'mean_fold_nlpd': float(np.mean(scores)), 'fold_nlpd': scores})
    if not all(np.isfinite(row['mean_fold_nlpd']) for row in choices):
        raise ValueError('Nonfinite training-only cross-validation score; no redraw.')
    best = int(np.argmin([row['mean_fold_nlpd'] for row in choices]))
    return choices, best, folds


@dataclass
class FittedPredictor:
    model: str
    train_x: np.ndarray
    train_z: object
    train_y: np.ndarray
    transform: object
    parameters: dict
    metadata: dict

    def predict(self, candidate_x, candidate_spectra=None):
        candidate_x = numeric(candidate_x, 'Candidate composition')
        if candidate_x.ndim != 2 or candidate_x.shape[1] != self.train_x.shape[1]:
            raise ValueError('Candidate composition dimensions differ.')
        candidate_z = None
        if self.model != 'composition':
            candidate_z = self.transform.apply(candidate_spectra)
            if len(candidate_z) != len(candidate_x):
                raise ValueError('Candidate spectra and composition rows differ.')
        mean, latent, observed, _, _, _ = _conditioned_predict(self.train_x, self.train_z, candidate_x, candidate_z, self.train_y, self.parameters)
        return {'mean': mean, 'latent_variance': latent, 'observation_variance': observed}


def fit_predictor(training_x, training_spectra, training_y, model):
    if model not in MODELS:
        raise ValueError('Unregistered representation.')
    x = numeric(training_x, 'Training composition')
    y = numeric(training_y, 'Training labels')
    if x.ndim != 2 or y.shape != (len(x),) or len(y) < 4:
        raise ValueError('Training observations are not aligned.')
    spectra = None if model == 'composition' else normalize_spectra(training_spectra)
    if spectra is not None and len(spectra) != len(x):
        raise ValueError('Training spectra and labels are not aligned.')
    choices, best, folds = cross_validation_records(x, spectra, y, model)
    parameters = choices[best]['parameters'].copy()
    transform = None if model == 'composition' else fit_spectral_transform(spectra, model)
    train_z = None if transform is None else transform.apply(spectra)
    location, scale, scaling = target_transform(y)
    metadata = {'model': model, 'parameters': parameters, 'training_count': len(y),
                'target_location': location, 'target_scale': scale, **scaling,
                'selected_grid_index': best, 'training_only_loo': choices,
                'spectral_transform': None if transform is None else transform.summary(),
                'fold_spectral_transforms': [fold['transform'] for fold in folds],
                'fold_spectral_distance_degenerate': [False if fold['transform'] is None else fold['transform']['distance_scale_degenerate'] for fold in folds],
                'fold_target_scaling_flags': [target_transform(fold['train_y'])[2] for fold in folds],
                'ei_variance': 'Latent GP variance; nugget excluded',
                'calibration_variance': 'Observation variance, adding regularization nugget; not a calibrated physical noise model',
                'scope': 'Common fitted GP kernel family with oracle observed candidate spectra; no hyperparameter or encoder uncertainty'}
    return FittedPredictor(model, x.copy(), train_z, y.copy(), transform, parameters, metadata)
