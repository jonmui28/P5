"""One reviewed prior-only gate, maximumresource fixture and variance-only DEV plan."""
from pathlib import Path
from time import perf_counter
import numpy as np
from scipy.stats import norm
import joint_gp as gp
import generator as gen


def prior_identifiability(bank,initial):
    result=gp.covariance_identifiability(bank,initial);b=result['bhattacharyya_affinity']
    passed=b>=.60 and b-b*b>=.05
    result.update(initial=list(map(int,initial)),registered_affinity_minimum=.60,
        registered_replica_affinity_reduction_minimum=.05,passed=bool(passed),
        strict_positive_conditional_pattern_information=(not np.array_equal(bank.covariance[0][np.ix_(initial,initial)],bank.covariance[1][np.ix_(initial,initial)])),
        proof='SPD distinct Gaussian laws with positive prior mass have overlapping support; after finiteY bothpatterns retainpositiveprobability and an independentSreplica has differentconditional likelihoods. ThusI(theta;S|Y)>0; not aBOgain guarantee.',
        classification='prerequisite_certified' if passed else 'near_identified_bound_certified' if b/2<=.05 else 'prerequisite_not_certified',
        no_field_draws=True,no_likelihood_fit=True)
    return result


def variance_only_plan(differences):
    import worker as common
    values=np.asarray(differences,float)
    if values.shape!=(64,) or not np.isfinite(values).all():raise ValueError('Exactly64 independent development library paired deltas required.')
    rng=np.random.Generator(np.random.PCG64(common.DEVELOPMENT_BOOTSTRAP_SEED))
    indices=rng.integers(0,64,size=(20000,64),dtype=np.int64)
    # Standard deviation only; common shifts of all outcomes cannot changeN.
    sd=np.std(values[indices],axis=1,ddof=1)
    upper=float(np.quantile(sd,.95,method='linear'));sigma_plan=1.25*max(.10,upper)
    z_alpha=float(norm.ppf(.975));z_power=float(norm.ppf(.8))
    n_required=int(np.ceil(((z_alpha+z_power)*sigma_plan/.05)**2))
    selected=128 if n_required<=128 else 256 if n_required<=256 else None
    return {'paired_differences':values.tolist(),'development_library_count':64,'SD_ddof':1,
        'bootstrap_seed':common.DEVELOPMENT_BOOTSTRAP_SEED,'bootstrap_replicates':20000,
        'bootstrap_SD_quantile':.95,'quantile_method':'linear','development_SD_q95':upper,
        'sigma_floor':.10,'sigma_plan':sigma_plan,'SD_inflation':1.25,'planning_true_effect':-.10,
        'worthwhile_null_margin':-.05,'effect_distance':.05,'nominal_planning_power':.8,
        'normal_critical_two_sided_95':z_alpha,'normal_critical_power80':z_power,
        'n_required':n_required,'selected_library_count':selected,'passed':selected is not None,
        'selection_uses':'variance_only_no_mean_sign_or_bootstrap_efficacy_criterion',
        'planning_scope':'Approximate normal planning with bootstrapSDcushion, not a guaranteedpower bound'}


def run_preflight(output,config,memory,config_sha):
    import worker as common
    from resource_fixture import maximum_cohort_resource,output_bytes,literal_shape_bounds
    root=Path(output);root.mkdir(parents=True,exist_ok=False);before=common.source_pins();began=perf_counter()
    summary={'completed':False,'preflight_status':'running','all_preflight_checks_pass':False,
        'scientific_admission_pass':False,'chosen_library_count':None,'selected_library_count':None,
        'completed_episodes':0,'scientific_fields_generated':0,'development_fields_generated':0,'resource_fields_generated':0,
        'prior_gate_file':None,'prior_gate_sha256':None,'resource_proof_file':None,'resource_proof_sha256':None,
        'development_power_file':None,'development_power_sha256':None,
        'model_specification':common.MODEL_SPEC,'policy_specification':common.POLICY_SPEC,
        'scientific_spec_sha256':config['stage_binding']['scientific_spec_sha256'],
        'implementation_sha256_before':before,'implementation_sha256_after':before}
    def save():
        summary.update(elapsed_seconds=perf_counter()-began,implementation_sha256_after=common.source_pins())
        if summary['implementation_sha256_after']!=before:raise ValueError('Preflight source changed.')
        common.write_json(root/'preflight_summary.json',summary)
        common.write_json(root/'diagnostics.json',{'all_structural_checks_pass':True,
            'scientific_admission_pass':summary['scientific_admission_pass'],'chosen_library_count':summary['chosen_library_count'],
            'completed_episodes':summary['completed_episodes'],'preflight_status':summary['preflight_status'],
            'scientific_fields_generated':0,'new_physical_measurements':0})
    save()
    if literal_shape_bounds()['combined_raw_upper_bytes']>512*1024**2:
        summary.update(completed=True,preflight_status='resource_nonpass',stop_reason='literal_fixed_maximum_raw_bound_failed_before_native_prior_calculation')
        save();return summary
    bank=gp.build_priors(gp.ternary_grid());initial=common.initial_set(bank.composition)
    gate=prior_identifiability(bank,initial);common.write_json(root/'prior_identifiability.json',gate)
    summary.update(prior_gate_file='prior_identifiability.json',prior_gate_sha256=common.digest(root/'prior_identifiability.json'))
    if not gate['passed']:
        summary.update(completed=True,preflight_status='prior_gate_nonpass',stop_reason='fixed_covariance_initialization_prerequisite_not_met_no_retuning')
        save();return summary
    resource=maximum_cohort_resource(root/'resource',config,config_sha,bank,memory)
    summary.update(resource_fields_generated=256,completed_episodes=resource['completed_episodes'],
        resource_proof_file='resource/resource_fixture_result.json',resource_proof_sha256=common.digest(root/'resource/resource_fixture_result.json'))
    elapsed=perf_counter()-began;dev_bound=1.25*(64/256)*resource['elapsed_seconds']+300.
    summary.update(preDEV_resource_admission_elapsed_seconds=elapsed,preDEV_development_and_metadata_bound_seconds=dev_bound,
        preDEV_complete_stage_projected_seconds=elapsed+dev_bound)
    if not resource['all_resource_checks_pass'] or elapsed+dev_bound>4200:
        summary.update(completed=True,preflight_status='resource_nonpass',stop_reason='maximum256_resource_or_complete_preDEV_resource_projection_failed_no_smaller_fake')
        save();return summary
    summary['development_started_after_resource_admission']=True;save()
    records,_=common.run_study(root/'development/output',64,purpose='development',library_seed_base=gen.DEVELOPMENT_LIBRARY_BASE,master_seed=gen.DEVELOPMENT_MASTER_SEED,bank=bank)
    common.seal_artifacts(root/'development/output',config,config_sha,began,len(records),memory.evidence())
    summary.update(development_fields_generated=64,completed_episodes=1280)
    by_key={(r['library_seed'],r['arm']):r for r in records}
    seeds=sorted({r['library_seed'] for r in records})
    differences=[by_key[(seed,'shared_pattern_ei')]['terminal_confirmed_simple_regret']-by_key[(seed,'property_only_ei')]['terminal_confirmed_simple_regret'] for seed in seeds]
    plan=variance_only_plan(differences);plan.update(library_seeds=seeds,development_records_sha256=common.digest(root/'development/output/records.json'))
    common.write_json(root/'development_power_plan.json',plan)
    summary.update(development_power_file='development_power_plan.json',development_power_sha256=common.digest(root/'development_power_plan.json'))
    if perf_counter()-began>4200 or output_bytes(root)>512*1024**2 or memory.peak>12*1024**3:
        summary.update(completed=True,preflight_status='resource_nonpass',stop_reason='completed_development_but_actual_prerequisite_resource_threshold_failed')
    elif not plan['passed']:
        summary.update(completed=True,preflight_status='development_power_nonpass',stop_reason='variance_only_planned_cohort_exceeds256_no_mean_based_repair')
    else:
        n=plan['selected_library_count']
        summary.update(completed=True,preflight_status='pass',all_preflight_checks_pass=True,scientific_admission_pass=True,
            selected_library_count=n,chosen_library_count=n,stop_reason='prior_resource_and_variance_only_cohort_prerequisites_passed')
    save();return summary
