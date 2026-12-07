"""Exact-null forecast storage fixtures; no scientific fields or kernel calculations."""
from pathlib import Path
import copy
import json
import tempfile
import unittest
import zipfile
import numpy as np
import controller as ctl
import worker

class ForecastAliasTests(unittest.TestCase):
    def fixture(self,root):
        rng=np.random.Generator(np.random.PCG64(902612079902))
        arrays={key:rng.normal(size=(14,2,30)) for key in ['component_mean','component_variance','component_ei']}
        arrays.update(weights=rng.uniform(size=(14,2)),ei=rng.normal(size=(14,30)),eligible=np.ones((14,30),bool))
        records=[]
        for arm in ctl.ARMS:
            folder=root/'episodes'/f'17-{arm}';folder.mkdir(parents=True)
            path=folder/'forecasts.npz';np.savez_compressed(path,**arrays)
            records.append({'library_seed':17,'arm':arm,'snapshot_file':path.relative_to(root).as_posix(),'snapshot_sha256':worker.digest(path)})
        return arrays,records

    def rewrite_reference(self,root,record,change):
        registry=json.loads((root/'forecast_aliases.json').read_text());row=registry['aliases'][0]
        change(row)
        local={key:value for key,value in row.items() if key not in ['alias_file','alias_sha256']}
        worker.write_json(root/row['alias_file'],local);row['alias_sha256']=worker.digest(root/row['alias_file'])
        record['snapshot_alias_sha256']=row['alias_sha256'];worker.write_json(root/'forecast_aliases.json',registry)

    def test_deterministic_NPZ_and_exact_roundtrip_with_one_hop_alias(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);arrays,records=self.fixture(root)
            source=root/records[0]['snapshot_file'];null=root/records[2]['snapshot_file']
            self.assertEqual(source.read_bytes(),null.read_bytes())
            original=null.read_bytes();worker.alias_null_forecasts(root,records)
            self.assertFalse(null.exists());resolved=worker.resolve_forecast(root,records[2]);self.assertEqual(resolved,source)
            self.assertEqual(resolved.read_bytes(),original)
            with np.load(resolved,allow_pickle=False) as archive:
                for key in ctl.VECTOR_KEYS:np.testing.assert_array_equal(archive[key],arrays[key])
            for record in [records[0],records[1],records[3]]:self.assertTrue(worker.resolve_forecast(root,record).exists())

    def test_no_precision_or_tolerance_based_alias(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);arrays,records=self.fixture(root);changed={key:value.copy() for key,value in arrays.items()}
            changed['ei'][0,0]+=1e-13;np.savez_compressed(root/records[2]['snapshot_file'],**changed)
            with self.assertRaises(ValueError):worker.alias_null_forecasts(root,records)
            self.assertTrue((root/records[2]['snapshot_file']).exists())

    def test_different_container_bytes_preserved_despite_equal_arrays(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);_,records=self.fixture(root);path=root/records[2]['snapshot_file']
            with zipfile.ZipFile(path,'a') as archive:archive.comment=b'unique container metadata retained'
            records[2]['snapshot_sha256']=worker.digest(path)
            worker.alias_null_forecasts(root,records)
            self.assertTrue(path.exists());self.assertEqual(records[2]['snapshot_storage'],'literal_npz')
            registry=json.loads((root/'forecast_aliases.json').read_text());self.assertEqual(registry['aliases'],[])

    def test_tamper_missing_chain_and_cross_library_rejected(self):
        for kind in ['tamper','missing','chain','cross_library','local_reference']:
            with self.subTest(kind=kind),tempfile.TemporaryDirectory() as directory:
                root=Path(directory);_,records=self.fixture(root);worker.alias_null_forecasts(root,records);record=records[2]
                if kind=='tamper':(root/records[0]['snapshot_file']).write_bytes(b'changed')
                elif kind in ['missing','chain']:
                    (root/records[0]['snapshot_file']).unlink()
                    if kind=='chain':worker.write_json(root/'chain.json',{'canonical':records[1]['snapshot_file']})
                elif kind=='cross_library':self.rewrite_reference(root,record,lambda row:row.update(canonical_path='episodes/18-property_only_ei/forecasts.npz'))
                else:(root/record['snapshot_alias_file']).write_text('{}')
                with self.assertRaises((ValueError,FileNotFoundError)):worker.resolve_forecast(root,record)

if __name__=='__main__':unittest.main()
