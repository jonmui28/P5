"""Two reviewed phases for exact shared-pattern learning; no field work at import."""
from argparse import ArgumentParser
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
import os
from pathlib import Path
import platform
from time import perf_counter
import numpy as np
from scipy.spatial.distance import cdist
from threadpoolctl import threadpool_limits
import controller as ctl
import generator as gen
import joint_gp as gp

SCHEMA='p5_shared_pattern_learning_v1'
SOURCE_FILES=('generator.py','joint_gp.py','controller.py','worker.py','preflight_worker.py','resource_fixture.py')
START_SEED=2026120502
BOOTSTRAP_SEED=2026120713
DEVELOPMENT_BOOTSTRAP_SEED=2026120714
MODEL_SPEC={'id':'finite_two_model_shared_pattern','kernel':gp.KERNEL_SETTINGS,'pattern_prior':[.5,.5],
    'property_source_relation':'independent_given_shared_pattern','null':'independent_source_pattern_exact_factorization',
    'empirical_centering_scaling':False,'source_is':'scalar_mechanism_abstraction_not_physical_XRD'}
POLICY_SPEC={'id':'exact_posterior_weighted_component_EI','arms':list(ctl.ARMS),'experiment_budget':20,
    'initial_experiments':6,'candidate_set':351,'tie_policy':'lowest_global_ID',
    'structure_available':'only_after_selected_material_synthesis','known_pattern_arm':'oracle_reference_not_upper_bound'}
SETTINGS={'pool_size':351,'starts':1,'start_seed':START_SEED,'model_specification':MODEL_SPEC,'policy_specification':POLICY_SPEC,
    'science_master_seed':gen.SCIENCE_MASTER_SEED,'science_library_base':gen.SCIENCE_LIBRARY_BASE,
    'development_master_seed':gen.DEVELOPMENT_MASTER_SEED,'development_library_base':gen.DEVELOPMENT_LIBRARY_BASE,
    'resource_master_seed':gen.RESOURCE_MASTER_SEED,'resource_library_base':gen.RESOURCE_LIBRARY_BASE,
    'development_libraries':64,'maximum_resource_libraries':256,'scientific_cohorts':[128,256],
    'prior_affinity_minimum':.60,'prior_replica_affinity_reduction_minimum':.05,
    'development_bootstrap_seed':DEVELOPMENT_BOOTSTRAP_SEED,'development_SD_bootstrap_replicates':20000,
    'development_SD_quantile':.95,'development_SD_floor':.10,'SD_planning_inflation':1.25,
    'planning_effect_distance':.05,'planning_true_effect':-.10,'planning_power':.8,
    'bootstrap_seed':BOOTSTRAP_SEED,'bootstrap_replicates':20000,'primary_quantiles':[.025,.975],
    'registered_worthwhile_threshold':-.05,'workers':8,'BLAS_threads':1,
    'forecast_arrays':list(ctl.VECTOR_KEYS),'forecast_dtype':'float64_except_eligible_bool','forecast_aliasing':'exact_null_same_library_whole_NPZ_v1',
    'resource_elapsed_threshold':4200,'stage_worker_seconds':4800,'raw_output_cap_bytes':512*1024**2,
    'zip_aggregate_cap_bytes':256*1024**2,'zip_part_cap_bytes':128*1024**2,'maximum_zip_parts':9}
MODEL_SCOPE=MODEL_SPEC
POLICY=POLICY_SPEC


def digest(path):return sha256(Path(path).read_bytes()).hexdigest()

def write_json(path,value):
    Path(path).write_text(json.dumps(ctl.plain(value),separators=(',',':'),allow_nan=False)+'\n',encoding='utf-8')

def source_pins():
    return {name:digest(Path(__file__).resolve().parent/name) for name in SOURCE_FILES}


def validate_config(config):
    required={'schema_version','phase','inputs_sha256','implementation_sha256','pool_size','starts','library_count','expected_episodes','settings','stage_binding'}
    if set(config)!=required or config['schema_version']!=SCHEMA or config['phase'] not in ['preflight','science']:
        raise ValueError('Unexpected reviewed phase configuration.')
    if config['pool_size']!=351 or config['starts']!=1 or config['settings']!=SETTINGS or config['implementation_sha256']!=source_pins():
        raise ValueError('Scientific source or settings changed before any prerequisite/draw.')
    root=Path(__file__).resolve().parent
    for relative,expected in config['inputs_sha256'].items():
        path=(root/relative).resolve()
        if not path.is_relative_to(root) or digest(path)!=expected:raise ValueError('Bound phase input changed before any draw.')
    binding=config['stage_binding']
    spec=(root/binding['scientific_spec_path']).resolve()
    if (not spec.is_relative_to(root) or digest(spec)!=binding['scientific_spec_sha256']
            or config['inputs_sha256'].get(binding['scientific_spec_path'])!=binding['scientific_spec_sha256']):
        raise ValueError('Exact scientific specification must be bound before every gate/draw.')
    if config['phase']=='preflight':
        from resource_fixture import preflight_literal_profile
        proof_path=(root/binding['resource_profile_path']).resolve()
        if (not proof_path.is_relative_to(root) or digest(proof_path)!=binding['resource_profile_sha256']
                or config['inputs_sha256'].get(binding['resource_profile_path'])!=binding['resource_profile_sha256']):
            raise ValueError('Source-bound literal IO admission must be pinned before native prior calculations.')
        proof=json.loads(proof_path.read_text())
        if proof!=preflight_literal_profile() or not proof['all_literal_checks_pass']:
            raise ValueError('Full fixed maximum preflight serialized-shape bound is invalid.')
    if config['phase']=='preflight' and (config['library_count']!=0 or config['expected_episodes']!=1280):
        raise ValueError('Preflight maximum is256 resource +64 development libraries, four arms each.')
    if config['phase']=='science' and (config['library_count'] not in [128,256] or config['expected_episodes']!=4*config['library_count']):
        raise ValueError('Use the preregistered128/256 cohort without outcome-dependent shrinking.')


def initial_set(composition):
    rng=np.random.Generator(np.random.PCG64(START_SEED));anchor=int(rng.permutation(len(composition))[0])
    distances=cdist(composition,composition);chosen=[anchor]
    while len(chosen)<6:
        available=np.setdiff1d(np.arange(len(composition)),chosen)
        chosen.append(int(available[np.argmax(distances[np.ix_(available,chosen)].min(axis=1))]))
    return chosen


class ObservationService:
    def __init__(self,fields,field_sha):self._fields=fields;self._sha=field_sha;self._seen=set()
    def query(self,candidate,channel):
        if candidate in self._seen or not 0<=candidate<len(self._fields['y']) or channel not in [None,'shared','independent']:
            raise ValueError('Illegal/duplicate synthesis or unregistered information channel.')
        self._seen.add(candidate);y=float(self._fields['y'][candidate])
        receipt={'candidate':candidate,'source_fields_sha256':self._sha,'y_value_sha256':gp.array_digest(np.array([y])),'source_channel':channel}
        result={'y':y,'receipt':receipt}
        if channel is not None:
            s=float(self._fields['s_shared' if channel=='shared' else 's_independent'][candidate]);result['s']=s
            receipt['s_value_sha256']=gp.array_digest(np.array([s]))
        return result


_CACHE=None
_THREAD_LIMIT=None

def initialize_episode_worker(bank):
    global _CACHE,_THREAD_LIMIT
    _THREAD_LIMIT=threadpool_limits(limits=1);_CACHE=(bank,initial_set(bank.composition))


def episode_task(task):
    root,field_file,library_seed,arm=task;root=Path(root);field_file=Path(field_file)
    bank,initial=_CACHE;folder=root/'episodes'/f'{library_seed}-{arm}';folder.mkdir(parents=True,exist_ok=False)
    with np.load(field_file,allow_pickle=False) as archive:fields={key:archive[key] for key in archive.files}
    observer=ObservationService(fields,digest(field_file));oracle=int(fields['theta_y']) if arm=='known_pattern_oracle_ei' else None
    def heartbeat(count):
        path=os.environ.get('P5_PROGRESS_PATH')
        if path:
            fd=os.open(path,os.O_WRONLY|os.O_APPEND|os.O_CREAT,0o600)
            try:os.write(fd,(json.dumps({'library_seed':library_seed,'arm':arm,'experiment_count':count})+'\n').encode())
            finally:os.close(fd)
    began=perf_counter()
    with (folder/'prequery_decisions.jsonl').open('w',encoding='utf-8') as commits:
        history,vectors=ctl.run_episode(bank,initial,observer,arm,commits,oracle_index=oracle,heartbeat=heartbeat)
    write_json(folder/'history.json',history)
    np.savez_compressed(folder/'forecasts.npz',**vectors)
    seal={'history_sha256':digest(folder/'history.json'),'decisions_sha256':digest(folder/'prequery_decisions.jsonl'),
        'forecasts_sha256':digest(folder/'forecasts.npz'),'source_fields_sha256':digest(field_file)}
    write_json(folder/'sealed_summary.json',seal)
    from resource_fixture import enforce_episode_sizes
    enforce_episode_sizes(folder)
    return {'library_seed':int(library_seed),'case_index':0,'arm':arm,'mode':history['mode'],
        'experiments_used':20,'terminal_best_observed':history['confirmed_best_observed'],
        'history_file':(folder/'history.json').relative_to(root).as_posix(),
        'snapshot_file':(folder/'forecasts.npz').relative_to(root).as_posix(),
        'history_sha256':seal['history_sha256'],'snapshot_sha256':seal['forecasts_sha256'],
        'decision_file':(folder/'prequery_decisions.jsonl').relative_to(root).as_posix(),
        'decision_sha256':seal['decisions_sha256'],'sourcefieldhash':seal['source_fields_sha256'],
        'source_field_file':field_file.relative_to(root).as_posix(),'elapsed_seconds':perf_counter()-began}



def alias_null_forecasts(root,records):
    root=Path(root).resolve();by_key={(r['library_seed'],r['arm']):r for r in records};aliases=[];fallbacks=[]
    for record in records:record['snapshot_storage']='literal_npz'
    for seed in sorted({r['library_seed'] for r in records}):
        base=by_key[(seed,'property_only_ei')];null=by_key[(seed,'independent_source_null_ei')]
        source=(root/base['snapshot_file']).resolve();duplicate=(root/null['snapshot_file']).resolve()
        if (not source.is_relative_to(root) or not duplicate.is_relative_to(root)
                or base['snapshot_file']!=f'episodes/{seed}-property_only_ei/forecasts.npz'
                or null['snapshot_file']!=f'episodes/{seed}-independent_source_null_ei/forecasts.npz'):
            raise ValueError('Exact-null alias cannot leave its same-library registered paths.')
        with np.load(source,allow_pickle=False) as a,np.load(duplicate,allow_pickle=False) as b:
            if (set(a.files)!=set(ctl.VECTOR_KEYS) or set(b.files)!=set(ctl.VECTOR_KEYS)
                    or any(a[key].dtype!=b[key].dtype or a[key].shape!=b[key].shape or not np.array_equal(a[key],b[key]) for key in ctl.VECTOR_KEYS)):
                raise ValueError('Exact factorized-null identity failed; no tolerance-based deduplication.')
        if source.stat().st_size!=duplicate.stat().st_size or source.read_bytes()!=duplicate.read_bytes():
            fallbacks.append(seed);continue
        sha=digest(source)
        if sha!=base['snapshot_sha256'] or sha!=null['snapshot_sha256']:raise ValueError('Committed exact-null forecast digest changed.')
        local={'format':'exact_null_forecast_alias_v1','library_seed':seed,'logical_path':null['snapshot_file'],
            'canonical_path':base['snapshot_file'],'sha256':sha,'bytes':source.stat().st_size}
        alias_path=duplicate.parent/'forecast_alias.json';write_json(alias_path,local)
        alias_name=alias_path.relative_to(root).as_posix();alias_sha=digest(alias_path)
        aliases.append(local|{'alias_file':alias_name,'alias_sha256':alias_sha})
        null.update(snapshot_storage='exact_null_alias_v1',snapshot_alias_file=alias_name,snapshot_alias_sha256=alias_sha)
        duplicate.unlink()  # New same-library byte-identical forecast only; every unique value stays canonical.
    write_json(root/'forecast_aliases.json',{'format':'exact_null_forecast_aliases_v1','aliases':aliases,
        'byte_equal_container_fallback_libraries':fallbacks,'scope':'Same-library null-to-property only; literal histories/receipts/sourceweights retained'})
    return digest(root/'forecast_aliases.json')


def resolve_forecast(root,record):
    root=Path(root).resolve();seed=int(record['library_seed']);arm=record['arm']
    if arm not in ctl.ARMS or record['snapshot_file']!=f'episodes/{seed}-{arm}/forecasts.npz':
        raise ValueError('Forecast logical path does not match its registered episode.')
    logical=(root/record['snapshot_file']).resolve()
    if not logical.is_relative_to(root):raise ValueError('Forecast path leaves study.')
    storage=record.get('snapshot_storage','literal_npz')
    if storage=='literal_npz':
        if not logical.is_file() or digest(logical)!=record['snapshot_sha256']:raise ValueError('Literal forecast changed.')
        return logical
    if storage!='exact_null_alias_v1' or arm!='independent_source_null_ei' or logical.exists():
        raise ValueError('Only an absent same-library null forecast may use an exact one-hop alias.')
    registry=json.loads((root/'forecast_aliases.json').read_text())
    if registry.get('format')!='exact_null_forecast_aliases_v1':raise ValueError('Invalid forecast alias registry.')
    rows=[row for row in registry['aliases'] if row['logical_path']==record['snapshot_file']]
    if len(rows)!=1:raise ValueError('Missing or ambiguous forecast alias.')
    row=rows[0];alias=(root/record['snapshot_alias_file']).resolve()
    if (not alias.is_relative_to(root) or row['alias_file']!=record['snapshot_alias_file']
            or row['alias_sha256']!=record['snapshot_alias_sha256'] or digest(alias)!=row['alias_sha256']):
        raise ValueError('Local forecast alias binding changed.')
    local=json.loads(alias.read_text());expected={key:value for key,value in row.items() if key not in ['alias_file','alias_sha256']}
    canonical_name=f'episodes/{seed}-property_only_ei/forecasts.npz';canonical=(root/canonical_name).resolve()
    if (local!=expected or row['format']!='exact_null_forecast_alias_v1' or row['library_seed']!=seed
            or row['canonical_path']!=canonical_name or row['sha256']!=record['snapshot_sha256']
            or not canonical.is_file() or canonical.stat().st_size!=row['bytes'] or digest(canonical)!=row['sha256']):
        raise ValueError('Changed/cross-library/chained forecast alias or missing canonical data.')
    return canonical


def summarize(records,library_seeds,*,purpose):
    rows={(r['library_seed'],r['arm']):r for r in records}
    deltas=np.array([rows[(seed,'shared_pattern_ei')]['terminal_confirmed_simple_regret']-rows[(seed,'property_only_ei')]['terminal_confirmed_simple_regret'] for seed in library_seeds])
    rng=np.random.Generator(np.random.PCG64(BOOTSTRAP_SEED));indices=rng.integers(0,len(deltas),size=(20000,len(deltas)),dtype=np.int64)
    interval=np.quantile(deltas[indices].mean(axis=1),[.025,.975],method='linear').tolist()
    contrast={'mean':float(deltas.mean()),'approximate_95_percent_interval':interval,'registered_threshold':-.05,
        'worthwhile_effect_supported':bool(interval[1]<-.05),'worthwhile_effect_excluded':bool(interval[0]>-.05),
        'interpretation':'Confirmatory only for scientific cohort; development/resource values descriptive and never a win-selection gate'}
    summary={'purpose':purpose,'library_count':len(library_seeds),'completed_episodes':len(records),
        'primary_endpoint':'Confirmed finite-pool simple regret after20 counted synthesis/property experiments',
        'arms':{arm:{'mean_terminal_regret':float(np.mean([r['terminal_confirmed_simple_regret'] for r in records if r['arm']==arm]))} for arm in ctl.ARMS},
        'model_specification':MODEL_SPEC,'policy_specification':POLICY_SPEC,
        'independent_source_null_trajectories_match_property_only':True,
        'oracle_interpretation':'Known-pattern EI is an oracle reference, not an upper bound on realized EI performance'}
    summary['mechanism_diagnostics']={arm:{key:float(np.mean([r[key] for r in records if r['arm']==arm])) for key in [
        'property_pattern_entropy_at6','property_pattern_entropy_at20','true_pattern_logscore_at6_evaluator_only','true_pattern_logscore_at20_evaluator_only']} for arm in ctl.ARMS}
    summary['true_pattern_counts_evaluator_only']={str(theta):sum(rows[(seed,'property_only_ei')]['true_pattern_index_evaluator_only']==theta for seed in library_seeds) for theta in [0,1]}
    primary={'purpose':purpose,'confirmatory':purpose=='scientific','bootstrap_seed':BOOTSTRAP_SEED,
        'bootstrap_replicates':20000,'quantile_method':'linear','unit':'dimensionless native GP property',
        'contrasts':{'shared_pattern_ei-minus-property_only_ei':contrast}}
    return summary,primary


def run_study(output,libraries,*,purpose,library_seed_base,master_seed,bank=None):
    root=Path(output);root.mkdir(parents=True,exist_ok=False);began=perf_counter()
    bank=gp.build_priors(gp.ternary_grid()) if bank is None else bank
    factors=gen.sampling_factors(bank);initial=initial_set(bank.composition)
    write_json(root/'geometry_and_initial.json',{'composition':bank.composition,'initial':initial,'start_seed':START_SEED,'prior_fingerprint':bank.fingerprint})
    np.savez_compressed(root/'known_priors.npz',composition=bank.composition,covariance=bank.covariance,factors=factors)
    folder=root/'evaluator_only';folder.mkdir();source_index={};seeds=[library_seed_base+i for i in range(libraries)]
    for seed in seeds:
        fields=gen.generate_library(bank,factors,seed,purpose=purpose,master_seed=master_seed)
        path=folder/f'library-{seed}.npz';np.savez_compressed(path,**fields)
        source_index[str(seed)]={'path':path.relative_to(root).as_posix(),'sha256':digest(path)}
    del fields
    source_seal={'purpose':purpose,'library_seeds':seeds,'master_seed':master_seed,'sources':source_index,'all_fields_sealed_before_episodes':True}
    write_json(root/'source_fields_seal_before_episodes.json',source_seal);source_sha=digest(root/'source_fields_seal_before_episodes.json')
    tasks=[(str(root),str(root/source_index[str(seed)]['path']),seed,arm) for seed in seeds for arm in ctl.ARMS]
    with ProcessPoolExecutor(max_workers=8,initializer=initialize_episode_worker,initargs=(bank,)) as executor:
        unscored=list(executor.map(episode_task,tasks))
    alias_registry_sha=alias_null_forecasts(root,unscored)
    write_json(root/'all_histories_sealed_before_evaluation.json',{'source_seal_sha256':source_sha,
        'forecast_alias_registry_sha256':alias_registry_sha,
        'histories':[{'library_seed':r['library_seed'],'arm':r['arm'],'history_sha256':r['history_sha256'],
            'decision_sha256':r['decision_sha256'],'snapshot_sha256':r['snapshot_sha256']} for r in unscored]})
    records=[]
    for seed in seeds:
        path=root/source_index[str(seed)]['path']
        if digest(path)!=source_index[str(seed)]['sha256']:raise ValueError('Sealed source changed.')
        with np.load(path,allow_pickle=False) as archive:y=archive['y'];theta=int(archive['theta_y']);theta_s=int(archive['theta_s_independent'])
        pool_max=float(y.max());by_arm={r['arm']:r for r in unscored if r['library_seed']==seed}
        histories={arm:json.loads((root/r['history_file']).read_text()) for arm,r in by_arm.items()}
        base=histories['property_only_ei'];null=histories['independent_source_null_ei']
        if [(e['candidate'],e['observed_y']) for e in base['events']]!=[(e['candidate'],e['observed_y']) for e in null['events']]:raise ValueError('Correctly factorized source null changed the property trajectory.')
        with np.load(resolve_forecast(root,by_arm['property_only_ei']),allow_pickle=False) as a,np.load(resolve_forecast(root,by_arm['independent_source_null_ei']),allow_pickle=False) as b:
            if any(not np.array_equal(a[key],b[key]) for key in ctl.VECTOR_KEYS):raise ValueError('Exact null forecast identity failed.')
        for arm,row in by_arm.items():
            history=histories[arm]
            if digest(root/row['history_file'])!=row['history_sha256']:raise ValueError('History changed after seal.')
            curve=[];best=-np.inf
            for event in history['events']:
                if float(y[event['candidate']])!=event['observed_y']:raise ValueError('Paid Y receipt differs from selected source row.')
                best=max(best,event['observed_y']);curve.append({'experiment_count':event['experiment_index'],'confirmed_best_observed':best,'confirmed_simple_regret':pool_max-best})
            ep=(root/row['history_file']).parent;write_json(ep/'experiment_count_trajectory.json',curve)
            result=row|{'terminal_confirmed_simple_regret':pool_max-row['terminal_best_observed'],
                'pool_max_evaluator_only':pool_max,'true_pattern_index_evaluator_only':theta,'independent_source_pattern_index_evaluator_only':theta_s,
                'final_true_pattern_probability_evaluator_only':history['final_property_pattern_weights'][theta],
                'theta_index_evaluator_only':theta,
                'property_pattern_entropy_at6':history['decisions'][0]['property_pattern_entropy'],
                'property_pattern_entropy_at20':ctl.entropy(history['final_property_pattern_weights']),
                'true_pattern_logscore_at6_evaluator_only':history['decisions'][0]['normalized_log_property_pattern_weights'][theta],
                'true_pattern_logscore_at20_evaluator_only':history['final_normalized_log_property_pattern_weights'][theta],
                'final_posterior_recommendation_quality_evaluator_only':float(y[history['final_posterior_recommendation']]),
                'trajectory_file':(ep/'experiment_count_trajectory.json').relative_to(root).as_posix()}
            write_json(ep/'record.json',result)
            from resource_fixture import enforce_episode_sizes
            enforce_episode_sizes(ep);records.append(result)
    if digest(root/'source_fields_seal_before_episodes.json')!=source_sha:raise ValueError('Source cohort seal changed.')
    records.sort(key=lambda r:(r['library_seed'],ctl.ARMS.index(r['arm'])))
    summary,primary=summarize(records,seeds,purpose=purpose)
    summary.update(elapsed_seconds=perf_counter()-began)
    write_json(root/'records.json',records);write_json(root/'summary.json',summary);write_json(root/'primary_contrasts.json',primary)
    write_json(root/'diagnostics.json',{'all_structural_checks_pass':True,'completed_episodes':len(records),
        'null_property_trajectories_exactly_identical':True,'scientific_fields_generated':libraries if purpose=='scientific' else 0,
        'purpose':purpose,'new_physical_measurements':0})
    return records,summary


def seal_artifacts(output,config,config_sha,began,completed,environment):
    root=Path(output);inventory={p.relative_to(root).as_posix():{'sha256':digest(p),'bytes':p.stat().st_size}
        for p in sorted(root.rglob('*')) if p.is_file() and p not in {root/'artifact_manifest.json',root/'execution_environment.json'}}
    manifest={'config_sha256':config_sha,'implementation_sha256':config['implementation_sha256'],
        'input_sha256':config['inputs_sha256'],'artifacts':inventory,'completed_episodes':completed,'new_physical_measurements':0}
    write_json(root/'artifact_manifest.json',manifest)
    write_json(root/'execution_environment.json',{'artifact_manifest_sha256':digest(root/'artifact_manifest.json'),
        'elapsed_seconds':perf_counter()-began,'platform':platform.platform(),'numpy_version':np.__version__,
        'worker_processes_maximum':8,'BLAS_threads_per_process':1,**environment})


def require_science_prerequisites(config,root):
    binding=config['stage_binding']
    for key in ['preflight_summary','preflight_certificate','resource_proof']:
        path=(root/binding[key+'_path']).resolve()
        if not path.is_relative_to(root) or digest(path)!=binding[key+'_sha256']:raise ValueError('Reviewed prerequisite binding changed.')
    summary=json.loads((root/binding['preflight_summary_path']).read_text());certificate=json.loads((root/binding['preflight_certificate_path']).read_text())
    proof=json.loads((root/binding['resource_proof_path']).read_text())
    n=config['library_count']
    if (certificate.get('status')!='pass' or certificate.get('all_independent_checks_pass') is not True
            or certificate.get('scientific_admission_pass') is not True
            or certificate.get('chosen_library_count')!=n or certificate.get('implementation_sha256')!=source_pins()
            or certificate.get('model_specification')!=MODEL_SPEC or certificate.get('policy_specification')!=POLICY_SPEC
            or certificate.get('scientific_spec_sha256')!=binding['scientific_spec_sha256']
            or summary.get('scientific_spec_sha256')!=binding['scientific_spec_sha256']
            or summary.get('scientific_admission_pass') is not True or summary.get('chosen_library_count')!=n
            or summary.get('model_specification')!=MODEL_SPEC or summary.get('policy_specification')!=POLICY_SPEC
            or proof.get('scientific_spec_sha256')!=binding['scientific_spec_sha256']
            or proof.get('model_specification')!=MODEL_SPEC or proof.get('policy_specification')!=POLICY_SPEC
            or certificate.get('preflight_summary_sha256')!=digest(root/binding['preflight_summary_path'])
            or certificate.get('resource_proof_sha256')!=digest(root/binding['resource_proof_path'])
            or summary.get('all_preflight_checks_pass') is not True or summary.get('selected_library_count')!=n
            or proof.get('all_resource_checks_pass') is not True or proof.get('library_count')!=256
            or proof.get('implementation_sha256_before')!=source_pins() or proof.get('implementation_sha256_after')!=source_pins()):
        raise ValueError('Complete independently audited preflight with identical model/policy and no cohort shrink required.')
    return True


def main():
    parser=ArgumentParser();parser.add_argument('--config',required=True);parser.add_argument('--output',required=True)
    args=parser.parse_args();config_path=Path(args.config);config=json.loads(config_path.read_text());validate_config(config)
    job=os.environ.get('SLURM_JOB_ID','')
    if not job.isdigit() or int(job)<=0:raise ValueError('Reviewed stages run only in bounded Locust allocation.')
    from resource_fixture import MemoryMonitor
    began=perf_counter()
    with MemoryMonitor() as memory:
        if config['phase']=='preflight':
            from preflight_worker import run_preflight
            summary=run_preflight(args.output,config,memory,digest(config_path))
            completed=summary['completed_episodes']
        else:
            root=Path(__file__).resolve().parent;require_science_prerequisites(config,root)
            records,summary=run_study(args.output,config['library_count'],purpose='scientific',library_seed_base=gen.SCIENCE_LIBRARY_BASE,master_seed=gen.SCIENCE_MASTER_SEED)
            completed=len(records)
    if memory.peak>12*1024**3:raise ValueError('Process-tree RSS exceeded12GiB safety allowance.')
    if config['implementation_sha256']!=source_pins():raise ValueError('Frozen runtime changed during execution.')
    seal_artifacts(args.output,config,digest(config_path),began,completed,memory.evidence())

if __name__=='__main__':
    for name in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ[name]='1'
    with threadpool_limits(limits=1):main()
