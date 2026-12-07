"""One-start/source/prerequisite contracts on fabricated metadata, no fields/network."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import dispatch as d

class Guards(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
        self.here=patch.object(d,'HERE',self.root);self.here.start()
        self.net=patch.object(d,'network',side_effect=AssertionError('Network forbidden in fixtures'));self.net.start()
    def tearDown(self):self.net.stop();self.here.stop();self.temp.cleanup()
    def test_unknown_phase_rejects(self):
        with self.assertRaises(ValueError):d.paths('historical')
    def test_allocation_fixed_both_stages(self):
        self.assertEqual(set(d.LIMITS),{'preflight','development','science'})
        self.assertEqual(d.LIMITS['preflight'],{'cpus':8,'memory_mib':16384,'slurm_minutes':90,'worker_seconds':4800})
        self.assertTrue(all(d.LIMITS[p]=={'cpus':8,'memory_mib':16384,'slurm_minutes':45,'worker_seconds':2400} for p in ('development','science')))
        self.assertEqual(sum(v['slurm_minutes'] for v in d.LIMITS.values()),180)
        self.assertEqual(sum(v['worker_seconds'] for v in d.LIMITS.values()),9600)
    def test_state_prevents_reset(self):
        d.write(self.root/'preflight_state.json',{'status':'submission_uncertain'})
        with self.assertRaises(ValueError):d.prepare('preflight')
    def test_frozen_directory_prevents_reset(self):
        (self.root/'frozen_preflight').mkdir()
        with self.assertRaises(ValueError):d.prepare('preflight')
    def test_input_archive_prevents_reset(self):
        (self.root/'preflight_input.zip').write_bytes(b'preserved')
        with self.assertRaises(ValueError):d.prepare('preflight')
    def test_unapproved_packet_cannot_freeze(self):
        d.write(self.root/'preflight_review_approval.json',{'status':'revision','phase':'preflight','formal_review_pass':1})
        with self.assertRaises(ValueError):d.prepare('preflight')
        self.assertFalse((self.root/'frozen_preflight').exists())
    def test_fourth_formal_pass_rejected(self):
        d.write(self.root/'preflight_review_approval.json',{'status':'approved','phase':'preflight','formal_review_pass':4})
        with self.assertRaises(ValueError):d.prepare('preflight')
    def test_consumed_start_never_submits(self):
        for status in ['submitted','submitting','submission_uncertain','complete','failed']:
            d.write(self.root/'preflight_state.json',{'status':status,'submitted_jobs':1})
            with self.assertRaises(ValueError):d.submit('preflight')
    def test_changed_input_archive_never_submits(self):
        (self.root/'frozen_preflight').mkdir();d.write(self.root/'frozen_preflight/freeze.json',{})
        (self.root/'preflight_input.zip').write_bytes(b'changed')
        d.write(self.root/'preflight_state.json',{'status':'prepared','submitted_jobs':0,
            'freeze_sha256':d.digest(self.root/'frozen_preflight/freeze.json'),'input_zip_sha256':'wrong'})
        with self.assertRaises(ValueError):d.submit('preflight')
    def test_incomplete_prerequisite_rejects_before_scientific_inputs(self):
        d.write(self.root/'preflight_state.json',{'status':'submitted'})
        d.write(self.root/'preflight_audit.json',{'status':'pass'})
        (self.root/'preflight_result/output').mkdir(parents=True)
        d.write(self.root/'preflight_result/output/preflight_summary.json',{})
        with self.assertRaises(ValueError):d.scientific_gate({})

if __name__=='__main__':unittest.main()
