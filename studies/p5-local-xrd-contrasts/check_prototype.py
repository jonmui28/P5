"""Deterministic engineering checks for the local-contrast GP prototype."""

import json

import numpy as np

from local_contrast_gp import LocalContrastEI, Settings


def compositions(first_element):
    first_element = np.asarray(first_element)
    return np.column_stack((first_element, 1 - first_element))


def main():
    x = compositions([0.06, 0.21, 0.432, 0.47, 0.51, 0.75, 0.91])
    y = np.array([-0.1, -0.1, -0.2, -1.0, 1.0, 0.1, 0.1])
    descriptor = np.array([0, 0, 0, 0, 1, 1, 1])[:, None]
    candidate = compositions([0.02, 0.40, 0.44, 0.48, 0.54, 0.60, 0.98])
    baseline = LocalContrastEI().fit(x, y, mode="composition")
    active = LocalContrastEI().fit(x, y, descriptors=descriptor)
    geometry = LocalContrastEI().fit(x, y, mode="geometry")
    shuffled = LocalContrastEI().fit(x, y, descriptors=descriptor, mode="reassigned",
                                     permutation=[0, 1, 4, 3, 2, 5, 6])

    assert active.variance > 0
    assert all(arm.receipt["modeled_paid_pairs"] == active.receipt["modeled_paid_pairs"] for arm in (geometry, shuffled))
    for arm in (active, geometry, shuffled):
        np.testing.assert_allclose(arm.receipt["effective_paid_feature_variance"], 1, rtol=1e-12)
        assert (arm.length, arm.noise) == (baseline.length, baseline.noise)
        features = arm.structural_features(candidate)
        np.testing.assert_array_equal(features[[0, -1]], 0)
        assert np.linalg.eigvalsh(features @ features.T).min() > -1e-10
    assert not np.array_equal(active.features, shuffled.features)
    assert not np.array_equal(active.features, geometry.features)
    assert np.max(np.abs(active.score(candidate) - baseline.score(candidate))) > 1e-5

    disabled = LocalContrastEI(Settings(variance_grid=(0.0,))).fit(x, y, descriptors=descriptor)
    identical_descriptors = LocalContrastEI().fit(x, y, descriptors=np.zeros_like(descriptor))
    no_edges = LocalContrastEI(Settings(max_pair_distance=0.005)).fit(x, y, descriptors=descriptor)
    for arm in (disabled, identical_descriptors, no_edges):
        assert arm.variance == 0
        np.testing.assert_array_equal(arm.score(candidate), baseline.score(candidate))

    order = np.array([5, 3, 4, 1, 0, 2, 6])
    reordered = LocalContrastEI().fit(x[order], y[order], descriptors=descriptor[order])
    np.testing.assert_allclose(reordered.score(candidate), active.score(candidate), rtol=1e-8, atol=1e-10)

    # Model-fit sees only the paid prefix. Changing the evaluator's candidate outcomes
    # and diffraction before selection is irrelevant to both the fit and EI scores.
    public = np.vstack((x, candidate))
    mask = np.arange(len(public)) < len(x)
    outcome_archive = np.r_[y, np.zeros(len(candidate))]
    descriptor_archive = np.vstack((descriptor, np.zeros((len(candidate), 1))))

    def score_once(archive_property, archive_descriptor):
        policy = LocalContrastEI().fit(public[mask], archive_property[mask], descriptors=archive_descriptor[mask])
        return policy.score(public[~mask])

    first = score_once(outcome_archive, descriptor_archive)
    outcome_archive[~mask] = 1e6
    descriptor_archive[~mask] = -1e6
    np.testing.assert_array_equal(first, score_once(outcome_archive, descriptor_archive))
    np.testing.assert_array_equal(first, active.score(candidate))

    try:
        active.fit(x[:-1], y[:-1], descriptors=descriptor)
    except ValueError:
        np.testing.assert_array_equal(first, active.score(candidate))
    else:
        raise AssertionError("An invalid refit did not reject the misaligned descriptors.")

    print(json.dumps({
        "pass": True, "toy_structural_variance": float(active.variance),
        "toy_composition_ei_argmax": int(np.argmax(baseline.score(candidate))),
        "toy_structure_ei_argmax": int(np.argmax(active.score(candidate))),
        "geometry_and_reassigned_matched_scale": True, "psd_and_local_support": True,
        "zero_variance_identity": True, "paid_row_order_invariant": True,
        "evaluator_candidate_outcome_and_spectrum_mutation_invariant": True,
        "invalid_refit_preserves_previous_fit": True,
    }))


if __name__ == "__main__":
    main()
