"""Create stage configurations from sealed resource and validation evidence."""
from hashlib import sha256
import json
from pathlib import Path
import shutil
import sys
import worker

HERE=Path(__file__).resolve().parent

def digest(path):return sha256(Path(path).read_bytes()).hexdigest()
def read(name):return json.loads((HERE/name).read_text())

def main():
    if len(sys.argv)!=2 or sys.argv[1] not in {'validation','science'}:raise SystemExit('make_configs.py validation|science')
    phase=sys.argv[1];path=HERE/(phase+'_config.json')
    if path.exists():raise ValueError('Preserve existing stage configuration.')
    binding={};inputs={};libraries=0
    if phase=='validation':
        name='validation_resource_profile.json'
        profile=read(name)
        if profile['implementation_sha256']!=worker.source_pins():raise ValueError('Resource proof does not match current sources.')
        binding={'resource_profile_path':name,'resource_profile_sha256':digest(HERE/name)}
    else:
        certificate=read('validation_audit.json');rehearsal=read('resource_fixture_result.json')
        if (certificate['status']!='pass' or certificate['all_independent_checks_pass'] is not True
                or certificate['all_numerical_checks_pass'] is not True):raise ValueError('Independent complete validation pass required.')
        fantasies=certificate['chosen_fantasies'];libraries=rehearsal['library_count']
        if libraries not in [32,64] or libraries>certificate['library_count'] or rehearsal['fantasies']!=fantasies:
            raise ValueError('Only same-fidelity64-to32 fallback is permitted.')
        summary_source=HERE/'validation_result/output/validation_summary.json'
        summary=HERE/'validation_summary.json'
        if summary.exists() and summary.read_bytes()!=summary_source.read_bytes():raise ValueError('Different existing validation summary.')
        if not summary.exists():shutil.copyfile(summary_source,summary)
        binding={'chosen_fantasies':fantasies,'selected_fantasies':fantasies,
            'validation_summary_path':'validation_summary.json','validation_summary_sha256':digest(summary),
            'validation_certificate_path':'validation_audit.json','validation_certificate_sha256':digest(HERE/'validation_audit.json'),
            'full_rehearsal_path':'resource_fixture_result.json','full_rehearsal_sha256':digest(HERE/'resource_fixture_result.json')}
        inputs={name:digest(HERE/name) for name in ['validation_summary.json','validation_audit.json','resource_fixture_result.json']}
    config={'schema_version':worker.SCHEMA,'phase':phase,'inputs_sha256':inputs,
        'implementation_sha256':worker.source_pins(),'pool_size':702,'starts':1,'library_count':libraries,
        'expected_episodes':4*libraries,'settings':worker.SETTINGS,'stage_binding':binding}
    worker.validate_config(config,phase)
    path.write_text(json.dumps(config,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'phase':phase,'config_sha256':digest(path),'library_count':libraries,
        'expected_episodes':4*libraries,'chosen_fantasies':binding.get('chosen_fantasies')}))

if __name__=='__main__':main()
