"""Make immutable phase configs from current exact source and independently bound prerequisites."""
from hashlib import sha256
import json
from pathlib import Path
import shutil
import sys
import worker

HERE=Path(__file__).resolve().parent
def digest(p):return sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def copy_same(source,target):
    if target.exists() and target.read_bytes()!=source.read_bytes():raise ValueError('Different existing prerequisite; preserve it.')
    if not target.exists():shutil.copyfile(source,target)

def main():
    phase=sys.argv[1] if len(sys.argv)==2 else ''
    if phase not in {'preflight','science'}:raise SystemExit('make_configs.py preflight|science')
    path=HERE/(phase+'_config.json')
    if path.exists():raise ValueError('Preserve existing phase config.')
    inputs={'SCIENTIFIC_SPEC.json':digest(HERE/'SCIENTIFIC_SPEC.json')}
    binding={'scientific_spec_path':'SCIENTIFIC_SPEC.json','scientific_spec_sha256':inputs['SCIENTIFIC_SPEC.json']}
    n=0
    if phase=='preflight':
        from resource_fixture import preflight_literal_profile
        profile=preflight_literal_profile()
        if not profile['all_literal_checks_pass']:raise ValueError('Literal combined maximum evidence exceeds bound before any gate/draw.')
        resource_path=HERE/'preflight_resource_profile.json';raw=(json.dumps(profile,indent=2)+'\n').encode()
        if resource_path.exists() and resource_path.read_bytes()!=raw:raise ValueError('Preserve existing source-bound profile.')
        if not resource_path.exists():resource_path.write_bytes(raw)
        inputs[resource_path.name]=digest(resource_path)
        binding.update(resource_profile_path=resource_path.name,resource_profile_sha256=inputs[resource_path.name])
    if phase=='science':
        certificate=read(HERE/'preflight_audit.json')
        if (certificate.get('status')!='pass' or certificate.get('all_independent_checks_pass') is not True
                or certificate.get('scientific_admission_pass') is not True):raise ValueError('Independent complete preflight admission required.')
        source=HERE/'preflight_result/output/preflight_summary.json'
        if digest(source)!=certificate['preflight_summary_sha256']:raise ValueError('Wrong summary binding.')
        summary=read(source);n=certificate['chosen_library_count']
        if n not in (128,256) or summary['chosen_library_count']!=n:raise ValueError('Exact variance-only cohort required.')
        copy_same(source,HERE/'preflight_summary.json')
        proof=(source.parent/summary['resource_proof_file']).resolve()
        if not proof.is_relative_to(source.parent.resolve()) or digest(proof)!=certificate['resource_proof_sha256']:
            raise ValueError('Wrong source-bound maximum-cohort resource proof.')
        copy_same(proof,HERE/'resource_fixture_result.json')
        for key,name in {'preflight_summary':'preflight_summary.json','preflight_certificate':'preflight_audit.json',
                'resource_proof':'resource_fixture_result.json'}.items():
            inputs[name]=digest(HERE/name);binding[key+'_path']=name;binding[key+'_sha256']=inputs[name]
    config={'schema_version':worker.SCHEMA,'phase':phase,'inputs_sha256':inputs,
        'implementation_sha256':worker.source_pins(),'pool_size':351,'starts':1,'library_count':n,
        'expected_episodes':1280 if phase=='preflight' else 4*n,'settings':worker.SETTINGS,'stage_binding':binding}
    worker.validate_config(config)
    if phase=='science':
        from dispatch import scientific_gate
        scientific_gate(config)
    path.write_text(json.dumps(config,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'phase':phase,'config_sha256':digest(path),'library_count':n,'maximum_expected_episodes':config['expected_episodes']}))

if __name__=='__main__':main()
