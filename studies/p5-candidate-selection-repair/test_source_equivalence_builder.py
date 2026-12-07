"""Fabricated metadata-only tests for the strict source-equivalence bridge."""
from pathlib import Path
import json
import shutil
import tempfile
import unittest

import source_equivalence as bridge

HERE=Path(__file__).resolve().parent

class SourceEquivalenceTests(unittest.TestCase):
    def fixture(self, root):
        (root/'lineage_source').mkdir()
        for name in bridge.SOURCE_FILES:
            old=(HERE/'lineage_source'/name).read_bytes()
            (root/'lineage_source'/name).write_bytes(old)
            (root/name).write_bytes(bridge.expected_current_bytes(name,old))
        shutil.copyfile(HERE/'source_equivalence.py',root/'source_equivalence.py')
        shutil.copyfile(HERE/'diagnostic_result/output/diagnostic_summary.json',root/'diagnostic_summary.json')
        pins={name:bridge.digest(root/name) for name in bridge.SOURCE_FILES}
        approval={'schema_version':'p5_delivery_source_equivalence_v1','status':'approved',
            'allowed_transform_id':bridge.TRANSFORM_ID,'old_implementation_sha256':bridge.ORIGINAL_PINS,
            'new_implementation_sha256':pins,'source_equivalence_sha256':bridge.digest(root/'source_equivalence.py'),
            'lineage_source_directory':'lineage_source','diagnostic_summary_sha256':bridge.DIAGNOSTIC_SUMMARY_SHA,
            'original_negative_resource_profile_sha256':bridge.ORIGINAL_NEGATIVE_SHA}
        path=root/'approval.json';path.write_text(json.dumps(approval))
        binding={'source_equivalence_approval_path':'approval.json','source_equivalence_approval_sha256':bridge.digest(path),
            'diagnostic_summary_path':'diagnostic_summary.json'}
        diagnostic=json.loads((root/'diagnostic_summary.json').read_text())
        return pins,approval,binding,diagnostic

    def test_exact_guard_amendment_with_explicit_receipt_accepted(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);pins,approval,binding,diagnostic=self.fixture(root)
            self.assertTrue(bridge.require_diagnostic_binding(root,binding,diagnostic,pins))
            self.assertTrue(bridge.require_diagnostic_binding(root,{'stage_binding':binding},diagnostic,pins))
            self.assertEqual(sum(pins[name]!=bridge.ORIGINAL_PINS[name] for name in pins),2)

    def test_any_unlisted_current_byte_rejected_even_if_receipt_mapping_updated(self):
        for name in bridge.SOURCE_FILES:
            with self.subTest(name=name),tempfile.TemporaryDirectory() as directory:
                root=Path(directory);pins,approval,binding,diagnostic=self.fixture(root)
                path=root/name;path.write_bytes(path.read_bytes()+b'\n# unauthorized change\n')
                pins[name]=bridge.digest(path);approval['new_implementation_sha256']=pins
                (root/'approval.json').write_text(json.dumps(approval))
                binding['source_equivalence_approval_sha256']=bridge.digest(root/'approval.json')
                with self.assertRaises(ValueError):bridge.require_diagnostic_binding(root,binding,diagnostic,pins)

    def test_original_math_or_policy_byte_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);pins,approval,binding,diagnostic=self.fixture(root)
            path=root/'lineage_source/controller.py';path.write_bytes(path.read_bytes()+b'\n')
            with self.assertRaises(ValueError):bridge.require_diagnostic_binding(root,binding,diagnostic,pins)

    def test_guard_change_beyond_exact_whitelist_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);pins,approval,binding,diagnostic=self.fixture(root)
            path=root/'resource_fixture.py';path.write_bytes(path.read_bytes().replace(b"row['result_zip_bytes'] <= 256",b"row['result_zip_bytes'] <= 512"))
            pins['resource_fixture.py']=bridge.digest(path)
            with self.assertRaises(ValueError):bridge.verify_source_bytes(root,pins)

    def test_unapproved_or_stale_helper_or_receipt_or_summary_rejected(self):
        for mutation in ['status','helper','receipt','summary','escape']:
            with self.subTest(mutation=mutation),tempfile.TemporaryDirectory() as directory:
                root=Path(directory);pins,approval,binding,diagnostic=self.fixture(root)
                if mutation=='status':
                    approval['status']='pending';(root/'approval.json').write_text(json.dumps(approval))
                    binding['source_equivalence_approval_sha256']=bridge.digest(root/'approval.json')
                elif mutation=='helper':(root/'source_equivalence.py').write_bytes(b'changed')
                elif mutation=='receipt':binding['source_equivalence_approval_sha256']='0'*64
                elif mutation=='summary':diagnostic['implementation_sha256_before']=pins
                else:binding['source_equivalence_approval_path']='../approval.json'
                with self.assertRaises((ValueError,FileNotFoundError)):bridge.require_diagnostic_binding(root,binding,diagnostic,pins)

if __name__=='__main__':unittest.main()
