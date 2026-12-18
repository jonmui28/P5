"""Verify exact blend support and matched controls on invented compositions."""

from types import SimpleNamespace

import numpy as np
from scipy.spatial.distance import cdist

import frozen_worker as frozen
import strategy_n as strategy
from stage_sqs_interpolation import initial_panels


def check_interpolation():
    composition = np.array([
        [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1],
        [.5, .5, 0, 0], [.30, .35, .35, 0], [.95, .05, 0, 0], [.5, .45, 0, .05], [.20, .25, .55, 0],
    ])
    sites = np.arange(4)
    query = np.arange(4, len(composition))
    distance = cdist(composition, composition)
    geometry = SimpleNamespace(composition=composition, distance=distance,
                               median=np.median(distance[np.triu_indices(len(composition), 1)]))
    reward = np.array([.6, .2, .4, -.55])
    kernels = tuple(frozen.kernel_bank(geometry, sites, query))
    base = np.array([.22, .20, .19, .28, .09])
    context = SimpleNamespace(geometry=geometry, sites=sites, query=query, y=reward, kernels=kernels, recipe_ei=base)
    labels = np.array([4., 4., 8., np.nan])
    width = .75
    params = {"compatibility_width": width, "witness_bonus": .30}
    witness = strategy.witness_scores(strategy.STRUCTURE, context, labels, params)
    np.testing.assert_array_equal(witness > 0, [True, True, False, False, True])
    assert witness[0] == np.exp(.5 * (.2 - .6))
    # The center weighs only the three observed endmembers; this computes the variance independently.
    weight = composition[5, :3]
    standardized = (labels[:3] - labels[:3].mean()) / labels[:3].std()
    weighted_variance = np.dot(weight, standardized ** 2) - np.dot(weight, standardized) ** 2
    expected = np.exp(.5 * (.2 - .6) - .5 * weighted_variance / width ** 2)
    np.testing.assert_allclose(witness[1], expected, atol=1e-12, rtol=0)
    np.testing.assert_allclose(strategy.scores(strategy.STRUCTURE, context, labels, params),
                               base / base.max() + .30 * witness, atol=1e-12, rtol=0)
    swapped = np.array([4., 8., 4., np.nan])
    assert strategy.witness_scores(strategy.STRUCTURE, context, swapped, params)[0] < witness[0]
    np.testing.assert_array_equal(strategy.scores(strategy.PROPERTY, context, labels, params),
                                  strategy.scores(strategy.PROPERTY, context, swapped, params))
    np.testing.assert_allclose(strategy.scores(strategy.STRUCTURE, context, 3 - 2 * labels, params),
                               strategy.scores(strategy.STRUCTURE, context, labels, params), atol=1e-12, rtol=0)
    only_one = np.array([4., np.nan, np.nan, np.nan])
    assert strategy.scores(strategy.STRUCTURE, context, only_one, params) is base
    assert strategy.scores(strategy.PROPERTY, context, only_one, params) is base


def check_panel_generation():
    recipes = []
    for a, b, c in ((0, 1, 2), (0, 1, 3), (0, 2, 3), (1, 2, 3), (0, 1, 4)):
        for fractions in ((.7, .15, .15), (.15, .7, .15), (.15, .15, .7), (.3, .4, .3), (.4, .3, .3)):
            row = np.zeros(5)
            row[[a, b, c]] = fractions
            recipes.append(row)
    corners = [index for index in range(len(recipes)) if index % 5 < 3]
    old = [corners[:12], corners[2:14], corners[3:15]]
    result = initial_panels(np.array(recipes), old)
    assert result == initial_panels(np.array(recipes), old)
    trials, visited, counts, _ = result
    assert len(trials) == 3 and sum(visited.values()) == 6 and min(counts) > 0
    for trial, previous in zip(trials, old, strict=True):
        assert len(set(trial["paid"])) == 12
        assert len(set(trial["paid"]) & set(previous)) >= 6
        assert {vertex for group in trial["nominal_corner_groups"] for vertex in group} <= set(trial["paid"])


if __name__ == "__main__":
    check_interpolation()
    check_panel_generation()
    print("Exact pair/triangle witnesses, paid-only controls, and deterministic twelve-assay panels verified.")
