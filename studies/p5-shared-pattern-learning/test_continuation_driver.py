"""Metadata-only continuation guards and call-contract fixtures; no GP fields/gates."""
from pathlib import Path
import ast
import copy
import json
import tempfile
import unittest
from unittest.mock import patch
from threadpoolctl import threadpool_limits
import continuation_driver as driver

HERE=Path(__file__).resolve().parent

class ContinuationTests(unittest.TestCase):
    def fixture(self,root,phase='development'):
        for name in driver.ORIGINAL_PINS:(root/name).write_bytes((HERE/name).read_bytes())
        (root/'continuation_driver.py').write_bytes((HERE/'continuation_driver.py').read_bytes())
        original={
            'scientific_spec':HERE/'SCIENTIFIC_SPEC.json',
            'original_preflight_config':HERE/'frozen_preflight/preflight_config.json',
            'original_preflight_summary':HERE/'preflight_result/output/preflight_summary.json',
            'original_preflight_manifest':HERE/'preflight_result/output/artifact_manifest.json',
            'original_preflight_audit':HERE/'preflight_audit.json',
            'original_prior_gate':HERE/'preflight_result/output/prior_identifiability.json',
            'original_resource_proof':HERE/'preflight_result/output/resource/resource_fixture_result.json'}
        binding={};inputs={}
        for key,path in original.items():
            target=root/(key+'.json');target.write_bytes(path.read_bytes());binding[key+'_path']=target.name
            binding[key+'_sha256']=driver.digest(target);inputs[target.name]=driver.digest(target)
        amendment=root/'OPERATIONAL_AMENDMENT.md';amendment.write_text('FIXTURE ONLY, not an execution approval.\n')
        spec=root/'CONTINUATION_SPEC.json';driver.common.write_json(spec,{'schema_version':'p5_e66_delivery_continuation_spec_v1',
            'scientific_spec_sha256':driver.ORIGINAL_SPEC_SHA,'original_implementation_sha256':driver.ORIGINAL_PINS,
            'model_specification':driver.common.MODEL_SPEC,'policy_specification':driver.common.POLICY_SPEC,
            'operational_settings':driver.OPERATIONAL_SETTINGS,'development_libraries':64,'scientific_cohorts':[128,256],'fixture_only':True})
        for key,path in [('operational_amendment',amendment),('continuation_spec',spec)]:
            binding[key+'_path']=path.name;binding[key+'_sha256']=driver.digest(path);inputs[path.name]=driver.digest(path)
        resource=driver.read(root/binding['original_resource_proof_path'])
        admission=root/'continuation_admission.json';driver.common.write_json(admission,{
            'schema_version':'p5_e66_delivery_continuation_admission_v1','admitted':True,'all_checks_pass':True,'fixture_only':True,
            'implementation_sha256':driver.ORIGINAL_PINS,'scientific_spec_sha256':driver.ORIGINAL_SPEC_SHA,
            'model_specification':driver.common.MODEL_SPEC,'policy_specification':driver.common.POLICY_SPEC,'operational_settings':driver.OPERATIONAL_SETTINGS,
            'allowed_original_failed_check':driver.ALLOWED_OLD_FAILURE,'operational_amendment_sha256':driver.digest(amendment),
            'continuation_spec_sha256':driver.digest(spec),
            'original_input_sha256':{key:binding[key+'_sha256'] for key in driver.ORIGINAL_BINDINGS},'resource_projection':driver.projection(resource)})
        binding.update(continuation_admission_path=admission.name,continuation_admission_sha256=driver.digest(admission));inputs[admission.name]=driver.digest(admission)
        config={'schema_version':driver.SCHEMA,'phase':phase,'implementation_sha256':driver.ORIGINAL_PINS,
            'settings':driver.common.SETTINGS,'operational_sha256':{'continuation_driver.py':driver.digest(root/'continuation_driver.py')},
            'inputs_sha256':inputs,'pool_size':351,'starts':1,'library_count':64 if phase=='development' else 128,
            'expected_episodes':256 if phase=='development' else 512,'stage_binding':binding}
        return config

    def replace_json(self,root,config,key,value):
        path=root/config['stage_binding'][key+'_path'];driver.common.write_json(path,value)
        sha=driver.digest(path);config['stage_binding'][key+'_sha256']=sha;config['inputs_sha256'][path.name]=sha

    def add_development(self,root,config,admitted=True):
        provenance=driver.provenance(config);plan={'passed':admitted,'selected_library_count':128 if admitted else None,'fixture_only':True}
        plan_path=root/'development_power_plan.json';driver.common.write_json(plan_path,plan)
        summary={'completed':True,'development_status':'pass' if admitted else 'power_nonpass','scientific_admission_pass':admitted,
            'chosen_library_count':128 if admitted else None,'completed_episodes':256,'development_fields_generated':64,'scientific_fields_generated':0,
            'development_power_plan_sha256':driver.digest(plan_path),**provenance}
        summary_path=root/'development_summary.json';driver.common.write_json(summary_path,summary)
        cert={'status':'pass','all_independent_checks_pass':True,'scientific_admission_pass':admitted,'chosen_library_count':128 if admitted else None,
            'development_summary_sha256':driver.digest(summary_path),'development_power_plan_sha256':driver.digest(plan_path),**provenance,'fixture_only':True}
        cert_path=root/'development_audit.json';driver.common.write_json(cert_path,cert)
        for key,path in [('development_summary',summary_path),('development_power_plan',plan_path),('development_certificate',cert_path)]:
            config['stage_binding'][key+'_path']=path.name;config['stage_binding'][key+'_sha256']=driver.digest(path);config['inputs_sha256'][path.name]=driver.digest(path)
        return summary,cert

    def test_development_metadata_contract_without_any_gate_or_field_call(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);config=self.fixture(root)
            with patch.object(driver.gen,'generate_library',side_effect=AssertionError('No fields')),patch.object(driver.common.gp,'build_priors',side_effect=AssertionError('No native priors')):
                self.assertTrue(driver.require_prerequisites(config,root))
            original=driver.read(root/config['stage_binding']['original_preflight_summary_path'])
            self.assertFalse(original['scientific_admission_pass']);self.assertEqual(original['preflight_status'],'resource_nonpass')

    def test_changed_source_original_proof_flags_model_seed_and_caps_rejected(self):
        for kind in ['source','proof','settings_seed','model','ops_cap','admission_flag']:
            with self.subTest(kind=kind),tempfile.TemporaryDirectory() as directory:
                root=Path(directory);config=copy.deepcopy(self.fixture(root))
                if kind=='source':(root/'controller.py').write_bytes((root/'controller.py').read_bytes()+b'\n')
                elif kind=='proof':
                    value=driver.read(root/config['stage_binding']['original_resource_proof_path']);value['resource_checks']['source_unchanged']=False
                    self.replace_json(root,config,'original_resource_proof',value)
                elif kind=='settings_seed':config['settings']['science_master_seed']+=1
                elif kind in ['model','ops_cap']:
                    value=driver.read(root/config['stage_binding']['continuation_spec_path'])
                    if kind=='model':value['model_specification']['pattern_prior']=[.9,.1]
                    else:value['operational_settings']['worker_seconds']=4800
                    self.replace_json(root,config,'continuation_spec',value)
                else:
                    value=driver.read(root/config['stage_binding']['continuation_admission_path']);value['admitted']=False
                    self.replace_json(root,config,'continuation_admission',value)
                with self.assertRaises(ValueError):driver.require_prerequisites(config,root)

    def test_independent_DEV_integrity_PASS_without_admission_cannot_enter_science(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);config=self.fixture(root,'science');self.add_development(root,config,False)
            with self.assertRaises(ValueError):driver.require_prerequisites(config,root)

    def test_science_requires_same_driver_MODEL_POLICY_SPEC_cohort_and_cert(self):
        for kind in ['valid','driver','model','policy','spec','cohort','certificate_status']:
            with self.subTest(kind=kind),tempfile.TemporaryDirectory() as directory:
                root=Path(directory);config=self.fixture(root,'science');summary,certificate=self.add_development(root,config)
                if kind=='driver':certificate['operational_sha256']={'continuation_driver.py':'0'*64}
                elif kind=='model':certificate.pop('model_specification')
                elif kind=='policy':certificate.pop('policy_specification')
                elif kind=='spec':certificate['scientific_spec_sha256']='0'*64
                elif kind=='cohort':certificate['chosen_library_count']=256
                elif kind=='certificate_status':certificate['all_independent_checks_pass']=False
                self.replace_json(root,config,'development_certificate',certificate)
                if kind=='valid':self.assertTrue(driver.require_prerequisites(config,root))
                else:
                    with self.assertRaises(ValueError):driver.require_prerequisites(config,root)

    def test_development_calls_unchanged_registered_study_and_variance_rule_in_sorted_order(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);config=self.fixture(root);output=root/'output';received=[]
            def fake_study(out,count,**kwargs):
                self.assertEqual(count,64);self.assertEqual(kwargs,{'purpose':'development','library_seed_base':driver.gen.DEVELOPMENT_LIBRARY_BASE,'master_seed':driver.gen.DEVELOPMENT_MASTER_SEED})
                Path(out).mkdir();records=[]
                for seed in reversed(range(driver.gen.DEVELOPMENT_LIBRARY_BASE,driver.gen.DEVELOPMENT_LIBRARY_BASE+64)):
                    for arm in driver.common.ctl.ARMS:records.append({'library_seed':seed,'arm':arm,'terminal_confirmed_simple_regret':1.})
                driver.common.write_json(Path(out)/'records.json',records);return records,{}
            original_rule=driver.original_preflight.variance_only_plan
            def rule(values):received.append(list(values));return original_rule(values)
            with patch.object(driver.common,'run_study',side_effect=fake_study) as run,patch.object(driver.original_preflight,'variance_only_plan',side_effect=rule),patch.object(driver.gen,'generate_library',side_effect=AssertionError('No fields')):
                summary=driver.run_development(output,config)
            self.assertEqual(run.call_count,1);self.assertEqual(received,[[0.]*64]);self.assertEqual(summary['chosen_library_count'],128)
            plan=driver.read(output/'development_power_plan.json');self.assertEqual(plan['library_seeds'],sorted(plan['library_seeds']))
            self.assertEqual(plan['rule_source_sha256'],driver.ORIGINAL_PINS['preflight_worker.py'])

    def test_only_registered_scientific_entrypoints_and_arguments_are_used(self):
        tree=ast.parse((HERE/'continuation_driver.py').read_text())
        calls=[node for node in ast.walk(tree) if isinstance(node,ast.Call)]
        old_calls=[node.func.attr for node in calls if isinstance(node.func,ast.Attribute) and isinstance(node.func.value,ast.Name) and node.func.value.id=='original_preflight']
        self.assertEqual(old_calls,['variance_only_plan'])
        common_calls=[node.func.attr for node in calls if isinstance(node.func,ast.Attribute) and isinstance(node.func.value,ast.Name) and node.func.value.id=='common']
        self.assertLessEqual(set(common_calls),{'source_pins','write_json','run_study'})
        studies=[node for node in calls if isinstance(node.func,ast.Attribute) and isinstance(node.func.value,ast.Name) and node.func.value.id=='common' and node.func.attr=='run_study']
        self.assertEqual(len(studies),2)
        self.assertEqual({next(k.value.value for k in call.keywords if k.arg=='purpose') for call in studies},{'development','scientific'})
        self.assertFalse(any(isinstance(node.func,ast.Name) and node.func.id in ['setattr','exec','eval'] for node in calls))

    def test_science_main_enters_original_study_only_with_passed_exact_DEV_contract(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);config=self.fixture(root,'science');self.add_development(root,config,True)
            driver.common.write_json(root/'config.json',config)
            def fake_study(out,count,**kwargs):
                self.assertEqual(count,128);self.assertEqual(kwargs,{'purpose':'scientific','library_seed_base':driver.gen.SCIENCE_LIBRARY_BASE,'master_seed':driver.gen.SCIENCE_MASTER_SEED})
                Path(out).mkdir();driver.common.write_json(Path(out)/'diagnostics.json',{'all_structural_checks_pass':True,'fixture_only':True})
                return [{'fixture_only':True}]*512,{}
            with patch.object(driver,'HERE',root),patch('sys.argv',['continuation_driver.py','--config',str(root/'config.json'),'--output',str(root/'output')]),patch.dict('os.environ',{'SLURM_JOB_ID':'1'}),patch.object(driver.common,'run_study',side_effect=fake_study) as run,patch.object(driver.gen,'generate_library',side_effect=AssertionError('No fields')) as generate:
                driver.main();self.assertEqual(run.call_count,1);generate.assert_not_called()
            manifest=driver.read(root/'output/artifact_manifest.json')
            self.assertEqual(manifest['implementation_sha256'],driver.ORIGINAL_PINS)
            self.assertEqual(manifest['operational_sha256'],config['operational_sha256']);self.assertEqual(manifest['completed_episodes'],512)

    def test_actual_main_rejects_unadmitted_DEV_before_run_or_prior(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);config=self.fixture(root,'science');self.add_development(root,config,False);driver.common.write_json(root/'config.json',config)
            with patch.object(driver,'HERE',root),patch('sys.argv',['continuation_driver.py','--config',str(root/'config.json'),'--output',str(root/'unused')]),patch.dict('os.environ',{'SLURM_JOB_ID':'1'}),patch.object(driver.common,'run_study',side_effect=AssertionError('No fieldentry')) as run:
                with self.assertRaises(ValueError):driver.main()
                run.assert_not_called();self.assertFalse((root/'unused').exists())

if __name__=='__main__':
    with threadpool_limits(limits=1):unittest.main()
