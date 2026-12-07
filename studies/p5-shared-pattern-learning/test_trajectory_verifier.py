"""Independent small algebra/receipt fixtures, not E66 prior-gate evaluation."""
import io
import copy
import json
import os
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch
import numpy as np
from scipy.linalg import block_diag
from scipy.stats import multivariate_normal
import joint_gp as source
import controller
import trajectory_verifier as audit

class IndependentAlgebraTests(unittest.TestCase):
    def setUp(self):
        n=24;t=np.linspace(0,1,n);self.x=np.c_[t,1-t,np.zeros(n)]
        separation=np.abs(np.arange(n)[:,None]-np.arange(n)[None,:])
        self.k=np.stack([np.exp(-separation/scale)+.1*np.eye(n) for scale in (2.,7.)])
        self.bank=source.PriorBank(self.x.copy(),self.k.copy(),{'scope':'contrived small SPD mathematical fixture'})
        self.ids=np.array([0,4,8,12,16,20]);self.y=np.sin(self.ids*.7);self.s=np.cos(self.ids*.5)

    def test_independent_full_density_component_posterior_and_mixture_EI(self):
        for mode in ('property_only','shared_pattern','independent_source_null','known_pattern_oracle'):
            paired=mode in ('shared_pattern','independent_source_null');oracle=1 if mode=='known_pattern_oracle' else None
            actual=source.posterior(self.bank,self.ids,self.y,self.s if paired else None,mode=mode,oracle_index=oracle)
            expected=audit.independent_posterior(self.k,self.ids,self.y,self.s if paired else None,mode=mode,oracle_index=oracle)
            for key in ('component_mean','component_variance','component_ei','weights','source_weights','log_y_likelihood','log_s_likelihood','ei','mean','variance'):
                np.testing.assert_allclose(actual[key],expected[key],atol=1e-11,rtol=1e-10)
            self.assertEqual(actual['log_weights'] is None,False)
            for i,k in enumerate(self.k):
                self.assertAlmostEqual(expected['log_y_likelihood'][i],multivariate_normal.logpdf(self.y,cov=k[np.ix_(self.ids,self.ids)]),places=11)

    def test_independent_four_state_null_and_known_parameter_source_identity(self):
        expected=audit.independent_posterior(self.k,self.ids,self.y,self.s,mode='independent_source_null')
        base=audit.independent_posterior(self.k,self.ids,self.y,mode='property_only')
        np.testing.assert_allclose(expected['independent_four_state_weights'].sum(axis=1),base['weights'],atol=1e-13)
        np.testing.assert_allclose(expected['independent_four_state_weights'].sum(axis=0),expected['source_weights'],atol=1e-13)
        for theta in (0,1):
            oracle=audit.independent_posterior(self.k,self.ids,self.y,self.s,mode='known_pattern_oracle',oracle_index=theta)
            k=self.k[theta];a=k[np.ix_(self.ids,self.ids)];joint=block_diag(a,a);cross=np.c_[k[:,self.ids],np.zeros((24,6))]
            np.testing.assert_allclose(cross@np.linalg.solve(joint,np.r_[self.y,self.s]),oracle['component_mean'][theta],atol=1e-12)
            self.assertEqual(oracle['log_weights'],[0. if i==theta else None for i in (0,1)])
        with self.assertRaises(ValueError):audit.independent_posterior(self.k,self.ids,self.y,mode='property_only',oracle_index=1)

    def test_source_changes_unknown_weights_not_conditional_property_components(self):
        a=audit.independent_posterior(self.k,self.ids,self.y,np.zeros(6),mode='shared_pattern')
        b=audit.independent_posterior(self.k,self.ids,self.y,np.array([10.,-10.]*3),mode='shared_pattern')
        for key in ('component_mean','component_variance','component_ei','log_y_likelihood'):np.testing.assert_array_equal(a[key],b[key])
        self.assertGreater(float(np.max(np.abs(a['weights']-b['weights']))),1e-5)
        true_mixture=.5*audit.expected_improvement(np.zeros(2),np.array([1.,9.]),0.).sum()
        self.assertGreater(abs(true_mixture-audit.expected_improvement(np.zeros(1),np.array([5.]),0.)[0]),.05)

    def test_prior_affinity_on_scalar_known_example_and_gate_boundary_semantics(self):
        # Scalar variances1/4: analytic coefficient sqrt(2*sqrt(4)/(1+4)).
        result=audit.prior_affinity(np.ones((1,1)),np.array([[4.]]));B=np.sqrt(.8)
        self.assertAlmostEqual(result['affinity'],B,places=14);self.assertAlmostEqual(result['paired_affinity'],.8,places=14)
        self.assertAlmostEqual(result['property_Bayes_error_lower'],(1-np.sqrt(.2))/2,places=14)
        self.assertTrue(audit.classify_gate(.60)['passed'])
        self.assertEqual(audit.classify_gate(.95)['interpretation'],'prerequisite_not_certified')
        self.assertEqual(audit.classify_gate(.10)['interpretation'],'certified_initial_near_identification')
        self.assertFalse(audit.classify_gate(1.)['passed'])
        # Prove the proposed naive bound subtraction never certifies an increase.
        B=np.linspace(0,1,101);lower=(1-np.sqrt(1-B*B))/2;paired_upper=B*B/2
        self.assertLessEqual(float(np.max(lower-paired_upper)),1e-14)

    def test_variance_only_size_rule_mean_sign_invariance_and_cap(self):
        constant=audit.independent_size_plan(np.zeros(64));self.assertEqual(constant['selected_library_count'],128);self.assertEqual(constant['required_libraries'],50)
        self.assertEqual(constant['sigma_plan'],.125)
        values=.2*np.sin(np.arange(64));a=audit.independent_size_plan(values)
        for altered in (-values,values+10.):
            b=audit.independent_size_plan(altered)
            self.assertAlmostEqual(a['sigma_plan'],b['sigma_plan'],places=12);self.assertEqual(a['selected_library_count'],b['selected_library_count'])
            self.assertEqual(a['bootstrap_indices_sha256'],b['bootstrap_indices_sha256'])
        self.assertIsNone(audit.independent_size_plan(10*np.sin(np.arange(64)))['selected_library_count'])
        with self.assertRaises(ValueError):audit.independent_size_plan(np.zeros(63))

    def test_complete_twenty_step_source_controller_against_independent_weighted_EI(self):
        fields={'y':np.sin(np.arange(24)*.7),'shared':np.cos(np.arange(24)*.5),'independent':np.sin(np.arange(24)*.19)}
        class Observer:
            def __init__(self,stream):self.stream=stream;self.seen=[]
            def query(obs,candidate,channel):
                if len(obs.seen)>=6:self.assertTrue(obs.stream.getvalue())
                self.assertNotIn(candidate,obs.seen);obs.seen.append(candidate)
                r={'y':float(fields['y'][candidate]),'receipt':{'candidate':candidate,'channel':channel}}
                if channel:r['s']=float(fields[channel][candidate])
                return r
        trajectories={}
        for arm,mode in zip(controller.ARMS,audit.MODES):
            stream=io.StringIO();oracle=1 if mode=='known_pattern_oracle' else None
            history,vectors=controller.run_episode(self.bank,self.ids,Observer(stream),arm,stream,oracle_index=oracle)
            ids=[];ys=[];ss=[];channel=history['source_channel']
            for i,event in enumerate(history['events']):
                candidate=event['candidate'];self.assertEqual(event['experiment_index'],i+1)
                if i>=6:
                    expected=audit.independent_posterior(self.k,ids,ys,ss if channel else None,mode=mode,oracle_index=oracle)
                    eligible=np.setdiff1d(np.arange(24),ids);chosen=int(eligible[np.argmax(expected['ei'][eligible])]);self.assertEqual(candidate,chosen)
                    for key in ('component_mean','component_variance','component_ei','weights'):
                        np.testing.assert_allclose(vectors[key][i-6],expected[key],atol=1e-11,rtol=1e-10)
                ids.append(candidate);ys.append(event['observed_y'])
                if channel:ss.append(event['observed_s'])
                self.assertEqual(event['confirmed_best_observed'],max(ys))
            self.assertEqual(len(ids),len(set(ids)));self.assertEqual(len(ids),20);self.assertEqual(len(stream.getvalue().splitlines()),14)
            trajectories[arm]=(ids,vectors)
        self.assertEqual(trajectories['property_only_ei'][0],trajectories['independent_source_null_ei'][0])
        for key in controller.VECTOR_KEYS:np.testing.assert_array_equal(trajectories['property_only_ei'][1][key],trajectories['independent_source_null_ei'][1][key])

class StageContractTests(unittest.TestCase):
    def setUp(self):
        self.here=Path(__file__).resolve().parent

    def test_current_config_literal_only_no_prior_or_world_execution(self):
        with patch.object(audit,'registered_geometry',side_effect=AssertionError('Native geometry/gate not authorized during review')):
            cfg=audit.audit_config(self.here/'preflight_config.json')
        self.assertEqual(cfg['phase'],'preflight');self.assertEqual(audit.literal_bounds()['raw'],532531728)

    def test_saved_small_fixture_full_study_and_alias_tampering(self):
        original=self.here/'test_artifacts/small_mathematical_fixture'
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)/'saved';shutil.copytree(original,root)
            with np.load(root/'known_priors.npz',allow_pickle=False) as q:priors={key:q[key] for key in q.files}
            priors['initial']=audit.load_json(root/'geometry_and_initial.json')['initial']
            priors['fingerprint']=audit.sha256((audit.array_digest(priors['composition'])+'|'+audit.array_digest(priors['covariance'])).encode()).hexdigest()
            result=audit.audit_study(root,1,purpose='mathematical_fixture',library_seed_base=902612079904,master_seed=9026120799,mathematical_priors=priors)
            self.assertEqual(result['episodes'],4);self.assertEqual(result['property_receipts'],80);self.assertEqual(result['source_receipts'],40)
            records=audit.load_json(root/'records.json');record=next(r for r in records if r['arm']=='independent_source_null_ei')
            registry_path=root/'forecast_aliases.json';registry=audit.load_json(registry_path)
            self.assertEqual(len(registry['aliases']),1)
            # Re-hashing a forged local/global descriptor must not legitimize a
            # different library, another information arm, a chain or traversal.
            for key,value in [('library_seed',902612079905),('canonical_path',record['snapshot_file']),
                    ('canonical_path','episodes/902612079904-shared_pattern_ei/forecasts.npz'),('canonical_path','../forecasts.npz'),('sha256','0'*64)]:
                bad=copy.deepcopy(registry);bad['aliases'][0][key]=value;row=bad['aliases'][0]
                local={k:v for k,v in row.items() if k not in ('alias_file','alias_sha256')};alias_path=root/row['alias_file']
                alias_path.write_text(json.dumps(local));row['alias_sha256']=audit.digest(alias_path);registry_path.write_text(json.dumps(bad))
                changed=record|{'snapshot_alias_sha256':row['alias_sha256']}
                with self.assertRaises((ValueError,FileNotFoundError)):audit.independent_forecast_resolver(root,changed)
            # Restore bytes and prove canonical content tampering is rejected.
            shutil.copyfile(original/'forecast_aliases.json',registry_path)
            row=registry['aliases'][0];shutil.copyfile(original/row['alias_file'],root/row['alias_file'])
            canonical=root/row['canonical_path'];canonical.write_bytes(canonical.read_bytes()+b'tampered')
            with self.assertRaises(ValueError):audit.independent_forecast_resolver(root,record)

    def test_zero_episode_stop_integrity_is_distinct_from_admission(self):
        cfg=audit.load_json(self.here/'preflight_config.json');pins=cfg['implementation_sha256'];spec=cfg['stage_binding']['scientific_spec_sha256']
        fake_gate={'passed':False,'classification':'prerequisite_not_certified','scope':'fabricated_branch_only'}
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);gate=root/'prior_identifiability.json';gate.write_text(json.dumps(fake_gate))
            summary={'completed':True,'preflight_status':'prior_gate_nonpass','all_preflight_checks_pass':False,'scientific_admission_pass':False,
                'chosen_library_count':None,'selected_library_count':None,'completed_episodes':0,'scientific_fields_generated':0,
                'development_fields_generated':0,'resource_fields_generated':0,'prior_gate_file':gate.name,'prior_gate_sha256':audit.digest(gate),
                'resource_proof_file':None,'resource_proof_sha256':None,'development_power_file':None,'development_power_sha256':None,
                'model_specification':cfg['settings']['model_specification'],'policy_specification':cfg['settings']['policy_specification'],
                'scientific_spec_sha256':spec,'implementation_sha256_before':pins,'implementation_sha256_after':pins,'elapsed_seconds':.2,
                'stop_reason':'fixed_covariance_initialization_prerequisite_not_met_no_retuning'}
            def save():
                (root/'preflight_summary.json').write_text(json.dumps(summary))
                diagnostics={k:summary[k] for k in ('preflight_status','scientific_admission_pass','chosen_library_count','completed_episodes','scientific_fields_generated')}
                diagnostics.update(all_structural_checks_pass=True,new_physical_measurements=0)
                (root/'diagnostics.json').write_text(json.dumps(diagnostics))
                import worker
                from time import perf_counter
                worker.seal_artifacts(root,cfg,audit.digest(self.here/'preflight_config.json'),perf_counter()-.3,0,{'aggregate_peak_rss_bytes':1000})
            save()
            with patch.object(audit,'audit_prior_gate',return_value=fake_gate):
                result=audit.audit_preflight(root,self.here/'preflight_config.json')
                self.assertEqual(result['status'],'pass');self.assertTrue(result['all_independent_checks_pass']);self.assertFalse(result['scientific_admission_pass'])
                self.assertIsNone(result['chosen_library_count']);self.assertEqual(result['episodes'],0)
                for key in ('model_specification','policy_specification','scientific_spec_sha256'):
                    self.assertIn(key,result)
                summary['scientific_admission_pass']=True;save()
                with self.assertRaises(ValueError):audit.audit_preflight(root,self.here/'preflight_config.json')
                summary['scientific_admission_pass']=False;save();(root/'unmanifested.txt').write_text('extra')
                with self.assertRaises(ValueError):audit.audit_preflight(root,self.here/'preflight_config.json')

    def test_actual_worker_main_science_prerequisites_no_field_entry(self):
        import worker
        from contextlib import ExitStack
        class ReachedNoFieldBoundary(Exception):pass
        class Memory:
            peak=1000
            def __enter__(self):return self
            def __exit__(self,*args):pass
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            for name in worker.SOURCE_FILES:shutil.copyfile(self.here/name,root/name)
            shutil.copyfile(self.here/'SCIENTIFIC_SPEC.json',root/'SCIENTIFIC_SPEC.json')
            cfg=audit.load_json(self.here/'preflight_config.json');cfg.update(phase='science',library_count=128,expected_episodes=512)
            cfg['inputs_sha256']={'SCIENTIFIC_SPEC.json':audit.digest(root/'SCIENTIFIC_SPEC.json')}
            cfg['stage_binding']={k:v for k,v in cfg['stage_binding'].items() if k.startswith('scientific_spec_')}
            pins=cfg['implementation_sha256'];spec=cfg['stage_binding']['scientific_spec_sha256']
            model=worker.MODEL_SPEC;policy=worker.POLICY_SPEC
            summary={'scientific_admission_pass':True,'all_preflight_checks_pass':True,'chosen_library_count':128,'selected_library_count':128,
                'model_specification':model,'policy_specification':policy,'scientific_spec_sha256':spec}
            proof={'all_resource_checks_pass':True,'library_count':256,'implementation_sha256_before':pins,'implementation_sha256_after':pins,
                'model_specification':model,'policy_specification':policy,'scientific_spec_sha256':spec}
            (root/'preflight_summary.json').write_text(json.dumps(summary));(root/'resource_fixture_result.json').write_text(json.dumps(proof))
            good={'status':'pass','all_independent_checks_pass':True,'scientific_admission_pass':True,'chosen_library_count':128,'implementation_sha256':pins,
                'model_specification':model,'policy_specification':policy,'scientific_spec_sha256':spec,
                'preflight_summary_sha256':audit.digest(root/'preflight_summary.json'),'resource_proof_sha256':audit.digest(root/'resource_fixture_result.json')}
            cases=[good]+[{k:v for k,v in good.items() if k!=key} for key in ('model_specification','policy_specification')]+[good|{'scientific_spec_sha256':'0'*64}]
            for case in cases:
                (root/'preflight_audit.json').write_text(json.dumps(case))
                for key,name in [('preflight_summary','preflight_summary.json'),('preflight_certificate','preflight_audit.json'),('resource_proof','resource_fixture_result.json')]:
                    cfg['inputs_sha256'][name]=audit.digest(root/name)
                    cfg['stage_binding'][key+'_path']=name;cfg['stage_binding'][key+'_sha256']=audit.digest(root/name)
                config=root/'science_config.json';config.write_text(json.dumps(cfg))
                with ExitStack() as stack:
                    stack.enter_context(patch.object(worker,'__file__',str(root/'worker.py')))
                    stack.enter_context(patch.dict(os.environ,{'SLURM_JOB_ID':'123'}))
                    stack.enter_context(patch('sys.argv',['worker.py','--config',str(config),'--output',str(root/'never_generated')]))
                    stack.enter_context(patch('resource_fixture.MemoryMonitor',Memory))
                    run=stack.enter_context(patch.object(worker,'run_study',side_effect=ReachedNoFieldBoundary))
                    stack.enter_context(patch.object(worker.gen,'generate_library',side_effect=AssertionError('No registered field may be generated')))
                    stack.enter_context(patch.object(worker.gp,'build_priors',side_effect=AssertionError('No native prior gate may be calculated')))
                    with self.assertRaises(ReachedNoFieldBoundary if case is good else ValueError):worker.main()
                    self.assertEqual(run.call_count,1 if case is good else 0)
                self.assertFalse((root/'never_generated').exists())

    def test_complete_preflight_stop_branch_contracts_without_native_fields(self):
        # State-machine fixtures isolate branch plumbing. Full numerical/source
        # evidence is independently tested by the saved N30 four-arm fixture.
        cfg=audit.load_json(self.here/'preflight_config.json');pins=cfg['implementation_sha256']
        for kind,reason in [('resource','maximum256_resource_or_complete_preDEV_resource_projection_failed_no_smaller_fake'),
                ('power','variance_only_planned_cohort_exceeds256_no_mean_based_repair'),
                ('pass','prior_resource_and_variance_only_cohort_prerequisites_passed'),
                ('post_resource','completed_development_but_actual_prerequisite_resource_threshold_failed')]:
            with self.subTest(kind=kind),tempfile.TemporaryDirectory() as temp:
                root=Path(temp);(root/'resource').mkdir();(root/'prior_identifiability.json').write_text('{}')
                (root/'resource/resource_fixture_result.json').write_text(json.dumps({'elapsed_seconds':10.}))
                development=kind!='resource';admitted=kind=='pass';power_result={'selected_library_count':128 if kind!='power' else None}
                summary={'completed':True,'preflight_status':'pass' if admitted else ('development_power_nonpass' if kind=='power' else 'resource_nonpass'),
                    'all_preflight_checks_pass':admitted,'scientific_admission_pass':admitted,'chosen_library_count':128 if admitted else None,
                    'selected_library_count':128 if admitted else None,'completed_episodes':1280 if development else 1024,
                    'scientific_fields_generated':0,'development_fields_generated':64 if development else 0,'resource_fields_generated':256,
                    'prior_gate_file':'prior_identifiability.json','prior_gate_sha256':audit.digest(root/'prior_identifiability.json'),
                    'resource_proof_file':'resource/resource_fixture_result.json','resource_proof_sha256':audit.digest(root/'resource/resource_fixture_result.json'),
                    'development_power_file':'development_power_plan.json' if development else None,'development_power_sha256':None,
                    'model_specification':cfg['settings']['model_specification'],'policy_specification':cfg['settings']['policy_specification'],
                    'scientific_spec_sha256':cfg['stage_binding']['scientific_spec_sha256'],'implementation_sha256_before':pins,'implementation_sha256_after':pins,
                    'elapsed_seconds':4300. if kind=='post_resource' else 20.,'stop_reason':reason,
                    'preDEV_resource_admission_elapsed_seconds':11.,'preDEV_development_and_metadata_bound_seconds':303.125,
                    'preDEV_complete_stage_projected_seconds':314.125}
                if development:
                    (root/'development/output').mkdir(parents=True);(root/'development_power_plan.json').write_text('{}')
                    summary.update(development_started_after_resource_admission=True,development_power_sha256=audit.digest(root/'development_power_plan.json'))
                (root/'preflight_summary.json').write_text(json.dumps(summary))
                (root/'diagnostics.json').write_text(json.dumps({k:summary[k] for k in ('preflight_status','scientific_admission_pass','chosen_library_count','completed_episodes','scientific_fields_generated')}|{'all_structural_checks_pass':True,'new_physical_measurements':0}))
                (root/'artifact_manifest.json').write_text('{}')
                with patch.object(audit,'audit_prior_gate',return_value={'passed':True}),\
                        patch.object(audit,'audit_manifest',return_value={'physical_bytes':100,'environment':{'aggregate_peak_rss_bytes':1000}}),\
                        patch.object(audit,'audit_resource',return_value={'all_resource_checks_pass':kind!='resource'}),\
                        patch.object(audit,'audit_study',return_value={'paired_deltas':[0.]*64}),\
                        patch.object(audit,'audit_power_plan',return_value=power_result):
                    result=audit.audit_preflight(root,self.here/'preflight_config.json')
                self.assertEqual(result['status'],'pass');self.assertEqual(result['scientific_admission_pass'],admitted)
                self.assertEqual(result['chosen_library_count'],128 if admitted else None);self.assertEqual(result['stop_reason'],reason)

    def test_independent_science_prerequisite_metadata_rejects_nonpass_and_model_drift(self):
        cfg=audit.load_json(self.here/'preflight_config.json');cfg.update(phase='science',library_count=128,expected_episodes=512)
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);model=cfg['settings']['model_specification'];policy=cfg['settings']['policy_specification']
            shared={'model_specification':model,'policy_specification':policy,'scientific_spec_sha256':cfg['stage_binding']['scientific_spec_sha256']}
            proof=shared|{'complete_maximum_resource_cohort':True,'library_count':256,'completed_episodes':1024,
                'implementation_sha256_before':cfg['implementation_sha256'],'implementation_sha256_after':cfg['implementation_sha256'],
                'settings':cfg['settings'],'all_resource_checks_pass':True,'actual_resource_zip_bytes':10*audit.MIB,
                'projected_complete_preflight_zip_bytes':int(1.10*1.25*10*audit.MIB+.999999)+51*audit.MIB,
                'elapsed_seconds':100.,'aggregate_peak_rss_bytes':1000,'literal_shape_bounds':{'combined_raw_upper_bytes':audit.literal_bounds()['raw']}}
            (root/'proof.json').write_text(json.dumps(proof));proof_sha=audit.digest(root/'proof.json')
            summary=shared|{'chosen_library_count':128,'selected_library_count':128,'all_preflight_checks_pass':True,'scientific_admission_pass':True,
                'completed':True,'preflight_status':'pass','completed_episodes':1280,'scientific_fields_generated':0,
                'resource_fields_generated':256,'development_fields_generated':64,'resource_proof_sha256':proof_sha}
            (root/'summary.json').write_text(json.dumps(summary));summary_sha=audit.digest(root/'summary.json')
            good=shared|{'status':'pass','all_independent_checks_pass':True,'scientific_admission_pass':True,
                'chosen_library_count':128,'selected_library_count':128,'implementation_sha256':cfg['implementation_sha256'],
                'preflight_summary_sha256':summary_sha,'resource_proof_sha256':proof_sha,'preflight_config_sha256':'1'*64,'preflight_manifest_sha256':'2'*64,
                'prior_gate_audit':{'passed':True},'resource_audit':{'all_resource_checks_pass':True},'power_audit':{'selected_library_count':128},
                'development_audit':{'independent_libraries':64}}
            for bad in [None,'scientific_admission_pass','model_specification','selected_library_count','implementation_sha256']:
                certificate=copy.deepcopy(good)
                if bad=='scientific_admission_pass':certificate[bad]=False
                elif bad=='model_specification':certificate[bad]={}
                elif bad=='selected_library_count':certificate[bad]=256
                elif bad=='implementation_sha256':certificate[bad]={}
                (root/'cert.json').write_text(json.dumps(certificate))
                for name,key in [('proof.json','resource_proof'),('summary.json','preflight_summary'),('cert.json','preflight_certificate')]:
                    cfg['stage_binding'][key+'_path']=name;cfg['stage_binding'][key+'_sha256']=audit.digest(root/name)
                    cfg['inputs_sha256'][name]=audit.digest(root/name)
                if bad:
                    with self.assertRaises(ValueError):audit.audit_science_prerequisites(cfg,root)
                else:self.assertEqual(audit.audit_science_prerequisites(cfg,root)['chosen_library_count'],128)

    def test_independent_complete_multipart_source_job_audit_and_tampering(self):
        import result_transport
        from zipfile import ZipFile
        def write(path,row):path.write_text(json.dumps(row));return audit.digest(path)
        with tempfile.TemporaryDirectory() as temp:
            bundle=Path(temp);frozen=bundle/'frozen_science';frozen.mkdir();result=bundle/'science_result';result.mkdir();parts=bundle/'science_result_parts';parts.mkdir()
            (frozen/'dummy.py').write_text('# fabricated transport fixture only\n')
            limits={'raw_group_bytes':64*audit.MIB,'part_zip_bytes':128*audit.MIB,'total_zip_bytes':256*audit.MIB,'maximum_parts':9}
            freeze={'experiment_number':66,'phase':'science','maximum_submitted_jobs':1,'remote_inputs':{},'limits':{'cpus':8,'memory_mib':16384,'slurm_minutes':90,'worker_seconds':4800},
                'inputs_sha256':{'dummy.py':audit.digest(frozen/'dummy.py')},'archive_layout':{'format':'p5_bounded_result_parts_v1',**limits}}
            freeze_sha=write(frozen/'freeze.json',freeze);binding={'phase':'science','slurm_job_id':'123','freeze_sha256':freeze_sha}
            with ZipFile(bundle/'science_input.zip','w') as archive:
                for p in frozen.iterdir():archive.write(p,p.name)
            write(result/'process_group_guard.json',{'passed':True,'scientific_fields_generated':0})
            (result/'arbitrary_saved_payload.txt').write_text('No actual field or posterior evaluation.\n')
            envelope=binding|{'status':'complete','returncode':0,'whole_process_group_stopped':True,'raw_outputs_in_home':False,
                'elapsed_seconds':.5,'peak_process_group_rss_bytes':1000,'files_sha256':{p.name:audit.digest(p) for p in result.iterdir()}}
            write(result/'remote_result.json',envelope)
            descriptor=result_transport.pack(result,list(result.iterdir()),parts,binding,limits=limits)
            state={'status':'complete','worker_status':'complete','submitted_jobs':1,'job_id':'123','freeze_sha256':freeze_sha,
                'input_zip_sha256':audit.digest(bundle/'science_input.zip'),
                'result_parts':descriptor['parts'],'aggregate_returned_zip_bytes':descriptor['total_zip_bytes'],
                'result_delivery_manifest_sha256':audit.digest(parts/'result_parts.json')}
            final={'phase':'science','job_id':'123','freeze_sha256':freeze_sha,'all_checks_pass':True,'checks':{'no_active_stage_job':True,'fixture_only':True},
                'slurm_accounting':'123|COMPLETED|0:0|1|16G|8|90|\n','result_delivery_manifest_sha256':state['result_delivery_manifest_sha256'],'result_parts':descriptor['parts']}
            state['final_audit_sha256']=write(bundle/'science_final_audit.json',final);write(bundle/'science_state.json',state)
            passed=audit.audit_delivery(bundle,'science');self.assertEqual(passed['status'],'pass');self.assertEqual(passed['files_streamed_and_matched'],3)
            self.assertEqual(passed['archive_aggregate_cap_bytes'],256*audit.MIB)
            (frozen/'__pycache__').mkdir();(frozen/'__pycache__/dummy.cpython-311.pyc').write_bytes(b'generated cache fixture only')
            with self.assertRaises(ValueError):audit.audit_delivery(bundle,'science')
            (frozen/'__pycache__/dummy.cpython-311.pyc').unlink()
            (frozen/'unexpected.py').write_text('not in frozen packet')
            with self.assertRaises(ValueError):audit.audit_delivery(bundle,'science')
            (frozen/'unexpected.py').unlink()
            payload=result/'arbitrary_saved_payload.txt';old=payload.read_bytes();payload.write_bytes(old+b'tampered')
            with self.assertRaises(ValueError):audit.audit_delivery(bundle,'science')
            payload.write_bytes(old);(parts/'extra.zip').write_bytes(b'extra')
            with self.assertRaises(ValueError):audit.audit_delivery(bundle,'science')
            (parts/'extra.zip').unlink();(frozen/'dummy.py').write_text('source changed')
            with self.assertRaises(ValueError):audit.audit_delivery(bundle,'science')

    def test_current_continuation_config_and_unmodified_original_false_flags(self):
        cfg=audit.audit_continuation_config(self.here/'development_config.json')
        self.assertEqual(cfg['phase'],'development');self.assertEqual(cfg['library_count'],64)
        original=audit.load_json(self.here/cfg['stage_binding']['original_preflight_summary_path'])
        self.assertFalse(original['scientific_admission_pass']);self.assertEqual(original['development_fields_generated'],0)

    def test_actual_science_config_real_DEV_certificate_and_CLI_no_field_boundary(self):
        import continuation_driver as driver
        from contextlib import ExitStack
        class NoFieldBoundary(Exception):pass
        class Memory:
            peak=1000
            def __enter__(self):return self
            def __exit__(self,*args):pass
        cfg=audit.audit_continuation_config(self.here/'science_config.json')
        admission=audit.audit_continuation_science_prerequisites(cfg,self.here)
        self.assertEqual(admission['registered_selected_libraries'],256);self.assertEqual(admission['variance_plan']['required_libraries'],235)
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            for name in set(cfg['inputs_sha256'])|set(cfg['implementation_sha256'])|{'continuation_driver.py','science_config.json'}:shutil.copyfile(self.here/name,root/name)
            with ExitStack() as stack:
                stack.enter_context(patch.object(driver,'HERE',root));stack.enter_context(patch.dict(os.environ,{'SLURM_JOB_ID':'1'}))
                stack.enter_context(patch('sys.argv',['continuation_driver.py','--config',str(root/'science_config.json'),'--output',str(root/'never_generated')]))
                stack.enter_context(patch.object(driver,'MemoryMonitor',Memory))
                run=stack.enter_context(patch.object(driver.common,'run_study',side_effect=NoFieldBoundary))
                stack.enter_context(patch.object(driver.gen,'generate_library',side_effect=AssertionError('No scientific draw')))
                stack.enter_context(patch.object(driver.common.gp,'build_priors',side_effect=AssertionError('No prior/gate rerun')))
                with self.assertRaises(NoFieldBoundary):driver.main()
                run.assert_called_once_with(str(root/'never_generated'),256,purpose='scientific',library_seed_base=202612076000,master_seed=2026120710)
            self.assertFalse((root/'never_generated').exists())

    def test_actual_development_certificate_exports_feed_science_CLI_without_fields(self):
        import continuation_driver as driver
        import preflight_worker
        from contextlib import ExitStack
        class NoFieldBoundary(Exception):pass
        class Memory:
            peak=1000
            def __enter__(self):return self
            def __exit__(self,*args):pass
        original_cfg=audit.load_json(self.here/'development_config.json')
        for stop in (False,True):
            with self.subTest(stop=stop),tempfile.TemporaryDirectory() as temp:
                base=Path(temp);output=base/'saved';output.mkdir()
                differences=(10*np.sin(np.arange(64))).tolist() if stop else [0.]*64
                (output/'records.json').write_text('[]');(output/'artifact_manifest.json').write_text('{}')
                plan=preflight_worker.variance_only_plan(differences)
                plan.update(library_seeds=list(range(202612076300,202612076364)),development_records_sha256=audit.digest(output/'records.json'),
                    rule_source_sha256=original_cfg['implementation_sha256']['preflight_worker.py'])
                (output/'development_power_plan.json').write_text(json.dumps(plan));chosen=plan['selected_library_count'];admitted=chosen is not None
                summary={'completed':True,'development_status':'pass' if admitted else 'power_nonpass','scientific_admission_pass':admitted,
                    'chosen_library_count':chosen,'selected_library_count':chosen,'completed_episodes':256,'development_fields_generated':64,'scientific_fields_generated':0,
                    'development_power_plan_file':'development_power_plan.json','development_power_plan_sha256':audit.digest(output/'development_power_plan.json'),
                    'development_records_sha256':audit.digest(output/'records.json'),**driver.provenance(original_cfg)}
                for name,row in [('development_summary.json',summary),('continuation_summary.json',summary),('continuation_provenance.json',driver.provenance(original_cfg)),
                        ('diagnostics.json',{'continuation_phase':'development','original_preflight_status':'resource_nonpass','operational_admission_pass':True,'scientific_admission_pass':admitted})]:
                    (output/name).write_text(json.dumps(row))
                with patch.object(audit,'audit_manifest',return_value={'fixture_only':True}),patch.object(audit,'audit_study',return_value={'episodes':256,'paired_deltas':differences,'property_receipts':5120,'source_receipts':2560,'adaptive_decisions':3584}):
                    certificate=audit.audit_continuation_development(output,self.here/'development_config.json')
                self.assertEqual(certificate['status'],'pass');self.assertEqual(certificate['scientific_admission_pass'],admitted);self.assertEqual(certificate['chosen_library_count'],chosen)
                for name in ('model_specification','policy_specification','scientific_spec_sha256','operational_settings','operational_sha256',
                        'development_summary_sha256','development_power_plan_sha256','continuation_admission_sha256'):self.assertIn(name,certificate)
                if stop:continue
                # Feed the ACTUAL exported certificate to the actual science
                # CLI, stopping exactly before any study/prior/field call.
                frozen=base/'future_science';frozen.mkdir();cfg=copy.deepcopy(original_cfg);cfg.update(phase='science',library_count=chosen,expected_episodes=4*chosen)
                for name in set(cfg['inputs_sha256'])|set(cfg['implementation_sha256'])|{'continuation_driver.py'}:shutil.copyfile(self.here/name,frozen/name)
                for certcase in ('valid','missing_model','missing_policy','wrong_spec'):
                    actual=copy.deepcopy(certificate)
                    if certcase=='missing_model':actual.pop('model_specification')
                    if certcase=='missing_policy':actual.pop('policy_specification')
                    if certcase=='wrong_spec':actual['scientific_spec_sha256']='0'*64
                    for key,name,row in [('development_summary','devsummary.json',summary),('development_power_plan','devplan.json',plan),('development_certificate','devcert.json',actual)]:
                        (frozen/name).write_text(json.dumps(row));sha=audit.digest(frozen/name)
                        cfg['inputs_sha256'][name]=sha;cfg['stage_binding'][key+'_path']=name;cfg['stage_binding'][key+'_sha256']=sha
                    (frozen/'config.json').write_text(json.dumps(cfg))
                    with ExitStack() as stack:
                        stack.enter_context(patch.object(driver,'HERE',frozen));stack.enter_context(patch.dict(os.environ,{'SLURM_JOB_ID':'1'}))
                        stack.enter_context(patch('sys.argv',['continuation_driver.py','--config',str(frozen/'config.json'),'--output',str(frozen/'never_generated')]))
                        stack.enter_context(patch.object(driver,'MemoryMonitor',Memory))
                        run=stack.enter_context(patch.object(driver.common,'run_study',side_effect=NoFieldBoundary))
                        stack.enter_context(patch.object(driver.gen,'generate_library',side_effect=AssertionError('No registered fields')))
                        stack.enter_context(patch.object(driver.common.gp,'build_priors',side_effect=AssertionError('No prior/gate rerun')))
                        with self.assertRaises(NoFieldBoundary if certcase=='valid' else ValueError):driver.main()
                        self.assertEqual(run.call_count,1 if certcase=='valid' else 0)
                    self.assertFalse((frozen/'never_generated').exists())

    def test_continuation_384_delivery_requires_exact_new_spec_config_and_rejects_tampering(self):
        import result_transport
        def write(path,row):path.write_text(json.dumps(row));return audit.digest(path)
        with tempfile.TemporaryDirectory() as temp:
            bundle=Path(temp);frozen=bundle/'frozen_development';frozen.mkdir();result=bundle/'development_result';result.mkdir();parts=bundle/'development_result_parts';parts.mkdir()
            cfg=audit.load_json(self.here/'development_config.json')
            for name in set(cfg['inputs_sha256'])|set(cfg['implementation_sha256'])|{'continuation_driver.py','development_config.json'}:
                shutil.copyfile(self.here/name,frozen/name)
            limits={'raw_group_bytes':64*audit.MIB,'part_zip_bytes':128*audit.MIB,'total_zip_bytes':384*audit.MIB,'maximum_parts':9}
            freeze={'experiment_number':66,'phase':'development','maximum_submitted_jobs':1,'remote_inputs':{},
                'limits':{'cpus':8,'memory_mib':16384,'slurm_minutes':45,'worker_seconds':2400},
                'inputs_sha256':{p.name:audit.digest(p) for p in frozen.iterdir()},'archive_layout':{'format':'p5_bounded_result_parts_v1',**limits}}
            freeze_sha=write(frozen/'freeze.json',freeze);binding={'phase':'development','slurm_job_id':'123','freeze_sha256':freeze_sha}
            write(result/'process_group_guard.json',{'passed':True,'scientific_fields_generated':0})
            (result/'saved_payload.txt').write_text('Metadata-only operational fixture, no generated fields.\n')
            envelope=binding|{'status':'complete','returncode':0,'whole_process_group_stopped':True,'raw_outputs_in_home':False,
                'elapsed_seconds':.5,'peak_process_group_rss_bytes':1000,'files_sha256':{p.name:audit.digest(p) for p in result.iterdir()}}
            write(result/'remote_result.json',envelope)
            descriptor=result_transport.pack(result,list(result.iterdir()),parts,binding,limits=limits)
            state={'status':'complete','worker_status':'complete','submitted_jobs':1,'job_id':'123','freeze_sha256':freeze_sha,
                'result_parts':descriptor['parts'],'aggregate_returned_zip_bytes':descriptor['total_zip_bytes'],
                'result_delivery_manifest_sha256':audit.digest(parts/'result_parts.json')}
            final={'phase':'development','job_id':'123','freeze_sha256':freeze_sha,'all_checks_pass':True,'checks':{'no_active_stage_job':True,'fixture_only':True},
                'slurm_accounting':'123|COMPLETED|0:0|1|16G|8|45|\n','result_delivery_manifest_sha256':state['result_delivery_manifest_sha256'],'result_parts':descriptor['parts']}
            state['final_audit_sha256']=write(bundle/'development_final_audit.json',final);write(bundle/'development_state.json',state)
            passed=audit.audit_delivery(bundle,'development');self.assertEqual(passed['archive_aggregate_cap_bytes'],384*audit.MIB)
            self.assertEqual(passed['operational_protocol'],'delivery_continuation')
            # Even a fully rehashed freeze cannot substitute another allocation.
            freeze['limits']['worker_seconds']=4800;state['freeze_sha256']=write(frozen/'freeze.json',freeze);write(bundle/'development_state.json',state)
            with self.assertRaises(ValueError):audit.audit_delivery(bundle,'development')

if __name__=='__main__':unittest.main()
