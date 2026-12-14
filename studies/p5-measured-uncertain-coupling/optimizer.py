"""Causal recipe-only and acquired-XRD expected improvement for P5 E113."""

import numpy as np
from scipy.linalg import cho_factor, cho_solve, solve_triangular
from scipy.spatial.distance import cdist
from scipy.special import ndtr, softmax


SHORT_LENGTH = 0.12
LONG_LENGTH = 0.45
NUGGET = 0.10
JITTER = 1e-10
SCORE_FLOOR = 1e-12
COUPLINGS = np.arange(-9, 10, dtype=float) / 10.0
ZERO_COUPLING = len(COUPLINGS) // 2

_PRIOR = np.exp(-0.5 * (COUPLINGS / 0.35) ** 2)
_PRIOR[ZERO_COUPLING] = 0.0
_PRIOR *= 0.5 / _PRIOR.sum()
_PRIOR[ZERO_COUPLING] = 0.5
ROOT_TWO = np.sqrt(2.0)


def _paid_history(x, blocks, observed, y):
    x = np.asarray(x, dtype=float)
    observed = np.asarray(observed)
    y = np.asarray(y, dtype=float)
    if x.ndim != 2 or x.shape[1] == 0 or not len(x) or not np.isfinite(x).all():
        raise ValueError("Expected one finite public recipe row per candidate.")
    if blocks is None:
        blocks = np.zeros(len(x), dtype=int)
    else:
        blocks = np.asarray(blocks)
    if blocks.shape != (len(x),):
        raise ValueError("Expected one optional public block ID per candidate.")
    if observed.ndim != 1 or (observed.size and observed.dtype.kind not in "iu"):
        raise ValueError("Committed candidate IDs must be a vector of integers.")
    observed = observed.astype(np.intp, copy=False)
    if np.any(observed < 0) or np.any(observed >= len(x)) or len(np.unique(observed)) != len(observed):
        raise ValueError("Committed candidate IDs must be distinct and in range.")
    if y.shape != observed.shape or not np.isfinite(y).all():
        raise ValueError("Expected one finite confirmed target per committed candidate, in commitment order.")
    return x, blocks, observed, y


def _paid_spectra(spectra, count):
    if spectra is None:
        return None
    spectra = np.asarray(spectra, dtype=float)
    if spectra.ndim != 2 or spectra.shape[0] != count or spectra.shape[1] == 0:
        raise ValueError("Expected spectra for committed candidates only, in commitment order.")
    # Archive processing can produce signed intensities. Preserve the signed
    # shape while using the ordinary unit-area transform on nonnegative scans.
    totals = np.abs(spectra).sum(axis=1, keepdims=True)
    if not np.isfinite(totals).all() or np.any(totals <= 0):
        raise ValueError("Paid spectra require finite intensities and a positive absolute area per row.")
    return spectra / totals


def _matern(distance, length):
    distance = np.sqrt(5.0) * distance / length
    return (1.0 + distance + distance**2 / 3.0) * np.exp(-distance)


def _kernels(left, left_block, right, right_block, independent_blocks=False):
    distance = cdist(left, right)
    same_block = left_block[:, None] == right_block[None, :]
    short = _matern(distance, SHORT_LENGTH) * (same_block if independent_blocks else 0.5 + 0.5 * same_block)
    long = _matern(distance, LONG_LENGTH)
    if independent_blocks:
        long *= same_block
    return 0.5 * (short + long), short


def _residual_score(x, scans):
    if scans is None or len(x) < 3:
        return None

    # Follow E102's free intercept and n/16 ridge penalty, using only paid rows.
    centered_x = x - x.mean(axis=0)
    centered_scans = scans - scans.mean(axis=0)
    gram = centered_x @ centered_x.T
    ridge = len(x) / 16.0
    factor = cho_factor(gram + ridge * np.eye(len(x)), lower=True, check_finite=False)
    residual = ridge * cho_solve(factor, centered_scans, check_finite=False)
    residual -= residual.mean(axis=0)
    values, vectors = np.linalg.eigh(residual @ residual.T)
    amplitude = np.sqrt(max(values[-1], 0.0))
    if amplitude <= SCORE_FLOOR * np.sqrt(len(x)):
        return None

    # Orient the first component by its largest absolute spectral loading.
    vector = vectors[:, -1]
    loading = vector @ residual
    if loading[np.argmax(np.abs(loading))] < 0:
        vector = -vector
    return np.sqrt(len(x)) * vector


def _ei(mean, variance, incumbent):
    scale = np.sqrt(np.maximum(variance, JITTER))
    improvement = mean - incumbent
    z = improvement / scale
    return np.maximum(improvement * ndtr(z) + scale * np.exp(-0.5 * z**2) / np.sqrt(2.0 * np.pi), 0.0)


def _posterior(x, blocks, observed, y, scans, query, mode, force_zero=False):
    """Return expected improvement and predictive mean in standardized target units."""
    if not len(observed):
        return np.ones(len(query)), np.zeros(len(query))

    observed_x = x[observed]
    observed_blocks = blocks[observed]
    independent_blocks = mode == "recipe_blocked"
    train_cov, train_short = _kernels(observed_x, observed_blocks, observed_x, observed_blocks, independent_blocks)
    noise = (NUGGET + JITTER) * np.eye(len(observed))
    train_cov += noise
    query_cov, query_short = _kernels(x[query], blocks[query], observed_x, observed_blocks, independent_blocks)
    prior_variance = 1.0 + NUGGET + JITTER

    target = y - y.mean()
    target_scale = max(float(target.std()), 1e-8 * float(np.max(np.abs(y))))
    if target_scale > 0:
        target /= target_scale
    incumbent = float(np.max(target))

    scores = _residual_score(observed_x, scans) if mode == "structure" else None
    baseline_factor = cho_factor(train_cov, lower=True, check_finite=False)
    if force_zero or scores is None:
        solved = solve_triangular(baseline_factor[0], query_cov.T, lower=True, check_finite=False)
        variance = prior_variance - np.sum(solved**2, axis=0)
        mean = query_cov @ cho_solve(baseline_factor, target, check_finite=False)
        return _ei(mean, variance, incumbent), mean

    # Condition on the acquired score first. For every absolute loading the
    # remaining property covariance and factor are shared by both signs.
    source_factor = cho_factor(train_short + noise, lower=True, check_finite=False)
    train_cross = train_short / ROOT_TWO
    query_cross = query_short / ROOT_TWO
    solved_train = cho_solve(source_factor, train_cross.T, check_finite=False)
    solved_scores = cho_solve(source_factor, scores, check_finite=False)
    source_train_mean = train_cross @ solved_scores
    source_query_mean = query_cross @ solved_scores
    removed_train = train_cross @ solved_train
    removed_cross = query_cross @ solved_train
    removed_variance = np.einsum(
        "ij,ji->i", query_cross, cho_solve(source_factor, query_cross.T, check_finite=False)
    )
    means = np.empty((len(COUPLINGS), len(query)))
    improvements = np.empty_like(means)
    log_weight = np.log(_PRIOR)

    for offset in range(ZERO_COUPLING + 1):
        rho = offset / 10.0
        rho2 = rho**2
        covariance = train_cov - rho2 * removed_train
        cross = query_cov - rho2 * removed_cross
        factor = baseline_factor if offset == 0 else cho_factor(covariance, lower=True, check_finite=False)
        lower = factor[0]
        solved_cross = solve_triangular(lower, cross.T, lower=True, check_finite=False)
        variance = prior_variance - rho2 * removed_variance - np.sum(solved_cross**2, axis=0)
        log_det_half = np.log(np.diag(lower)).sum()
        for index in {ZERO_COUPLING - offset, ZERO_COUPLING + offset}:
            signed_rho = COUPLINGS[index]
            residual = target - signed_rho * source_train_mean
            residual_solved = solve_triangular(lower, residual, lower=True, check_finite=False)
            log_weight[index] -= log_det_half + 0.5 * (residual_solved @ residual_solved)
            mean = signed_rho * source_query_mean + solved_cross.T @ residual_solved
            means[index] = mean
            improvements[index] = _ei(mean, variance, incumbent)

    weight = softmax(log_weight)
    return weight @ improvements, weight @ means


def acquisition(x, blocks, observed, y, spectra, mode, *, force_zero=False):
    """Return sorted unlabeled candidates and their EI under one fixed policy."""
    if mode not in {"recipe", "recipe_blocked", "structure"}:
        raise ValueError("Mode must be recipe or structure.")
    x, blocks, observed, y = _paid_history(x, blocks, observed, y)
    scans = _paid_spectra(spectra, len(observed)) if mode == "structure" else None
    query = np.setdiff1d(np.arange(len(x)), observed, assume_unique=True)
    if not len(query):
        raise ValueError("No uncommitted candidates remain.")
    values, _ = _posterior(x, blocks, observed, y, scans, query, mode, force_zero)
    return query, values


def choose(x, blocks, observed, y, spectra, mode):
    """Choose the lowest-index maximizer using only the compact paid history."""
    query, values = acquisition(x, blocks, observed, y, spectra, mode)
    return int(query[np.argmax(values)])


def _nearest_pairs(x, ids):
    """Greedily match disjoint nearest recipe pairs using public geometry."""
    left, right = np.triu_indices(len(ids), k=1)
    distances = cdist(x[ids], x[ids])[left, right]
    order = np.lexsort((ids[right], ids[left], distances))
    used = set()
    pairs = []
    for index in order:
        a, b = int(left[index]), int(right[index])
        if a not in used and b not in used:
            used.update((a, b))
            pairs.append((a, b, float(distances[index])))
    return pairs


def _concordance(predicted, a, b, truth):
    difference = predicted[a] - predicted[b]
    if abs(difference) <= 1e-12:
        return 0.5
    return float(np.sign(difference) == np.sign(truth))


def diagnostic(x, blocks, observed, y, spectra, *, property_tolerance=0.0):
    """Return (concordance lift or None, fold audit) on one common paid start.

    Each model sees only other blocks' paid properties and, for structure,
    their scans. The held-out recipes may be used as query features. The
    held-out targets score paired rankings; their scans are withheld.
    """
    x, blocks, observed, y = _paid_history(x, blocks, observed, y)
    scans = _paid_spectra(spectra, len(observed))
    if not np.isfinite(property_tolerance) or property_tolerance < 0:
        raise ValueError("Property tie tolerance must be finite and nonnegative.")
    records = []
    if scans is not None:
        for block in np.unique(blocks[observed]):
            test = np.flatnonzero(blocks[observed] == block)
            train = np.flatnonzero(blocks[observed] != block)
            test = test[np.argsort(observed[test])]
            pairs = _nearest_pairs(x, observed[test])
            comparable = [(a, b, d) for a, b, d in pairs if abs(y[test[a]] - y[test[b]]) > property_tolerance]
            record = {"block": block.item() if isinstance(block, np.generic) else block,
                      "training_count": int(len(train)), "holdout_count": int(len(test)),
                      "geometry_pair_count": len(pairs), "comparable_pair_count": len(comparable),
                      "mean_recipe_distance": float(np.mean([d for _, _, d in pairs])) if pairs else None,
                      "recipe_concordance": None, "structure_concordance": None, "lift": None}
            if len(train) >= 4 and comparable:
                _, recipe = _posterior(x, blocks, observed[train], y[train], None, observed[test], "recipe")
                _, structure = _posterior(x, blocks, observed[train], y[train], scans[train], observed[test], "structure")
                matches_recipe = []
                matches_structure = []
                for a, b, _ in comparable:
                    truth = y[test[a]] - y[test[b]]
                    matches_recipe.append(_concordance(recipe, a, b, truth))
                    matches_structure.append(_concordance(structure, a, b, truth))
                record["recipe_concordance"] = float(np.mean(matches_recipe))
                record["structure_concordance"] = float(np.mean(matches_structure))
                record["lift"] = record["structure_concordance"] - record["recipe_concordance"]
            records.append(record)

    lifts = [record["lift"] for record in records if record["lift"] is not None]
    if scans is None:
        reason = "spectra_unavailable"
    elif len(lifts) < 2:
        reason = "fewer_than_two_comparable_holdout_blocks"
    else:
        reason = None
    score = None if reason else float(np.mean(lifts))
    return score, {"reason": reason, "evaluable_blocks": len(lifts), "folds": records}
