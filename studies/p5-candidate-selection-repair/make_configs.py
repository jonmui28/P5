"""Create one source-bound config for each reviewed repair stage; preserve all existing configs."""
from hashlib import sha256
import json
from pathlib import Path
import shutil
import sys
import worker

HERE=Path(__file__).resolve().parent

def digest(path):return sha256(Path(path).read_bytes()).hexdigest()
def read(name):return json.loads((HERE/name).read_text(encoding='utf-8'))
def copy_same(source,destination):
    if destination.exists() and destination.read_bytes()!=source.read_bytes():raise ValueError('Different existing bound evidence: '+str(destination))
    if not destination.exists():shutil.copyfile(source,destination)

def main():
    if len(sys.argv)!=2 or sys.argv[1] not in {'diagnostic','validation','science'}:raise SystemExit('make_configs.py diagnostic|validation|science')
    phase=sys.argv[1];path=HERE/(phase+'_config.json')
    if path.exists():raise ValueError('Preserve existing stage configuration.')
    binding={};inputs={};libraries=0
    if phase in {'diagnostic','validation'}:
        name='validation_resource_profile_multipart.json' if phase=='validation' else 'diagnostic_resource_profile.json';profile=read(name)
        if profile['implementation_sha256']!=worker.source_pins():raise ValueError('Resource proof does not match current sources.')
        binding={'resource_profile_path':name,'resource_profile_sha256':digest(HERE/name)}
        if phase=='diagnostic':
            expected={'E64_known_priors.npz','E64_comp12_state.json','E64_comp12_production.json','E64_near6_state.json','E64_artifact_manifest.json','E64_validation_audit.json','saved_input_provenance.json'}
            names={p.name for p in (HERE/'data').iterdir() if p.is_file()}
            if names!=expected:raise ValueError('Diagnostic saved-input inventory differs.')
            inputs={'data/'+name:digest(HERE/'data'/name) for name in sorted(names)}
        else:
            certificate=read('diagnostic_audit.json')
            if (certificate.get('status')!='pass' or certificate.get('audit_integrity_verified') is not True
                    or certificate.get('diagnostic_protocol_completed') is not True
                    or certificate.get('all_registered_looks_complete') is not True):raise ValueError('Complete independently audited diagnostic required, regardless of signs.')
            source=HERE/'diagnostic_result/output/diagnostic_summary.json';target=HERE/'diagnostic_summary.json'
            if digest(source)!=certificate['diagnostic_summary_sha256']:raise ValueError('Diagnostic summary binding differs.')
            copy_same(source,target)
            binding.update(diagnostic_summary_path='diagnostic_summary.json',diagnostic_summary_sha256=digest(target),
                diagnostic_certificate_path='diagnostic_audit.json',diagnostic_certificate_sha256=digest(HERE/'diagnostic_audit.json'))
            binding.update(source_equivalence_approval_path=profile['source_equivalence_approval_path'],
                source_equivalence_approval_sha256=profile['source_equivalence_approval_sha256'])
            inputs={name:digest(HERE/name) for name in ['diagnostic_summary.json','diagnostic_audit.json','source_equivalence_approval.json']}
            inputs.update({'lineage_source/'+name:digest(HERE/'lineage_source'/name) for name in worker.SOURCE_FILES})
    else:
        certificate=read('validation_audit.json')
        if (certificate['status']!='pass' or certificate['all_independent_checks_pass'] is not True
                or certificate['all_numerical_checks_pass'] is not True
                or certificate.get('all_phase1_checks_pass') is not True):raise ValueError('Independent complete validation pass required.')
        source=HERE/'validation_result/output/validation_summary.json';saved=json.loads(source.read_text(encoding='utf-8'))
        rehearsal_source=(source.parent/saved['full_rehearsal_file']).resolve()
        if not rehearsal_source.is_relative_to(source.parent.resolve()) or digest(rehearsal_source)!=certificate['full_rehearsal_sha256']:
            raise ValueError('Certificate must bind exact on-Locust full rehearsal.')
        copy_same(rehearsal_source,HERE/'resource_fixture_result.json');rehearsal=read('resource_fixture_result.json')
        fantasies=certificate['chosen_fantasies'];libraries=rehearsal['library_count']
        if libraries!=32 or libraries!=certificate['library_count'] or rehearsal['fantasies']!=fantasies or fantasies!=2048:
            raise ValueError('Use fixed validated fine fidelity and cohort without fallback.')
        copy_same(source,HERE/'validation_summary.json')
        binding={'chosen_fantasies':fantasies,'selected_fantasies':fantasies,
            'validation_summary_path':'validation_summary.json','validation_summary_sha256':digest(HERE/'validation_summary.json'),
            'validation_certificate_path':'validation_audit.json','validation_certificate_sha256':digest(HERE/'validation_audit.json'),
            'full_rehearsal_path':'resource_fixture_result.json','full_rehearsal_sha256':digest(HERE/'resource_fixture_result.json')}
        inputs={name:digest(HERE/name) for name in ['validation_summary.json','validation_audit.json','resource_fixture_result.json']}
    config={'schema_version':worker.SCHEMA,'phase':phase,'inputs_sha256':inputs,
        'implementation_sha256':worker.source_pins(),'pool_size':702,'starts':1,'library_count':libraries,
        'expected_episodes':4*libraries,'settings':worker.SETTINGS,'stage_binding':binding}
    worker.validate_config(config,phase)
    path.write_text(json.dumps(config,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'phase':phase,'config_sha256':digest(path),'library_count':libraries,
        'expected_episodes':4*libraries,'fine_fantasies':binding.get('chosen_fantasies')}))

if __name__=='__main__':main()
