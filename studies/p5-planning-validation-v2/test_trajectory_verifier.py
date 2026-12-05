"""Independent mathematical fixtures; no registered development-field draws."""
import unittest
import tempfile
import json
from pathlib import Path
import numpy as np

import joint_gp
import rollout
import trajectory_verifier as audit
import validation_worker


class IndependentStreamingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.priors,_=joint_gp.build_priors(joint_gp.ternary_grid()[::30])
        cls.prior=cls.priors['near'];m=len(cls.prior.y_mean)//2
        cls.ids=[0,m,5,m+5,m-1,2*m-1]
        cls.y=np.sin(np.asarray(cls.ids)*.4)+cls.prior.y_mean[cls.ids]
        cls.s=np.cos(np.asarray(cls.ids)*.7)

    def test_rb_full_horizon_unsimplified_block_replay_and_final_label_not_read(self):
        for paired in (False,True):
            model=rollout.GaussianModel(self.prior,paired)
            context=model.condition(self.ids,self.y,self.s if paired else None)
            worlds=rollout.sample_worlds(context,4,9026120521001)
            candidate=next(i for i in range(model.n) if i not in self.ids)
            for horizon in (1,5,14):
                result=rollout.complete_ei(context,worlds,candidate,horizon)
                for row,world in enumerate(worlds):
                    expected,gap=audit.replay_rb_path(self.prior,self.ids,self.y,self.s,world,result['paths'][row],paired)
                    self.assertAlmostEqual(result['terminal_utility'][row],expected,places=10)
                    self.assertLess(gap,1e-9)
                changed=worlds.copy()
                for row,last in enumerate(result['paths'][:,-1]):
                    changed[row,last]+=100.
                    if paired:changed[row,model.n+last]-=100.
                again=rollout.complete_ei(context,changed,candidate,horizon)
                np.testing.assert_array_equal(again['paths'],result['paths'])
                np.testing.assert_array_equal(again['terminal_utility'],result['terminal_utility'])

    def test_forced_h1_scores_candidate_ei_not_global_max(self):
        model=rollout.GaussianModel(self.prior,True);context=model.condition(self.ids,self.y,self.s)
        mean,var=audit.block_posterior(self.prior.ky,self.prior.ks,self.prior.kys,self.prior.y_mean,self.ids,self.y,self.s)
        ei=audit.improvement(mean,var,max(self.y));eligible=np.setdiff1d(np.arange(model.n),self.ids)
        candidate=int(eligible[np.argmin(ei[eligible])]);self.assertLess(ei[candidate],ei[eligible].max())
        worlds=rollout.sample_worlds(context,4,9026120521002)
        result=rollout.complete_ei(context,worlds,candidate,1)
        np.testing.assert_allclose(result['terminal_utility'],max(self.y)+ei[candidate],atol=1e-12,rtol=1e-12)

    def test_block_prefix_rng_and_loss_moment_units(self):
        model=rollout.GaussianModel(self.prior,False);context=model.condition(self.ids,self.y)
        seed=audit.expected_stream_seed(902612059999,'composition',6,'unit_test')
        self.assertEqual(seed,rollout.fantasy_seed(902612059999,'composition',6,'unit_test'))
        self.assertEqual(audit.expected_block_seed(seed,0),rollout.block_seed(seed,0))
        candidates=np.setdiff1d(np.arange(model.n),self.ids)[:2]
        with rollout.StreamEvaluator(context,1) as evaluator:
            small=evaluator.evaluate(64,seed,candidates,3,comparisons=((0,1),))
            large=evaluator.evaluate(256,seed,candidates,3,comparisons=((0,1),))
        self.assertEqual(small['moments']['count'],32)
        self.assertEqual(small['blocks'][0]['pairs'],32)
        np.testing.assert_array_equal(small['pair_losses'],large['pair_losses'][:,:32])
        self.assertEqual(small['blocks'][0]['worlds_sha256'],large['blocks'][0]['worlds_sha256'])
        merged=None
        for block in large['blocks']:
            begin=block['pair_start'];pairs=large['pair_losses'][:,begin:begin+block['pairs']]
            expected=audit.moments(pairs)
            np.testing.assert_allclose(block['loss_moments']['mean'],expected['mean'],atol=1e-13)
            np.testing.assert_allclose(block['loss_moments']['m2'],expected['m2'],atol=1e-13)
            merged=audit.merge_moments(merged,expected)
        whole=audit.moments(large['pair_losses'])
        self.assertEqual(merged['count'],128)
        np.testing.assert_allclose(merged['mean'],whole['mean'],atol=1e-13)
        np.testing.assert_allclose(merged['m2'],whole['m2'],atol=1e-13)

    def test_three_look_one_sided_family_uses_pair_count(self):
        values=np.tile(np.arange(8,dtype=float),1024)[None,:]
        dev=audit.loss_upper_from_pairs(values,6);held=audit.loss_upper_from_pairs(values,8)
        self.assertEqual(dev['pairs'],8192)
        self.assertGreater(held['critical'],dev['critical'])
        self.assertGreater(float(held['upper'][0]),float(dev['upper'][0]))
        zero=audit.loss_upper_from_pairs(np.zeros((1,8192)),8)
        self.assertEqual(float(zero['upper'][0]),0.)

    def test_actual_retained_block_producer_and_independent_audit_tamper_guard(self):
        model=rollout.GaussianModel(self.prior,True);context=model.condition(self.ids,self.y,self.s)
        matrices={'y_mean':self.prior.y_mean,'ky':self.prior.ky,'ks':self.prior.ks,'kys':self.prior.kys}
        independent=audit.independent_context(matrices,self.ids,self.y,self.s,True)
        candidates=np.setdiff1d(np.arange(model.n),self.ids)[:2]
        seed=audit.expected_stream_seed(902612059999,'near',6,'unit_test')
        with rollout.StreamEvaluator(context,1) as evaluator:
            result=evaluator.evaluate(64,seed,candidates,14)
        with tempfile.TemporaryDirectory() as temporary:
            root=Path(temporary);validation_worker.save_phase(root,'production',result)
            _,certificate=audit.audit_phase(root,'production',independent,self.prior,candidates,64,seed)
            self.assertEqual(certificate['independent_pairs'],32)
            self.assertEqual(certificate['retained_block_audits'][0]['independent_full_block_RB_decisions'],56)
            path=root/'production.json';metadata=json.loads(path.read_text());metadata['blocks'][0]['pair_start']=32
            path.write_text(json.dumps(metadata))
            with self.assertRaisesRegex(ValueError,'Ordered exact independent blocks'):
                audit.audit_phase(root,'production',independent,self.prior,candidates,64,seed)

    def test_look_prefix_and_first_certification_cannot_be_invented(self):
        losses=np.zeros((1,8192));row=validation_worker.loss_interval(losses[0],8)
        row['pair_loss_prefix_sha256']=audit.array_digest(losses[0])
        state={'completed':True,'family_size':8,'look_fantasies':[16384,65536,262144],
            'actual_validation_independent_pairs':8192,'actual_validation_fantasies':16384,
            'looks':[{'fantasies':16384,'completed_block_prefix':256,'comparisons':{'256':row}}],
            'certifications':{'256':dict(row,certified_block_prefix=256)},'certified_fidelities':[256],
            'unpassed_fidelities':[],'all_comparisons_certified':True}
        checked=audit.audit_look_certifications(state,[256],losses,False)
        self.assertEqual(checked['first_certified_pairs'],{'256':8192})
        state['certifications']['256']['certified_block_prefix']=128
        with self.assertRaisesRegex(ValueError,'Immutable first certification'):
            audit.audit_look_certifications(state,[256],losses,False)

    def test_global_resource_stop_is_verified_but_never_approves_science(self):
        with tempfile.TemporaryDirectory() as temporary:
            root=Path(temporary);frozen=root/'frozen';frozen.mkdir();out=root/'output';out.mkdir()
            def write(path,value):
                path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(value),encoding='utf-8')
            names=['generator.py','joint_gp.py','rollout.py','controller.py','worker.py','validation_worker.py','resource_fixture.py']
            for name in names:(frozen/name).write_text('# fabricated parser fixture\n')
            pins={name:audit.digest(frozen/name) for name in names};arms=['composition_ei','joint_near_ei','composition_rollout','joint_near_rollout']
            measurements=[]
            for fidelity in [64,256,1024]:
                for arm in arms:
                    if fidelity!=64 and arm.endswith('_ei'):continue
                    measurements.append({'fantasies':fidelity,'arm':arm,'copies':8,'completed_episodes':8,'batch_wall_seconds':100.,
                        'effective_eight_CPU_service_wall_seconds_per_episode':12.5})
            profile={'completed':True,'workers':8,'copies_per_arm':8,'implementation_sha256_before':pins,'implementation_sha256_after':pins,
                'measurements':measurements,'aggregate_peak_rss_bytes':1024**3,'by_fidelity':{},'profiled_fidelities':[64,256,1024],
                'local_excluded_target_fidelities':[],'local_excluded_target_status':'unrun_not_required',
                'completed_arm_rejection_rule':'120+1.25*32*sum(completed8copybatchwalls/8)>2000'}
            for fidelity in [64,256,1024]:
                profile['by_fidelity'][str(fidelity)]={'four_arm_service_wall_seconds':dict.fromkeys(arms,12.5),
                    'sum_four_arm_service_wall_seconds':50.,'sum_completed_arm_service_wall_seconds':50.,
                    'completed_arms':arms,'unrun_arms':[],'full_four_arm_measurement_complete':True,
                    'resource_rejected_after_completed_arms':False,'projection_is_lower_bound':False,
                    'projected_science_seconds':{'32':2120.,'64':4120.}}
            prospective={'local_production_profile':profile};write(frozen/'prospective.json',prospective)
            config={'phase':'validation','library_count':0,'expected_episodes':0,'implementation_sha256':pins,
                'inputs_sha256':{'prospective.json':audit.digest(frozen/'prospective.json')},
                'stage_binding':{'resource_profile_path':'prospective.json','resource_profile_sha256':audit.digest(frozen/'prospective.json')}}
            write(frozen/'validation_config.json',config)
            target=dict(profile,profiled_fidelities=[],local_excluded_target_fidelities=[64,256,1024],measurements=[],by_fidelity={})
            write(out/'resource_profile/production_profile.json',target)
            local_sha=audit.sha256(json.dumps(profile,sort_keys=True,allow_nan=False).encode()).hexdigest()
            summary={'completed':True,'all_numerical_checks_pass':False,'science_authorized':False,'chosen_fantasies':None,'chosen_library_count':None,
                'development':[],'heldout':[],'scientific_fields_generated':0,'implementation_sha256_before':pins,'implementation_sha256_after':pins,
                'resource_profile_file':'resource_profile/production_profile.json','resource_profile_sha256':audit.digest(out/'resource_profile/production_profile.json'),
                'local_profile_canonical_sha256':local_sha,'local_resource_feasible_fidelities_at32':[],'target_resource_feasible_fidelities_at32':[],
                'resource_feasible_fidelities_at32':[],'stop_reason':'no_production_fidelity_resource_feasible_at32_libraries'}
            write(out/'validation_summary.json',summary)
            write(out/'diagnostics.json',{'all_structural_checks_pass':True,'all_numerical_checks_pass':False,'complete_validation_stage':True,'scientific_fields_generated':0})
            files={p.relative_to(out).as_posix():{'sha256':audit.digest(p),'bytes':p.stat().st_size} for p in out.rglob('*') if p.is_file()}
            write(out/'artifact_manifest.json',{'config_sha256':audit.digest(frozen/'validation_config.json'),'implementation_sha256':pins,
                'input_sha256':config['inputs_sha256'],'artifacts':files,'completed_episodes':0,'new_physical_measurements':0})
            write(out/'execution_environment.json',{'artifact_manifest_sha256':audit.digest(out/'artifact_manifest.json'),'worker_processes_maximum':8,
                'BLAS_threads_per_process':1,'aggregate_peak_rss_bytes':1024**3,'elapsed_seconds':1000.})
            certificate=audit.audit_validation(out,frozen/'validation_config.json')
            self.assertEqual(certificate['status'],'not_passed');self.assertTrue(certificate['audit_integrity_verified'])
            self.assertFalse(certificate['all_independent_checks_pass']);self.assertEqual(certificate['heldout_states_checked'],0)


    def test_scientific_receipts_full_twenty_count_and_forecast_audit(self):
        import io
        import controller as ctl
        import worker
        base=joint_gp.ternary_grid();prior=joint_gp.build_priors(base)[0]['near'];initial=worker.initial_sets(base)
        matrices={'y_mean':prior.y_mean,'ky':prior.ky,'ks':prior.ks,'kys':prior.kys,
                  'factor_target':np.linalg.cholesky(prior.ky)}
        fields={'y':prior.y_mean+np.sin(np.arange(702)/31.),'s_near':np.cos(np.arange(702)/17.)}
        for arm in ('composition_ei','joint_near_ei'):
            with self.subTest(arm=arm),tempfile.TemporaryDirectory() as temporary:
                root=Path(temporary);seed=902612051000;field=root/f'evaluator_only/library-{seed}.npz';field.parent.mkdir()
                np.savez_compressed(field,**fields);folder=root/'episodes'/f'{seed}-{arm}';folder.mkdir(parents=True)
                paired=arm.startswith('joint_near');observer=worker.ObservationService(fields,audit.digest(field),prior.region_ids)
                commits=io.StringIO();model=rollout.GaussianModel(prior,paired)
                history,vectors=ctl.run_episode(prior,model,initial,observer,arm,64,seed,commits)
                worker.write_json(folder/'history.json',history);(folder/'prequery_decisions.jsonl').write_text(commits.getvalue())
                np.savez_compressed(folder/'forecasts.npz',**vectors)
                row={'library_seed':seed,'arm':arm,'property_count':20,'characterization_count':20 if paired else 0,
                    'history_file':(folder/'history.json').relative_to(root).as_posix(),'history_sha256':audit.digest(folder/'history.json'),
                    'evaluator_field_file':field.relative_to(root).as_posix(),'sourcefieldhash':audit.digest(field),
                    'snapshot_file':(folder/'forecasts.npz').relative_to(root).as_posix(),
                    'terminal_best_observed':history['terminal_best_observed'],'experiments_used':20,
                    'experiments_A':int(np.sum(prior.region_ids[history['observed_candidates']]==0))}
                record=worker.score_saved_episodes([row],root)[0]
                result=audit.audit_science_episode(root,record,matrices,prior,fields,initial,64)
                self.assertEqual(result['arm'],arm);self.assertLess(result['maximum_GP_errors']['mean'],1e-7)
                history['events'][6]['observed_y']+=.1;worker.write_json(folder/'history.json',history)
                record['history_sha256']=audit.digest(folder/'history.json')
                with self.assertRaisesRegex(ValueError,'Paid property'):
                    audit.audit_science_episode(root,record,matrices,prior,fields,initial,64)



    def test_full_geometry_optimized_paths_against_unsimplified_gaussian(self):
        import worker
        base=joint_gp.ternary_grid();prior=joint_gp.build_priors(base)[0]['near'];ids=worker.initial_sets(base)
        y=prior.y_mean[ids]+np.sin(np.asarray(ids)/19.);structure=np.cos(np.asarray(ids)/23.)
        for paired in (False,True):
            context=rollout.GaussianModel(prior,paired).condition(ids,y,structure if paired else None)
            worlds=rollout.sample_worlds(context,2,9026120521999)
            candidates=rollout.shortlist(context,prior.region_ids)[[0,11,23]]
            optimized=rollout.evaluate_actions(context,worlds,candidates,14)
            for action in range(len(candidates)):
                for row in (0,1):
                    value,_=audit.replay_rb_path(prior,ids,y,structure,worlds[row],optimized['paths'][action,row],paired)
                    self.assertAlmostEqual(value,optimized['terminal_utility'][action,row],places=7)



    def test_completed_arm_lower_bound_excludes_but_never_certifies_partial(self):
        from copy import deepcopy
        arms=['composition_ei','joint_near_ei','composition_rollout','joint_near_rollout']
        times=dict(zip(arms[:3],[.5,.5,60.]))
        profile={'completed':True,'workers':8,'copies_per_arm':8,'implementation_sha256_before':{},'implementation_sha256_after':{},
            'profiled_fidelities':[1024],'local_excluded_target_fidelities':[64,256],
            'local_excluded_target_status':'unrun_not_required',
            'completed_arm_rejection_rule':'120+1.25*32*sum(completed8copybatchwalls/8)>2000',
            'aggregate_peak_rss_bytes':1024**3,'measurements':[{'fantasies':1024,'arm':arm,'copies':8,'completed_episodes':8,
                'batch_wall_seconds':value*8,'effective_eight_CPU_service_wall_seconds_per_episode':value} for arm,value in times.items()],
            'by_fidelity':{'1024':{'four_arm_service_wall_seconds':times,'completed_arms':arms[:3],'unrun_arms':arms[3:],
                'sum_four_arm_service_wall_seconds':61.,'sum_completed_arm_service_wall_seconds':61.,
                'full_four_arm_measurement_complete':False,'resource_rejected_after_completed_arms':True,'projection_is_lower_bound':True,
                'projected_science_seconds':{'32':2560.,'64':5000.}}}}
        result=audit.audit_profile(profile,{})
        self.assertGreater(result[1024][32],2000);self.assertTrue(np.isinf(result[64][32]))
        malformed=deepcopy(profile);malformed['by_fidelity']['1024']['projection_is_lower_bound']=False
        with self.assertRaisesRegex(ValueError,'explicitly a rejection'):audit.audit_profile(malformed,{})
        malformed=deepcopy(profile);row=malformed['by_fidelity']['1024'];row['four_arm_service_wall_seconds']['composition_rollout']=1.
        row['sum_four_arm_service_wall_seconds']=row['sum_completed_arm_service_wall_seconds']=2.
        row['projected_science_seconds']={'32':200.,'64':280.}
        malformed['measurements'][2]['batch_wall_seconds']=8.;malformed['measurements'][2]['effective_eight_CPU_service_wall_seconds_per_episode']=1.
        with self.assertRaisesRegex(ValueError,'only prove resource ineligibility'):audit.audit_profile(malformed,{})
        malformed=deepcopy(profile);del malformed['by_fidelity']['1024']
        with self.assertRaisesRegex(ValueError,'Explicit profiled'):audit.audit_profile(malformed,{})


if __name__=='__main__':unittest.main()
