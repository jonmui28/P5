"""Export already-verified fixed policy metadata; no numerical/statistical change."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
from unittest.mock import patch
import worker
import controller

ROOT=Path(__file__).resolve().parent
PRIOR_CERT='cd8744ade7d5f2834f909b7dec9ff366d4cab36cf3e5027046508bdfcfb30bde'

def digest(path):return sha256(Path(path).read_bytes()).hexdigest()
def canonical(value):return sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def verify_policy_packets(policy,packets,expected_names):
    if set(packets)!=set(expected_names):raise ValueError('Missing or extra policy provenance packet.')
    for name,value in packets.items():
        if value!=policy:raise ValueError('Policy metadata differs: '+name)
    return True

class StoppedBeforeScientificFields(Exception):pass

def worker_prerequisite_witness(config_path,expect_accept):
    entered=[]
    def stop(libraries,fantasies,output,**kwargs):
        assert libraries==32 and fantasies==2048 and kwargs=={'purpose':'scientific','library_seed_base':202612075000,'master_seed':2026120701}
        entered.append(True);raise StoppedBeforeScientificFields()
    with tempfile.TemporaryDirectory(prefix='p5-e65-prerequisite-',dir=ROOT) as directory:
        output=Path(directory)/'never-created-output'
        with patch.object(sys,'argv',['worker.py','--config',str(config_path),'--output',str(output)]), \
             patch.object(worker,'run_study',side_effect=stop), \
             patch.object(worker.gen,'generate_library',side_effect=AssertionError('Scientific fields forbidden in integration witness')), \
             patch.object(socket,'create_connection',side_effect=AssertionError('Network forbidden in integration witness')):
            try:worker.main()
            except StoppedBeforeScientificFields:
                if not expect_accept:raise AssertionError('Old incomplete certificate unexpectedly passed.')
            except ValueError as exc:
                if expect_accept or str(exc)!='Independent validation certificate did not approve this algorithm/fidelity.':raise
            else:raise AssertionError('Worker did not stop at the registered prerequisite boundary.')
        assert bool(entered) is expect_accept and not output.exists()
    return {'status':'pass','accepted_prerequisites':expect_accept,'stopped_before_real_run_study':True,'field_generation_forbidden':True,'network_forbidden':True,'output_created':False}

def main():
    config_path=ROOT/'science_config.json';old_config=json.loads(config_path.read_text());assert digest(config_path)=='c43775f007371380b39aa6ccc1a7854cb0b1356a36d5bc3502976f22d396e4ec'
    certificate_path=ROOT/'validation_audit.json';certificate=json.loads(certificate_path.read_text());assert digest(certificate_path)==PRIOR_CERT and 'production_policy' not in certificate
    pins=worker.source_pins();assert pins==old_config['implementation_sha256']
    negative=worker_prerequisite_witness(config_path,False)
    output=ROOT/'validation_result/output';frozen_config=ROOT/'frozen_validation/validation_config.json';frozen=json.loads(frozen_config.read_text());manifest_path=output/'artifact_manifest.json';manifest=json.loads(manifest_path.read_text())
    assert digest(manifest_path)==certificate['validation_manifest_sha256'] and digest(frozen_config)==certificate['validation_config_sha256']
    summary=json.loads((output/'validation_summary.json').read_text());assert digest(output/'validation_summary.json')==certificate['validation_summary_sha256']
    policy=frozen['settings']['production_policy'];assert policy==controller.PRODUCTION_POLICY
    packets={'frozen_config.settings':policy};hashes={'frozen_config.settings':digest(frozen_config)}
    def saved(label,relative):
        path=output/relative;value=json.loads(path.read_text());assert digest(path)==manifest['artifacts'][relative]['sha256']
        packets[label]=value['production_policy'];hashes[label]=digest(path)
    saved('validation_summary','validation_summary.json');saved('cohort_seal','cohort_seal_before_development.json');saved('numerical_pass_seal','numerical_pass_before_rehearsal.json')
    states=summary['development']+summary['heldout'];assert len(states)==10
    for row in states:
        directory=Path(row['path']).parent.as_posix()
        saved(directory+'/state_commitment',directory+'/state_commitment.json');saved(directory+'/state_result',row['path'])
    expected=set(packets);assert len(expected)==24;verify_policy_packets(policy,packets,expected)
    negative_cases=[]
    for name in sorted(expected):
        changed=deepcopy(packets);changed[name]['fine_fantasies']=1024
        try:verify_policy_packets(policy,changed,expected)
        except ValueError:negative_cases.append(name)
        else:raise AssertionError('Mismatched frozen policy accepted.')
    for mutation in ('missing','extra'):
        changed=deepcopy(packets)
        if mutation=='missing':changed.pop(next(iter(changed)))
        else:changed['unregistered']=deepcopy(policy)
        try:verify_policy_packets(policy,changed,expected)
        except ValueError:negative_cases.append(mutation)
        else:raise AssertionError('Wrong packet set accepted.')
    prior=ROOT/'validation_audit_before_policy_export.json';assert not prior.exists();shutil.copyfile(certificate_path,prior)
    receipt={'schema_version':'p5_e65_verified_policy_metadata_export_v1','status':'pass','prior_certificate_sha256':PRIOR_CERT,
        'fixed_policy':policy,'fixed_policy_canonical_sha256':canonical(policy),'source_controller_sha256':digest(ROOT/'controller.py'),
        'frozen_config_sha256':digest(frozen_config),'saved_packet_sha256':hashes,'all24_policy_metadata_objects_exactly_equal':True,
        'negative_packet_mutations_rejected':negative_cases,'negative_old_worker_prerequisite':negative,
        'script_sha256':digest(__file__),'runtime8_sha256':pins,'runtime_outputs_or_statistical_fields_changed':False,
        'scope':'Export declared frozen policy for the existing science CLI prerequisite; no model, numerical result, uncertainty bound, endpoint, stream or statistical decision changed.'}
    receipt_path=ROOT/'validation_policy_export_audit.json';receipt_path.write_text(json.dumps(receipt,indent=2)+'\n')
    certificate['production_policy']=deepcopy(policy)
    certificate['production_policy_export']={'receipt_file':receipt_path.name,'receipt_sha256':digest(receipt_path),'prior_certificate_file':prior.name,'prior_certificate_sha256':PRIOR_CERT,
        'fixed_policy_canonical_sha256':canonical(policy),'reason':'Frozen auditor omitted declared policy metadata required by unchanged science CLI; verified across frozen source/config and24 saved provenance objects.'}
    certificate_path.write_text(json.dumps(certificate,indent=2)+'\n')
    restored=deepcopy(certificate);restored.pop('production_policy');restored.pop('production_policy_export');assert restored==json.loads(prior.read_text())
    draft=ROOT/'preparation_attempts/science-config-schema-draft';draft.mkdir(parents=True,exist_ok=True);assert not (draft/'science_config.json').exists();config_path.rename(draft/'science_config.json')
    draft_receipt={'status':'preserved_before_formal_science_review','old_science_config_sha256':digest(draft/'science_config.json'),'prior_certificate_sha256':PRIOR_CERT,'reason':'Cross-stage certificate metadata omitted frozen production_policy required by unchanged worker.main.','scientific_jobs_submitted':0,'source8_unchanged':True}
    (draft/'receipt.json').write_text(json.dumps(draft_receipt,indent=2)+'\n')
    regenerate=subprocess.run([sys.executable,str(ROOT/'make_configs.py'),'science'],cwd=ROOT,capture_output=True,text=True,check=True)
    positive=worker_prerequisite_witness(config_path,True)
    assert worker.source_pins()==pins
    delta={'schema_version':'p5_e65_validation_policy_export_delta_v1','status':'pass','prior_certificate_sha256':PRIOR_CERT,'final_certificate_sha256':digest(certificate_path),
        'export_receipt_sha256':digest(receipt_path),'script_sha256':digest(__file__),'original_science_config_sha256':draft_receipt['old_science_config_sha256'],
        'final_science_config_sha256':digest(config_path),'positive_exact_worker_prerequisite':positive,'negative_old_worker_prerequisite':negative,
        'runtime8_sha256_unchanged':pins,'new_fields':0,'new_GP_fits':0,'remote_jobs':0,'regeneration_stdout':regenerate.stdout.strip()}
    (ROOT/'validation_policy_export_delta.json').write_text(json.dumps(delta,indent=2)+'\n');print(json.dumps(delta,indent=2))

if __name__=='__main__':main()
