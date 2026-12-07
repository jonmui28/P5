"""Independent saved-packet algebra and preflight stage decoder for E66.
No source-library RNG replay or GP hyperparameter fitting. Prior-gate functions
are not executed on the registered design before review approval.
"""
from hashlib import sha256
import json
from pathlib import Path
import numpy as np
from scipy.special import ndtr
from scipy.stats import norm

TOLERANCE={'rtol':1e-7,'atol':1e-8}
ARMS=('property_only_ei','shared_pattern_ei','independent_source_null_ei','known_pattern_oracle_ei')
MODES=('property_only','shared_pattern','independent_source_null','known_pattern_oracle')

def require(value,message):
    if not value:raise ValueError(message)

def digest(path):
    h=sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(1024**2),b''):h.update(block)
    return h.hexdigest()

def array_digest(value):
    value=np.ascontiguousarray(value)
    prefix=json.dumps({'shape':list(value.shape),'dtype':str(value.dtype)},sort_keys=True).encode()
    return sha256(prefix+value.tobytes()).hexdigest()

def close(actual,expected,label):
    require(np.shape(actual)==np.shape(expected) and np.isfinite(actual).all() and np.isfinite(expected).all(),label+' finite shape')
    require(np.allclose(actual,expected,**TOLERANCE),label+' independent algebra')

def normalize(scores):
    scores=np.asarray(scores,float);require(scores.shape==(2,) and np.isfinite(scores).all(),'Finite two-state log scores')
    shift=float(scores.max());normalizer=shift+np.log(np.exp(scores-shift).sum())
    logweights=scores-normalizer;weights=np.exp(logweights);weights/=weights.sum()
    return weights,logweights

def gaussian_component(covariance,ids,y):
    covariance=np.asarray(covariance,float);ids=np.asarray(ids,int);y=np.asarray(y,float)
    require(covariance.ndim==2 and covariance.shape[0]==covariance.shape[1] and ids.ndim==1 and
        len(ids)==len(y) and len(set(ids.tolist()))==len(ids) and np.all((ids>=0)&(ids<len(covariance))),'Legal acquired-only Gaussian inputs')
    observed=covariance[np.ix_(ids,ids)];sign,logdet=np.linalg.slogdet(observed)
    require(sign==1 and np.isfinite(logdet),'Positive acquired covariance determinant')
    solved=np.linalg.solve(observed,y);cross=covariance[:,ids]
    mean=cross@solved;variance=np.diag(covariance)-np.einsum('ij,ji->i',cross,np.linalg.solve(observed,cross.T))
    require(np.isfinite(mean).all() and np.isfinite(variance).all() and variance.min()>=-1e-8,'Valid independent conditional GP')
    mean[ids]=y;variance=np.maximum(variance,0.);variance[ids]=0.
    loglike=float(-.5*(len(ids)*np.log(2*np.pi)+logdet+y@solved))
    return mean,variance,loglike

def expected_improvement(mean,variance,incumbent):
    mean=np.asarray(mean,float);variance=np.asarray(variance,float)
    require(mean.shape==variance.shape and np.isfinite(mean).all() and np.isfinite(variance).all() and np.all(variance>=0) and np.isfinite(incumbent),'Finite EI inputs')
    scale=np.sqrt(variance);difference=mean-float(incumbent);z=np.divide(difference,scale,out=np.zeros_like(difference),where=scale>0)
    return np.maximum(np.where(scale>0,difference*norm.cdf(z)+scale*norm.pdf(z),np.maximum(difference,0.)),0.)

def independent_posterior(covariance,ids,y,s=None,*,mode,oracle_index=None):
    covariance=np.asarray(covariance,float);require(covariance.ndim==3 and covariance.shape[0]==2,'Exactly two registered covariance components')
    require(mode in MODES,'Declared information mode')
    if mode!='known_pattern_oracle':require(oracle_index is None,'No true-pattern label in operational arms')
    if mode in ('shared_pattern','independent_source_null'):require(s is not None,'Paid source observations required')
    if s is not None:require(np.shape(s)==np.shape(y),'Exactly co-located source receipts')
    components=[gaussian_component(k,ids,y) for k in covariance]
    mean=np.stack([q[0] for q in components]);variance=np.stack([q[1] for q in components]);ly=np.array([q[2] for q in components])
    ls=np.zeros(2) if s is None else np.array([gaussian_component(k,ids,s)[2] for k in covariance])
    if mode=='known_pattern_oracle':
        require(oracle_index in (0,1),'Explicit known-pattern reference')
        weights=np.eye(2)[oracle_index];logweights=[0. if i==oracle_index else None for i in range(2)]
    else:
        weights,logweights=normalize(np.log(.5)+ly+(ls if mode=='shared_pattern' else 0.))
        logweights=logweights.tolist()
    source_weights=weights.copy() if mode=='shared_pattern' else normalize(np.log(.5)+ls)[0]
    ce=expected_improvement(mean,variance,float(np.max(y)));mixture_ei=weights@ce
    aggregate_mean=weights@mean;aggregate_variance=np.maximum(weights@(variance+mean**2)-aggregate_mean**2,0.)
    joint_scores=np.log(.25)+ly[:,None]+ls[None,:];shift=joint_scores.max();joint=np.exp(joint_scores-shift);joint/=joint.sum()
    return {'component_mean':mean,'component_variance':variance,'component_ei':ce,'weights':weights,'log_weights':logweights,
        'source_weights':source_weights,'log_y_likelihood':ly,'log_s_likelihood':ls,'ei':mixture_ei,'mean':aggregate_mean,
        'variance':aggregate_variance,'independent_four_state_weights':joint}

def prior_affinity(c0,c1):
    c0=np.asarray(c0,float);c1=np.asarray(c1,float)
    require(c0.shape==c1.shape and c0.ndim==2 and c0.shape[0]==c0.shape[1],'Matched prior-only Gaussian dimensions')
    values=[np.linalg.slogdet(m) for m in (c0,c1,(c0+c1)/2)]
    require(all(sign==1 and np.isfinite(logdet) for sign,logdet in values),'Positive prior-only covariance determinants')
    logB=.25*(values[0][1]+values[1][1])-.5*values[2][1]
    require(logB<=1e-10,'Gaussian affinity cannot exceed one')
    B=float(np.exp(min(0.,logB)));return {'log_affinity':float(min(0.,logB)),'affinity':B,
        'paired_affinity':B*B,'affinity_reduction':B-B*B,
        'property_Bayes_error_lower':B*B/(2*(1+np.sqrt(max(0.,1-B*B)))),
        'property_Bayes_error_upper':B/2}

def classify_gate(B):
    require(np.isfinite(B) and 0<=B<=1,'Valid Gaussian affinity')
    passed=bool(B>=.60 and B-B*B>=.05)
    return {'passed':passed,'ambiguity_pass':bool(B>=.60),'discriminability_pass':bool(B-B*B>=.05),
        'interpretation':'admitted_engineering_prerequisite' if passed else
            ('certified_initial_near_identification' if B/2<=.05 else 'prerequisite_not_certified'),
        'not_a_mutual_information_or_BO_effect_bound':True}

def independent_size_plan(deltas):
    deltas=np.asarray(deltas,float);require(deltas.shape==(64,) and np.isfinite(deltas).all(),'Exactly64 independent development-library differences')
    indices=np.random.Generator(np.random.PCG64(2026120714)).integers(0,64,size=(20000,64),dtype=np.int64)
    deviations=np.std(deltas[indices],axis=1,ddof=1);upper=float(np.quantile(deviations,.95,method='linear'))
    sigma=1.25*max(.10,upper);required=int(np.ceil(((1.959963984540054+.8416212335729143)*sigma/.05)**2))
    return {'bootstrap_indices_sha256':array_digest(indices),'bootstrap_sd_95th':upper,'sigma_plan':sigma,'required_libraries':required,
        'selected_library_count':128 if required<=128 else (256 if required<=256 else None),
        'scope':'Approximate normal planning under fixed true-effect alternative -0.10 versus worthwhile threshold -0.05; no guaranteed power or mean-based selection.'}

def load_json(path):
    def pairs(items):
        result={}
        for key,value in items:
            require(key not in result,'Duplicate JSON key');result[key]=value
        return result
    def constant(value):raise ValueError('Nonfinite JSON constant '+value)
    return json.loads(Path(path).read_text(encoding='utf-8-sig'),object_pairs_hook=pairs,parse_constant=constant)

def checked_path(root,name):
    root=Path(root).resolve();path=(root/name).resolve()
    require(path.is_relative_to(root),'Artifact path leaves reviewed output')
    return path

def registered_geometry():
    return np.array([[i/25,j/25,(25-i-j)/25] for i in range(26) for j in range(26-i)],float)

def registered_initial(composition):
    chosen=[int(np.random.Generator(np.random.PCG64(2026120502)).permutation(len(composition))[0])]
    distances=np.sqrt(np.sum((composition[:,None]-composition[None,:])**2,axis=2))
    while len(chosen)<6:
        available=np.setdiff1d(np.arange(len(composition)),chosen)
        chosen.append(int(available[np.argmax(distances[np.ix_(available,chosen)].min(axis=1))]))
    return chosen

def audit_priors(path):
    with np.load(path,allow_pickle=False) as archive:
        require(set(archive.files)=={'composition','covariance','factors'},'Known-prior archive schema')
        x=archive['composition'];k=archive['covariance'];factors=archive['factors']
    expected_x=registered_geometry();require(np.array_equal(x,expected_x) and x.dtype==np.float64,'Full registered public351 geometry')
    require(k.shape==factors.shape==(2,351,351) and k.dtype==factors.dtype==np.float64,'Two float64 covariance/factor arrays')
    separation=np.sqrt(np.sum((x[:,None]-x[None,:])**2,axis=2))
    for index,length in enumerate((.12,.45)):
        r=np.sqrt(5.)*separation/length;expected=(1+r+r*r/3)*np.exp(-r)+1e-10*np.eye(len(x))
        close(k[index],expected,'Registered Matern component')
        require(np.array_equal(factors[index],np.tril(factors[index])) and np.all(np.diag(factors[index])>0),'Declared positive lower sampling factor')
        close(factors[index]@factors[index].T,k[index],'Saved factor reconstructs covariance')
    fingerprint=sha256((array_digest(x)+'|'+array_digest(k)).encode()).hexdigest()
    return {'composition':x,'covariance':k,'factors':factors,'fingerprint':fingerprint,'initial':registered_initial(x)}

def audit_field(path,priors):
    n=len(priors['composition'])
    with np.load(path,allow_pickle=False) as archive:
        require(set(archive.files)=={'theta_y','theta_s_independent','xi_y','xi_s','y','s_shared','s_independent'},'Sealed field/innovation schema')
        fields={key:archive[key] for key in archive.files}
    for key in ('theta_y','theta_s_independent'):
        require(fields[key].shape==() and fields[key].dtype==np.int64 and int(fields[key]) in (0,1),'Evaluator-only discrete pattern')
    for key in ('xi_y','xi_s','y','s_shared','s_independent'):
        require(fields[key].shape==(n,) and fields[key].dtype==np.float64 and np.isfinite(fields[key]).all(),'Finite sealed float64 field')
    iy=int(fields['theta_y']);is_=int(fields['theta_s_independent']);L=priors['factors']
    close(fields['y'],L[iy]@fields['xi_y'],'Saved property L@innovation')
    close(fields['s_shared'],L[iy]@fields['xi_s'],'Saved shared-pattern source L@innovation')
    close(fields['s_independent'],L[is_]@fields['xi_s'],'Saved independent-pattern source L@sameinnovation')
    return fields

def independent_state_hash(priors,ids,y,s,mode,oracle):
    row={'prior':priors['fingerprint'],'mode':mode,'indices':list(map(int,ids)),'y_sha256':array_digest(np.asarray(y,float))}
    if mode in ('shared_pattern','independent_source_null'):row['s_sha256']=array_digest(np.asarray(s,float))
    if mode=='known_pattern_oracle':row['oracle_pattern_index']=int(oracle)
    return sha256(json.dumps(row,sort_keys=True).encode()).hexdigest()

def vector_digest(vectors):
    keys=('component_mean','component_variance','component_ei','weights','ei','eligible')
    return sha256('|'.join(key+':'+array_digest(vectors[key]) for key in keys).encode()).hexdigest()

def compare_logweights(actual,expected,mode):
    require(isinstance(actual,list) and len(actual)==2,'Declared two normalized log weights')
    for a,b in zip(actual,expected):
        if b is None:require(a is None and mode=='known_pattern_oracle','Inactive oracle logweight explicitnull')
        else:require(a is not None and np.isfinite(a) and np.isclose(a,b,**TOLERANCE),'Independent normalized logweight')

def audit_episode(root,record,priors,fields,*,resolve_snapshot=None):
    root=Path(root);n=len(priors['composition']);arm=record['arm'];require(arm in ARMS,'Registered operational/oracle arm')
    mode=MODES[ARMS.index(arm)];channel={'shared_pattern':'shared','independent_source_null':'independent'}.get(mode)
    oracle=int(fields['theta_y']) if mode=='known_pattern_oracle' else None
    history_path=checked_path(root,record['history_file']);history=load_json(history_path)
    require(digest(history_path)==record['history_sha256'] and history['arm']==arm and history['mode']==mode and history['initial']==priors['initial'],'History/arm/start binding')
    decision_path=checked_path(root,record['decision_file']);require(digest(decision_path)==record['decision_sha256'],'Prequery decision-file SHA')
    lines=decision_path.read_text().splitlines();require(len(lines)==len(history['decisions'])==14 and len(history['events'])==20,'Full20 receipts and14 committed adaptive decisions')
    logical_snapshot=checked_path(root,record['snapshot_file'])
    snapshot=logical_snapshot if resolve_snapshot is None else resolve_snapshot(root,record)
    require(digest(snapshot)==record['snapshot_sha256'],'Committed full-precision forecast archive')
    with np.load(snapshot,allow_pickle=False) as archive:vectors={key:archive[key] for key in archive.files}
    keys=('component_mean','component_variance','component_ei','weights','ei','eligible');require(set(vectors)==set(keys),'Forecast vector schema')
    for key in keys:
        shape=(14,2,n) if key.startswith('component_') else ((14,2) if key=='weights' else (14,n))
        require(vectors[key].shape==shape and vectors[key].dtype==(np.dtype(bool) if key=='eligible' else np.dtype(float)),'Forecast shape/dtype '+key)
        require(np.isfinite(vectors[key]).all(),'Finite forecast array '+key)
    field_path=checked_path(root,record['source_field_file']);require(digest(field_path)==record['sourcefieldhash'],'Same sealed source across arms')
    ids=[];ys=[];ss=[];errors={key:0. for key in keys if key!='eligible'};decisions=[]
    for step,event in enumerate(history['events']):
        candidate=event['candidate'];require(isinstance(candidate,int) and 0<=candidate<n and candidate not in ids,'Unique legal counted synthesis')
        require(event['experiment_index']==step+1 and event['characterization_observed'] is (channel is not None) and event['source_channel']==channel,'Actual experiment/channel order')
        if step<6:
            require(candidate==priors['initial'][step] and event['phase']=='initialization' and event['state_before_sha256'] is None and event['decision_sha256'] is None,'Fixed six counted initial observations')
        else:
            position=step-6;line=lines[position];payload=json.loads(line);decision=history['decisions'][position];decision_sha=sha256(line.encode()).hexdigest()
            require(decision==payload|{'decision_sha256':decision_sha} and event['decision_sha256']==decision_sha,'Literal prequery/history/receipt commitment')
            row={key:vectors[key][position] for key in keys};before=independent_state_hash(priors,ids,ys,ss,mode,oracle)
            require(payload['step']==position and payload['next_experiment_index']==step+1 and payload['candidate']==candidate and payload['mode']==mode and
                payload['state_before_sha256']==event['state_before_sha256']==before and payload['vectors_sha256']==vector_digest(row),'Prequery state/vector/candidate binding')
            require(payload['candidate_structure_available_before_choice'] is False and payload['true_pattern_available_to_policy'] is (oracle is not None) and
                payload['criterion']=='exact_posterior_weighted_component_EI' and payload['incumbent']==max(ys),'Permitted information and exact EI criterion')
            expected=independent_posterior(priors['covariance'],ids,ys,ss if channel else None,mode=mode,oracle_index=oracle)
            eligible=np.ones(n,bool);eligible[ids]=False;ei=expected['ei'].copy();ei[~eligible]=0.
            require(np.array_equal(row['eligible'],eligible) and np.all(row['ei'][~eligible]==0),'Common unassayed eligible set')
            available=np.flatnonzero(eligible);require(candidate==int(available[np.argmax(row['ei'][available])]) and
                payload['selected_ei']==float(row['ei'][candidate]),'Exact saved-vector EI argmax and low-ID ties')
            for key in keys[:-1]:
                target=ei if key=='ei' else expected[key];close(row[key],target,'Independent actual posterior '+key)
                errors[key]=max(errors[key],float(np.max(np.abs(row[key]-target))))
            for key,expectedkey in [('property_pattern_weights','weights'),('source_pattern_weights','source_weights'),('log_y_likelihood','log_y_likelihood'),('log_s_likelihood','log_s_likelihood')]:
                close(np.asarray(payload[key]),expected[expectedkey],'Acquired-only metadata '+key)
            compare_logweights(payload['normalized_log_property_pattern_weights'],expected['log_weights'],mode)
            weights=row['weights'];positive=weights>0;entropy=float(-np.sum(weights[positive]*np.log(weights[positive])))
            require(np.isclose(payload['property_pattern_entropy'],entropy,**TOLERANCE) and
                payload['exact_argmax_tie_count']==int(np.sum(row['ei'][available]==row['ei'][candidate])),'Parameter entropy and exact tie diagnostics')
            near=int(np.sum(np.abs(row['ei'][available]-row['ei'][candidate])<=1e-12*max(1.,abs(float(row['ei'][candidate])))))
            require(payload['near_argmax_count_relative_1e_12']==near,'Saved numerical near-tie diagnostic')
            require(event['phase']=='mixture_ei_adaptive_experiment','Actual adaptive policy phase')
            decisions.append(payload)
        receipt=event['observation_receipt'];require(receipt['candidate']==candidate and receipt['source_channel']==channel and
            receipt['source_fields_sha256']==record['sourcefieldhash'],'Actual selected material source receipt')
        value=float(fields['y'][candidate]);require(event['observed_y']==value and receipt['y_value_sha256']==array_digest(np.array([value])),'Paid property from selected source row')
        ids.append(candidate);ys.append(value)
        if channel:
            sval=float(fields['s_shared' if channel=='shared' else 's_independent'][candidate])
            require(event['observed_s']==sval and receipt['s_value_sha256']==array_digest(np.array([sval])),'Post-selection paired source receipt');ss.append(sval)
        else:require('observed_s' not in event and 's_value_sha256' not in receipt,'No source or source truth in Y-only/oracle arm')
        require(event['state_after_sha256']==independent_state_hash(priors,ids,ys,ss,mode,oracle) and event['confirmed_best_observed']==max(ys),'Receipt-updated state and confirmed best')
    final=independent_posterior(priors['covariance'],ids,ys,ss if channel else None,mode=mode,oracle_index=oracle)
    require(history['experiments_used']==record['experiments_used']==20 and history['property_measured']==sorted(ids) and
        history['characterization_measured']==(sorted(ids) if channel else []) and history['source_channel']==channel and
        history['true_pattern_available_to_policy'] is (oracle is not None) and history['stop_reason']=='exactly20_synthesis_property_experiments_completed','Registered completed protocol')
    require(history['confirmed_best_observed']==record['terminal_best_observed']==max(ys) and history['confirmed_recommendation']==min(ids,key=lambda i:(-float(fields['y'][i]),i)),
        'Confirmed endpoint and paid recommendation')
    close(np.asarray(history['final_property_pattern_weights']),final['weights'],'Final property pattern weights')
    close(np.asarray(history['final_source_pattern_weights']),final['source_weights'],'Final source pattern weights')
    compare_logweights(history['final_normalized_log_property_pattern_weights'],final['log_weights'],mode)
    recommendation=history['final_posterior_recommendation'];require(isinstance(recommendation,int) and 0<=recommendation<n and
        float(final['mean'].max()-final['mean'][recommendation])<=1e-8 and history['final_recommendation_confirmed'] is (recommendation in ids),'Separate posterior recommendation')
    require(history['final_state_sha256']==independent_state_hash(priors,ids,ys,ss,mode,oracle),'Final state fingerprint')
    maximum=float(fields['y'].max());regret=maximum-max(ys);require(record['pool_max_evaluator_only']==maximum and record['terminal_confirmed_simple_regret']==regret,'Evaluator-only pool maximum and terminal confirmed regret')
    curve=load_json(checked_path(root,record['trajectory_file']));require(curve==[{'experiment_count':e['experiment_index'],'confirmed_best_observed':e['confirmed_best_observed'],'confirmed_simple_regret':maximum-e['confirmed_best_observed']} for e in history['events']],
        'Complete20-count confirmed trajectory')
    theta=int(fields['theta_y']);require(record['true_pattern_index_evaluator_only']==theta and record['independent_source_pattern_index_evaluator_only']==int(fields['theta_s_independent']),
        'True pattern labels restricted to evaluator records')
    require(record['final_posterior_recommendation_quality_evaluator_only']==float(fields['y'][recommendation]),'Separate recommendation quality')
    require(np.isclose(record['final_true_pattern_probability_evaluator_only'],final['weights'][theta],**TOLERANCE),'Evaluator pattern recovery')
    return {'library_seed':record['library_seed'],'arm':arm,'maximum_component_EI_posterior_errors':errors,'property_receipts':20,'source_receipts':20 if channel else 0,
        'initial_optimum':bool(max(fields['y'][priors['initial']])==maximum),'terminal_optimum':bool(regret==0.),'true_pattern_evaluator_only':theta,
        'policy_Y_indices':ids,'snapshot_logical_path':record['snapshot_file'],'snapshot_physical_sha256':digest(snapshot)}

def independent_forecast_resolver(root,record):
    root=Path(root).resolve();seed=record['library_seed'];arm=record['arm'];logical=f'episodes/{seed}-{arm}/forecasts.npz'
    require(arm in ARMS and record['snapshot_file']==logical,'Registered same-episode logical forecast path')
    path=checked_path(root,logical);storage=record.get('snapshot_storage','literal_npz')
    if storage=='literal_npz':
        require(path.is_file() and digest(path)==record['snapshot_sha256'],'Literal forecast source')
        require('snapshot_alias_file' not in record and 'snapshot_alias_sha256' not in record,'No alias metadata on literal forecast')
        return path
    require(storage=='exact_null_alias_v1' and arm=='independent_source_null_ei' and not path.exists(),'Only absent exact-null snapshot may be aliased')
    registry=load_json(root/'forecast_aliases.json');require(registry['format']=='exact_null_forecast_aliases_v1','Declared exact-null alias registry')
    matches=[r for r in registry['aliases'] if r['logical_path']==logical];require(len(matches)==1,'Exactly one null logical alias')
    row=matches[0];alias_name=f'episodes/{seed}-independent_source_null_ei/forecast_alias.json'
    require(record['snapshot_alias_file']==row['alias_file']==alias_name and record['snapshot_alias_sha256']==row['alias_sha256'],
        'Same-episode local alias receipt binding')
    alias=checked_path(root,alias_name);require(digest(alias)==row['alias_sha256'],'Local alias receipt SHA')
    local=load_json(alias);require(local=={k:v for k,v in row.items() if k not in ('alias_file','alias_sha256')},'Identical local/global alias records')
    canonical=f'episodes/{seed}-property_only_ei/forecasts.npz';target=checked_path(root,canonical)
    require(row['format']=='exact_null_forecast_alias_v1' and row['library_seed']==seed and row['canonical_path']==canonical and
        row['sha256']==record['snapshot_sha256'] and target.is_file() and target.stat().st_size==row['bytes'] and digest(target)==row['sha256'],
        'Strict same-library property canonical bytes; no chains/cross-arm alias')
    return target

def audit_alias_registry(root,records):
    root=Path(root);registry=load_json(root/'forecast_aliases.json');require(registry['format']=='exact_null_forecast_aliases_v1','Forecast alias registry format')
    aliases=registry['aliases'];names=[r['logical_path'] for r in aliases]
    require(len(names)==len(set(names)),'Unique logical null aliases')
    lookup={(r['library_seed'],r['arm']):r for r in records};seeds=sorted({r['library_seed'] for r in records})
    actual_aliases=[];fallbacks=[]
    for seed in seeds:
        base=lookup[seed,'property_only_ei'];null=lookup[seed,'independent_source_null_ei']
        bpath=independent_forecast_resolver(root,base);npath=independent_forecast_resolver(root,null)
        if null['snapshot_storage']=='exact_null_alias_v1':
            require(digest(bpath)==digest(npath)==base['snapshot_sha256']==null['snapshot_sha256'],'Identical null/property whole-byte snapshot')
            actual_aliases.append(null['snapshot_file'])
        else:fallbacks.append(seed)
        with np.load(bpath,allow_pickle=False) as b,np.load(npath,allow_pickle=False) as n:
            require(set(b.files)==set(n.files) and all(np.array_equal(b[k],n[k]) and b[k].dtype==n[k].dtype for k in b.files),
                'Exact factorized-null forecast array identity')
    require(set(actual_aliases)==set(names) and registry['byte_equal_container_fallback_libraries']==fallbacks,'Complete control-only alias/fallback inventory')
    require(not set(names)&{r['canonical_path'] for r in aliases},'No forecast alias chains')
    return {'aliases':len(aliases),'literal_container_fallback_libraries':fallbacks,'registry_sha256':digest(root/'forecast_aliases.json'),
        'all_history_receipts_and_source_weights_literal':True,'scope':'Only same-library exact-null forecasts share bytes; all four policies ran full20.'}

def audit_study(root,libraries,*,purpose,library_seed_base,master_seed,mathematical_priors=None):
    root=Path(root).resolve()
    require(mathematical_priors is None or (purpose=='mathematical_fixture' and 20<=len(mathematical_priors['composition'])<=40),'Native study cannot override registered priors')
    priors=audit_priors(root/'known_priors.npz') if mathematical_priors is None else mathematical_priors
    seeds=list(range(library_seed_base,library_seed_base+libraries))
    geometry=load_json(root/'geometry_and_initial.json')
    require(geometry['initial']==priors['initial'] and geometry['start_seed']==2026120502 and geometry['prior_fingerprint']==priors['fingerprint'] and
        np.array_equal(np.asarray(geometry['composition']),priors['composition']),'Complete source-bound public geometry/start')
    seal_path=root/'source_fields_seal_before_episodes.json';seal=load_json(seal_path)
    require(seal['purpose']==purpose and seal['master_seed']==master_seed and seal['library_seeds']==seeds and
        seal['all_fields_sealed_before_episodes'] is True and set(seal['sources'])==set(map(str,seeds)),'Exact source cohort sealed before all policies')
    fields={}
    for seed in seeds:
        binding=seal['sources'][str(seed)];require(binding['path']==f'evaluator_only/library-{seed}.npz','Registered private source path')
        path=checked_path(root,binding['path']);require(digest(path)==binding['sha256'],'Immutable field source SHA')
        fields[seed]=audit_field(path,priors)
    records=load_json(root/'records.json');require(len(records)==4*libraries and
        {(r['library_seed'],r['arm']) for r in records}=={(seed,arm) for seed in seeds for arm in ARMS} and
        all(r['case_index']==0 for r in records),'Every independent library and four registered arms retained')
    histories_seal=load_json(root/'all_histories_sealed_before_evaluation.json')
    expected_histories=[{k:r[k] for k in ('library_seed','arm','history_sha256','decision_sha256','snapshot_sha256')} for r in records]
    require(histories_seal['source_seal_sha256']==digest(seal_path) and histories_seal['histories']==expected_histories and
        histories_seal['forecast_alias_registry_sha256']==digest(root/'forecast_aliases.json'),'All histories/source/alias commitments sealed before truth scoring')
    aliases=audit_alias_registry(root,records);episode_audits=[]
    for record in records:
        seed=record['library_seed'];require(record['sourcefieldhash']==seal['sources'][str(seed)]['sha256'] and
            record['source_field_file']==seal['sources'][str(seed)]['path'],'Exact same property realization for every arm')
        result=audit_episode(root,record,priors,fields[seed],resolve_snapshot=independent_forecast_resolver);episode_audits.append(result)
        folder=checked_path(root,record['history_file']).parent;sealed=load_json(folder/'sealed_summary.json')
        require(sealed=={'history_sha256':record['history_sha256'],'decisions_sha256':record['decision_sha256'],
            'forecasts_sha256':record['snapshot_sha256'],'source_fields_sha256':record['sourcefieldhash']},'Original per-episode seal retained')
        require(load_json(folder/'record.json')==record,'Unchanged evaluator record copy')
        history=load_json(checked_path(root,record['history_file']));first=history['decisions'][0];theta=int(fields[seed]['theta_y'])
        last_weights=np.asarray(history['final_property_pattern_weights']);positive=last_weights>0
        expected_metrics={'property_pattern_entropy_at6':first['property_pattern_entropy'],
            'property_pattern_entropy_at20':float(-np.sum(last_weights[positive]*np.log(last_weights[positive]))),
            'true_pattern_logscore_at6_evaluator_only':first['normalized_log_property_pattern_weights'][theta],
            'true_pattern_logscore_at20_evaluator_only':history['final_normalized_log_property_pattern_weights'][theta]}
        for key,value in expected_metrics.items():require(np.isclose(record[key],value,**TOLERANCE),'Post-seal mechanism diagnostic '+key)
    lookup={(r['library_seed'],r['arm']):r for r in records}
    for seed in seeds:
        base=load_json(checked_path(root,lookup[seed,'property_only_ei']['history_file']));null=load_json(checked_path(root,lookup[seed,'independent_source_null_ei']['history_file']))
        require([(e['candidate'],e['observed_y']) for e in base['events']]==[(e['candidate'],e['observed_y']) for e in null['events']],
            'Whole20 exact-null property trajectory identity')
    delta=np.array([lookup[s,'shared_pattern_ei']['terminal_confirmed_simple_regret']-lookup[s,'property_only_ei']['terminal_confirmed_simple_regret'] for s in seeds])
    indices=np.random.Generator(np.random.PCG64(2026120713)).integers(0,libraries,size=(20000,libraries),dtype=np.int64)
    interval=np.quantile(delta[indices].mean(axis=1),[.025,.975],method='linear');primary=load_json(root/'primary_contrasts.json');summary=load_json(root/'summary.json')
    require(primary['purpose']==purpose and primary['confirmatory'] is (purpose=='scientific') and primary['bootstrap_seed']==2026120713 and
        primary['bootstrap_replicates']==20000 and primary['quantile_method']=='linear' and
        set(primary['contrasts'])=={'shared_pattern_ei-minus-property_only_ei'},'One registered primary contrast; correct inferential purpose')
    contrast=primary['contrasts']['shared_pattern_ei-minus-property_only_ei']
    require(np.isclose(contrast['mean'],float(delta.mean()),**TOLERANCE),'Independent library-paired mean regret contrast')
    close(np.asarray(contrast['approximate_95_percent_interval']),interval,'Registered whole-library percentile interval')
    require(contrast['registered_threshold']==-.05 and contrast['worthwhile_effect_supported'] is bool(interval[1]<-.05) and
        contrast['worthwhile_effect_excluded'] is bool(interval[0]>-.05),'Registered worthwhile claim and exclusion boundaries')
    require(summary['purpose']==purpose and summary['library_count']==libraries and summary['completed_episodes']==4*libraries and
        summary['independent_source_null_trajectories_match_property_only'] is True and set(summary['arms'])==set(ARMS),'Full four-arm absolute outcome summary')
    for arm in ARMS:
        group=[lookup[s,arm] for s in seeds]
        require(np.isclose(summary['arms'][arm]['mean_terminal_regret'],np.mean([r['terminal_confirmed_simple_regret'] for r in group]),**TOLERANCE),'Absolute arm terminal mean')
        for key in ('property_pattern_entropy_at6','property_pattern_entropy_at20','true_pattern_logscore_at6_evaluator_only','true_pattern_logscore_at20_evaluator_only'):
            require(np.isclose(summary['mechanism_diagnostics'][arm][key],np.mean([r[key] for r in group]),**TOLERANCE),'Separate mechanism aggregate')
    require(summary['true_pattern_counts_evaluator_only']=={str(i):sum(int(fields[s]['theta_y'])==i for s in seeds) for i in (0,1)},'IID-regime counts reported without exclusions')
    diagnostics=load_json(root/'diagnostics.json');require(diagnostics['all_structural_checks_pass'] is True and diagnostics['completed_episodes']==4*libraries and
        diagnostics['null_property_trajectories_exactly_identical'] is True and diagnostics['purpose']==purpose and
        diagnostics['scientific_fields_generated']==(libraries if purpose=='scientific' else 0) and diagnostics['new_physical_measurements']==0,'Scientific versus development/resource scope')
    return {'episodes':4*libraries,'independent_libraries':libraries,'property_receipts':80*libraries,'source_receipts':40*libraries,'adaptive_decisions':56*libraries,
        'alias_audit':aliases,'episode_audits':episode_audits,'paired_deltas':delta.tolist(),'paired_mean':float(delta.mean()),
        'registered_interval':interval.tolist(),'bootstrap_indices_sha256':array_digest(indices),
        'initial_optimum_episodes':sum(r['initial_optimum'] for r in episode_audits),'terminal_optimum_episodes':sum(r['terminal_optimum'] for r in episode_audits),
        'source_seal_sha256':digest(seal_path),'purpose':purpose,'scientific_field_redraws':0,'hyperparameter_fits':0}

RUNTIME=('generator.py','joint_gp.py','controller.py','worker.py','preflight_worker.py','resource_fixture.py')
MIB=1024**2


def literal_bounds():
    forecast=3*14*2*351*8+14*2*8+14*351*8+14*351+6*512
    episode=forecast+56*1024+32*1024+12*1024
    field=5*351*8+2*8+7*512;priors=4*351*351*8+351*3*8+3*512
    return {'forecast':forecast,'episode':episode,'field':field,'priors':priors,
        'raw':4*320*episode+320*field+2*priors+24*MIB}


def audit_config(config_path):
    path=Path(config_path).resolve();config=load_json(path);root=path.parent
    if config.get('schema_version')=='p5_e66_delivery_continuation_v1':return audit_continuation_config(path)
    require(config['schema_version']=='p5_shared_pattern_learning_v1' and config['phase'] in ('preflight','science'), 'Registered stage schema')
    require(set(config['implementation_sha256'])==set(RUNTIME),'Exact six implementation pins')
    for name,value in config['implementation_sha256'].items():require(digest(checked_path(root,name))==value,'Frozen implementation '+name)
    for name,value in config['inputs_sha256'].items():require(digest(checked_path(root,name))==value,'Frozen configuration input '+name)
    binding=config['stage_binding'];spec=checked_path(root,binding['scientific_spec_path'])
    require(digest(spec)==binding['scientific_spec_sha256']==config['inputs_sha256']['SCIENTIFIC_SPEC.json'],'Exact scientific specification')
    # Producer constants are used only for schema equality, never posterior,
    # affinity, field construction, statistics or trajectory verification.
    import worker
    require(config['settings']==worker.SETTINGS,'Exact registered settings; no tolerance/seed/model changes')
    require(config['pool_size']==351 and config['starts']==1,'Full registered domain and fixed start')
    n=config['library_count'];require((config['phase']=='preflight' and n==0 and config['expected_episodes']==1280) or
        (config['phase']=='science' and n in (128,256) and config['expected_episodes']==4*n),'Registered stage cohort')
    if config['phase']=='preflight':
        profile=load_json(checked_path(root,binding['resource_profile_path']))
        require(digest(checked_path(root,binding['resource_profile_path']))==binding['resource_profile_sha256'],'Literal profile binding')
        require(profile['implementation_sha256']==config['implementation_sha256'] and profile['settings']==config['settings'] and
            profile['literal_shape_bounds']['combined_raw_upper_bytes']==literal_bounds()['raw']==532531728 and
            profile['all_literal_checks_pass'] is True and profile['no_field_draws'] is True and
            profile['source_field_or_kernel_calculations_executed'] is False,'Prior-only arithmetic profile, no evaluated prerequisite')
    return config


def audit_manifest(root,config,config_sha,completed):
    root=Path(root);manifest=load_json(root/'artifact_manifest.json');env=load_json(root/'execution_environment.json')
    files={p.relative_to(root).as_posix():{'sha256':digest(p),'bytes':p.stat().st_size} for p in root.rglob('*') if p.is_file()
        and p not in {root/'artifact_manifest.json',root/'execution_environment.json'}}
    require(manifest['artifacts']==files,'Complete exact saved artifact inventory, including nested manifests')
    require(manifest['config_sha256']==config_sha and manifest['implementation_sha256']==config['implementation_sha256'] and
        manifest['input_sha256']==config['inputs_sha256'] and manifest['completed_episodes']==completed and
        manifest['new_physical_measurements']==0,'Manifest stage/input/source/count bindings')
    continuation=config['schema_version']=='p5_e66_delivery_continuation_v1'
    if continuation:
        require(manifest['phase']==config['phase'] and manifest['operational_sha256']==config['operational_sha256'] and
            all(manifest[k+'_sha256']==config['stage_binding'][k+'_sha256'] for k in
                ('scientific_spec','continuation_spec','operational_amendment','continuation_admission')),'Separate continuation operational/phase/document manifest bindings')
    require(env['artifact_manifest_sha256']==digest(root/'artifact_manifest.json') and env['worker_processes_maximum']==8 and
        env['BLAS_threads_per_process']==1 and 0<env['aggregate_peak_rss_bytes']<=12*1024**3 and
        0<env['elapsed_seconds']<=(2400 if continuation else 4800),'Measured execution resources and manifest commitment')
    return {'artifact_manifest_sha256':digest(root/'artifact_manifest.json'),'physical_files':len(files)+2,
        'physical_bytes':sum(p.stat().st_size for p in root.rglob('*') if p.is_file()),'environment':env}


def audit_prior_gate(gate):
    # Called on saved post-execution output, never by review preparation.
    x=registered_geometry();initial=registered_initial(x)
    selected=x[initial];distance=np.sqrt(np.sum((selected[:,None]-selected[None,:])**2,axis=2))
    cov=[]
    for length in (.12,.45):
        r=np.sqrt(5.)*distance/length;cov.append((1+r+r*r/3)*np.exp(-r)+1e-10*np.eye(6))
    affinity=prior_affinity(*cov);B=affinity['affinity'];classification=classify_gate(B)
    mapping={'bhattacharyya_affinity':B,'shared_paired_affinity':B*B,
        'affinity_reduction_with_shared_replica':B-B*B,'equal_prior_bayes_error_lower_bound':affinity['property_Bayes_error_lower'],
        'equal_prior_bayes_error_upper_bound':B/2}
    for i in (0,1):
        other=1-i;ld=[np.linalg.slogdet(q)[1] for q in cov]
        kl=float(.5*(np.trace(np.linalg.solve(cov[other],cov[i]))-6+ld[other]-ld[i]))
        mapping['property_KL_'+str(i)+'_to_'+str(other)]=kl
        mapping['shared_paired_KL_'+str(i)+'_to_'+str(other)]=2*kl
    for key,value in mapping.items():require(np.isclose(gate[key],value,**TOLERANCE),'Independent initial covariance diagnostic '+key)
    expected_class='prerequisite_certified' if classification['passed'] else ('near_identified_bound_certified' if B/2<=.05 else 'prerequisite_not_certified')
    require(gate['initial']==initial and gate['passed'] is classification['passed'] and gate['classification']==expected_class and
        gate['observed_count']==6 and gate['registered_affinity_minimum']==.60 and gate['registered_replica_affinity_reduction_minimum']==.05 and
        gate['strict_positive_conditional_pattern_information'] is True and gate['no_field_draws'] is True and
        gate['no_likelihood_fit'] is True and gate['source_information_given_known_pattern']==0,'Fixed prior-only gate and honest stop classification')
    return {'affinity':B,'passed':classification['passed'],'classification':expected_class,'initial':initial}


def verify_model_policy(row,config,label):
    require(row['model_specification']==config['settings']['model_specification'] and
        row['policy_specification']==config['settings']['policy_specification'] and
        row['scientific_spec_sha256']==config['stage_binding']['scientific_spec_sha256'],label+' exact model/policy/specification')


def audit_resource(proof,folder,config,config_sha):
    require(proof['implementation_sha256_before']==proof['implementation_sha256_after']==config['implementation_sha256'] and
        proof['settings']==config['settings'],'Maximum resource source/settings continuity')
    verify_model_policy(proof,config,'Maximum resource proof')
    require(proof['complete_maximum_resource_cohort'] is True and proof['library_count']==256 and proof['completed_episodes']==1024,'No smaller resource substitute')
    require(proof['literal_shape_bounds']['combined_raw_upper_bytes']==literal_bounds()['raw'] and
        proof['resource_output_manifest_sha256']==digest(folder/'output/artifact_manifest.json'),'Resource literal and actual manifest bindings')
    actual_raw=sum(p.stat().st_size for p in (folder/'output').rglob('*') if p.is_file())
    require(proof['actual_resource_raw_bytes']==actual_raw and proof['temporary_size_zip_retained'] is False and
        isinstance(proof['temporary_size_zip_sha256'],str) and len(proof['temporary_size_zip_sha256'])==64,'Saved raw bytes and honest removed ZIP provenance')
    zipped=proof['actual_resource_zip_bytes'];require(isinstance(zipped,int) and zipped>0,'Positive actual measured compression size')
    projection=int(1.10*1.25*zipped+.999999)+51*MIB
    require(proof['projected_complete_preflight_zip_bytes']==projection,'Whole preflight compression projection with repeated metadata and reserves')
    require(np.isfinite(proof['elapsed_seconds']) and proof['elapsed_seconds']>0 and
        np.isfinite(proof['aggregate_peak_rss_bytes']) and proof['aggregate_peak_rss_bytes']>0,'Finite measured resource evidence')
    checks={'source_unchanged':True,'full_1024_episodes':True,'maxscience_resource_elapsed_within4200':proof['elapsed_seconds']<=4200,
        'combined_literal_raw_within512MiB':literal_bounds()['raw']<=512*MIB,'combined_empirical_ZIP_within256MiB':projection<=256*MIB,
        'RSS_within12GiB':proof['aggregate_peak_rss_bytes']<=12*1024**3}
    require(proof['resource_checks']==checks and proof['all_resource_checks_pass'] is all(checks.values()),'Independent resource checks, not producer flag alone')
    inventory=audit_manifest(folder/'output',config,config_sha,1024)
    study=audit_study(folder/'output',256,purpose='resource_fixture',library_seed_base=902612076500,master_seed=9026120712)
    return {'all_resource_checks_pass':all(checks.values()),'checks':checks,'measured_zip_bytes':zipped,'projected_zip_bytes':projection,
        'removed_temporary_zip_not_recreated':True,'inventory':inventory,'study':study}


def audit_power_plan(plan,study,root,records_path=None):
    expected=independent_size_plan(study['paired_deltas']);mapping={'development_SD_q95':expected['bootstrap_sd_95th'],
        'sigma_plan':expected['sigma_plan'],'n_required':expected['required_libraries'],'selected_library_count':expected['selected_library_count']}
    for key,value in mapping.items():
        if value is None:require(plan[key] is None,'Variance-only infeasible cohort')
        else:require(np.isclose(plan[key],value,**TOLERANCE),'Independent variance-only plan '+key)
    close(np.asarray(plan['paired_differences']),np.asarray(study['paired_deltas']),'Development paired differences in ascending independent-library order')
    constants={'development_library_count':64,'SD_ddof':1,'bootstrap_seed':2026120714,'bootstrap_replicates':20000,
        'bootstrap_SD_quantile':.95,'quantile_method':'linear','sigma_floor':.10,'SD_inflation':1.25,
        'planning_true_effect':-.10,'worthwhile_null_margin':-.05,'effect_distance':.05,'nominal_planning_power':.8}
    for key,value in constants.items():require(plan[key]==value,'Frozen power-planning convention '+key)
    require(plan['passed'] is (expected['selected_library_count'] is not None) and
        plan['library_seeds']==list(range(202612076300,202612076364)) and
        plan['development_records_sha256']==digest(root/'development/output/records.json' if records_path is None else records_path) and
        plan['selection_uses']=='variance_only_no_mean_sign_or_bootstrap_efficacy_criterion','No sign/efficacy-based sample selection')
    for key,value in {'normal_critical_two_sided_95':1.959963984540054,'normal_critical_power80':.8416212335729143}.items():
        require(np.isclose(plan[key],value,**TOLERANCE),'Registered normal planning quantile')
    return expected


def audit_preflight(output,config_path):
    root=Path(output).resolve();config_path=Path(config_path).resolve();config=audit_config(config_path)
    require(config['phase']=='preflight','Preflight configuration required');config_sha=digest(config_path)
    summary_path=root/'preflight_summary.json';summary=load_json(summary_path)
    require(summary['completed'] is True and summary['scientific_fields_generated']==0 and
        summary['implementation_sha256_before']==summary['implementation_sha256_after']==config['implementation_sha256'],'Complete immutable-source preflight; no scientific worlds')
    verify_model_policy(summary,config,'Preflight summary');count=summary['completed_episodes']
    require(count in (0,1024,1280) and np.isfinite(summary['elapsed_seconds']) and 0<summary['elapsed_seconds']<=4800,'Legitimate full-cohort stopping counts and elapsed')
    manifest=audit_manifest(root,config,config_sha,count);gate=None;resource=None;development=None;power=None
    gate_path=summary['prior_gate_file'];resource_path=summary['resource_proof_file'];power_path=summary['development_power_file']
    for pathkey,hashkey in [('prior_gate_file','prior_gate_sha256'),('resource_proof_file','resource_proof_sha256'),('development_power_file','development_power_sha256')]:
        if summary[pathkey] is None:require(summary[hashkey] is None,'No invented artifact binding on unrun branch')
        else:require(digest(checked_path(root,summary[pathkey]))==summary[hashkey],'Bound prerequisite artifact '+pathkey)
    if gate_path is None:
        require(literal_bounds()['raw']>512*MIB,'Literal stop must be mathematically required')
        expected_status='resource_nonpass';expected_reason='literal_fixed_maximum_raw_bound_failed_before_native_prior_calculation'
    else:
        require(gate_path=='prior_identifiability.json','Fixed prior-gate path');gate=audit_prior_gate(load_json(root/gate_path))
        if not gate['passed']:
            expected_status='prior_gate_nonpass';expected_reason='fixed_covariance_initialization_prerequisite_not_met_no_retuning'
        else:
            require(resource_path=='resource/resource_fixture_result.json','Passed gate requires whole maximum resource cohort')
            proof=load_json(root/resource_path);resource=audit_resource(proof,root/'resource',config,config_sha)
            elapsed=summary['preDEV_resource_admission_elapsed_seconds'];bound=1.25*.25*proof['elapsed_seconds']+300
            require(0<elapsed<=summary['elapsed_seconds'] and np.isclose(summary['preDEV_development_and_metadata_bound_seconds'],bound,**TOLERANCE) and
                np.isclose(summary['preDEV_complete_stage_projected_seconds'],elapsed+bound,**TOLERANCE),'PreDEV remaining full-work admission arithmetic')
            if not resource['all_resource_checks_pass'] or elapsed+bound>4200:
                expected_status='resource_nonpass';expected_reason='maximum256_resource_or_complete_preDEV_resource_projection_failed_no_smaller_fake'
            else:
                require(summary['development_started_after_resource_admission'] is True and power_path=='development_power_plan.json','Development only after fixed maximum resource admission')
                audit_manifest(root/'development/output',config,config_sha,256)
                development=audit_study(root/'development/output',64,purpose='development',library_seed_base=202612076300,master_seed=2026120711)
                power=audit_power_plan(load_json(root/power_path),development,root)
                if summary['preflight_status']=='resource_nonpass':
                    # The sampled clock/RSS at the decision is not reproducible
                    # from a later snapshot; retain measured overshoot evidence.
                    require(summary['elapsed_seconds']>4200 or manifest['physical_bytes']>512*MIB or
                        manifest['environment']['aggregate_peak_rss_bytes']>12*1024**3,'Measured postDEV resource-stop evidence')
                    expected_status='resource_nonpass';expected_reason='completed_development_but_actual_prerequisite_resource_threshold_failed'
                elif power['selected_library_count'] is None:
                    expected_status='development_power_nonpass';expected_reason='variance_only_planned_cohort_exceeds256_no_mean_based_repair'
                else:expected_status='pass';expected_reason='prior_resource_and_variance_only_cohort_prerequisites_passed'
    expected_count=1280 if development else (1024 if resource else 0)
    require(count==expected_count and summary['resource_fields_generated']==(256 if resource else 0) and
        summary['development_fields_generated']==(64 if development else 0),'Exact generated-purpose and episode counts on every stop branch')
    require(summary['preflight_status']==expected_status and summary['stop_reason']==expected_reason,'Registered preflight stop, no replacement branch')
    admitted=expected_status=='pass';chosen=power['selected_library_count'] if admitted else None
    require(summary['scientific_admission_pass'] is admitted and summary['all_preflight_checks_pass'] is admitted and
        summary['chosen_library_count']==summary['selected_library_count']==chosen,'Admission distinct from successful audit integrity')
    require((resource_path is not None)==bool(resource) and (power_path is not None)==bool(power),'No unrun prerequisite artifacts')
    if not resource:require(not (root/'resource').exists(),'No resource fields before passed prior gate')
    if not development:require(not (root/'development').exists(),'No development fields before resource admission')
    diagnostics=load_json(root/'diagnostics.json')
    for key,value in {'all_structural_checks_pass':True,'scientific_admission_pass':admitted,'chosen_library_count':chosen,
        'completed_episodes':count,'preflight_status':expected_status,'scientific_fields_generated':0,'new_physical_measurements':0}.items():
        require(diagnostics[key]==value,'Final scope/stop diagnostics '+key)
    return {'status':'pass','all_independent_checks_pass':True,'scientific_admission_pass':admitted,
        'chosen_library_count':chosen,'selected_library_count':chosen,'preflight_status':expected_status,'stop_reason':expected_reason,
        'implementation_sha256':config['implementation_sha256'],'model_specification':config['settings']['model_specification'],
        'policy_specification':config['settings']['policy_specification'],'scientific_spec_sha256':config['stage_binding']['scientific_spec_sha256'],
        'preflight_config_sha256':config_sha,'preflight_summary_sha256':digest(summary_path),
        'preflight_manifest_sha256':digest(root/'artifact_manifest.json'),'resource_proof_sha256':summary['resource_proof_sha256'],
        'episodes':count,'manifest_audit':manifest,'prior_gate_audit':gate,'resource_audit':resource,'development_audit':development,
        'power_audit':power,'scientific_library_redraws':0,'hyperparameter_fits':0,
        'audit_scope':'Saved fields/Lxi, exact Gaussian mixture likelihoods/posteriors/component EI, all paid receipts/full20 curves, null identities, fixed prior-only gate and variance-only planning. Temporary ZIP hash is retained measurement provenance, not recreated.'}


CONTINUATION_OP={'cpus':8,'memory_mib':16384,'slurm_minutes':45,'worker_seconds':2400,
    'maximum_new_allocations':{'development':1,'science':1},'remaining_slurm_minutes_total':90,
    'minimum_home_free_mib':512,'minimum_private_scratch_free_mib':4096,'raw_output_cap_bytes':512*MIB,
    'zip_aggregate_cap_bytes':384*MIB,'zip_part_cap_bytes':128*MIB,'maximum_zip_parts':9,'logical_group_bytes':64*MIB,
    'common_metadata_cap_bytes':3*MIB,'descriptor_cap_bytes':4*MIB,'process_tree_rss_cap_bytes':12*1024**3,
    'BLAS_threads':1,'resource_projection_seconds_cap':1800,'original_preflight_result':'resource_nonpass_preserved'}
ORIGINAL_CONFIG_SHA='95668c56d16a5ad3cd0baa0ab0327b17f847c64c4c4ca3d4a0bb63f550bf8360'
ORIGINAL_SPEC_SHA='b6fbd3646bdd0221e38c7a18687953dd968581e1635a84ffe36d60b63c45c1b5'
ORIGINAL_AUDIT_SHA='8d739e5b48f181ee23cfcc7e60c85f41e77a03a2188ffa5bfbe517327c95add0'
ORIGINAL_MANIFEST_SHA='3619c3e4dd1fc972a78a30a862a5e0240265b9c22c39515a32eb6e99630e5b09'


def audit_continuation_config(config_path):
    config_path=Path(config_path).resolve();root=config_path.parent;config=load_json(config_path)
    require(set(config)=={'schema_version','phase','implementation_sha256','settings','operational_sha256','inputs_sha256',
        'pool_size','starts','library_count','expected_episodes','stage_binding'} and config['schema_version']=='p5_e66_delivery_continuation_v1' and
        config['phase'] in ('development','science'),'Explicit continuation stage schema')
    for name,value in config['inputs_sha256'].items():
        path=checked_path(root,name);require(path.suffix.lower() in ('.json','.md') and digest(path)==value,'Exact small continuation metadata input')
    originals=('original_preflight_config','original_preflight_summary','original_preflight_manifest','original_preflight_audit','original_prior_gate','original_resource_proof')
    keys=('scientific_spec','continuation_spec','operational_amendment','continuation_admission')+originals
    copies={};paths={}
    for key in keys:
        relative=config['stage_binding'][key+'_path'];path=checked_path(root,relative)
        require(digest(path)==config['stage_binding'][key+'_sha256']==config['inputs_sha256'][relative],'Exact continuation evidence '+key)
        paths[key]=path
        if path.suffix=='.json':copies[key]=load_json(path)
    old=copies['original_preflight_config'];pins=old['implementation_sha256']
    require(digest(paths['original_preflight_config'])==ORIGINAL_CONFIG_SHA and digest(paths['scientific_spec'])==ORIGINAL_SPEC_SHA and
        digest(paths['original_preflight_manifest'])==ORIGINAL_MANIFEST_SHA and digest(paths['original_preflight_audit'])==ORIGINAL_AUDIT_SHA,
        'Immutable exact original scientific protocol and audited completed preflight')
    require(set(pins)==set(RUNTIME) and config['implementation_sha256']==pins and all(digest(root/n)==v for n,v in pins.items()) and
        config['settings']==old['settings'],'No change to any scientific-six byte, model, seed or statistical setting')
    require(config['operational_sha256']=={'continuation_driver.py':digest(root/'continuation_driver.py')},'Separate explicit operational driver hash')
    summary=copies['original_preflight_summary'];manifest=copies['original_preflight_manifest'];prior=copies['original_prior_gate'];proof=copies['original_resource_proof'];audit=copies['original_preflight_audit']
    require(audit['status']=='pass' and audit['all_independent_checks_pass'] is True and audit['scientific_admission_pass'] is False and
        audit['episodes']==1024 and audit['preflight_manifest_sha256']==ORIGINAL_MANIFEST_SHA and audit['preflight_config_sha256']==ORIGINAL_CONFIG_SHA and
        audit['preflight_summary_sha256']==digest(paths['original_preflight_summary']) and audit['resource_proof_sha256']==digest(paths['original_resource_proof']),
        'Original integrity PASS and scientific nonadmission both preserved')
    require(summary['completed'] is True and summary['preflight_status']=='resource_nonpass' and summary['scientific_admission_pass'] is False and
        summary['all_preflight_checks_pass'] is False and summary['chosen_library_count'] is None and summary['selected_library_count'] is None and
        summary['development_fields_generated']==summary['scientific_fields_generated']==0 and summary['resource_fields_generated']==256 and
        summary['completed_episodes']==1024 and summary['development_power_file'] is None and
        not any(n.startswith('development/') for n in manifest['artifacts']),'Original DEV/science unopened; no outcome-based route replacement')
    for name,key in [('preflight_summary.json','original_preflight_summary'),(summary['prior_gate_file'],'original_prior_gate'),(summary['resource_proof_file'],'original_resource_proof')]:
        require(manifest['artifacts'][name]=={'sha256':digest(paths[key]),'bytes':paths[key].stat().st_size},'Original saved artifact provenance')
    require(prior['passed'] is True and audit['prior_gate_audit']['passed'] is True and audit['resource_audit']['study']['episodes']==1024 and
        proof['implementation_sha256_before']==proof['implementation_sha256_after']==pins and proof['library_count']==256 and
        proof['complete_maximum_resource_cohort'] is True and proof['completed_episodes']==1024,'Already-audited prior and full256 resource cohort reused without redraw')
    checks=proof['resource_checks'];failure='combined_empirical_ZIP_within256MiB'
    require(set(checks)=={'source_unchanged','full_1024_episodes','maxscience_resource_elapsed_within4200','combined_literal_raw_within512MiB',failure,'RSS_within12GiB'} and
        checks[failure] is False and all(v is True for k,v in checks.items() if k!=failure) and proof['all_resource_checks_pass'] is False,
        'Only the originally failed combined archive planning check is excepted')
    import math
    T=proof['elapsed_seconds'];Z=proof['actual_resource_zip_bytes']
    projected={'development_runtime_upper_seconds':300+1.25*.25*T,'science_runtime_upper_seconds':300+1.25*T,
        'development_zip_upper_bytes':math.ceil(1.10*.25*Z)+51*MIB,'science_zip_upper_bytes':math.ceil(1.10*Z)+51*MIB}
    require(max(projected[k] for k in ('development_runtime_upper_seconds','science_runtime_upper_seconds'))<=1800 and
        max(projected[k] for k in ('development_zip_upper_bytes','science_zip_upper_bytes'))<=384*MIB and
        proof['literal_shape_bounds']['combined_raw_upper_bytes']==literal_bounds()['raw']<=512*MIB and
        proof['aggregate_peak_rss_bytes']<=12*1024**3,'Independent prospective separate-stage resource projections')
    spec=copies['continuation_spec'];admission=copies['continuation_admission']
    require(spec['schema_version']=='p5_e66_delivery_continuation_spec_v1' and spec['scientific_spec_sha256']==ORIGINAL_SPEC_SHA and
        spec['original_implementation_sha256']==pins and spec['model_specification']==old['settings']['model_specification'] and
        spec['policy_specification']==old['settings']['policy_specification'] and spec['operational_settings']==CONTINUATION_OP and
        spec['development_libraries']==64 and spec['scientific_cohorts']==[128,256],'Prospective operational spec; unchanged mathematical/statistical protocol')
    budget=spec['budget_accounting'];require(budget['total_Slurm_minutes']==180 and budget['total_worker_seconds']==9600 and
        budget['maximum_total_submitted_allocations']==3 and budget['original_unconsumed90minute_route_replaced_not_additional'] is True,
        'Original90 plus DEV45 and conditional SCI45 replaces original unused90; no additional allowance')
    require(admission['schema_version']=='p5_e66_delivery_continuation_admission_v1' and admission['admitted'] is True and
        admission['all_checks_pass'] is True and admission['execution_approved'] is False and admission['implementation_sha256']==pins and
        admission['operational_sha256']==config['operational_sha256'] and admission['scientific_spec_sha256']==ORIGINAL_SPEC_SHA and
        admission['model_specification']==old['settings']['model_specification'] and admission['policy_specification']==old['settings']['policy_specification'] and
        admission['operational_settings']==CONTINUATION_OP and admission['allowed_original_failed_check']==failure and
        admission['operational_amendment_sha256']==digest(paths['operational_amendment']) and admission['continuation_spec_sha256']==digest(paths['continuation_spec']) and
        admission['original_input_sha256']=={k:digest(paths[k]) for k in originals} and
        all(admission['resource_projection'][k]==v for k,v in projected.items()),'Independent limited operational admission, no launch approval or original PASS forgery')
    n=config['library_count'];require(config['pool_size']==351 and config['starts']==1 and config['expected_episodes']==4*n and
        ((config['phase']=='development' and n==64) or (config['phase']=='science' and n in (128,256))),'Exact original DEV and variance-selected scientific cohorts')
    return config


def continuation_provenance(config):
    binding=config['stage_binding']
    return {'implementation_sha256':config['implementation_sha256'],'operational_sha256':config['operational_sha256'],
        'scientific_spec_sha256':ORIGINAL_SPEC_SHA,'continuation_spec_sha256':binding['continuation_spec_sha256'],
        'operational_amendment_sha256':binding['operational_amendment_sha256'],'continuation_admission_sha256':binding['continuation_admission_sha256'],
        'model_specification':config['settings']['model_specification'],'policy_specification':config['settings']['policy_specification'],
        'operational_settings':CONTINUATION_OP,'original_preflight_status':'resource_nonpass','original_scientific_admission_pass':False,
        'scope':'Only unopened original DEV and conditional science; no prior/resource rerun or scientific changes'}


def audit_continuation_development(output,config_path):
    root=Path(output).resolve();config_path=Path(config_path).resolve();config=audit_continuation_config(config_path)
    require(config['phase']=='development','Development continuation configuration required')
    inventory=audit_manifest(root,config,digest(config_path),256)
    study=audit_study(root,64,purpose='development',library_seed_base=202612076300,master_seed=2026120711)
    plan_path=root/'development_power_plan.json';plan=load_json(plan_path)
    power=audit_power_plan(plan,study,root,records_path=root/'records.json')
    require(plan['rule_source_sha256']==config['implementation_sha256']['preflight_worker.py'],'Byte-identical original variance rule')
    summary_path=root/'development_summary.json';summary=load_json(summary_path);expected_n=power['selected_library_count'];admitted=expected_n is not None
    expected_status='pass' if admitted else 'power_nonpass'
    require(summary['completed'] is True and summary['development_status']==expected_status and summary['scientific_admission_pass'] is admitted and
        summary['chosen_library_count']==summary['selected_library_count']==expected_n and summary['completed_episodes']==256 and
        summary['development_fields_generated']==64 and summary['scientific_fields_generated']==0 and
        summary['development_power_plan_file']=='development_power_plan.json' and summary['development_power_plan_sha256']==digest(plan_path) and
        summary['development_records_sha256']==digest(root/'records.json'),'Independent original variance-only rule determines admission/cohort, no mean gate')
    provenance=continuation_provenance(config)
    require(all(summary[k]==v for k,v in provenance.items()) and load_json(root/'continuation_summary.json')==summary and
        load_json(root/'continuation_provenance.json')==provenance,'Complete unchanged-science and distinct operational lineage')
    diagnostics=load_json(root/'diagnostics.json');require(diagnostics['continuation_phase']=='development' and
        diagnostics['original_preflight_status']=='resource_nonpass' and diagnostics['operational_admission_pass'] is True and
        diagnostics['scientific_admission_pass'] is admitted,'Original nonpass distinct from current operational and scientific admission')
    return {'schema_version':'p5_e66_continuation_development_audit_v1','phase':'development','status':'pass','all_independent_checks_pass':True,
        'scientific_admission_pass':admitted,'chosen_library_count':expected_n,'selected_library_count':expected_n,
        'development_status':expected_status,'development_fields_generated':64,'scientific_fields_generated':0,
        'development_config_sha256':digest(config_path),'development_manifest_sha256':digest(root/'artifact_manifest.json'),
        'development_summary_sha256':digest(summary_path),'development_power_plan_sha256':digest(plan_path),**provenance,
        'manifest_audit':inventory,'power_audit':power,**study,'verifier_sha256':digest(__file__),'hyperparameter_fits':0,
        'audit_scope':'Every saved DEV64 full20 four-arm episode, source Lxi/posteriors/component weighted EI/receipts/curves/null identity, exact original variance-only bootstrap/cohort and operational lineage. No new scientific GP draw; DEV mean/sign cannot affect admission.'}


def audit_continuation_science_prerequisites(config,root):
    root=Path(root);rows={};paths={}
    for key in ('development_summary','development_power_plan','development_certificate'):
        name=config['stage_binding'][key+'_path'];path=checked_path(root,name)
        require(digest(path)==config['stage_binding'][key+'_sha256']==config['inputs_sha256'][name],'Exact audited DEV prerequisite copy '+key)
        rows[key]=load_json(path);paths[key]=path
    summary=rows['development_summary'];plan=rows['development_power_plan'];certificate=rows['development_certificate'];n=config['library_count']
    require(certificate['schema_version']=='p5_e66_continuation_development_audit_v1' and certificate['phase']=='development' and
        certificate['status']=='pass' and certificate['all_independent_checks_pass'] is True and certificate['scientific_admission_pass'] is True and
        certificate['chosen_library_count']==certificate['selected_library_count']==summary['chosen_library_count']==summary['selected_library_count']==n and
        certificate['development_summary_sha256']==digest(paths['development_summary']) and
        certificate['development_power_plan_sha256']==summary['development_power_plan_sha256']==digest(paths['development_power_plan']),
        'Independent DEV integrity/admission and exact variance-only cohort required')
    require(summary['completed'] is True and summary['development_status']=='pass' and summary['scientific_admission_pass'] is True and
        summary['development_fields_generated']==64 and summary['scientific_fields_generated']==0 and summary['completed_episodes']==256 and
        certificate['episodes']==256 and certificate['independent_libraries']==64 and certificate['property_receipts']==5120 and
        certificate['source_receipts']==2560 and certificate['adaptive_decisions']==3584,'Complete audited DEV64 source/trajectory scope')
    provenance=continuation_provenance(config)
    require(all(summary[k]==v and certificate[k]==v for k,v in provenance.items()),'Unchanged original scientific and amended operational contract after DEV')
    require(plan['library_seeds']==list(range(202612076300,202612076364)) and plan['passed'] is True and
        plan['selected_library_count']==n and plan['rule_source_sha256']==config['implementation_sha256']['preflight_worker.py'],
        'Exact registered independent DEV library order and original variance-rule bytes')
    close(np.asarray(plan['paired_differences']),np.asarray(certificate['paired_deltas']),'Audited DEV variance inputs, no confirmation data')
    selected=independent_size_plan(plan['paired_differences'])
    require(selected['selected_library_count']==certificate['power_audit']['selected_library_count']==n and
        selected['required_libraries']==plan['n_required']==certificate['power_audit']['required_libraries'] and
        np.isclose(selected['sigma_plan'],plan['sigma_plan'],**TOLERANCE) and
        np.isclose(selected['bootstrap_sd_95th'],plan['development_SD_q95'],**TOLERANCE),
        'Variance-only cohort is recomputed before evaluating confirmation')
    return {'development_certificate_sha256':digest(paths['development_certificate']),'development_summary_sha256':digest(paths['development_summary']),
        'development_power_plan_sha256':digest(paths['development_power_plan']),
        'development_config_sha256':certificate['development_config_sha256'],'development_manifest_sha256':certificate['development_manifest_sha256'],
        'registered_selected_libraries':n,'variance_plan':selected,'no_new_cohort_or_fidelity_selection':True}


def audit_continuation_science(output,config_path):
    root=Path(output).resolve();config_path=Path(config_path).resolve();config=audit_continuation_config(config_path)
    require(config['phase']=='science','Scientific continuation configuration required')
    prerequisite=audit_continuation_science_prerequisites(config,config_path.parent);n=config['library_count']
    inventory=audit_manifest(root,config,digest(config_path),4*n)
    study=audit_study(root,n,purpose='scientific',library_seed_base=202612076000,master_seed=2026120710)
    summary=load_json(root/'continuation_summary.json');provenance=continuation_provenance(config)
    require(summary['completed'] is True and summary['phase']=='science' and summary['completed_episodes']==4*n and
        summary['chosen_library_count']==n and all(summary[k]==v for k,v in provenance.items()) and
        load_json(root/'continuation_provenance.json')==provenance,'Exact confirmation count/provenance, original preflight nonpass preserved')
    scientific_summary=load_json(root/'summary.json')
    require(scientific_summary['model_specification']==config['settings']['model_specification'] and
        scientific_summary['policy_specification']==config['settings']['policy_specification'],'Original model/policy in full four-arm summary')
    diagnostics=load_json(root/'diagnostics.json');require(diagnostics['continuation_phase']=='science' and
        diagnostics['original_preflight_status']=='resource_nonpass' and diagnostics['operational_admission_pass'] is True and
        diagnostics['scientific_admission_pass'] is True,'Confirmation admitted only through audited DEV, not old preflight forgery')
    return {'schema_version':'p5_e66_continuation_science_audit_v1','phase':'science','status':'pass','all_independent_checks_pass':True,
        'scientific_admission_pass':True,'chosen_library_count':n,'selected_library_count':n,**provenance,
        'science_config_sha256':digest(config_path),'science_manifest_sha256':digest(root/'artifact_manifest.json'),
        'science_summary_sha256':digest(root/'summary.json'),'primary_contrasts_sha256':digest(root/'primary_contrasts.json'),
        'manifest_audit':inventory,'development_prerequisite_audit':prerequisite,**study,'verifier_sha256':digest(__file__),
        'audit_scope':'Every independent scientific library, all four full20 paid trajectories/commitments/receipts/source innovations and known Gaussian component likelihood/posterior/mixtureEI snapshots, exact-null aliases and property paths, original registered one-contrast whole-library bootstrap and operational/DEV cohort lineage. No scientific RNG replay, hyperparameter fitting, subgroup/horizon selection or oracle-bound claim.'}


def audit_science_prerequisites(config,root):
    root=Path(root);binding=config['stage_binding'];copies={}
    for key in ('preflight_summary','preflight_certificate','resource_proof'):
        path=checked_path(root,binding[key+'_path']);require(digest(path)==binding[key+'_sha256']==config['inputs_sha256'][binding[key+'_path']],
            'Exact scientific prerequisite copy '+key)
        copies[key]=load_json(path)
    prior=copies['preflight_certificate'];summary=copies['preflight_summary'];proof=copies['resource_proof'];n=config['library_count']
    require(prior['status']=='pass' and prior['all_independent_checks_pass'] is True and prior['scientific_admission_pass'] is True and
        prior['chosen_library_count']==prior['selected_library_count']==summary['chosen_library_count']==summary['selected_library_count']==n and
        prior['implementation_sha256']==config['implementation_sha256'],'Independent integrity/admission with exact selected cohort and unchanged implementation')
    for key,row in copies.items():verify_model_policy(row,config,'Scientific prerequisite '+key)
    require(prior['preflight_summary_sha256']==binding['preflight_summary_sha256'] and
        prior['resource_proof_sha256']==binding['resource_proof_sha256']==summary['resource_proof_sha256'] and
        summary['all_preflight_checks_pass'] is True and summary['scientific_admission_pass'] is True and
        summary['completed'] is True and summary['preflight_status']=='pass' and summary['completed_episodes']==1280 and
        summary['scientific_fields_generated']==0 and summary['resource_fields_generated']==256 and summary['development_fields_generated']==64,
        'Original complete preflight certificate, summary and maximum resource proof lineage')
    require(proof['complete_maximum_resource_cohort'] is True and proof['library_count']==256 and proof['completed_episodes']==1024 and
        proof['implementation_sha256_before']==proof['implementation_sha256_after']==config['implementation_sha256'] and
        proof['settings']==config['settings'] and proof['all_resource_checks_pass'] is True,
        'Same maximum cohort rehearsal and production source, no smaller replacement')
    recomputed_projection=int(1.10*1.25*proof['actual_resource_zip_bytes']+.999999)+51*MIB
    require(proof['projected_complete_preflight_zip_bytes']==recomputed_projection<=256*MIB and
        proof['elapsed_seconds']<=4200 and proof['aggregate_peak_rss_bytes']<=12*1024**3 and
        proof['literal_shape_bounds']['combined_raw_upper_bytes']==literal_bounds()['raw']<=512*MIB,
        'Recomputed prerequisite resource bounds')
    require(prior['prior_gate_audit']['passed'] is True and prior['resource_audit']['all_resource_checks_pass'] is True and
        prior['power_audit']['selected_library_count']==n and prior['development_audit']['independent_libraries']==64,
        'Prior independent full preflight checks explicitly exported')
    return {'preflight_certificate_sha256':binding['preflight_certificate_sha256'],
        'preflight_summary_sha256':binding['preflight_summary_sha256'],'resource_proof_sha256':binding['resource_proof_sha256'],
        'preflight_config_sha256':prior['preflight_config_sha256'],'preflight_manifest_sha256':prior['preflight_manifest_sha256'],
        'chosen_library_count':n,'same_model_policy_and_source':True}


def audit_science(output,config_path):
    config_path=Path(config_path).resolve();root=Path(output).resolve();config=audit_config(config_path)
    require(config['phase']=='science','Scientific configuration required')
    lineage=audit_science_prerequisites(config,config_path.parent);n=config['library_count']
    inventory=audit_manifest(root,config,digest(config_path),4*n)
    study=audit_study(root,n,purpose='scientific',library_seed_base=202612076000,master_seed=2026120710)
    summary=load_json(root/'summary.json')
    require(summary['model_specification']==config['settings']['model_specification'] and
        summary['policy_specification']==config['settings']['policy_specification'],'Scientific summary model/policy; specification is bound by manifest/config')
    return {'schema_version':'p5_shared_pattern_science_audit_v1','phase':'science','status':'pass','all_independent_checks_pass':True,
        'scientific_admission_pass':True,'chosen_library_count':n,'selected_library_count':n,'implementation_sha256':config['implementation_sha256'],
        'model_specification':config['settings']['model_specification'],'policy_specification':config['settings']['policy_specification'],
        'scientific_spec_sha256':config['stage_binding']['scientific_spec_sha256'],
        'science_config_sha256':digest(config_path),'science_manifest_sha256':digest(root/'artifact_manifest.json'),
        'summary_sha256':digest(root/'summary.json'),'primary_contrasts_sha256':digest(root/'primary_contrasts.json'),
        'manifest_audit':inventory,'prerequisite_audit':lineage,**study,'verifier_sha256':digest(__file__),
        'audit_scope':'All saved scientific libraries/factors/innovations, every paid receipt and full20 policy path, independent Gaussian component likelihoods/posteriors and mixture EI, null forecast aliases and identities, evaluator-only diagnostics and one registered whole-library bootstrap. No scientific RNG redraw, hyperparameter fitting or empirical Bayes tuning.'}


def audit_delivery(bundle,phase):
    """Independent physical ZIP/job/freeze audit, without extraction or network.

    Source/runtime mathematics remains the frozen stage CLI's responsibility.
    Scheduler and queue state are checked against the saved terminal receipt.
    """
    from zipfile import ZipFile
    bundle=Path(bundle).resolve();require(phase in ('preflight','development','science'),'Registered delivery phase')
    frozen=bundle/('frozen_'+phase);result=bundle/(phase+'_result');parts=bundle/(phase+'_result_parts')
    state=load_json(bundle/(phase+'_state.json'));final_path=bundle/(phase+'_final_audit.json');final=load_json(final_path)
    require(state['status']=='complete' and state['worker_status']=='complete' and state['submitted_jobs']==1 and
        isinstance(state['job_id'],str) and state['job_id'].isdigit() and int(state['job_id'])>0,'One completed scheduler allocation')
    freeze=load_json(frozen/'freeze.json');require(digest(frozen/'freeze.json')==state['freeze_sha256'] and
        freeze['experiment_number']==66 and freeze['phase']==phase and freeze['maximum_submitted_jobs']==1 and freeze['remote_inputs']=={},'Exact fresh stage freeze, no external data')
    # Historical preflight remains exactly90min/256MiB. Continuation stages
    # require the explicitly versioned scientific+operational config and SPEC;
    # do not trust arbitrary limits merely because a descriptor repeats them.
    stage_config_path=frozen/(phase+'_config.json')
    continuation=phase=='development' or (phase=='science' and stage_config_path.exists() and
        load_json(stage_config_path).get('schema_version')=='p5_e66_delivery_continuation_v1')
    minutes=45 if continuation else 90;seconds=2400 if continuation else 4800;zip_cap=(384 if continuation else 256)*MIB
    require(freeze['limits']=={'cpus':8,'memory_mib':16384,'slurm_minutes':minutes,'worker_seconds':seconds},'Registered versioned allocation')
    if continuation:
        stage_config=audit_continuation_config(stage_config_path)
        require(stage_config['phase']==phase,'Continuation delivery exact phase')
    frozen_files={p.relative_to(frozen).as_posix():digest(p) for p in frozen.rglob('*') if p.is_file() and p!=frozen/'freeze.json'}
    require(freeze['inputs_sha256']==frozen_files,'Exact complete unchanged frozen input inventory')
    descriptor_path=parts/'result_parts.json';descriptor=load_json(descriptor_path);common=descriptor['delivery']
    binding={'phase':phase,'slurm_job_id':state['job_id'],'freeze_sha256':state['freeze_sha256']}
    limits={'raw_group_bytes':64*MIB,'part_zip_bytes':128*MIB,'total_zip_bytes':zip_cap,'maximum_parts':9}
    metadata=(json.dumps(common,sort_keys=True,separators=(',',':'))+'\n').encode()
    require(common['schema']=='p5_bounded_result_parts_v1' and common['binding']==binding and common['limits']==limits and
        freeze['archive_layout']=={'format':'p5_bounded_result_parts_v1',**limits} and
        descriptor['delivery_sha256']==sha256(metadata).hexdigest() and len(metadata)<=3*MIB and descriptor_path.stat().st_size<=4*MIB,
        'Exact bounded common metadata and source/job binding')
    groups=common['groups'];physical=descriptor['parts'];inventory=common['inventory']
    names=[f'result-part-{i:03d}.zip' for i in range(1,len(physical)+1)]
    require(1<=len(physical)<=9 and [r['name'] for r in physical]==[r['name'] for r in groups]==names and
        {p.name for p in parts.glob('*.zip')}==set(names),'Complete ordered physical part set')
    member_names=[n for g in groups for n in g['members']]
    require(len(member_names)==len(set(member_names)) and set(member_names)==set(inventory),'No missing, extra or repeated logical members')
    for name,item in inventory.items():
        from pathlib import PurePosixPath
        rel=PurePosixPath(name)
        require(name and str(rel)==name and not rel.is_absolute() and '..' not in rel.parts and
            '.' not in name.split('/') and ':' not in name and '\\' not in name,'Safe normalized relative delivery name')
        checked_path(result,name)
        require(name!='RESULT_DELIVERY.json' and isinstance(item['bytes'],int) and 0<=item['bytes']<=64*MIB,'Bounded safe file inventory')
    require(sum(v['bytes'] for k,v in inventory.items() if k!='remote_result.json')<=512*MIB and
        inventory['remote_result.json']['bytes']<=4*MIB,'Expanded raw and worker envelope caps')
    expanded={p.relative_to(result).as_posix() for p in result.rglob('*') if p.is_file()}
    require(expanded==set(inventory),'Exact extracted result inventory')
    total=0;checked=0
    for row,group in zip(physical,groups):
        path=parts/row['name'];length=path.stat().st_size;total+=length
        require(0<length==row['bytes']<=128*MIB and digest(path)==row['sha256'],'Physical part size/SHA')
        require(group['members'] and sum(inventory[n]['bytes'] for n in group['members'])<=64*MIB,'Logical raw group bound')
        with ZipFile(path) as archive:
            actual=archive.namelist();require(len(actual)==len(set(actual)) and set(actual)==set(group['members'])|{'RESULT_DELIVERY.json'},'Exact ZIP member set')
            require(archive.read('RESULT_DELIVERY.json')==metadata,'Identical complete common metadata in each ZIP')
            for name in group['members']:
                item=inventory[name];require(archive.getinfo(name).file_size==item['bytes'],'Declared uncompressed member size')
                h=sha256();count=0
                with archive.open(name) as stream:
                    for block in iter(lambda:stream.read(MIB),b''):
                        count+=len(block);require(count<=item['bytes'],'No expanded size overrun');h.update(block)
                require(count==item['bytes'] and h.hexdigest()==item['sha256'] and
                    (result/name).stat().st_size==count and digest(result/name)==item['sha256'],'Streamed complete ZIP CRC/SHA and exact extracted member bytes')
                checked+=1
    require(total==descriptor['total_zip_bytes']==state['aggregate_returned_zip_bytes']<=zip_cap and
        physical==state['result_parts']==final['result_parts'] and digest(descriptor_path)==state['result_delivery_manifest_sha256']==final['result_delivery_manifest_sha256'],
        'Whole delivery inventory/aggregate hash chain')
    envelope=load_json(result/'remote_result.json')
    require(all(envelope[k]==v for k,v in binding.items()) and envelope['status']=='complete' and envelope['returncode']==0 and
        envelope['whole_process_group_stopped'] is True and envelope['raw_outputs_in_home'] is False and
        0<=envelope['elapsed_seconds']<=seconds+10 and 0<envelope['peak_process_group_rss_bytes']<=12*1024**3 and
        set(inventory)==set(envelope['files_sha256'])|{'remote_result.json'} and
        all(inventory[k]['sha256']==v for k,v in envelope['files_sha256'].items()),'Complete stopped worker/source envelope')
    guard=load_json(result/'process_group_guard.json');require(guard['passed'] is True and guard['scientific_fields_generated']==0,'Actual descendant-timeout fixture before work')
    require(final['phase']==phase and final['job_id']==state['job_id'] and final['freeze_sha256']==state['freeze_sha256'] and
        digest(final_path)==state['final_audit_sha256'] and final['all_checks_pass'] is True and
        final['checks'] and all(value is True for value in final['checks'].values()),'Exact saved terminal/finalize checks')
    rows=[line.split('|') for line in final['slurm_accounting'].splitlines() if line.split('|')[0]==state['job_id']]
    require(len(rows)==1 and rows[0][1:3]==['COMPLETED','0:0'] and int(rows[0][3])<=minutes*60 and rows[0][4] in ('16384M','16G') and rows[0][5:7]==['8',str(minutes)] and
        final['checks']['no_active_stage_job'] is True,'Saved terminal scheduler/queue receipt, not a new remote query')
    return {'status':'pass','all_independent_checks_pass':True,'phase':phase,'job_id':state['job_id'],'freeze_sha256':state['freeze_sha256'],
        'descriptor_sha256':digest(descriptor_path),'final_audit_sha256':digest(final_path),'parts':physical,'aggregate_zip_bytes':total,
        'files_streamed_and_matched':checked,'saved_scheduler_receipt_verified':True,'new_remote_queries':0,
        'operational_protocol':'delivery_continuation' if continuation else 'original_preflight_protocol','archive_aggregate_cap_bytes':zip_cap}


def main():
    from argparse import ArgumentParser
    parser=ArgumentParser();parser.add_argument('--phase',required=True,choices=['preflight','development','science']);parser.add_argument('--output',required=True)
    parser.add_argument('--config',required=True);parser.add_argument('--certificate',required=True);args=parser.parse_args()
    function={'preflight':audit_preflight,'development':audit_continuation_development,'science':audit_science}[args.phase]
    if args.phase=='science' and load_json(args.config).get('schema_version')=='p5_e66_delivery_continuation_v1':function=audit_continuation_science
    result=function(args.output,args.config)
    Path(args.certificate).write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    keys=('status','scientific_admission_pass','chosen_library_count','episodes','preflight_status') if args.phase=='preflight' else ('status','episodes','property_receipts','source_receipts','adaptive_decisions')
    print(json.dumps({key:result[key] for key in keys}))


if __name__=='__main__':main()
