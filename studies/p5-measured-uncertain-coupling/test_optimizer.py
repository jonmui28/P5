"""Fabricated checks for the frozen E113 optimizer and observation boundary."""

import numpy as np
from unittest import TestCase
from unittest.mock import patch

import optimizer


def fabricated():
    x = np.linspace(0.01, 0.99, 36).reshape(3, 12).T.reshape(-1, 1)
    blocks = np.tile(["a", "b", "c"], 12)
    observed = np.array([0, 1, 2, 3, 4, 5, 9, 10, 11, 15, 16, 17])
    signal = np.sin(14 * x[:, 0])
    y = 1.0 + x[observed, 0] + 0.4 * signal[observed]
    spectra = np.column_stack((2.0 + signal[observed], 2.0 - signal[observed], 1.0 + 0.2 * x[observed, 0]))
    return x, blocks, observed, y, spectra


def test_structure_zero_and_unavailable_source_recover_recipe():
    x, blocks, observed, y, spectra = fabricated()
    recipe, recipe_ei = optimizer.acquisition(x, blocks, observed, y, None, "recipe")
    for source, force_zero in ((spectra, True), (None, False), (np.ones_like(spectra), False)):
        candidate, value = optimizer.acquisition(x, blocks, observed, y, source, "structure", force_zero=force_zero)
        np.testing.assert_array_equal(candidate, recipe)
        np.testing.assert_array_equal(value, recipe_ei)
    assert optimizer.choose(x, blocks, observed, y, None, "structure") == recipe[np.argmax(recipe_ei)]
    with TestCase().assertRaisesRegex(ValueError, "committed candidates only"):
        optimizer.choose(x, blocks, observed, y, np.ones((len(x), 3)), "structure")


def test_mixture_agrees_with_direct_joint_gaussian():
    x, blocks, observed, y, spectra = fabricated()
    x_test = np.array([6, 13, 20])
    scans = optimizer._paid_spectra(spectra, len(observed))
    fast_ei, fast_mean = optimizer._posterior(x, blocks, observed, y, scans, x_test, "structure")
    target = (y - y.mean()) / y.std()
    score = optimizer._residual_score(x[observed], scans)
    train, short = optimizer._kernels(x[observed], blocks[observed], x[observed], blocks[observed])
    train_noise = (optimizer.NUGGET + optimizer.JITTER) * np.eye(len(observed))
    cross, test_short = optimizer._kernels(x[x_test], blocks[x_test], x[observed], blocks[observed])
    response = np.r_[target, score]
    weights = []
    means = []
    eis = []
    for rho, prior in zip(optimizer.COUPLINGS, optimizer._PRIOR):
        cov = np.block([[train + train_noise, rho * short / np.sqrt(2.0)],
                        [rho * short / np.sqrt(2.0), short + train_noise]])
        cross_joint = np.c_[cross, rho * test_short / np.sqrt(2.0)]
        solved = np.linalg.solve(cov, response)
        mean = cross_joint @ solved
        variance = 1.0 + optimizer.NUGGET + optimizer.JITTER - np.sum(
            np.linalg.solve(cov, cross_joint.T).T * cross_joint, axis=1
        )
        weights.append(np.log(prior) - 0.5 * (np.linalg.slogdet(cov)[1] + response @ solved))
        means.append(mean)
        eis.append(optimizer._ei(mean, variance, target.max()))
    weight = optimizer.softmax(weights)
    np.testing.assert_allclose(fast_ei, weight @ eis, rtol=1e-11, atol=1e-11)
    np.testing.assert_allclose(fast_mean, weight @ means, rtol=1e-11, atol=1e-11)

    _, recipe_ei = optimizer.acquisition(x, blocks, observed, y, None, "recipe")
    _, intact_ei = optimizer.acquisition(x, blocks, observed, y, spectra, "structure")
    assert np.max(np.abs(recipe_ei - intact_ei)) > 1e-4


def test_diagnostic_withholds_fold_spectra_and_reports_missing_contrasts():
    x, blocks, observed, y, spectra = fabricated()
    reference = optimizer._posterior
    calls = []

    def inspect(x, blocks, observed, y, scans, query, mode, force_zero=False):
        assert set(blocks[observed]).isdisjoint(blocks[query])
        if mode == "structure":
            assert len(scans) == len(observed)
            calls.append((tuple(observed), blocks[query][0]))
        return reference(x, blocks, observed, y, scans, query, mode, force_zero)

    with patch.object(optimizer, "_posterior", inspect):
        score, meta = optimizer.diagnostic(x, blocks, observed, y, spectra)
        assert -1.0 <= score <= 1.0
        assert meta["evaluable_blocks"] == 3 and len(calls) == 3
        assert all(fold["comparable_pair_count"] == 2 for fold in meta["folds"])
        original = {fold["block"]: fold for fold in meta["folds"]}
        modified = spectra.copy()
        modified[blocks[observed] == "a"] = [100.0, 1.0, 1.0]
        _, perturbed = optimizer.diagnostic(x, blocks, observed, y, modified)
        changed = {fold["block"]: fold for fold in perturbed["folds"]}
        assert changed["a"] == original["a"]
        score, meta = optimizer.diagnostic(x, blocks, observed, y, spectra, property_tolerance=10.0)
        assert score is None and meta["reason"] == "fewer_than_two_comparable_holdout_blocks"
        score, meta = optimizer.diagnostic(x, None, observed, y, spectra)
        assert score is None and meta["evaluable_blocks"] == 0


def test_signed_spectra_preserve_both_signs():
    x, blocks, observed, y, spectra = fabricated()
    spectra[:, 0] *= -1
    normalized = optimizer._paid_spectra(spectra, len(observed))
    np.testing.assert_allclose(np.abs(normalized).sum(axis=1), 1)
    assert (normalized[:, 0] < 0).all()
    assert (normalized[:, 1:] > 0).all()
    assert optimizer.choose(x, blocks, observed, y, spectra, "structure") not in observed


def test_stable_tie_and_exhausted_set():
    x = np.zeros((4, 1))
    assert optimizer.choose(x, None, [], [], None, "recipe") == 0
    assert optimizer.choose(x, None, [2, 0], [0, 0], None, "recipe") == 1
    with TestCase().assertRaisesRegex(ValueError, "No uncommitted candidates"):
        optimizer.choose(x, None, [0, 1, 2, 3], [0, 0, 0, 0], None, "recipe")


if __name__ == "__main__":
    for test in (test_structure_zero_and_unavailable_source_recover_recipe,
                 test_mixture_agrees_with_direct_joint_gaussian,
                 test_diagnostic_withholds_fold_spectra_and_reports_missing_contrasts,
                 test_signed_spectra_preserve_both_signs,
                 test_stable_tie_and_exhausted_set):
        test()
        print(f"PASS {test.__name__}")
