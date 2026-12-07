"""Bind unchanged scientific code and separately reviewed continuation provenance."""
from pathlib import Path
from hashlib import sha256
import json
import shutil
import sys
import continuation_driver as driver
import worker

HERE=Path(__file__).resolve().parent
def digest(p):return sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def same(source,target):
    if target.exists() and target.read_bytes()!=source.read_bytes():raise ValueError('Preserve different existing bound evidence: '+target.name)
    if not target.exists():shutil.copyfile(source,target)

def main():
    phase=sys.argv[1] if len(sys.argv)==2 else ''
    if phase not in {'development','science'}:raise SystemExit('make_continuation_configs.py development|science')
    target=HERE/(phase+'_config.json')
    if target.exists():raise ValueError('Preserve existing phase configuration.')
    sources={'scientific_spec':HERE/'SCIENTIFIC_SPEC.json','continuation_spec':HERE/'CONTINUATION_SPEC.json',
        'operational_amendment':HERE/'OPERATIONAL_AMENDMENT.md','continuation_admission':HERE/'continuation_admission.json',
        'original_preflight_config':HERE/'frozen_preflight/preflight_config.json',
        'original_preflight_summary':HERE/'preflight_result/output/preflight_summary.json',
        'original_preflight_manifest':HERE/'preflight_result/output/artifact_manifest.json',
        'original_preflight_audit':HERE/'preflight_audit.json',
        'original_prior_gate':HERE/'preflight_result/output/prior_identifiability.json',
        'original_resource_proof':HERE/'preflight_result/output/resource/resource_fixture_result.json'}
    n=64
    if phase=='science':
        audit=read(HERE/'development_audit.json')
        if audit.get('status')!='pass' or audit.get('scientific_admission_pass') is not True:
            raise ValueError('Independent complete development admission required.')
        n=audit['chosen_library_count']
        if n not in (128,256):raise ValueError('No unregistered science cohort.')
        sources.update(development_summary=HERE/'development_result/output/development_summary.json',
            development_power_plan=HERE/'development_result/output/development_power_plan.json',
            development_certificate=HERE/'development_audit.json')
    inputs={};binding={}
    for key,source in sources.items():
        if key.startswith('original_') or key in {'development_summary','development_power_plan'}:
            path=HERE/(key+'.json');same(source,path)
        else:path=source
        inputs[path.name]=digest(path);binding[key+'_path']=path.name;binding[key+'_sha256']=inputs[path.name]
    config={'schema_version':driver.SCHEMA,'phase':phase,'implementation_sha256':driver.original_sources(),
        'settings':worker.SETTINGS,'operational_sha256':driver.operational_pins(),'inputs_sha256':inputs,
        'pool_size':351,'starts':1,'library_count':n,'expected_episodes':4*n,'stage_binding':binding}
    driver.validate_config(config);driver.require_prerequisites(config)
    target.write_text(json.dumps(config,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'phase':phase,'config_sha256':digest(target),'library_count':n,'expected_episodes':4*n,
        'original_scientific_code_unchanged':True,'phase_input_bytes':sum((HERE/name).stat().st_size for name in inputs)}))

if __name__=='__main__':main()
