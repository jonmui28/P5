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
            worlds=rollout.sample_worlds(context,4,9026120602001)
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
        dev=audit.loss_upper_from_pairs(values,8);held=audit.loss_upper_from_pairs(values,10)
        self.assertEqual(dev['pairs'],8192)
        self.assertGreater(held['critical'],dev['critical'])
        self.assertGreater(float(held['upper'][0]),float(dev['upper'][0]))
        zero=audit.loss_upper_from_pairs(np.zeros((1,8192)),10)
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
        losses=np.zeros((1,8192));row=validation_worker.loss_interval(losses[0],10)
        row['pair_loss_prefix_sha256']=audit.array_digest(losses[0])
        state={'completed':True,'family_size':10,'look_fantasies':[16384,65536,262144],
            'actual_validation_independent_pairs':8192,'actual_validation_fantasies':16384,
            'looks':[{'fantasies':16384,'completed_block_prefix':256,'comparisons':{'1024':row}}],
            'certifications':{'1024':dict(row,certified_block_prefix=256)},'certified_fidelities':[1024],
            'unpassed_fidelities':[],'all_comparisons_certified':True}
        checked=audit.audit_look_certifications(state,[1024],losses,False)
        self.assertEqual(checked['first_certified_pairs'],{'1024':8192})
        state['certifications']['1024']['certified_block_prefix']=128
        with self.assertRaisesRegex(ValueError,'Immutable first certification'):
            audit.audit_look_certifications(state,[1024],losses,False)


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
                root=Path(temporary);seed=902612064000;field=root/f'evaluator_only/library-{seed}.npz';field.parent.mkdir()
                np.savez_compressed(field,**fields);folder=root/'episodes'/f'{seed}-{arm}';folder.mkdir(parents=True)
                paired=arm.startswith('joint_near');observer=worker.ObservationService(fields,audit.digest(field),prior.region_ids)
                commits=io.StringIO();model=rollout.GaussianModel(prior,paired)
                history,vectors=ctl.run_episode(prior,model,initial,observer,arm,2048,seed,commits)
                original=history['decisions'];(folder/'prequery_decisions.jsonl').write_text(commits.getvalue())
                before=(folder/'prequery_decisions.jsonl').read_bytes()
                history=worker.reference_history_decisions(history,folder/'prequery_decisions.jsonl')
                worker.write_json(folder/'history.json',history)
                resolved,_=audit.resolve_canonical_decisions(history,folder/'history.json')
                self.assertEqual(resolved,original);self.assertEqual((folder/'prequery_decisions.jsonl').read_bytes(),before)
                from copy import deepcopy
                corrupt=deepcopy(history);corrupt['decisions'][0]['evidence_line_1based']=2
                with self.assertRaisesRegex(ValueError,'Exact ordered history reference'):
                    audit.resolve_canonical_decisions(corrupt,folder/'history.json')
                np.savez_compressed(folder/'forecasts.npz',**vectors)
                row={'library_seed':seed,'arm':arm,'production_policy':audit.REPAIR_POLICY,'property_count':20,'characterization_count':20 if paired else 0,
                    'history_file':(folder/'history.json').relative_to(root).as_posix(),'history_sha256':audit.digest(folder/'history.json'),
                    'evaluator_field_file':field.relative_to(root).as_posix(),'sourcefieldhash':audit.digest(field),
                    'snapshot_file':(folder/'forecasts.npz').relative_to(root).as_posix(),
                    'terminal_best_observed':history['terminal_best_observed'],'experiments_used':20,
                    'experiments_A':int(np.sum(prior.region_ids[history['observed_candidates']]==0))}
                record=worker.score_saved_episodes([row],root)[0]
                result=audit.audit_science_episode(root,record,matrices,prior,fields,initial,2048)
                self.assertEqual(result['arm'],arm);self.assertLess(result['maximum_GP_errors']['mean'],1e-7)
                history['events'][6]['observed_y']+=.1;worker.write_json(folder/'history.json',history)
                record['history_sha256']=audit.digest(folder/'history.json')
                with self.assertRaisesRegex(ValueError,'Paid property'):
                    audit.audit_science_episode(root,record,matrices,prior,fields,initial,2048)



    def test_full_geometry_optimized_paths_against_unsimplified_gaussian(self):
        import worker
        base=joint_gp.ternary_grid();prior=joint_gp.build_priors(base)[0]['near'];ids=worker.initial_sets(base)
        y=prior.y_mean[ids]+np.sin(np.asarray(ids)/19.);structure=np.cos(np.asarray(ids)/23.)
        for paired in (False,True):
            context=rollout.GaussianModel(prior,paired).condition(ids,y,structure if paired else None)
            worlds=rollout.sample_worlds(context,2,9026120602999)
            candidates=rollout.shortlist(context,prior.region_ids)[[0,11,23]]
            optimized=rollout.evaluate_actions(context,worlds,candidates,14)
            for action in range(len(candidates)):
                for row in (0,1):
                    value,_=audit.replay_rb_path(prior,ids,y,structure,worlds[row],optimized['paths'][action,row],paired)
                    self.assertAlmostEqual(value,optimized['terminal_utility'][action,row],places=7)




    def test_three_family_interaction_cannot_be_replaced_by_two_main_effects(self):
        records=[];seeds=[101,102,103,104]
        # Near rollout beats both comparison arms by.2, but structure helps EI
        # by.3 and rollout by.2: the registered interaction is adverse +.1.
        for seed in seeds:
            for arm,regret in [('composition_ei',.9),('joint_near_ei',.6),('composition_rollout',.6),('joint_near_rollout',.4)]:
                records.append({'library_seed':seed,'arm':arm,'terminal_confirmed_simple_regret':regret})
        values=audit.registered_contrast_values(records,seeds)
        np.testing.assert_allclose(values['joint_near_rollout-minus-composition_rollout'],-.2)
        np.testing.assert_allclose(values['joint_near_rollout-minus-joint_near_ei'],-.2)
        np.testing.assert_allclose(values['policy_information_interaction'],.1)
        self.assertEqual([1/120,119/120],[.008333333333333333,.9916666666666667])
        for row in records:
            if row['arm']=='composition_ei':row['terminal_confirmed_simple_regret']=.6
        self.assertTrue(np.all(audit.registered_contrast_values(records,seeds)['policy_information_interaction']<0))
        import worker
        _,primary=worker.summarize(records,seeds)
        checked=audit.audit_primary_summary(primary,records,seeds)
        self.assertLess(checked['policy_information_interaction']['interval'][1],0.)
        primary['ei_specific_interaction_supported']=False
        with self.assertRaisesRegex(ValueError,'Combined claim versus EI-specific'):
            audit.audit_primary_summary(primary,records,seeds)




    @staticmethod
    def target_profile(pins):
        arms=['composition_ei','joint_near_ei','composition_rollout','joint_near_rollout'];times=dict(zip(arms[:3],[.5,.5,110.]))
        return {'completed':True,'workers':8,'copies_per_arm':8,'pool_size':702,'all_source_pins_unchanged':True,
            'implementation_sha256_before':pins,'implementation_sha256_after':pins,'profiled_fidelities':[1024],
            'resource_admission_mode':'target_only_fixed_f1024','remaining_numerical_bound_seconds':1000.,
            'completed_arm_rejection_rule':'P32>4200 OR elapsedStage+remainingNumericalBound+P32>6600',
            'elapsed_seconds':900.,'output_bytes':1000,'aggregate_peak_rss_bytes':1024**3,
            'measurements':[{'fantasies':1024,'arm':arm,'copies':8,'completed_episodes':8,'batch_wall_seconds':v*8,
                'effective_eight_CPU_service_wall_seconds_per_episode':v} for arm,v in times.items()],
            'by_fidelity':{'1024':{'four_arm_service_wall_seconds':times,'completed_arms':arms[:3],'unrun_arms':arms[3:],
                'full_four_arm_measurement_complete':False,'resource_rejected_after_completed_arms':True,'projection_is_lower_bound':True,
                'remaining_numerical_bound_seconds':1000.,'sum_four_arm_service_wall_seconds':111.,'sum_completed_arm_service_wall_seconds':111.,
                'projected_science_seconds':{'32':4560.,'64':9000.},'combined_stage_lower_bound_seconds':{'32':6460.,'64':10900.}}}}



    def test_profile_alias_roundtrip_uses_logical_adjacent_commitment_path(self):
        with tempfile.TemporaryDirectory() as temporary:
            root=Path(temporary);(root/'objects').mkdir();(root/'other').mkdir()
            lines=[];references=[];original=[]
            for index in range(14):
                row={'step':index,'next_experiment_index':index+7,'candidate':index+50,'state_before_sha256':'a'*64,'vectors_sha256':'b'*64,'planning':{'full_unique_payload':[index,.123]}}
                line=json.dumps(row);sha=audit.sha256(line.encode()).hexdigest();lines.append(line);original.append(row|{'decision_sha256':sha})
                references.append({key:original[-1][key] for key in ('step','next_experiment_index','candidate','state_before_sha256','vectors_sha256','decision_sha256')}|{'evidence_line_1based':index+1})
            commitment=root/'other/rows.jsonl';commitment.write_text('\n'.join(lines)+'\n')
            history={'decisions':references,'decision_payload_storage':{'format':'canonical_prequery_jsonl_v1','path':'prequery_decisions.jsonl',
                'sha256':audit.digest(commitment),'line_count':14,'line_indexing':'1-based','line_digest':'SHA256 UTF8 complete line excluding newline'}}
            physical_history=root/'objects/history.json';physical_history.write_text(json.dumps(history))
            aliases=[{'path':'logical/episode/history.json','canonical_path':'objects/history.json','sha256':audit.digest(physical_history),'bytes':physical_history.stat().st_size},
                {'path':'logical/episode/prequery_decisions.jsonl','canonical_path':'other/rows.jsonl','sha256':audit.digest(commitment),'bytes':commitment.stat().st_size}]
            mapping=audit.profile_alias_map(root,aliases)
            resolve=lambda path:mapping[Path(path).resolve().relative_to(root).as_posix()]
            recovered,_=audit.resolve_canonical_decisions(history,root/'logical/episode/history.json',resolve_path=resolve)
            self.assertEqual(recovered,original)
            commitment.write_text('tampered')
            with self.assertRaisesRegex(ValueError,'Exact profile alias bytes'):audit.profile_alias_map(root,aliases)



    def test_diagnostic_two_sided_family_and_dependent_contrast_closure(self):
        from scipy.stats import t
        first=np.tile(np.arange(8,dtype=float)*.001,1024);second=-first+.002
        values=np.stack([first,second,first+second]);out=audit.diagnostic_interval(values)
        self.assertEqual(out['independent_pairs'],8192)
        self.assertAlmostEqual(out['critical'],float(t.ppf(1-.05/(2*3*3),8191)))
        np.testing.assert_allclose(out['interval'][:,0],out['mean']-out['critical']*out['standard_error'])
        np.testing.assert_allclose(out['interval'][:,1],out['mean']+out['critical']*out['standard_error'])
        values[2]+=.01
        with self.assertRaisesRegex(ValueError,'Dependent diagnostic contrast closure'):audit.diagnostic_interval(values)



    def test_repaired_paired_SE_membership_and_legitimate_IVR(self):
        import controller
        ids=np.arange(24);common=(np.arange(32)-15.5)*1000.;values=common[None,:]+(50-ids)[:,None]
        noise=(np.arange(32)-15.5)**2;noise=noise-noise.mean();values[20]+=noise*8
        actual,scores=controller.refine_membership(ids,values,22,23)
        d=values-values[0];expected_SE=d.std(axis=1,ddof=1)/np.sqrt(32)
        np.testing.assert_allclose(scores['paired_difference_SE'],expected_SE)
        expected,leader=audit.independent_refinement(ids,values.mean(axis=1),d.mean(axis=1),expected_SE,22,23)
        np.testing.assert_array_equal(actual,expected);self.assertEqual(leader,0);self.assertIn(20,actual)
        self.assertEqual(scores['paired_difference_SE'][0],0.)
        for paired in (False,True):
            source=rollout.GaussianModel(self.prior,paired).condition(self.ids,self.y,self.s if paired else None)
            m={'y_mean':self.prior.y_mean,'ky':self.prior.ky,'ks':self.prior.ks,'kys':self.prior.kys}
            context=audit.independent_context(m,self.ids,self.y,self.s if paired else None,paired);q=context['covariance'];n=context['n']
            exact=np.zeros(n)
            for candidate in np.setdiff1d(np.arange(n),self.ids):
                outputs=[candidate,n+candidate] if paired else [candidate]
                cross=q[:n,outputs];exact[candidate]=np.sum(cross*np.linalg.solve(q[np.ix_(outputs,outputs)],cross.T).T)
            np.testing.assert_allclose(audit.independent_ivr(context)[np.setdiff1d(np.arange(n),self.ids)],exact[np.setdiff1d(np.arange(n),self.ids)],rtol=1e-9,atol=1e-10)
            np.testing.assert_allclose(rollout.receipt_ivr(source)[np.setdiff1d(np.arange(n),self.ids)],exact[np.setdiff1d(np.arange(n),self.ids)],rtol=1e-9,atol=1e-10)

    def test_repaired_policy_tables_and_rawpair_witness_independent_audit(self):
        import controller
        m={'y_mean':self.prior.y_mean,'ky':self.prior.ky,'ks':self.prior.ks,'kys':self.prior.kys}
        for paired in (False,True):
            source=rollout.GaussianModel(self.prior,paired).condition(self.ids,self.y,self.s if paired else None)
            context=audit.independent_context(m,self.ids,self.y,self.s if paired else None,paired)
            seed=902612079999;model='near' if paired else 'composition'
            chosen,metadata,witnesses,tables=controller.plan(source,self.prior.region_ids,2048,seed,model,workers=1)
            with tempfile.TemporaryDirectory() as temporary:
                root=Path(temporary);path=root/'tables.npz';np.savez_compressed(path,**tables)
                metadata['numerical_tables']={'path':path.name,'sha256':audit.digest(path)};bindings=[]
                for key,data in witnesses.items():
                    path=root/(key+'.npz');np.savez_compressed(path,**data);bindings.append({'id':key,'path':path.name,'sha256':audit.digest(path)})
                result=audit.audit_planning_metadata(root,metadata,chosen,bindings,context,self.prior,2048,seed,model)
                self.assertTrue(result['all_candidate_selection_tables_verified']);self.assertEqual(len(result['fine_candidates']),16)
                self.assertTrue(result['retained_witnesses'][0]['complete_coarse_pair_matrix_checked'])
                binding=next(row for row in bindings if row['id']=='coarse-0');path=root/binding['path']
                with np.load(path,allow_pickle=False) as archive:data={key:archive[key] for key in archive.files}
                data['all_antithetic_pair_mean_utilities'][0,0]+=.01;np.savez_compressed(path,**data);binding['sha256']=audit.digest(path)
                with self.assertRaisesRegex(ValueError,'All-candidate coarse means'):
                    audit.audit_planning_metadata(root,metadata,chosen,bindings,context,self.prior,2048,seed,model)


class IndependentRepairStageTests(unittest.TestCase):
    def test_independent_exact_delivery_byte_bridge_and_forged_mapping_rejected(self):
        import shutil
        root=Path(__file__).resolve().parent
        proof=json.loads((root/'validation_resource_profile_multipart.json').read_text())
        result=audit.audit_delivery_bridge(root,proof,proof['implementation_sha256'])
        self.assertEqual(result['changed_files'],['resource_fixture.py','validation_worker.py'])
        with tempfile.TemporaryDirectory() as directory:
            fixture=Path(directory)
            names=set(proof['bootstrap_source_sha256'])|set(proof['implementation_sha256'])|{'source_equivalence.py','source_equivalence_approval.json'}
            for name in names:
                destination=fixture/name;destination.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(root/name,destination)
            pins=dict(proof['implementation_sha256']);path=fixture/'controller.py';path.write_bytes(path.read_bytes()+b'\n# unlisted edit\n');pins['controller.py']=audit.digest(path)
            approval=json.loads((fixture/'source_equivalence_approval.json').read_text());approval['new_implementation_sha256']=pins
            (fixture/'source_equivalence_approval.json').write_text(json.dumps(approval))
            changed=dict(proof);changed['source_equivalence_approval_sha256']=audit.digest(fixture/'source_equivalence_approval.json')
            with self.assertRaisesRegex(ValueError,'Independent exact delivery-only byte transform'):
                audit.audit_delivery_bridge(fixture,changed,pins)
        changed=dict(proof);changed['zip_upper_bound_bytes']=100000000
        with self.assertRaisesRegex(ValueError,'Explicit repeated part metadata'):
            audit.audit_delivery_bridge(root,changed,proof['implementation_sha256'])

    def test_e65_fixed32_combined_clock_and_resource_censor(self):
        info={'projections':{32:6500.,64:13000.},'complete':True,'numerical_bound':3000.}
        decisions={str(n):{'projected_rehearsal_seconds':info['projections'][n],
            'combined_worst_case_seconds':500.+3000.+info['projections'][n],
            'io_admissible':n==32,'exclusion_reason':None if n==32 else 'prospective_combined_IO_bound',
            'eligible':n==32} for n in (32,64)}
        self.assertEqual(audit.audit_cohort_admission(decisions,info),(32,500.))
        decisions['32']['eligible']=False
        with self.assertRaisesRegex(ValueError,'combined-budget admission'):audit.audit_cohort_admission(decisions,info)
        info['complete']=False
        self.assertIsNone(audit.audit_cohort_admission(decisions,info)[0])

    def test_repaired_reference_must_include_all16_production_finalists(self):
        from unittest.mock import patch
        from types import SimpleNamespace
        from scipy.stats import t
        initial=list(range(6));library=902612079999;model='composition';available=np.arange(6,702)
        production_fine=np.arange(10,26);expected_union=np.r_[production_fine,np.arange(686,702)]
        losses=np.zeros((1,8192));nominee=10;reference=701;prior=SimpleNamespace(fingerprint='fixture-prior')
        context={'outputs':np.array(initial),'values':np.zeros(6)}
        row={'mean_reference_minus_production':0.,'standard_error':0.,'student_t_critical':float(t.ppf(1-.05/30,8191)),
            'upper':0.,'independent_pairs':8192,'fantasies':16384,'student_t_df':8191,
            'pair_loss_prefix_sha256':audit.array_digest(losses[0]),'passed':True}
        with tempfile.TemporaryDirectory() as directory:
            folder=Path(directory);np.savez_compressed(folder/'production-tables.npz',fine_candidates=production_fine)
            production={'audit_files':[],'numerical_tables':{'path':'production-tables.npz'}}
            (folder/'production.json').write_text(json.dumps(production))
            seal={'production_nominees':{'2048':nominee},'fine_reference_nominee':reference,'fine_candidates':expected_union.tolist(),
                'validation_not_opened':True,'return_semantics':'RB_final_expected_confirmed_best','production_policy':audit.REPAIR_POLICY,
                'production_fine_candidates':production_fine.tolist()}
            for phase in ('production_coarse','production_fine','broad','fine'):
                seal[phase+'_stream_seed']=audit.expected_stream_seed(library,model,6,phase)
            (folder/'nominees_before_validation.json').write_text(json.dumps(seal))
            core={'library_seed':library,'model':model,'observed_count':6,'prior_sha256':prior.fingerprint,'development':True,
                'production_policy':audit.REPAIR_POLICY,'observed_candidates':initial,'observed_outputs':initial,'observed_values':[0.]*6}
            (folder/'state_commitment.json').write_text(json.dumps(core|{'completed':False}))
            state=core|{'completed':True,'production_nominees':{'2048':nominee},'reference_nominee':reference,
                'nomination_commitment_sha256':audit.digest(folder/'nominees_before_validation.json'),'family_size':10,'look_fantasies':[16384,65536,262144],
                'looks':[{'fantasies':16384,'completed_block_prefix':256,'comparisons':{'2048':row}}],
                'actual_validation_independent_pairs':8192,'actual_validation_fantasies':16384,
                'certifications':{'2048':row|{'certified_block_prefix':256}},'certified_fidelities':[2048],
                'unpassed_fidelities':[],'all_comparisons_certified':True}
            (folder/'state_result.json').write_text(json.dumps(state))
            np.savez_compressed(folder/'validation_pair_losses.npz',fidelity=np.array([2048]),pair_losses=losses,validation_candidates=np.array([nominee,reference]))
            def phase_stub(_folder,name,_context,_prior,candidates,fantasies,seed,**kwargs):
                if name=='broad':np.testing.assert_array_equal(candidates,available)
                elif name=='fine':np.testing.assert_array_equal(candidates,expected_union)
                elif name=='validation':np.testing.assert_array_equal(candidates,[nominee,reference])
                return {'moments':{'mean':np.arange(len(candidates),dtype=float)}},{'fixture_phase':name}
            with patch.object(audit,'state_context',return_value=context),patch.object(audit,'audit_planning_metadata',return_value={'checked':True}), \
                 patch.object(audit,'audit_phase',side_effect=phase_stub):
                result,evidence=audit.audit_screen_state(folder,{},prior,{},initial,development=True,chosen_fantasies=2048,expected_ids=initial)
                self.assertEqual(result['certified_fidelities'],[2048]);self.assertEqual(evidence['certification']['one_sided_family'],30)
                seal['production_fine_candidates']=production_fine[1:].tolist()
                (folder/'nominees_before_validation.json').write_text(json.dumps(seal))
                state['nomination_commitment_sha256']=audit.digest(folder/'nominees_before_validation.json');(folder/'state_result.json').write_text(json.dumps(state))
                with self.assertRaisesRegex(ValueError,'complete refinement union'):audit.audit_screen_state(folder,{},prior,{},initial,development=True,expected_ids=initial)

    def test_predev_IO_rejection_is_terminal_without_fields_or_numerical_certificate(self):
        from unittest.mock import patch
        root=Path(__file__).resolve().parent;actual=json.loads((root/'validation_resource_profile_multipart.json').read_text())
        implementation=actual['implementation_sha256']
        with tempfile.TemporaryDirectory() as directory:
            bundle=Path(directory);output=bundle/'output';output.mkdir();config_path=bundle/'config.json';config_path.write_text('{}')
            proof_path=bundle/'resource.json';proof_path.write_text(json.dumps(actual));profile_path=output/'profile.json'
            measured={'output_bytes':actual['cohort_io_bounds']['32']['target_profile_unique_raw_upper']+1,'elapsed_seconds':500.}
            profile_path.write_text(json.dumps(measured));bound=actual['fixed_remaining_numerical_bound_seconds']
            summary={'completed':True,'scientific_fields_generated':0,'science_authorized':False,'chosen_fantasies':2048,'fixed_production_fantasies':2048,
                'resource_admission_mode':'target_only_all_pool_coarse_refine','implementation_sha256_before':implementation,'implementation_sha256_after':implementation,
                'max_science_libraries_by_io':32,'fixed_remaining_numerical_bound_seconds':bound,'resource_profile_file':'profile.json',
                'resource_profile_sha256':audit.digest(profile_path),'target_profile_unique_raw_bytes':measured['output_bytes'],'chosen_library_count':None,
                'development':[],'heldout':[],'all_numerical_checks_pass':False,'full_rehearsal_file':None,'all_phase1_checks_pass':False,
                'full_rehearsal_all_resource_checks_pass':False,'full_fake_rehearsal_passed':False,'phase1_status':'resource_rejected_before_development',
                'stop_reason':'target_profile_unique_evidence_exceeds_prospective_IO_bound'}
            (output/'validation_summary.json').write_text(json.dumps(summary));(output/'artifact_manifest.json').write_text('{}')
            diagnostic={'all_structural_checks_pass':True,'all_numerical_checks_pass':False,'all_phase1_checks_pass':False,'phase1_status':summary['phase1_status'],
                'full_rehearsal_all_resource_checks_pass':False,'complete_validation_stage':True,'scientific_fields_generated':0}
            (output/'diagnostics.json').write_text(json.dumps(diagnostic))
            config={'phase':'validation','library_count':0,'expected_episodes':0,'implementation_sha256':implementation,
                'stage_binding':{'resource_profile_path':'resource.json','resource_profile_sha256':audit.digest(proof_path)}}
            info={'numerical_bound':bound}
            with patch.object(audit,'audit_manifest',return_value=(config,{},{})),patch.object(audit,'audit_delivery_bridge',return_value={'checked':True}), \
                 patch.object(audit,'audit_profile',return_value=info),patch.object(audit,'audit_profile_aliases',return_value={}):
                result=audit.audit_validation(output,config_path)
                self.assertEqual(result['status'],'not_passed');self.assertTrue(result['audit_integrity_verified'])
                self.assertFalse(result['all_numerical_checks_pass']);self.assertEqual(len(result['unrun_contexts']),10)
                (output/'evaluator_only').mkdir()
                with self.assertRaisesRegex(ValueError,'No numerical fields/states'):audit.audit_validation(output,config_path)


if __name__=='__main__':unittest.main()
