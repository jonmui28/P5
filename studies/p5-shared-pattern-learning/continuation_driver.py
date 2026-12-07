"""E66 reviewed delivery-only continuation; original scientific six are immutable.
This is not the old combined-preflight CLI and never turns its resource_nonpass into PASS.
"""
from argparse import ArgumentParser
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import platform
from time import perf_counter
import numpy as np
from threadpoolctl import threadpool_limits
import worker as common
import generator as gen
import preflight_worker as original_preflight
from resource_fixture import MemoryMonitor

HERE=Path(__file__).resolve().parent
SCHEMA='p5_e66_delivery_continuation_v1'
ORIGINAL_SPEC_SHA='b6fbd3646bdd0221e38c7a18687953dd968581e1635a84ffe36d60b63c45c1b5'
ORIGINAL_CONFIG_SHA='95668c56d16a5ad3cd0baa0ab0327b17f847c64c4c4ca3d4a0bb63f550bf8360'
ORIGINAL_MANIFEST_SHA='3619c3e4dd1fc972a78a30a862a5e0240265b9c22c39515a32eb6e99630e5b09'
ORIGINAL_AUDIT_SHA='8d739e5b48f181ee23cfcc7e60c85f41e77a03a2188ffa5bfbe517327c95add0'
ORIGINAL_PINS={
 'generator.py':'e39f6164fc48ed39a2a9a7e1f1a030119c82b60f5ed10ad200c402873d821489',
 'joint_gp.py':'ddc2a952998e7e82ccf704b288309552d36128e1e775094d1534807aa292a02b',
 'controller.py':'e7b0d12be4fbbd3a2f5cac9bf51a3b7aa854dc2a5ef82d89768720356334130e',
 'worker.py':'fbc89e24794b19049e013505e5e21008bf7ecd18fdd6e56a2942b0fb4f4a7b0d',
 'preflight_worker.py':'7c0463d1ffa6956867fba71dc7b51dc567e60413ccee7e89bbec3fb34d885239',
 'resource_fixture.py':'3dc994c6c7bbcc8a79ba314a1685e71ea2236348a05118d4b50280155bc27eda'}
MIB=1024**2
OPERATIONAL_SETTINGS={'cpus':8,'memory_mib':16384,'slurm_minutes':45,'worker_seconds':2400,
 'maximum_new_allocations':{'development':1,'science':1},'remaining_slurm_minutes_total':90,
 'minimum_home_free_mib':512,'minimum_private_scratch_free_mib':4096,
 'raw_output_cap_bytes':512*MIB,'zip_aggregate_cap_bytes':384*MIB,'zip_part_cap_bytes':128*MIB,
 'maximum_zip_parts':9,'logical_group_bytes':64*MIB,'common_metadata_cap_bytes':3*MIB,'descriptor_cap_bytes':4*MIB,
 'process_tree_rss_cap_bytes':12*1024**3,'BLAS_threads':1,'resource_projection_seconds_cap':1800,
 'original_preflight_result':'resource_nonpass_preserved'}
ORIGINAL_BINDINGS=('original_preflight_config','original_preflight_summary','original_preflight_manifest','original_preflight_audit','original_prior_gate','original_resource_proof')
COMMON_BINDINGS=('scientific_spec','continuation_spec','operational_amendment','continuation_admission')+ORIGINAL_BINDINGS
OLD_RESOURCE_KEYS={'source_unchanged','full_1024_episodes','maxscience_resource_elapsed_within4200','combined_literal_raw_within512MiB','combined_empirical_ZIP_within256MiB','RSS_within12GiB'}
ALLOWED_OLD_FAILURE='combined_empirical_ZIP_within256MiB'


def digest(path):return sha256(Path(path).read_bytes()).hexdigest()

def operational_pins():return {'continuation_driver.py':digest(HERE/'continuation_driver.py')}

def read(path):return json.loads(Path(path).read_text(encoding='utf-8'))

def original_sources(root=None):
    root=Path(HERE if root is None else root).resolve();actual={name:digest(root/name) for name in ORIGINAL_PINS}
    if actual!=ORIGINAL_PINS or common.source_pins()!=ORIGINAL_PINS:
        raise ValueError('Original scientific source-six changed; no equivalence exceptions allowed.')
    return actual


def bound_path(config,key,root=None):
    root=Path(HERE if root is None else root).resolve();binding=config['stage_binding']
    if key+'_path' not in binding or key+'_sha256' not in binding:raise ValueError('Missing exact continuation input binding: '+key)
    relative=binding[key+'_path']
    path=(root/relative).resolve();expected=binding[key+'_sha256']
    if (not path.is_relative_to(root) or config['inputs_sha256'].get(relative)!=expected or digest(path)!=expected):
        raise ValueError('Changed/missing/outside bound continuation input: '+key)
    return path


def projection(resource):
    seconds=float(resource['elapsed_seconds']);zipped=int(resource['actual_resource_zip_bytes'])
    return {'development_runtime_upper_seconds':300+1.25*(64/256)*seconds,
        'science_runtime_upper_seconds':300+1.25*seconds,
        'development_zip_upper_bytes':math.ceil(1.10*(64/256)*zipped)+27*MIB+24*MIB,
        'science_zip_upper_bytes':math.ceil(1.10*zipped)+27*MIB+24*MIB,
        'runtime_method':'Saved maximum256 workload,1.25 empiricalfactor+300; DEVratio.25,science usesfull256 evenwhenN128',
        'ZIP_method':'Saved maximum256 ZIP,1.10 empiricalfactor+27MiB repeatedmetadata+24MiB outer/global reserve; DEVratio.25; not a formalcompressionguarantee'}


def validate_original_prerequisites(config,root=None):
    root=Path(HERE if root is None else root).resolve();paths={key:bound_path(config,key,root) for key in ORIGINAL_BINDINGS}
    original_config=read(paths['original_preflight_config'])
    if (digest(paths['original_preflight_config'])!=ORIGINAL_CONFIG_SHA or original_config['implementation_sha256']!=ORIGINAL_PINS
            or original_config['settings']!=common.SETTINGS or original_config['phase']!='preflight'
            or original_config['library_count']!=0 or original_config['expected_episodes']!=1280):
        raise ValueError('Exact original preflight configuration/settings required.')
    summary=read(paths['original_preflight_summary']);manifest=read(paths['original_preflight_manifest'])
    audit=read(paths['original_preflight_audit']);prior=read(paths['original_prior_gate']);resource=read(paths['original_resource_proof'])
    if digest(paths['original_preflight_manifest'])!=ORIGINAL_MANIFEST_SHA or digest(paths['original_preflight_audit'])!=ORIGINAL_AUDIT_SHA:
        raise ValueError('Reuse only the exact completed original manifest and independent audit.')
    if (manifest['config_sha256']!=ORIGINAL_CONFIG_SHA or manifest['implementation_sha256']!=ORIGINAL_PINS
            or manifest['completed_episodes']!=1024 or manifest['new_physical_measurements']!=0):
        raise ValueError('Original completed-stage source/config/scope differs.')
    required_artifacts={'preflight_summary.json':paths['original_preflight_summary'],summary['prior_gate_file']:paths['original_prior_gate'],summary['resource_proof_file']:paths['original_resource_proof']}
    if any(manifest['artifacts'].get(name,{}).get('sha256')!=digest(path) or manifest['artifacts'][name]['bytes']!=path.stat().st_size for name,path in required_artifacts.items()):
        raise ValueError('Original prior/proof/summary linkage to the immutable manifest changed.')
    if (audit.get('status')!='pass' or audit.get('all_independent_checks_pass') is not True
            or audit.get('scientific_admission_pass') is not False or audit.get('chosen_library_count') is not None
            or audit.get('preflight_status')!='resource_nonpass' or audit.get('implementation_sha256')!=ORIGINAL_PINS
            or audit.get('model_specification')!=common.MODEL_SPEC or audit.get('policy_specification')!=common.POLICY_SPEC
            or audit.get('scientific_spec_sha256')!=ORIGINAL_SPEC_SHA or audit.get('preflight_config_sha256')!=ORIGINAL_CONFIG_SHA
            or audit.get('preflight_manifest_sha256')!=digest(paths['original_preflight_manifest'])
            or audit.get('preflight_summary_sha256')!=digest(paths['original_preflight_summary'])
            or audit.get('resource_proof_sha256')!=digest(paths['original_resource_proof'])):
        raise ValueError('Original mathematical integrity PASS/operational nonpass must both remain explicit.')
    if (not summary['completed'] or summary['preflight_status']!='resource_nonpass'
            or summary['all_preflight_checks_pass'] is not False or summary['scientific_admission_pass'] is not False
            or summary['chosen_library_count'] is not None or summary['selected_library_count'] is not None
            or summary['completed_episodes']!=1024 or summary['resource_fields_generated']!=256
            or summary['development_fields_generated']!=0 or summary['scientific_fields_generated']!=0
            or summary['development_power_file'] is not None or summary['development_power_sha256'] is not None
            or summary['implementation_sha256_before']!=ORIGINAL_PINS or summary['implementation_sha256_after']!=ORIGINAL_PINS
            or summary['scientific_spec_sha256']!=ORIGINAL_SPEC_SHA
            or any(name.startswith('development/') or name=='development_power_plan.json' for name in manifest['artifacts'])):
        raise ValueError('Development/science must be unopened; preserve original resource_nonpass.')
    b=prior['bhattacharyya_affinity']
    if (prior['passed'] is not True or b<.60 or b-b*b<.05 or prior['initial']!=[62,350,25,0,272,260]
            or digest(paths['original_prior_gate'])!=summary['prior_gate_sha256']):
        raise ValueError('Reuse the original passed prior prerequisite; do not rerun or retune it.')
    checks=resource['resource_checks']
    if (set(checks)!=OLD_RESOURCE_KEYS or {key for key,value in checks.items() if value is not True}!={ALLOWED_OLD_FAILURE}
            or checks[ALLOWED_OLD_FAILURE] is not False or resource['all_resource_checks_pass'] is not False
            or not resource['complete_maximum_resource_cohort'] or resource['library_count']!=256 or resource['completed_episodes']!=1024
            or resource['implementation_sha256_before']!=ORIGINAL_PINS or resource['implementation_sha256_after']!=ORIGINAL_PINS
            or resource['settings']!=common.SETTINGS or resource['scientific_spec_sha256']!=ORIGINAL_SPEC_SHA
            or resource['model_specification']!=common.MODEL_SPEC or resource['policy_specification']!=common.POLICY_SPEC):
        raise ValueError('The sole original exception must be combined ZIP planning; scientific/resource failures are not bypassable.')
    calculated=projection(resource)
    if (max(calculated['development_runtime_upper_seconds'],calculated['science_runtime_upper_seconds'])>1800
            or max(calculated['development_zip_upper_bytes'],calculated['science_zip_upper_bytes'])>384*MIB
            or resource['literal_shape_bounds']['combined_raw_upper_bytes']>512*MIB
            or resource['aggregate_peak_rss_bytes']>12*1024**3):
        raise ValueError('Existing source-identical evidence cannot admit the new separate operational limits.')
    return {'paths':paths,'summary':summary,'manifest':manifest,'audit':audit,'prior':prior,'resource':resource,'projection':calculated}


def validate_config(config,root=None):
    root=Path(HERE if root is None else root).resolve()
    required={'schema_version','phase','implementation_sha256','settings','operational_sha256','inputs_sha256','pool_size','starts','library_count','expected_episodes','stage_binding'}
    if set(config)!=required or config['schema_version']!=SCHEMA or config['phase'] not in ['development','science']:
        raise ValueError('Unexpected continuation phase configuration.')
    if (config['implementation_sha256']!=original_sources(root) or config['settings']!=common.SETTINGS
            or config['operational_sha256']!={'continuation_driver.py':digest(root/'continuation_driver.py')}
            or config['pool_size']!=351 or config['starts']!=1):
        raise ValueError('Scientific or separately bound operational source/settings changed.')
    for relative,expected in config['inputs_sha256'].items():
        path=(root/relative).resolve()
        if not path.is_relative_to(root) or path.suffix.lower() not in ['.json','.md'] or digest(path)!=expected:
            raise ValueError('Only exact bound small JSON/Markdown evidence may enter this continuation.')
    for key in COMMON_BINDINGS:bound_path(config,key,root)
    if digest(bound_path(config,'scientific_spec',root))!=ORIGINAL_SPEC_SHA:raise ValueError('Original scientific SPEC is immutable.')
    spec=read(bound_path(config,'continuation_spec',root))
    if (spec.get('schema_version')!='p5_e66_delivery_continuation_spec_v1' or spec.get('scientific_spec_sha256')!=ORIGINAL_SPEC_SHA
            or spec.get('original_implementation_sha256')!=ORIGINAL_PINS or spec.get('model_specification')!=common.MODEL_SPEC
            or spec.get('policy_specification')!=common.POLICY_SPEC or spec.get('operational_settings')!=OPERATIONAL_SETTINGS
            or spec.get('development_libraries')!=64 or spec.get('scientific_cohorts')!=[128,256]):
        raise ValueError('The prospective continuation must preserve every model/policy/seed/statistical choice.')
    evidence=validate_original_prerequisites(config,root)
    admission=read(bound_path(config,'continuation_admission',root))
    if (admission.get('schema_version')!='p5_e66_delivery_continuation_admission_v1'
            or admission.get('admitted') is not True or admission.get('all_checks_pass') is not True
            or admission.get('implementation_sha256')!=ORIGINAL_PINS or admission.get('scientific_spec_sha256')!=ORIGINAL_SPEC_SHA
            or admission.get('model_specification')!=common.MODEL_SPEC or admission.get('policy_specification')!=common.POLICY_SPEC
            or admission.get('operational_settings')!=OPERATIONAL_SETTINGS
            or admission.get('allowed_original_failed_check')!=ALLOWED_OLD_FAILURE
            or admission.get('operational_amendment_sha256')!=digest(bound_path(config,'operational_amendment',root))
            or admission.get('continuation_spec_sha256')!=digest(bound_path(config,'continuation_spec',root))
            or admission.get('original_input_sha256')!={key:digest(evidence['paths'][key]) for key in ORIGINAL_BINDINGS}
            or admission.get('resource_projection')!=evidence['projection']):
        raise ValueError('Explicit, exact, new operational admission is required; old false flags remain false.')
    n=config['library_count']
    if config['expected_episodes']!=4*n or (config['phase']=='development' and n!=64) or (config['phase']=='science' and n not in [128,256]):
        raise ValueError('Only unchanged DEV64 and variance-selected SCI128/256 are permitted.')
    return evidence


def require_development_admission(config,root=None):
    root=Path(HERE if root is None else root).resolve();paths={key:bound_path(config,key,root) for key in ['development_summary','development_power_plan','development_certificate']}
    summary=read(paths['development_summary']);plan=read(paths['development_power_plan']);certificate=read(paths['development_certificate']);n=config['library_count']
    common_bindings={'scientific_spec_sha256':ORIGINAL_SPEC_SHA,
        'continuation_spec_sha256':digest(bound_path(config,'continuation_spec',root)),
        'operational_amendment_sha256':digest(bound_path(config,'operational_amendment',root)),
        'continuation_admission_sha256':digest(bound_path(config,'continuation_admission',root)),
        'implementation_sha256':ORIGINAL_PINS,'operational_sha256':config['operational_sha256'],
        'model_specification':common.MODEL_SPEC,'policy_specification':common.POLICY_SPEC,'operational_settings':OPERATIONAL_SETTINGS}
    if (certificate.get('status')!='pass' or certificate.get('all_independent_checks_pass') is not True
            or certificate.get('scientific_admission_pass') is not True or certificate.get('chosen_library_count')!=n
            or summary.get('completed') is not True or summary.get('scientific_admission_pass') is not True
            or summary.get('chosen_library_count')!=n or summary.get('development_status')!='pass'
            or summary.get('development_fields_generated')!=64 or summary.get('scientific_fields_generated')!=0
            or summary.get('completed_episodes')!=256 or plan.get('passed') is not True or plan.get('selected_library_count')!=n
            or certificate.get('development_summary_sha256')!=digest(paths['development_summary'])
            or certificate.get('development_power_plan_sha256')!=digest(paths['development_power_plan'])
            or summary.get('development_power_plan_sha256')!=digest(paths['development_power_plan'])
            or any(certificate.get(key)!=value or summary.get(key)!=value for key,value in common_bindings.items())):
        raise ValueError('Independently audited DEV variance-only admission with exact same sources/model/policy and cohort required.')
    return True



def require_prerequisites(config,root=None):
    validate_config(config,root)
    if config['phase']=='science':require_development_admission(config,root)
    return True


def provenance(config):
    binding=config['stage_binding']
    return {'implementation_sha256':ORIGINAL_PINS,'operational_sha256':config['operational_sha256'],
        'scientific_spec_sha256':ORIGINAL_SPEC_SHA,'continuation_spec_sha256':binding['continuation_spec_sha256'],
        'operational_amendment_sha256':binding['operational_amendment_sha256'],
        'continuation_admission_sha256':binding['continuation_admission_sha256'],
        'model_specification':common.MODEL_SPEC,'policy_specification':common.POLICY_SPEC,'operational_settings':OPERATIONAL_SETTINGS,
        'original_preflight_status':'resource_nonpass','original_scientific_admission_pass':False,
        'scope':'Only unopened original DEV and conditional science; no prior/resource rerun or scientific changes'}


def run_development(output,config):
    records,_=common.run_study(output,64,purpose='development',library_seed_base=gen.DEVELOPMENT_LIBRARY_BASE,master_seed=gen.DEVELOPMENT_MASTER_SEED)
    root=Path(output);rows={(r['library_seed'],r['arm']):r for r in records};seeds=sorted({r['library_seed'] for r in records})
    expected=list(range(gen.DEVELOPMENT_LIBRARY_BASE,gen.DEVELOPMENT_LIBRARY_BASE+64))
    if seeds!=expected or len(records)!=256:raise ValueError('Exact registered64 development libraries/four arms required.')
    differences=[rows[(seed,'shared_pattern_ei')]['terminal_confirmed_simple_regret']-rows[(seed,'property_only_ei')]['terminal_confirmed_simple_regret'] for seed in seeds]
    plan=original_preflight.variance_only_plan(differences)
    plan.update(library_seeds=seeds,development_records_sha256=digest(root/'records.json'),
        rule_source_sha256=ORIGINAL_PINS['preflight_worker.py'])
    common.write_json(root/'development_power_plan.json',plan)
    n=plan['selected_library_count'];summary={'completed':True,'development_status':'pass' if plan['passed'] else 'power_nonpass',
        'scientific_admission_pass':bool(plan['passed']),'chosen_library_count':n,'selected_library_count':n,
        'completed_episodes':len(records),'development_fields_generated':64,'scientific_fields_generated':0,
        'development_power_plan_file':'development_power_plan.json','development_power_plan_sha256':digest(root/'development_power_plan.json'),
        'development_records_sha256':digest(root/'records.json'),**provenance(config)}
    common.write_json(root/'development_summary.json',summary)
    return summary


def seal(output,config,config_sha,began,completed,environment):
    root=Path(output);inventory={p.relative_to(root).as_posix():{'bytes':p.stat().st_size,'sha256':digest(p)}
        for p in sorted(root.rglob('*')) if p.is_file() and p not in {root/'artifact_manifest.json',root/'execution_environment.json'}}
    manifest={'config_sha256':config_sha,'phase':config['phase'],'implementation_sha256':ORIGINAL_PINS,
        'operational_sha256':config['operational_sha256'],'input_sha256':config['inputs_sha256'],'artifacts':inventory,
        'completed_episodes':completed,'new_physical_measurements':0,'scientific_spec_sha256':ORIGINAL_SPEC_SHA,
        'continuation_spec_sha256':config['stage_binding']['continuation_spec_sha256'],
        'operational_amendment_sha256':config['stage_binding']['operational_amendment_sha256'],
        'continuation_admission_sha256':config['stage_binding']['continuation_admission_sha256']}
    common.write_json(root/'artifact_manifest.json',manifest)
    common.write_json(root/'execution_environment.json',{'artifact_manifest_sha256':digest(root/'artifact_manifest.json'),
        'elapsed_seconds':perf_counter()-began,'platform':platform.platform(),'numpy_version':np.__version__,
        'worker_processes_maximum':8,'BLAS_threads_per_process':1,**environment})


def main():
    parser=ArgumentParser();parser.add_argument('--config',required=True);parser.add_argument('--output',required=True)
    args=parser.parse_args();config_path=Path(args.config);config=read(config_path);validate_config(config);require_prerequisites(config)
    job=os.environ.get('SLURM_JOB_ID','')
    if not job.isdigit() or int(job)<=0:raise ValueError('Reviewed continuation executes only in its bounded Locust allocation.')
    began=perf_counter()
    with MemoryMonitor() as memory:
        if config['phase']=='development':
            summary=run_development(args.output,config);completed=summary['completed_episodes']
        else:
            records,_=common.run_study(args.output,config['library_count'],purpose='scientific',library_seed_base=gen.SCIENCE_LIBRARY_BASE,master_seed=gen.SCIENCE_MASTER_SEED)
            completed=len(records);summary={'completed':True,'phase':'science','completed_episodes':completed,
                'chosen_library_count':config['library_count'],**provenance(config)}
        root=Path(args.output);common.write_json(root/'continuation_provenance.json',provenance(config))
        if memory.peak>12*1024**3 or sum(p.stat().st_size for p in root.rglob('*') if p.is_file())>512*MIB:
            if config['phase']=='development':
                summary.update(development_status='resource_nonpass',scientific_admission_pass=False,chosen_library_count=None,selected_library_count=None)
                common.write_json(root/'development_summary.json',summary)
            else:raise ValueError('Scientific continuation exceeded unchanged raw/RSS limits.')
        common.write_json(root/'continuation_summary.json',summary)
        diagnostics=read(root/'diagnostics.json');diagnostics.update(continuation_phase=config['phase'],
            original_preflight_status='resource_nonpass',operational_admission_pass=True,
            scientific_admission_pass=summary.get('scientific_admission_pass',True))
        common.write_json(root/'diagnostics.json',diagnostics)
    if original_sources()!=config['implementation_sha256'] or operational_pins()!=config['operational_sha256']:
        raise ValueError('Frozen scientific/operational implementation changed during continuation.')
    seal(args.output,config,digest(config_path),began,completed,memory.evidence())

if __name__=='__main__':
    for name in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ[name]='1'
    with threadpool_limits(limits=1):main()
