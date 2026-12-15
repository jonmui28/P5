"""Fabricated W–Re–Os phase worker checks; no measured evaluator access."""

import argparse
from itertools import product
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

import model
import replay


def fixture():
    recipes = [(1+3*a, 3*b, 99-3*a-3*b) for a, b in product(range(8), repeat=2)]
    x = np.array(recipes, dtype=float) / 100
    z = (np.arange(len(x)) + np.floor(18 * x[:, 0] + 25 * x[:, 1])).astype(int) % 5
    y = 90.0 + 12.0 * z + 15.0 * np.sin(28 * x[:, 0]) + 7.0 * np.cos(34 * x[:, 1])
    return x, z, y


def brute_matching_size(graph):
    if len(graph) < 2:
        return 0
    size = brute_matching_size(graph[1:, 1:])
    for partner in np.flatnonzero(graph[0]):
        rest = [j for j in range(1, len(graph)) if j != partner]
        size = max(size, 1 + brute_matching_size(graph[np.ix_(rest, rest)]))
    return size


class PhaseChecks(unittest.TestCase):
    def test_exact_zero_capacity_and_compact_paid_only(self):
        x, z, y = fixture()
        geo = model.prepare_geometry(x)
        paid = [7, 0, 5, 37, 13, 18, 8, 11, 6, 3, 28, 21]
        base = model.acquisition(geo, paid, y[paid], None, "recipe")
        reduced = model.acquisition(geo, paid, y[paid], z[paid], "phase", phase_capacity=0)
        np.testing.assert_array_equal(base[0], reduced[0])
        np.testing.assert_array_equal(base[1], reduced[1])
        for unavailable in (None, z):
            with self.assertRaisesRegex(ValueError, "compact paid"):
                model.acquisition(geo, paid, y[paid], unavailable, "phase")
        _, actual = model.acquisition(geo, paid, y[paid], z[paid], "phase")
        self.assertGreater(np.max(np.abs(actual - base[1])), 1e-3)
        rename = np.array([4, 3, 0, 2, 1])
        _, permuted = model.acquisition(geo, paid, y[paid], rename[z[paid]], "phase")
        np.testing.assert_allclose(actual, permuted, atol=1e-12, rtol=1e-12)

    def test_conditional_phase_ei_matches_dense_recipe_plus_category_gp(self):
        x, z, y = fixture()
        geo = model.prepare_geometry(x)
        paid = np.array([0, 4, 6, 11, 29, 31, 47, 61])
        query = np.array([5, 12, 36])
        centered = (y[paid] - y[paid].mean()) / y[paid].std()
        train = geo.kernels[0][np.ix_(paid, paid)] + (model.PROPERTY_NUGGET + model.JITTER) * np.eye(len(paid))
        cross = geo.kernels[0][np.ix_(query, paid)]
        phase = model._phase_information(geo, paid, query, z[paid])
        seen, states, probability = phase
        self.assertTrue(np.all(probability > 0))
        np.testing.assert_allclose(probability.sum(axis=1), 1.0)
        gain = model.PHASE_CAPACITY
        exact_cov = train + gain * seen @ seen.T
        exact_y = np.linalg.solve(exact_cov, centered)
        effects = []
        for state in states:
            links = cross + gain * state @ seen.T
            means = links @ exact_y
            variances = 1.0 + model.PROPERTY_NUGGET + gain * (state @ state)
            variances -= np.sum(links * np.linalg.solve(exact_cov, links.T).T, axis=1)
            effects.append(model._expected_improvement(means, variances, centered.max()))
        target, _ = model._component(train, cross, centered, centered.max(), phase, gain)
        np.testing.assert_allclose(target, np.sum(probability * np.array(effects).T, axis=1),
                                   atol=1e-12, rtol=1e-12)

    def test_one_hop_matching_is_maximum_and_keeps_isolated_identity(self):
        x, _, _ = fixture()
        geo = model.prepare_geometry(x)
        paid = np.array([1, 9, 2, 0, 10, 17, 21, 63])
        donor = replay.paid_map(geo, paid, 111)
        moved = np.flatnonzero(donor != np.arange(len(paid)))
        self.assertEqual(len(moved) // 2, brute_matching_size(geo.hops[np.ix_(paid, paid)] == 1))
        np.testing.assert_array_equal(donor[donor], np.arange(len(paid)))
        self.assertTrue(np.all(geo.hops[paid[moved], paid[donor[moved]]] == 1))
        self.assertEqual(donor[-1], len(paid) - 1)
        alternate = replay.paid_map(geo, paid[::-1], 111)
        np.testing.assert_array_equal(paid[donor], paid[::-1][alternate][::-1])

    def test_full_fabricated_paid_receipts(self):
        x, z, y = fixture()
        ids = np.array([f"patch-{i}" for i in range(len(x))])
        with TemporaryDirectory() as tmp:
            temp = Path(tmp)
            a, b, reg, out = [temp / name for name in ("a.npz", "b.npz", "reg.json", "result.json")]
            np.savez_compressed(a, x=x, ids=ids, elements=["W", "Re", "Os"])
            np.savez_compressed(b, ids=ids, phase=z, y=y)
            replay.register(argparse.Namespace(input=a, evaluation=b, register=reg, fabricated=True))
            launch = argparse.Namespace(input=a, evaluation=b, register=reg, output=out, worker_index=0)
            replay.run(launch)
            registered = json.loads(reg.read_text(encoding="utf-8"))
            result = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(result["registration_sha256"], replay.sha256(reg))
            row, = result["starts"]
            iso = registered["starts"][0]["sites"]
            geo = model.prepare_geometry(x)
            for name, mode, seed in replay.ARMS:
                arm = row["arms"][name]
                sites = arm["sites"]
                self.assertEqual(sites[:12], iso)
                self.assertEqual(len(sites), 40)
                self.assertEqual(len(set(sites)), 40)
                self.assertEqual(arm["site_ids"], ids[sites].tolist())
                self.assertEqual(len(arm["selected_ei"]), 28)
                np.testing.assert_allclose(arm["confirmed_regret"], y.max() - np.maximum.accumulate(y[sites]))
                self.assertEqual(len(arm["model_phase_tapes"]), 28 if mode == "phase" else 0)
                for step, tape in enumerate(arm["model_phase_tapes"], start=12):
                    paid = np.array(sites[:step])
                    donor = replay.paid_map(geo, paid, seed) if seed is not None else np.arange(step)
                    self.assertEqual(tape, paid[donor].tolist())
                    self.assertEqual(arm["model_phase_lot_tapes"][step-12], ids[tape].tolist())
            intact = row["arms"]["phase"]["sites"]
            for name, _, seed in replay.ARMS:
                if seed is not None:
                    qc = row["same_intact_history_map_quality"][name]
                    self.assertEqual(len(qc["prefixes"]), 28)
                    for count, record in enumerate(qc["prefixes"], start=12):
                        prefix = np.asarray(intact[:count])
                        donor = replay.paid_map(geo, prefix, seed)
                        self.assertEqual(record["moved"], int(np.count_nonzero(donor != np.arange(count))))
                        self.assertEqual(record["phase_changed"], int(np.count_nonzero(z[prefix] != z[prefix[donor]])))
            registered["counts"]["total"] += 1
            reg.write_text(json.dumps(registered), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Registration differs"):
                replay.run(launch)


if __name__ == "__main__":
    unittest.main()
