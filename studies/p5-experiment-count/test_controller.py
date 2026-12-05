"""Fabricated full-count episodes and strict unsynthesized-data boundaries."""
from hashlib import sha256
import io
import json
import unittest
from unittest.mock import patch

import numpy as np
from threadpoolctl import threadpool_limits

import controller as ctl
from common import initial_set


def fabricated_pool(count=25, channels=89, smooth=False):
    rng = np.random.default_rng(56251)
    x = rng.dirichlet([1.3, 1.3, 1.3], size=count)
    p = np.linspace(0, 1, channels)
    profiles = np.array([.01+np.exp(-((p-center)/.10)**2) for center in [.2, .5, .8]])
    if smooth:
        fractions = x
    else:
        logits = np.column_stack([np.sin(9*x[:, 0]), np.cos(7*x[:, 1]), np.sin(5*x[:, 2])])
        fractions = np.exp(logits-logits.max(axis=1, keepdims=True)); fractions /= fractions.sum(axis=1, keepdims=True)
    raw = (fractions@profiles)*(100+50*x[:, 0])[:, None]
    target = 2+np.sin(7*x[:, 0])+1.2*np.cos(5*x[:, 1])+.5*np.sin(8*fractions[:, 0])
    return x, raw, target


class FixtureObserver:
    def __init__(self, raw, target, permutation=None):
        self.raw = raw; self.target = target
        self.permutation = np.arange(len(target)) if permutation is None else np.asarray(permutation)
        self.property_bought = set(); self.spectrum_bought = set(); self.queries = []

    def query(self, index, mode):
        if mode not in {'property', 'paired'} or index in self.property_bought:
            raise ValueError('Only unique synthesis/property experiments are permitted.')
        self.property_bought.add(index); self.queries.append((int(index), mode))
        result = {'y': float(self.target[index]), 'receipt': {'candidate_global_id': int(index), 'synthesized_candidate_global_id': int(index)}}
        if mode == 'paired':
            self.spectrum_bought.add(index)
            source = int(self.permutation[index]); raw = self.raw[source].copy()
            result['raw_xrd'] = raw
            result['receipt'].update(raw_source_global_id=source, raw_xrd_dtype=str(raw.dtype),
                raw_xrd_sha256=sha256(raw.tobytes()).hexdigest(),
                normalized_xrd_sha256=sha256(ctl.normalize_observed_row(raw).tobytes()).hexdigest())
        return result


def episode_fixture(arm):
    x, raw, target = fabricated_pool()
    initial = initial_set(x, 0, 6)
    permutation = np.roll(np.arange(len(x)), 1) if arm.endswith('shuffled') else None
    observer = FixtureObserver(raw, target, permutation)
    result = ctl.run_episode(x, initial, observer, arm, ctl.DEFAULT_SETTINGS, 562511, io.StringIO())
    return result, observer, (x, raw, target)


class ControllerTests(unittest.TestCase):
    def test_all_five_policies_run_exactly20_unique_experiments(self):
        for arm in ctl.ARMS:
            result, observer, _ = episode_fixture(arm)
            self.assertEqual(result['experiments_used'], 20)
            self.assertEqual(len(result['events']), 20)
            self.assertEqual(len(set(event['candidate'] for event in result['events'])), 20)
            self.assertEqual([event['experiment_index'] for event in result['events']], list(range(1, 21)))
            self.assertEqual(len(observer.queries), 20)
            self.assertEqual(len(result['property_measured']), 20)
            self.assertEqual(len(result['xrd_measured']), 0 if arm == 'composition_ei' else 20)
            self.assertTrue(all(event['mode'] == ('property' if arm == 'composition_ei' else 'paired') for event in result['events']))
            self.assertNotIn('spent', result); self.assertNotIn('xrd_price', result)
            for event in result['events'][6:]:
                self.assertNotEqual(event['state_before_sha256'], event['state_after_sha256'])

    def test_kg13_recomputations_and_exact_terminal_ei_boundary(self):
        calls = []
        original = ctl.ParentKnownNetwork.rank_actions
        def tracked(model, *args, **kwargs):
            calls.append(ctl.state_fingerprint(model, False))
            return original(model, *args, **kwargs)
        with patch.object(ctl.ParentKnownNetwork, 'rank_actions', new=tracked):
            result, _, _ = episode_fixture('paired_kg_intact')
        self.assertEqual(result['kg_recomputations'], 13)
        self.assertEqual(len(calls), 14)  # One first-decision independent audit.
        self.assertEqual(len(set(calls)), 13)
        self.assertEqual([row['phase'] for row in result['decisions']], ['paired_kg']*13+['terminal_ei_boundary'])
        self.assertEqual(result['events'][-1]['experiment_index'], 20)
        self.assertEqual(result['terminal_ei_boundary_experiment'], 20)
        self.assertEqual(result['policy_label'], 'Repeated paired KG with terminal EI boundary')
        for step, row in enumerate(result['decisions']):
            self.assertEqual(len(row['action_scores']), 25-6-step)
            self.assertEqual({item['mode'] for item in row['action_scores']}, {'paired'})
            self.assertTrue(all(item['experiment_count'] == 1 for item in row['action_scores']))
            if row['phase'] == 'paired_kg':
                self.assertTrue(all(item['gain'] == item['selection_score'] for item in row['action_scores']))

    def test_all_hidden_targets_and_assigned_unsynthesized_spectra_do_not_change_first_decision(self):
        x, raw, target = fabricated_pool()
        initial = initial_set(x, 0, 6)
        class StopBeforeAdaptive(FixtureObserver):
            def query(self, index, mode):
                if len(self.queries) == 6:
                    raise RuntimeError('fixture stops after committed first decision, before new synthesis')
                return super().query(index, mode)
        for arm in ['paired_ei_intact', 'paired_ei_shuffled', 'paired_kg_intact', 'paired_kg_shuffled']:
            permutation = np.roll(np.arange(len(x)), 1) if arm.endswith('shuffled') else np.arange(len(x))
            altered_raw = raw.copy(); altered_target = target.copy()
            hidden_candidates = sorted(set(range(len(x)))-set(initial))
            hidden_sources = sorted(set(range(len(x)))-set(permutation[initial]))
            altered_target[hidden_candidates] += 100*np.arange(1, len(hidden_candidates)+1)
            altered_raw[hidden_sources] = np.roll(altered_raw[hidden_sources], 9, axis=1)+3.
            packets = []
            for spectra, values in [(raw, target), (altered_raw, altered_target)]:
                sink = io.StringIO()
                with self.assertRaisesRegex(RuntimeError, 'fixture stops'):
                    ctl.run_episode(x, initial, StopBeforeAdaptive(spectra, values, permutation), arm,
                                    ctl.DEFAULT_SETTINGS, 562512, sink)
                packets.append(sink.getvalue())
            self.assertEqual(packets[0], packets[1])

    def test_candidate_parent_uncertainty_is_integrated_without_candidate_spectrum_input(self):
        x, raw, target = fabricated_pool()
        initial = initial_set(x, 0, 6)
        encoder = ctl.fit_initial_encoder(initial, np.array([ctl.normalize_observed_row(raw[i]) for i in initial]))
        g = encoder.transform(np.array([ctl.normalize_observed_row(raw[i]) for i in initial]))
        first = ctl.make_network(x, initial, target[initial], g, 1e-8)
        second = ctl.make_network(x, initial, target[initial], g, 1e-8)
        second.g_cov = [4*cov for cov in second.g_cov]
        missing = np.array(sorted(set(range(len(x)))-set(initial)))
        ei_first = first.expected_improvement(missing, 32)
        ei_second = second.expected_improvement(missing, 32)
        self.assertFalse(np.allclose(ei_first, ei_second, rtol=1e-10, atol=1e-12))
        first_ranked = first.rank_actions(ctl.paired_actions(first), 14., 0., 64, 562514)
        second_ranked = second.rank_actions(ctl.paired_actions(second), 14., 0., 64, 562514)
        first_gains = {row.action.candidate: row.expected_property_gain for row in first_ranked}
        second_gains = {row.action.candidate: row.expected_property_gain for row in second_ranked}
        self.assertFalse(np.allclose([first_gains[int(i)] for i in missing],
                                    [second_gains[int(i)] for i in missing], rtol=1e-10, atol=1e-12))
        # Neither method call accepts actual candidate spectral rows.

    def test_decision_is_committed_before_every_new_synthesis(self):
        x, raw, target = fabricated_pool()
        initial = initial_set(x, 0, 6); sink = io.StringIO()
        class InspectObserver(FixtureObserver):
            def query(self, index, mode):
                if len(self.queries) >= 6:
                    decision = json.loads(sink.getvalue().splitlines()[-1])
                    if (decision['selected']['candidate'], decision['selected']['mode']) != (index, mode):
                        raise AssertionError('Synthesis before matching committed decision.')
                return super().query(index, mode)
        ctl.run_episode(x, initial, InspectObserver(raw, target), 'paired_ei_intact', ctl.DEFAULT_SETTINGS, 562513, sink)

    def test_repeated_fantasy_update_matches_actual_paired_update_and_parent_is_immutable(self):
        x, raw, target = fabricated_pool(count=49, smooth=True)
        initial = initial_set(x, 0, 6)
        normalized = np.array([ctl.normalize_observed_row(row) for row in raw])
        encoder = ctl.fit_initial_encoder(initial, normalized[initial]); g = encoder.transform(normalized)
        model = ctl.make_network(x, initial, target[initial], g[initial], 1e-8)
        missing = sorted(set(range(len(x)))-set(initial))
        for index in missing[:3]:
            model = model.with_paired(index, g[index], target[index])
        before = ctl.state_fingerprint(model, False); index = missing[3]
        predicted = model.future_means(index, 'paired', g[index][None, :], np.array([target[index]]))[0]
        actual = model.with_paired(index, g[index], target[index])
        np.testing.assert_allclose(predicted, actual.analytic_mean(), rtol=1e-8, atol=1e-8)
        self.assertEqual(before, ctl.state_fingerprint(model, False))
        self.assertNotEqual(before, ctl.state_fingerprint(actual, False))


if __name__ == '__main__':
    with threadpool_limits(limits=1):
        unittest.main()
