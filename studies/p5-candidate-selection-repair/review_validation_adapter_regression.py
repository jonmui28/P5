"""Mathematical toy witness schema regression; no scientific library draws."""
from pathlib import Path
import hashlib
import importlib.util
import json
import tempfile
import numpy as np
import joint_gp
import rollout
import controller

ROOT=Path(__file__).resolve().parent

def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def main():
    frozen=ROOT/'frozen_validation/trajectory_verifier.py';supplement=ROOT/'supplemental_validation_verifier.py'
    old=module('frozen_original_validation_audit',frozen);new=module('supplemental_validation_audit',supplement)
    before=b"row.get('id',row.get('block_id'))";after=b"row.get('id',row.get('block_id',row.get('block')))"
    assert frozen.read_bytes().count(before)==1 and frozen.read_bytes().replace(before,after,1)==supplement.read_bytes()
    config=json.loads((ROOT/'frozen_validation/validation_config.json').read_text());pins=config['implementation_sha256']
    for name,h in pins.items():assert digest(ROOT/name)==h
    priors,_=joint_gp.build_priors(joint_gp.ternary_grid()[::30]);prior=priors['near'];m=len(prior.y_mean)//2
    ids=[0,m,5,m+5,m-1,2*m-1];y=np.sin(np.asarray(ids)*.4)+prior.y_mean[ids];s=np.cos(np.asarray(ids)*.7)
    matrices={'y_mean':prior.y_mean,'ky':prior.ky,'ks':prior.ks,'kys':prior.kys};checks=[]
    for paired in (False,True):
        source=rollout.GaussianModel(prior,paired).condition(ids,y,s if paired else None)
        context=new.independent_context(matrices,ids,y,s if paired else None,paired)
        seed=902612079999;model='near' if paired else 'composition'
        chosen,metadata,witnesses,tables=controller.plan(source,prior.region_ids,2048,seed,model,workers=1)
        with tempfile.TemporaryDirectory(prefix='p5-e65-adapter-regression-') as directory:
            folder=Path(directory);path=folder/'tables.npz';np.savez_compressed(path,**tables)
            metadata['numerical_tables']={'path':path.name,'sha256':digest(path)};base=[]
            for label,data in witnesses.items():
                path=folder/(label+'.npz');np.savez_compressed(path,**data);base.append({'block':label,'path':path.name,'sha256':digest(path)})
            try:old.audit_planning_metadata(folder,metadata,chosen,base,context,prior,2048,seed,model)
            except ValueError as exc:assert str(exc)=='Predetermined repaired-policy witness blocks'
            else:raise AssertionError('Original omitted producer key unexpectedly accepted.')
            accepted=[]
            for key in ('id','block_id','block'):
                rows=[{key:row['block'],'path':row['path'],'sha256':row['sha256']} for row in base]
                result=new.audit_planning_metadata(folder,metadata,chosen,rows,context,prior,2048,seed,model)
                assert result['chosen']==chosen and result['all_candidate_selection_tables_verified'] is True and len(result['retained_witnesses'])==3
                accepted.append(key)
            negative={
                'missing':base[:2],
                'duplicate':[base[0],base[1],dict(base[2],block=base[1]['block'])],
                'unknown':[base[0],base[1],dict(base[2],block='not-registered')]}
            rejected=[]
            for label,rows in negative.items():
                try:new.audit_planning_metadata(folder,metadata,chosen,rows,context,prior,2048,seed,model)
                except ValueError as exc:assert str(exc)=='Predetermined repaired-policy witness blocks'
                else:raise AssertionError('Invalid witness set accepted: '+label)
                rejected.append(label)
            checks.append({'model':model,'original_fails_on_actual_producer_key':True,'accepted_key_spellings':accepted,
                'missing_duplicate_unknown_sets_rejected':rejected,'all_policy_tables_and_three_raw_pair_witnesses_checked':True})
    for name,h in pins.items():assert digest(ROOT/name)==h
    receipt={'schema_version':'p5_e65_validation_auditor_schema_regression_v1','status':'pass','checks':checks,
        'original_frozen_verifier_sha256':digest(frozen),'supplemental_verifier_sha256':digest(supplement),
        'all_other_verifier_bytes_identical':True,'script_sha256':digest(__file__),
        'runtime8_sha256_unchanged':pins,'new_scientific_library_draws':0,'new_hyperparameter_fits':0,
        'scope':'Two mathematical toy acquired-data contexts, conditional algorithmic fantasies and fixed schema spellings; identical selection/math/tolerances, missing/duplicate/unknown witnesses remain rejected.'}
    (ROOT/'validation_auditor_schema_regression.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt,indent=2))

if __name__=='__main__':main()
