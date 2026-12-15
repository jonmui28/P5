"""Fabricated E118 checks for the archive/evaluator boundary and paired replay."""

from argparse import Namespace
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

import model
import replay


def fixture():
    rng = np.random.default_rng(118021)
    pair = np.array([(i,j) for i in range(14,24) for j in range(29,39)], dtype=np.int16)
    nominal = np.zeros((len(pair), 118))
    nominal[:,7] = .6
    nominal[np.arange(len(pair))[:,None],pair-1] = .2
    ids = np.array([f"anonymous-{i:03}" for i in range(len(pair))])
    strata = np.repeat(list(replay.STRATA), 50)
    peak = np.zeros((len(pair),20,2))
    peak[:,:5,0] = np.linspace(19,64,5)[None,:] + pair[:,1,None]/5 + rng.normal(0,1.7,(len(pair),5))
    peak[:,:5,1] = rng.uniform(.2,7,size=(len(pair),5))
    native = np.sin(pair[:,1]/3) - 2*np.cos(pair[:,0]/7) + 0.15*peak[:,0,1]
    return ids, pair, nominal, strata, peak, native


class ReplayTests(unittest.TestCase):
    def test_exact_zero_capacity_and_cation_swap_symmetry(self):
        _, pair, _, _, peaks, native = fixture()
        geo = model.prepare_geometry(pair[:50])
        alternate = model.prepare_geometry(pair[:50, ::-1])
        np.testing.assert_array_equal(geo.distances, alternate.distances)
        for a,b in zip(geo.kernels, alternate.kernels):
            np.testing.assert_array_equal(a,b)
            self.assertGreater(np.linalg.eigvalsh(a).min(),-1e-9)
        start = replay._initial_sets(geo,0)[0]["sites"]
        recipe = model.acquisition(geo,start,-native[start],None,"recipe")
        zero = model.acquisition(geo,start,-native[start],peaks[start],"structure",capacity=0.0)
        np.testing.assert_array_equal(recipe[0],zero[0])
        np.testing.assert_array_equal(recipe[1],zero[1])
        with self.assertRaisesRegex(ValueError,"Only paid"):
            model.acquisition(geo,start,-native[start],peaks[:50],"structure")

    def test_same_training_for_hidden_and_own_scan_diagnostic(self):
        _, pair, _, _, peaks, native = fixture()
        geo = model.prepare_geometry(pair[:50])
        start = replay._initial_sets(geo,0)[0]["sites"]
        first = model.diagnostic(geo,start,-native[start],peaks[start])
        changed = peaks[start].copy()
        changed[0,:5,0] += 20
        second = model.diagnostic(geo,start,-native[start],changed)
        k = "hidden_structure_contrast_error"
        self.assertEqual(first["folds"][0][k],second["folds"][0][k])
        self.assertNotEqual(first["folds"][0]["forecast_fingerprint_squared_error"],
                            second["folds"][0]["forecast_fingerprint_squared_error"])

    def test_public_and_scan_only_registration_then_one_full_fabricated_shard(self):
        ids,pair,x,stratum,peaks,native=fixture()
        with TemporaryDirectory() as p:
            work=Path(p)
            public, evaluator, scan_only, reg, check, result = [work/n for n in
               ("public.npz","evaluator.npz","scan-only.npz","registration.json","preflight.json","result.json")]
            np.savez_compressed(public,ids=ids,pair=pair,x=x,stratum=stratum)
            np.savez_compressed(evaluator,ids=ids,y=native,peaks=peaks)
            np.savez_compressed(scan_only,ids=ids,peaks=peaks)
            replay._write_json(reg,replay.registration(public,scan_only,fabricated=True))
            replay.preflight(Namespace(public=public,evaluator=scan_only,registration=reg,output=check))
            self.assertEqual(replay.load_json(check)["scope"],"identity and paid-start peak arrays only")
            check.unlink()
            replay._write_json(reg,replay.registration(public,evaluator,fabricated=True))
            replay.preflight(Namespace(public=public,evaluator=evaluator,registration=reg,output=check))
            name=list(replay.STRATA)[0]
            replay.run(Namespace(public=public,evaluator=evaluator,registration=reg,preflight=check,
                                 output=result,stratum=name,start_index=0))
            report=replay.load_json(result)
            registered=replay.load_json(reg)
            initial=registered["strata"][name]["starts"][0]["sites"]
            geo=model.prepare_geometry(pair[:50])
            self.assertEqual(report["native_optimum"],native[:50].min())
            self.assertEqual(report["registration_sha256"],replay.sha256(reg))
            for arm,mode,seed in replay.ARMS:
                row=report["arms"][arm]
                sites=row["sites"]
                self.assertEqual(len(set(sites)),40)
                self.assertEqual(sites[:12],initial)
                self.assertEqual(row["site_ids"],ids[sites].tolist())
                np.testing.assert_allclose(row["confirmed_regret"],
                                           np.minimum.accumulate(native[sites])-native[:50].min())
                tapes=row["model_peak_tapes"]
                self.assertEqual(len(tapes),0 if mode=="recipe" else 28)
                for count,tape in enumerate(tapes,12):
                    paid=np.asarray(sites[:count])
                    mapped = np.arange(count) if seed is None else replay.paid_map(geo,paid,seed)
                    self.assertEqual(tape,paid[mapped].tolist())
                    if seed is not None:
                        a=replay.paid_map(geo,paid[::-1],seed)
                        np.testing.assert_array_equal(paid[mapped],paid[::-1][a][::-1])
                        self.assertTrue(np.all(mapped!=np.arange(count)))


if __name__ == "__main__":
    unittest.main()
