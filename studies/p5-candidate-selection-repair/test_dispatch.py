"""Fabricated one-attempt and stage-binding guards; never connects to Locust."""
from io import BytesIO
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile
import dispatch
import storage_profile

class Dispatch(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
        self.patch=patch.object(dispatch,'HERE',self.root);self.patch.start()
    def tearDown(self):self.patch.stop();self.temp.cleanup()
    def state(self,phase='validation',**extra):
        value={'phase':phase,'status':'prepared','submitted_jobs':0,'job_id':None,
            'remote_directory':'research-factory-workers/studies/fixture','freeze_sha256':'fixture'}|extra
        dispatch.write(self.root/(phase+'_state.json'),value);return value
    def payload(self):
        frozen=self.root/'frozen_validation';frozen.mkdir();(frozen/'freeze.json').write_text('{}')
        bundle=self.root/'validation_input.zip';bundle.write_bytes(b'fixture')
        self.state(freeze_sha256=dispatch.digest(frozen/'freeze.json'),input_zip_sha256=dispatch.digest(bundle))
    def test_invalid_phase_rejected(self):
        with self.assertRaises(ValueError):dispatch.paths('other')
    def test_no_reprepare_existing_stage(self):
        self.state(status='complete',submitted_jobs=1)
        with self.assertRaises(ValueError):dispatch.prepare('validation')
    def test_cannot_resubmit_consumed_or_uncertain_stage(self):
        for status in ['submitted','submitting','submission_uncertain','complete','collected']:
            self.state(status=status,submitted_jobs=1)
            with patch.object(dispatch,'network') as network:
                with self.assertRaises(ValueError):dispatch.submit('validation')
                network.assert_not_called()
    def test_quota_failure_does_not_consume_attempt(self):
        self.payload()
        with (patch.object(dispatch,'network',return_value=(None,{})),
              patch.object(storage_profile,'require_headroom',side_effect=ValueError('insufficient quota'))):
            with self.assertRaises(ValueError):dispatch.submit('validation')
        self.assertEqual(json.loads((self.root/'validation_state.json').read_text())['submitted_jobs'],0)
    def test_lost_submission_cannot_retry(self):
        self.payload();target={'python':'worker/python','account':'test','partition':'test','qos':'test'}
        calls=[]
        def fail(*args):calls.append(args);raise RuntimeError('connection lost')
        with (patch.object(dispatch,'network',return_value=(fail,target)),
              patch.object(storage_profile,'require_headroom',return_value={'headroom_passes':True})):
            with self.assertRaises(RuntimeError):dispatch.submit('validation')
            with self.assertRaises(ValueError):dispatch.submit('validation')
        state=json.loads((self.root/'validation_state.json').read_text())
        self.assertEqual(state['status'],'submission_uncertain');self.assertEqual(len(calls),1)
    def test_changed_frozen_payload_blocks_submission(self):
        self.payload();(self.root/'validation_input.zip').write_bytes(b'changed')
        with patch.object(dispatch,'network') as network:
            with self.assertRaises(ValueError):dispatch.submit('validation')
            network.assert_not_called()
    def test_wrong_job_archive_not_extracted(self):
        self.state(status='submitted',submitted_jobs=1,job_id='123')
        buffer=BytesIO()
        with ZipFile(buffer,'w') as archive:
            archive.writestr('remote_result.json',json.dumps({'phase':'validation','slurm_job_id':'999','freeze_sha256':'fixture'}))
        with patch.object(dispatch,'network',return_value=(lambda *args:buffer.getvalue(),{})):
            with self.assertRaises(ValueError):dispatch.collect('validation')
        self.assertFalse((self.root/'validation_result').exists())
    def test_science_cannot_bypass_failed_validation(self):
        dispatch.write(self.root/'validation_audit.json',{'status':'fail'})
        self.state(status='complete',submitted_jobs=1)
        with self.assertRaises(ValueError):dispatch.scientific_gate({'stage_binding':{}})
    def test_science_requires_exact_validated_cohort_and_fidelity(self):
        (self.root/'frozen_validation').mkdir()
        for name in dispatch.ALGORITHMS:
            (self.root/name).write_bytes(b'same');(self.root/'frozen_validation'/name).write_bytes(b'same')
        output=self.root/'validation_result/output';(output/'resource_profile').mkdir(parents=True)
        (output/'full_rehearsal').mkdir()
        dispatch.write(output/'validation_summary.json',{'resource_profile_file':'resource_profile/production_profile.json',
            'full_rehearsal_file':'full_rehearsal/resource_fixture_result.json'})
        for path in [output/'artifact_manifest.json',output/'cohort_seal_before_development.json',
                     output/'resource_profile/production_profile.json',self.root/'frozen_validation/validation_config.json',
                     output/'full_rehearsal/resource_fixture_result.json']:
            path.write_text('{}')
        audit={'status':'pass','all_independent_checks_pass':True,'all_numerical_checks_pass':True,'all_phase1_checks_pass':True,
            'chosen_fantasies':2048,'library_count':32,
            'validated_algorithm_sha256':{name:dispatch.digest(self.root/name) for name in dispatch.ALGORITHMS},
            'validation_manifest_sha256':dispatch.digest(output/'artifact_manifest.json'),
            'validation_summary_sha256':dispatch.digest(output/'validation_summary.json'),
            'validation_config_sha256':dispatch.digest(self.root/'frozen_validation/validation_config.json'),
            'cohort_seal_sha256':dispatch.digest(output/'cohort_seal_before_development.json'),
            'resource_profile_sha256':dispatch.digest(output/'resource_profile/production_profile.json'),
            'full_rehearsal_sha256':dispatch.digest(output/'full_rehearsal/resource_fixture_result.json')}
        dispatch.write(self.root/'validation_audit.json',audit)
        self.state(status='complete',submitted_jobs=1)
        binding={'validation_certificate_sha256':dispatch.digest(self.root/'validation_audit.json'),'chosen_fantasies':2048,
            'full_rehearsal_sha256':audit['full_rehearsal_sha256']}
        dispatch.scientific_gate({'library_count':32,'stage_binding':binding})
        with self.assertRaises(ValueError):dispatch.scientific_gate({'library_count':64,'stage_binding':binding})
        with self.assertRaises(ValueError):dispatch.scientific_gate({'library_count':32,'stage_binding':binding|{'chosen_fantasies':64}})
        (self.root/'rollout.py').write_bytes(b'changed')
        with self.assertRaises(ValueError):dispatch.scientific_gate({'library_count':32,'stage_binding':binding})

    def diagnostic_fixture(self):
        output=self.root/'diagnostic_result/output';output.mkdir(parents=True)
        frozen=self.root/'frozen_diagnostic';frozen.mkdir()
        for path in [output/'artifact_manifest.json',output/'diagnostic_summary.json',frozen/'diagnostic_config.json',self.root/'diagnostic_summary.json']:
            path.write_bytes(b'{}')
        for path in [self.root/'controller.py',frozen/'controller.py']:path.write_bytes(b'policy')
        pins={'controller.py':dispatch.digest(self.root/'controller.py')}
        audit={'status':'pass','audit_integrity_verified':True,'diagnostic_protocol_completed':True,'all_registered_looks_complete':True,
            'implementation_sha256':pins,'diagnostic_manifest_sha256':dispatch.digest(output/'artifact_manifest.json'),
            'diagnostic_summary_sha256':dispatch.digest(output/'diagnostic_summary.json'),
            'diagnostic_config_sha256':dispatch.digest(frozen/'diagnostic_config.json'),
            'contrasts':{'coverage_improvement':-1.0}}
        dispatch.write(self.root/'diagnostic_audit.json',audit);self.state(phase='diagnostic',status='complete',submitted_jobs=1)
        config={'implementation_sha256':pins,'stage_binding':{'diagnostic_certificate_sha256':dispatch.digest(self.root/'diagnostic_audit.json'),
            'diagnostic_summary_sha256':audit['diagnostic_summary_sha256']}}
        return audit,config
    def test_diagnostic_integrity_not_favorable_result_gates_validation(self):
        audit,config=self.diagnostic_fixture()
        dispatch.diagnostic_gate(config)
    def test_incomplete_diagnostic_cannot_advance(self):
        audit,config=self.diagnostic_fixture();audit['all_registered_looks_complete']=False
        dispatch.write(self.root/'diagnostic_audit.json',audit)
        config['stage_binding']['diagnostic_certificate_sha256']=dispatch.digest(self.root/'diagnostic_audit.json')
        with self.assertRaises(ValueError):dispatch.diagnostic_gate(config)
    def test_diagnostic_source_tamper_blocks_validation(self):
        _,config=self.diagnostic_fixture();(self.root/'frozen_diagnostic/controller.py').write_bytes(b'changed')
        with self.assertRaises(ValueError):dispatch.diagnostic_gate(config)
    def test_copied_diagnostic_evidence_cannot_be_substituted(self):
        _,config=self.diagnostic_fixture();(self.root/'diagnostic_summary.json').write_bytes(b'different')
        with self.assertRaises(ValueError):dispatch.diagnostic_gate(config)

    def calibration_fixture(self):
        output=self.root/'diagnostic_result/output';output.mkdir(parents=True)
        path=output/'H14-composition-tables.npz';path.write_bytes(b'audited calibration bytes')
        name=path.relative_to(self.root).as_posix();value=dispatch.digest(path)
        dispatch.write(output/'artifact_manifest.json',{'artifacts':{path.name:{'sha256':value}}})
        dispatch.write(self.root/'diagnostic_audit.json',{'status':'pass','audit_integrity_verified':True,
            'diagnostic_manifest_sha256':dispatch.digest(output/'artifact_manifest.json')})
        dispatch.write(self.root/'validation_resource_profile_multipart.json',{'bootstrap_source_sha256':{name:value}})
        return name,value,path
    def test_exact_audited_calibration_packet_admitted(self):
        name,value,_=self.calibration_fixture()
        self.assertTrue(dispatch.permitted_frozen_binary('validation',name,value,{}))
    def test_calibration_tamper_or_unlisted_binary_rejected(self):
        name,value,path=self.calibration_fixture();path.write_bytes(b'changed')
        self.assertFalse(dispatch.permitted_frozen_binary('validation',name,value,{}))
        for other in ['data/E64_known_priors.npz','diagnostic_result/output/actual_truth.npz','diagnostic_result/output/copied-H14-composition-tables.npz']:
            self.assertFalse(dispatch.permitted_frozen_binary('validation',other,value,{}))
        self.assertFalse(dispatch.permitted_frozen_binary('science',name,value,{}))
        self.assertFalse((self.root/'frozen_validation').exists())
    def test_calibration_needs_both_bootstrap_and_audit_binding(self):
        name,value,_=self.calibration_fixture()
        dispatch.write(self.root/'validation_resource_profile_multipart.json',{'bootstrap_source_sha256':{name:'wrong'}})
        self.assertFalse(dispatch.permitted_frozen_binary('validation',name,value,{}))
        dispatch.write(self.root/'validation_resource_profile_multipart.json',{'bootstrap_source_sha256':{name:value}})
        dispatch.write(self.root/'diagnostic_audit.json',{'status':'pass','audit_integrity_verified':True,'diagnostic_manifest_sha256':'wrong'})
        self.assertFalse(dispatch.permitted_frozen_binary('validation',name,value,{}))

if __name__=='__main__':unittest.main()
