"""Fabricated metadata, serialization, and prior/power algebra; no native gate/draw."""
from pathlib import Path
from time import perf_counter
import copy
import io
import json
import tempfile
import unittest
from unittest.mock import patch
import numpy as np
from threadpoolctl import threadpool_limits
import controller as ctl
import generator as gen
import joint_gp as gp
import preflight_worker as pre
import resource_fixture as resource
import worker

HERE=Path(__file__).resolve().parent

class PrerequisiteTests(unittest.TestCase):
    def test_affinity_and_gate_on_small_toy_covariances_only(self):
        bank=gp.build_priors(gp.ternary_grid()[np.linspace(0,350,30,dtype=int)]);ids=[0,5,10,15,20,25]
        values=gp.covariance_identifiability(bank,ids)
        a,b=[k[np.ix_(ids,ids)] for k in bank.covariance]
        expected=np.exp(.25*(np.linalg.slogdet(a)[1]+np.linalg.slogdet(b)[1])-.5*np.linalg.slogdet((a+b)/2)[1])
        self.assertAlmostEqual(values['bhattacharyya_affinity'],expected,places=13)
        gate=pre.prior_identifiability(bank,ids)
        self.assertEqual(gate['passed'],expected>=.60 and expected-expected**2>=.05)
        self.assertGreaterEqual(gate['equal_prior_bayes_error_upper_bound'],gate['equal_prior_bayes_error_lower_bound'])
        self.assertTrue(gate['strict_positive_conditional_pattern_information'])

    def test_variance_plan_ignores_common_mean_shift_and_has_no_small_fallback(self):
        low=pre.variance_only_plan(np.linspace(-.01,.01,64));shift=pre.variance_only_plan(np.linspace(-.01,.01,64)+10)
        self.assertEqual(low['selected_library_count'],128);self.assertEqual(low['n_required'],shift['n_required'])
        mid=pre.variance_only_plan(np.linspace(-.3,.3,64));self.assertEqual(mid['selected_library_count'],256)
        high=pre.variance_only_plan(np.linspace(-3.,3.,64));self.assertIsNone(high['selected_library_count']);self.assertFalse(high['passed'])
        self.assertEqual(low['sigma_plan'],.125)
        with self.assertRaises(ValueError):pre.variance_only_plan(np.zeros(63))

    def test_literal_full_tape_NPZ_bound_with_high_entropy_layout_arrays(self):
        rng=np.random.Generator(np.random.PCG64(902612079901))
        arrays={key:rng.normal(size=(14,2,351)) for key in ['component_mean','component_variance','component_ei']}
        arrays.update(weights=rng.uniform(size=(14,2)),ei=rng.normal(size=(14,351)),eligible=rng.integers(0,2,size=(14,351),dtype=np.uint8).astype(bool))
        buffer=io.BytesIO();np.savez_compressed(buffer,**arrays)
        bound=resource.literal_shape_bounds()
        self.assertLessEqual(len(buffer.getvalue()),bound['forecasts_npz_per_episode_upper'])
        self.assertLessEqual(bound['combined_raw_upper_bytes'],512*1024**2)
        self.assertEqual(bound['episodes'],1280)

    def test_adversarial_full_history_and_JSONL_serialization_ceiling(self):
        bank=gp.build_priors(gp.ternary_grid()[np.linspace(0,350,30,dtype=int)])
        fields=gen.generate_library(bank,gen.sampling_factors(bank),gen.TOY_LIBRARY_BASE+2,purpose='mathematical_fixture',master_seed=gen.TOY_MASTER_SEED)
        history,_=ctl.run_episode(bank,[0,5,10,15,20,25],worker.ObservationService(fields,'f'*64),'independent_source_null_ei')
        def widest(value):
            if isinstance(value,dict):return {key:widest(item) for key,item in value.items()}
            if isinstance(value,list):return [widest(item) for item in value]
            if isinstance(value,float):return -1.2345678901234567e-123
            if isinstance(value,int) and not isinstance(value,bool):return 350
            return value
        value=widest(history);bound=resource.literal_shape_bounds()
        raw=json.dumps(value,separators=(',',':'),allow_nan=False).encode()+b'\n'
        self.assertLessEqual(len(raw),bound['history_json_per_episode_upper'])
        rows=[]
        for decision in value['decisions']:
            row=dict(decision);row.pop('decision_sha256')
            rows.append(json.dumps(row,sort_keys=True,allow_nan=False))
        self.assertLessEqual(len(('\n'.join(rows)+'\n').encode()),bound['decision_JSONL_per_episode_upper'])

    def metadata_fixture(self,root):
        for name in worker.SOURCE_FILES:(root/name).write_bytes((HERE/name).read_bytes())
        spec=root/'SCIENTIFIC_SPEC.json';worker.write_json(spec,{'fabricated_metadata_only':True})
        pins={name:worker.digest(root/name) for name in worker.SOURCE_FILES}
        summary={'all_preflight_checks_pass':True,'scientific_admission_pass':True,'selected_library_count':128,
            'chosen_library_count':128,'scientific_spec_sha256':worker.digest(spec),'model_specification':worker.MODEL_SPEC,'policy_specification':worker.POLICY_SPEC}
        proof={'all_resource_checks_pass':True,'library_count':256,'implementation_sha256_before':pins,'implementation_sha256_after':pins,'model_specification':worker.MODEL_SPEC,'policy_specification':worker.POLICY_SPEC,'scientific_spec_sha256':worker.digest(spec)}
        worker.write_json(root/'preflight_summary.json',summary);worker.write_json(root/'resource.json',proof)
        cert={'status':'pass','all_independent_checks_pass':True,'scientific_admission_pass':True,'chosen_library_count':128,
            'implementation_sha256':pins,'model_specification':worker.MODEL_SPEC,'policy_specification':worker.POLICY_SPEC,
            'scientific_spec_sha256':worker.digest(spec),'preflight_summary_sha256':worker.digest(root/'preflight_summary.json'),
            'resource_proof_sha256':worker.digest(root/'resource.json')}
        worker.write_json(root/'audit.json',cert)
        binding={'scientific_spec_path':spec.name,'scientific_spec_sha256':worker.digest(spec)}
        for key,name in [('preflight_summary','preflight_summary.json'),('preflight_certificate','audit.json'),('resource_proof','resource.json')]:binding.update({key+'_path':name,key+'_sha256':worker.digest(root/name)})
        config={'schema_version':worker.SCHEMA,'phase':'science','inputs_sha256':{name:worker.digest(root/name) for name in ['SCIENTIFIC_SPEC.json','preflight_summary.json','resource.json','audit.json']},
            'implementation_sha256':pins,'pool_size':351,'starts':1,'library_count':128,'expected_episodes':512,'settings':worker.SETTINGS,'stage_binding':binding}
        return config,cert

    def test_science_prerequisites_complete_contract_before_field_entry(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);config,cert=self.metadata_fixture(root)
            with patch.object(worker,'__file__',str(root/'worker.py')):
                worker.validate_config(config);self.assertTrue(worker.require_science_prerequisites(config,root))
                for mutation in ['admission','model','policy','spec','cohort','status']:
                    changed=copy.deepcopy(cert)
                    if mutation=='admission':changed['scientific_admission_pass']=False
                    elif mutation=='model':changed.pop('model_specification')
                    elif mutation=='policy':changed.pop('policy_specification')
                    elif mutation=='spec':changed['scientific_spec_sha256']='0'*64
                    elif mutation=='cohort':changed['chosen_library_count']=256
                    else:changed['status']='not_passed'
                    worker.write_json(root/'audit.json',changed)
                    config['stage_binding']['preflight_certificate_sha256']=worker.digest(root/'audit.json')
                    with self.assertRaises(ValueError):worker.require_science_prerequisites(config,root)

    def test_actual_main_rejects_certificate_before_any_generation(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);config,cert=self.metadata_fixture(root);cert['scientific_admission_pass']=False
            worker.write_json(root/'audit.json',cert);newhash=worker.digest(root/'audit.json')
            config['stage_binding']['preflight_certificate_sha256']=newhash;config['inputs_sha256']['audit.json']=newhash
            worker.write_json(root/'config.json',config)
            with patch.object(worker,'__file__',str(root/'worker.py')),patch.dict('os.environ',{'SLURM_JOB_ID':'1'}),patch('sys.argv',['worker.py','--config',str(root/'config.json'),'--output',str(root/'unused_output')]),patch.object(worker,'run_study',side_effect=AssertionError('Fieldentry forbidden')) as run:
                with self.assertRaises(ValueError):worker.main()
                run.assert_not_called()
            self.assertFalse((root/'unused_output').exists())

    def test_nested_manifest_is_in_outer_inventory(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);(root/'nested').mkdir();worker.write_json(root/'nested/artifact_manifest.json',{'child':1});worker.write_json(root/'nested/execution_environment.json',{'child':2})
            worker.seal_artifacts(root,{'implementation_sha256':worker.source_pins(),'inputs_sha256':{}},'a'*64,perf_counter(),0,{'aggregate_peak_rss_bytes':0})
            manifest=json.loads((root/'artifact_manifest.json').read_text())
            self.assertEqual(set(manifest['artifacts']),{'nested/artifact_manifest.json','nested/execution_environment.json'})

if __name__=='__main__':
    with threadpool_limits(limits=1):unittest.main()
