"""Close the fixed preflight with correctness tests and immutable evidence checks."""
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import unittest
from threadpoolctl import threadpool_info,threadpool_limits
import accuracy_gate

HERE=Path(__file__).resolve().parent

def digest(path):return sha256(Path(path).read_bytes()).hexdigest()

def main():
    modules=['test_accuracy_gate','test_dispatch','test_storage_profile','test_remote_entry',
             'test_planning','test_trajectory_verifier']
    suite=unittest.defaultTestLoader.loadTestsFromNames(modules)
    before={path.name:digest(path) for path in HERE.glob('*.py')}
    stream=StringIO()
    with threadpool_limits(limits=1):
        pools=threadpool_info()
        result=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite)
    after={path.name:digest(path) for path in HERE.glob('*.py')}
    screen=json.loads((HERE/'accuracy_result.json').read_text())
    audit=json.loads((HERE/'accuracy_audit.json').read_text())
    additional={'python_sources_unchanged_during_tests':before==after,
        'all_loaded_blas_one_thread':all(pool['num_threads']==1 for pool in pools),
        'independent_stop_verified':audit['status']=='verified' and not audit['screen_passed'],
        'audit_binds_result':audit['result_sha256']==digest(HERE/'accuracy_result.json'),
        'audit_binds_current_verifier':audit['verifier_sha256']==digest(HERE/'trajectory_verifier.py'),
        'zero_scientific_fields':screen['scientific_fields_generated']==0,
        'no_scientific_execution_files':not any((HERE/name).exists() for name in ['build_state.json','frozen','worker.py','result'])}
    for name,expected in screen['implementation_sha256_before'].items():
        additional['screened_source:'+name]=digest(HERE/name)==expected==screen['implementation_sha256_after'][name]
    for name,item in screen['output_artifacts'].items():
        path=HERE/'accuracy_output'/name
        additional['artifact:'+name]=digest(path)==item['sha256'] and path.stat().st_size==item['bytes']
    old=(HERE.parent/'p5-information-location/generator.py').read_text()
    for original,replacement in [
        ('SCIENCE_MASTER_SEED = 2026120508','SCIENCE_MASTER_SEED = 2026120511'),
        ('SCIENCE_LIBRARY_BASE = 202612050200','SCIENCE_LIBRARY_BASE = 202612050300'),
        ('FIXTURE_MASTER_SEED = 9026120508','FIXTURE_MASTER_SEED = 9026120511'),
        ('FIXTURE_LIBRARY_BASE = 902612050200','FIXTURE_LIBRARY_BASE = 902612050300')]:
        old=old.replace(original,replacement)
    additional['generator_changed_only_four_seed_constants']=old==(HERE/'generator.py').read_text()
    additional['joint_gp_prior_source_unchanged']=digest(HERE/'joint_gp.py')==digest(HERE.parent/'p5-information-location/joint_gp.py')
    try:
        accuracy_gate.validate_accuracy(HERE,verify_numeric_artifacts=True)
        additional['actual_failed_numerical_screen_blocks_preparation']=False
    except ValueError:
        additional['actual_failed_numerical_screen_blocks_preparation']=True
    (HERE/'final_test_log.txt').write_text(stream.getvalue(),encoding='utf-8')
    receipt={'all_tests_pass':result.wasSuccessful() and all(additional.values()),
        'correctness_tests_run':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),
        'additional_checks':additional,'python_source_sha256_before':before,'python_source_sha256_after':after,
        'loaded_threadpools':pools,'log_sha256':digest(HERE/'final_test_log.txt'),
        'numerical_precision_screen_passed':False,'scientific_jobs_submitted':0}
    (HERE/'final_test_result.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps({'correctness_tests_run':result.testsRun,'all_tests_pass':receipt['all_tests_pass'],
        'additional_checks':len(additional),'failed_additional_checks':[name for name,passed in additional.items() if not passed]}))
    if not receipt['all_tests_pass']:raise SystemExit(1)
    state={'status':'preflight_stopped_accuracy','closed_on_client_date':'2026-12-05',
        'scientific_jobs_submitted':0,'scientific_optimization_episodes':0,'scientific_job_id':None,
        'independent_stop_verified':True,'formal_review_passes':0,'scientific_execution_permitted':False,
        'planned_numerical_states':6,'attempted_numerical_states':1,'failed_numerical_states':1,
        'unrun_numerical_states':5,'accuracy_result_sha256':digest(HERE/'accuracy_result.json'),
        'accuracy_audit_sha256':digest(HERE/'accuracy_audit.json'),
        'fixed_screen_sha256':digest(HERE/'NUMERICAL_SCREEN.json'),
        'reason':'First fixed fabricated screen did not certify loss upper bound <=0.01; no tolerance/fidelity change or automatic retry.'}
    path=HERE/'preflight_state.json'
    if path.exists():raise ValueError('Closure already recorded; preserve it.')
    path.write_text(json.dumps(state,indent=2)+'\n')

if __name__=='__main__':main()
