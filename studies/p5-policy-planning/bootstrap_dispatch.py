"""Create new reviewed one-job infrastructure without changing old studies."""
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'p5-information-location'

def create(name,content):
    path=HERE/name
    if path.exists():raise ValueError('Preserve existing file: '+name)
    path.write_text(content,encoding='utf-8')

def main():
    dispatch=(OLD/'dispatch.py').read_text(encoding='utf-8')
    dispatch=dispatch.replace('structural information-location study','structural policy-planning study')
    dispatch=dispatch.replace('p5-information-location','p5-policy-planning')
    dispatch=dispatch.replace('information_location_study_blocks_authorized','policy_planning_study_blocks_authorized')
    dispatch=dispatch.replace("'test_location.py'", "'test_planning.py'")
    dispatch=dispatch.replace("required = {'controller.py'", "required = {'rollout.py', 'test_remote_entry.py', 'controller.py'")
    create('dispatch.py',dispatch)
    for name in ['progress.py','test_dispatch.py']:
        create(name,(OLD/name).read_text(encoding='utf-8'))
    create('remote_inputs.json','{}\n')
    create('remote_input_verification.json',json.dumps({'all_pins_match':True,
        'data_upload_required':False,'inputs':{},
        'scope':'No external numerical inputs. Scientific fields generated on Locust from the frozen unchanged law and fresh seeds.'},indent=2)+'\n')
    create('EVALUATION_POLICY.md',(HERE.parents[1]/'docs/p5-evaluation-policy.md').read_text(encoding='utf-8'))
    profile=json.loads((OLD/'STORAGE_PROFILE.json').read_text())
    profile.update(profile='p5_policy_planning_scratch_trace_v1',minimum_free_mib=128,
        stage_output_and_result_archive_allowance_mib=64,
        minimum_compute_scratch_free_mib=1024,
        raw_outputs_in_private_compute_scratch=True,
        scope='New prospectively reviewed scratch-worker profile. Raw scientific output stays in private compute-node scratch; only code and returned ZIP use HOME. Require complete fabricated raw output and returned ZIP each <=64MiB, fresh per-user HOME hard-quota headroom >=128MiB and compute scratch >=1GiB before fields. Home allowances:64MiBZIP+16code+8logs+40reserve. No historical files/guards changed.')
    create('STORAGE_PROFILE.json',json.dumps(profile,indent=2)+'\n')
    storage=(OLD/'storage_profile.py').read_text()
    storage=storage.replace('information-location','policy-planning scratch-worker').replace('p5_information_location_bounded_trace_v1','p5_policy_planning_scratch_trace_v1')
    storage=storage.replace("profile['minimum_free_mib'] != 192","profile['minimum_free_mib'] != 128")
    storage=storage.replace("or not 0 < row['result_zip_bytes']", "or not 0 < row['result_zip_bytes'] <= 64*MIB")
    storage=storage.replace("row['stage_plus_result_bytes'] > 128*MIB", "row['stage_plus_result_bytes'] > 128*MIB")
    storage=storage.replace("if sum(profile[key] for key in allowances) != 192:", "if (sum(profile[key] for key in allowances) != 128\n            or profile.get('minimum_compute_scratch_free_mib') != 1024\n            or profile.get('raw_outputs_in_private_compute_scratch') is not True):")
    storage=storage.replace('minimum_free_mib != 192 or free_mib < 192','minimum_free_mib != 128 or free_mib < 128').replace('available;192 required.','available;128 required.')
    storage=storage.replace("'minimum_free_mib':192", "'minimum_free_mib':128")
    create('storage_profile.py',storage)
    tests=(OLD/'test_storage_profile.py').read_text()
    tests=tests.replace("},192)","},128)").replace("},192),229", "},128),229")
    tests=tests.replace("'used_kib':1024*809", "'used_kib':1024*873")
    tests=tests.replace("},128)\n\n\nclass StorageEvidence", "},192)\n\n\nclass StorageEvidence")
    tests=tests.replace("profile['minimum_free_mib'],192", "profile['minimum_free_mib'],128")
    create('test_storage_profile.py',tests)
    print('Created guarded dispatch, explicit scratch storage profile and fabricated guard tests.')

if __name__=='__main__':main()
