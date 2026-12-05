"""Fabricated complete-episode fixtures; no actual archive arrays are opened."""
from hashlib import sha256
import io
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import numpy as np
from threadpoolctl import threadpool_limits

import controller as ctl
from common import initial_set


def fabricated_pool(count=49, channels=89, smooth=False):
    rng = np.random.default_rng(56131)
    x = rng.dirichlet([1.3, 1.3, 1.3], size=count)
    p = np.linspace(0, 1, channels)
    profiles = np.array([.01+np.exp(-((p-center)/.10)**2) for center in [.2, .5, .8]])
    if smooth:
        fractions = x.copy()
    else:
        logits = np.column_stack([np.sin(9*x[:, 0]), np.cos(7*x[:, 1]), np.sin(5*x[:, 2])])
        fractions = np.exp(logits-logits.max(axis=1, keepdims=True)); fractions /= fractions.sum(axis=1, keepdims=True)
    raw = (fractions@profiles)*(100+50*x[:, 0])[:, None]
    y = 2+np.sin(7*x[:, 0])+1.2*np.cos(5*x[:, 1])+.5*np.sin(8*fractions[:, 0])
    return x, raw, y


class FixtureObserver:
    def __init__(self, raw, y, permutation=None):
        self.raw = raw; self.y = y; self.permutation = np.arange(len(y)) if permutation is None else np.asarray(permutation)
        self.queries = []

    def query(self, index, mode):
        self.queries.append((int(index), mode))
        result = {'receipt': {'candidate_global_id': int(index)}}
        if mode in {'property', 'paired'}:
            result['y'] = float(self.y[index])
        if mode in {'xrd', 'paired'}:
            source = int(self.permutation[index]); row = self.raw[source].copy()
            result['raw_xrd'] = row
            result['receipt'].update(raw_source_global_id=source, raw_xrd_dtype=str(row.dtype),
                raw_xrd_sha256=sha256(np.ascontiguousarray(row).tobytes()).hexdigest(),
                normalized_xrd_sha256=sha256(ctl.normalize_observed_row(row).tobytes()).hexdigest())
        return result


def run_fixture(arm, price=.01, count=25, smooth=False, settings=None):
    x, raw, y = fabricated_pool(count=count, smooth=smooth)
    initial = initial_set(x, 0, 6).tolist()
    permutation = np.roll(np.arange(count), 1) if arm.endswith('shuffled') else None
    observer = FixtureObserver(raw, y, permutation)
    result = ctl.run_episode(x, initial, observer, arm, price, 20.5,
                             ctl.DEFAULT_SETTINGS if settings is None else settings, 56111, io.StringIO())
    return result, observer, (x, raw, y)


class ControllerTests(unittest.TestCase):
    def test_full_composition_and_paired_episodes_costs_and_updates(self):
        for arm in ['composition_ei', 'paired_ei_intact', 'paired_ei_shuffled']:
            result, observer, _ = run_fixture(arm, price=.25)
            self.assertEqual(result['spent_ticks']+result['unused_ticks'], 2050)
            self.assertEqual(len(result['events']), len(observer.queries))
            self.assertGreater(len(result['property_measured']), 6)
            if arm == 'composition_ei':
                self.assertEqual(len(result['property_measured']), 20)
                self.assertEqual(len(result['xrd_measured']), 0)
            else:
                self.assertEqual(len(result['property_measured']), 16)
            for event in result['events'][6:]:
                self.assertNotEqual(event['state_before_sha256'], event['state_after_sha256'])

    def test_repeated_kg_recomputes_each_receipt_and_never_uses_ei_remainder(self):
        calls = []
        original = ctl.ParentKnownNetwork.rank_actions
        def tracked(model, *args, **kwargs):
            calls.append(ctl.state_fingerprint(model, False))
            return original(model, *args, **kwargs)
        with patch.object(ctl.ParentKnownNetwork, 'rank_actions', new=tracked):
            result, observer, _ = run_fixture('repeated_kg_intact', count=25)
        regular = [row for row in result['decisions'] if row['phase'] == 'repeated_kg']
        self.assertGreater(len(regular), 2)
        self.assertEqual(len(calls), len(regular)+1)  # Independent audit at first step.
        self.assertEqual(len(set(calls)), len(regular))
        self.assertTrue(result['no_ei_remainder'])
        self.assertEqual(result['events'][-1]['phase'], 'terminal_closing_assay')
        self.assertEqual(len(result['events']), len(observer.queries))
        for before, after in zip(regular, regular[1:]):
            self.assertNotEqual(before['state_before_sha256'], after['state_before_sha256'])
        for row in regular:
            chosen = row['selected']
            ranked = sorted(row['action_scores'], key=lambda item: (-item['score_per_cost'], item['cost'], item['candidate'], item['mode']))
            self.assertEqual((chosen['candidate'], chosen['mode']), (ranked[0]['candidate'], ranked[0]['mode']))

    def test_only_purchased_source_rows_and_fixed_shuffle_are_exposed(self):
        result, observer, (_, raw, y) = run_fixture('paired_ei_shuffled', price=.01)
        for event in result['events']:
            index = event['candidate']; source = event['observation_receipt']['raw_source_global_id']
            self.assertEqual(event['observed_y'], float(y[index]))
            np.testing.assert_array_equal(event['raw_xrd'], raw[source])
            self.assertNotEqual(source, index)
        self.assertEqual(len(observer.queries), len(result['property_measured']))

    def test_decision_is_written_before_observation_and_ticks_are_exact(self):
        x, raw, y = fabricated_pool(count=25)
        sink = io.StringIO()
        class InspectObserver(FixtureObserver):
            def query(self, index, mode):
                if len(self.queries) >= 6:
                    self.assert_committed(index, mode)
                return super().query(index, mode)
            def assert_committed(self, index, mode):
                last = json.loads(sink.getvalue().splitlines()[-1])
                if (last['selected']['candidate'], last['selected']['mode']) != (index, mode):
                    raise AssertionError('Purchase happened before its committed decision.')
        observer = InspectObserver(raw, y)
        result = ctl.run_episode(x, initial_set(x, 0, 6), observer, 'paired_ei_intact', .01, 20.5,
                                 ctl.DEFAULT_SETTINGS, 56112, sink)
        self.assertEqual(result['spent_ticks'], 2020)
        self.assertTrue(all(event['cumulative_cost'] == event['cumulative_cost_ticks']/100 for event in result['events']))

    def test_repeated_fantasy_update_algebra_matches_actual_conditioning_and_parent_is_immutable(self):
        x, raw, y = fabricated_pool(count=25)
        initial = initial_set(x, 0, 6)
        normalized = np.array([ctl.normalize_observed_row(row) for row in raw])
        encoder = ctl.fit_initial_encoder(initial, normalized[initial])
        g = encoder.transform(normalized)
        model = ctl.make_network(x, initial, y[initial], g[initial], 1e-8)
        missing = sorted(set(range(25))-set(initial))
        model = model.with_scan(missing[0], g[missing[0]])
        model = model.with_paired(missing[1], g[missing[1]], y[missing[1]])
        for mode, index in [('xrd', missing[2]), ('property', missing[0]), ('paired', missing[3])]:
            before = ctl.state_fingerprint(model, False)
            scores = g[index][None, :]
            values = None if mode == 'xrd' else np.array([y[index]])
            hypothetical = model.future_means(index, mode, scores, values)[0]
            if mode == 'xrd':
                conditioned = model.with_scan(index, g[index])
            elif mode == 'property':
                conditioned = model.with_property(index, y[index])
            else:
                conditioned = model.with_paired(index, g[index], y[index])
            np.testing.assert_allclose(hypothetical, conditioned.analytic_mean(), rtol=1e-8, atol=1e-8)
            self.assertEqual(before, ctl.state_fingerprint(model, False))
            self.assertNotEqual(before, ctl.state_fingerprint(conditioned, False))

    def test_maximum_smooth_scan_path_consumes_fixed_source_ridge_once(self):
        x, raw, y = fabricated_pool(count=49, smooth=True)
        initial = initial_set(x, 0, 6)
        normalized = np.array([ctl.normalize_observed_row(row) for row in raw])
        encoder = ctl.fit_initial_encoder(initial, normalized[initial])
        g = encoder.transform(normalized)
        model = ctl.make_network(x, initial, y[initial], g[initial], 1e-8)
        for covariance in model.g_cov:
            np.testing.assert_array_equal(covariance[initial], 0.)
        for index in sorted(set(range(49))-set(initial)):
            model = model.with_scan(index, g[index])
            for covariance in model.g_cov:
                np.testing.assert_array_equal(covariance[index], 0.)
                np.testing.assert_array_equal(covariance[:, index], 0.)
        for index in sorted(set(range(49))-set(initial))[:14]:
            model = model.with_property(index, y[index])
        self.assertEqual(len(model.scanned), 49)
        self.assertEqual(len(model.initial), 20)


if __name__ == '__main__':
    with threadpool_limits(limits=1):
        unittest.main()
