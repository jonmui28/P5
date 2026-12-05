import numpy as np
import pytest

from audit_saved_e54 import ranking_metrics, rank_correlation, top_weights


def test_fractional_top_k_exact_ties_and_mass():
    weights = top_weights([5, 4, 4, 4, 1], 2)
    assert np.array_equal(weights, [1, 1/3, 1/3, 1/3, 0])
    assert weights.sum() == pytest.approx(2)


def test_known_selected_optimism_and_tie_rank():
    y = np.array([3., 3., 1., 0.])
    result = ranking_metrics([4, 2, 1, 0], [1]*4, [2, 1, .5, 0], [2, 1, .5, 0], y, 2., 0)
    assert result['selected_true_midrank'] == 1.5
    assert result['selected_realized_improvement'] == 1
    assert result['selected_mean_error'] == 1
    assert result['selected_ei_minus_realized_improvement'] == 1
    assert result['selected_opportunity_regret'] == 0
    assert result['ei_top_decile_recall_fractional_ties'] == .5


def test_constant_improvement_correlation_is_undefined():
    assert rank_correlation([1, 2, 3], [0, 0, 0]) is None


def test_saved_stable_argmax_cannot_be_replaced_by_truth():
    with pytest.raises(ValueError, match='stable argmax'):
        ranking_metrics([1, 2], [1, 1], [1, 1], [1, 1], [1, 9], 0, 1)
