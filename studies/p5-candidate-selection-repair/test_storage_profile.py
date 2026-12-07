"""Fabricated quota and source-sized profile witnesses."""
import json
from pathlib import Path
import tempfile
import unittest
from hashlib import sha256
import storage_profile

class Storage(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
        self.write('STORAGE_PROFILE_MULTIPART.json',json.loads((Path(__file__).parent/'STORAGE_PROFILE_MULTIPART.json').read_text()))
        (self.root/'fixture.py').write_bytes(b'fixture');self.pins={'fixture.py':sha256(b'fixture').hexdigest()}
        self.config={'implementation_sha256':self.pins,'settings':{'workers':8}}
        self.write('validation_config.json',self.config)
        self.evidence={'implementation_sha256_before':self.pins.copy(),'implementation_sha256_after':self.pins.copy(),
            'settings':{'workers':8},'aggregate_peak_rss_bytes':1024**3,'output_upper_bound_bytes':30*1024**2,
            'zip_upper_bound_bytes':20*1024**2,'all_resource_checks_pass':True,'conservative_runtime_seconds':6500}
        self.evidence.update(archive_format='p5_bounded_result_parts_v1',maximum_part_zip_bytes=128*1024**2,max_aggregate_zip_bytes=256*1024**2,maximum_parts=5,logical_group_bytes=64*1024**2)
        self.evidence.update(resource_admission_mode='target_only_all_pool_coarse_refine',fixed_production_fantasies=2048,max_science_libraries_by_io=32)
        (self.root/'diagnostic_summary.json').write_bytes(b'{}')
        self.evidence['diagnostic_summary_sha256']=sha256(b'{}').hexdigest()
        self.save()
    def tearDown(self):self.temp.cleanup()
    def write(self,name,value):(self.root/name).write_text(json.dumps(value))
    def save(self):self.write('validation_resource_profile_multipart.json',self.evidence)
    def test_source_matched_reviewed_evidence_admitted(self):storage_profile.validate_evidence(self.root,'validation')
    def test_source_mutation_rejected(self):
        (self.root/'fixture.py').write_bytes(b'changed')
        with self.assertRaises(ValueError):storage_profile.validate_evidence(self.root,'validation')
    def test_worstcase_budget_overrun_rejected(self):
        self.evidence['conservative_runtime_seconds']=12001;self.save()
        with self.assertRaises(ValueError):storage_profile.validate_evidence(self.root,'validation')
    def test_aggregate_memory_not_parent_only_rejected(self):
        self.evidence['aggregate_peak_rss_bytes']=13*1024**3;self.save()
        with self.assertRaises(ValueError):storage_profile.validate_evidence(self.root,'validation')
    def test_returned_zip_over_profile_rejected(self):
        self.evidence['zip_upper_bound_bytes']=257*1024**2;self.save()
        with self.assertRaises(ValueError):storage_profile.validate_evidence(self.root,'validation')
    def test_changed_settings_rejected(self):
        self.evidence['settings']['workers']=16;self.save()
        with self.assertRaises(ValueError):storage_profile.validate_evidence(self.root,'validation')
    def test_fresh_quota_floor_enforced(self):
        self.assertEqual(storage_profile.evaluate_headroom({'hard_limit_kib':1024*1000,'used_kib':1024*579}),421)
        with self.assertRaises(ValueError):storage_profile.evaluate_headroom({'hard_limit_kib':1024*1000,'used_kib':1024*745})
    def test_zero_negative_nonfinite_evidence_rejected(self):
        for key in ['aggregate_peak_rss_bytes','output_upper_bound_bytes','zip_upper_bound_bytes','conservative_runtime_seconds']:
            original=self.evidence[key]
            for value in [0,-1,float('nan'),float('inf')]:
                self.evidence[key]=value;self.save()
                with self.assertRaises(ValueError):storage_profile.validate_evidence(self.root,'validation')
            self.evidence[key]=original
    def test_resource_pass_requires_boolean_true(self):
        self.evidence['all_resource_checks_pass']='true';self.save()
        with self.assertRaises(ValueError):storage_profile.validate_evidence(self.root,'validation')
    def test_changed_target_microbenchmark_rejected(self):
        (self.root/'diagnostic_summary.json').write_bytes(b'changed')
        with self.assertRaises(ValueError):storage_profile.validate_evidence(self.root,'validation')
    def test_nonfixed_fidelity_or_wrong_admission_mode_rejected(self):
        self.evidence['fixed_production_fantasies']=256;self.save()
        with self.assertRaises(ValueError):storage_profile.validate_evidence(self.root,'validation')
        self.evidence['fixed_production_fantasies']=2048;self.evidence['resource_admission_mode']='local_intersection';self.save()
        with self.assertRaises(ValueError):storage_profile.validate_evidence(self.root,'validation')

if __name__=='__main__':unittest.main()
