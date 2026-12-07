"""Independent v2 stage audit: streamed algorithmic replay, never scientific RNG."""
from hashlib import sha256
import json
from pathlib import Path
import numpy as np
from scipy.linalg import cho_factor,cho_solve
from scipy.special import ndtr
ATOL=1e-8
RTOL=1e-7


def expected_stream_seed(library, model, count, phase):
    message=f'planning-v2|2026120702|{library}|{model}|{count}|{phase}'
    return int.from_bytes(sha256(message.encode()).digest()[:8], 'little')


def expected_block_seed(stream, block):
    return int.from_bytes(sha256(f'planning-v2-block|{stream}|{block}'.encode()).digest()[:8], 'little')


def replay_rb_path(prior, actual_ids, actual_y, actual_s, world, path, paired):
    """Verify every retained tail decision with unsimplified Gaussian solves."""
    ids=list(map(int,actual_ids)); y=list(map(float,actual_y)); s=list(map(float,actual_s)) if paired else []
    n=len(prior.y_mean); largest_gap=0.
    for step,candidate in enumerate(map(int,path)):
        require(0<=candidate<n and candidate not in ids,'Unique valid hypothetical synthesis')
        if step or len(path)==1:
            mean,var=block_posterior(prior.ky,prior.ks,prior.kys,prior.y_mean,ids,y,s if paired else None)
            ei=improvement(mean,var,max(y));ei[ids]=-np.inf
            if step:
                gap=float(ei.max()-ei[candidate]);largest_gap=max(largest_gap,gap)
                require(gap<=ATOL+RTOL*abs(float(ei.max())),'Independent RB-tail EI candidate')
        if step==len(path)-1:
            # H1 forces its nominated first action; H>1 tail chose global EI.
            return float(max(y)+ei[candidate]),largest_gap
        ids.append(candidate);y.append(float(world[candidate]))
        if paired:s.append(float(world[n+candidate]))
    raise ValueError('Empty hypothetical horizon')


def moments(values):
    values=np.asarray(values,float)
    mean=values.mean(axis=-1)
    return {'count':values.shape[-1],'mean':mean,'m2':np.sum((values-mean[...,None])**2,axis=-1)}


def merge_moments(left,right):
    if left is None:
        return {key:np.array(value,copy=True) if key!='count' else int(value) for key,value in right.items()}
    n1,n2=int(left['count']),int(right['count']);n=n1+n2
    lm,rm=np.asarray(left['mean']),np.asarray(right['mean']);delta=rm-lm
    return {'count':n,'mean':lm+delta*(n2/n),
            'm2':np.asarray(left['m2'])+np.asarray(right['m2'])+delta**2*(n1*n2/n)}


def loss_upper_from_pairs(pairs,comparison_family):
    from scipy.stats import t
    pairs=np.asarray(pairs,float);n=pairs.shape[-1]
    require(n>=2 and np.isfinite(pairs).all(),'Independent finite antithetic pairs')
    mean=pairs.mean(axis=-1);se=pairs.std(axis=-1,ddof=1)/np.sqrt(n)
    critical=float(t.ppf(1-.05/(comparison_family*3),n-1))
    return {'pairs':n,'mean':mean,'standard_error':se,'critical':critical,'upper':mean+critical*se}

def diagnostic_interval(pair_differences):
    from scipy.stats import t
    values=np.asarray(pair_differences,float)
    require(values.ndim==2 and values.shape[0]==3 and values.shape[1]>=2 and np.isfinite(values).all(),'Three finite diagnostic pair-difference tapes')
    close(values[0]+values[1],values[2],'Dependent diagnostic contrast closure')
    n=values.shape[1];mean=values.mean(axis=1);se=values.std(axis=1,ddof=1)/np.sqrt(n)
    critical=float(t.ppf(1-.05/(2*3*3),n-1))
    return {'independent_pairs':n,'mean':mean,'standard_error':se,'critical':critical,
        'interval':np.stack((mean-critical*se,mean+critical*se),axis=1)}


def require(condition, message):
    if not condition:
        raise ValueError(message)

def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()

def array_digest(values):
    values = np.ascontiguousarray(values)
    prefix = json.dumps({'shape': list(values.shape), 'dtype': str(values.dtype)}, sort_keys=True).encode()
    return sha256(prefix+values.tobytes()).hexdigest()

def close(actual, expected, label):
    require(np.isfinite(actual).all() and np.isfinite(expected).all(), label+': nonfinite')
    require(np.allclose(actual, expected, atol=ATOL, rtol=RTOL), label+': numerical mismatch')

def block_posterior(ky, ks, kys, prior_mean, ids, y, s=None):
    ids = np.asarray(ids, int); y = np.asarray(y, float); prior_mean = np.asarray(prior_mean, float)
    covariance = ky[np.ix_(ids, ids)]; cross = ky[:, ids]; values = y-prior_mean[ids]
    if s is not None:
        ys = kys[np.ix_(ids, ids)]
        covariance = np.block([[covariance, ys], [ys.T, ks[np.ix_(ids, ids)]]])
        cross = np.concatenate((cross, kys[:, ids]), axis=1); values = np.r_[values, np.asarray(s, float)]
    factor = cho_factor(covariance, lower=True)
    mean = prior_mean+cross@cho_solve(factor, values)
    variance = np.diag(ky).copy()-np.sum(cross*cho_solve(factor, cross.T).T, axis=1)
    require(variance.min() >= -ATOL, 'Invalid independent posterior variance')
    variance = np.maximum(variance, 0.); mean[ids] = y; variance[ids] = 0.
    return mean, variance

def improvement(mean, variance, incumbent):
    sd = np.sqrt(np.maximum(variance, 0.)); delta = mean-incumbent
    z = np.divide(delta, sd, out=np.zeros_like(delta), where=sd > 0)
    return np.maximum(np.where(sd > 0, delta*ndtr(z)+sd*np.exp(-z*z/2)/np.sqrt(2*np.pi), np.maximum(delta, 0.)), 0.)

def load_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))

def independent_context(matrices, ids, y, s, paired):
    n = len(matrices['y_mean'])
    covariance = (np.block([[matrices['ky'], matrices['kys']], [matrices['kys'].T, matrices['ks']]])
                  if paired else matrices['ky'].copy())
    prior_mean = np.r_[matrices['y_mean'], np.zeros(n)] if paired else matrices['y_mean'].copy()
    outputs = np.r_[ids, n+np.asarray(ids)] if paired else np.asarray(ids, int)
    values = np.r_[y, s] if paired else np.asarray(y, float)
    factor = cho_factor(covariance[np.ix_(outputs, outputs)], lower=True)
    cross = covariance[:, outputs]
    mean = prior_mean+cross@cho_solve(factor, values-prior_mean[outputs])
    posterior_covariance = covariance-cross@cho_solve(factor, cross.T)
    posterior_covariance = (posterior_covariance+posterior_covariance.T)/2
    mean[outputs] = values; posterior_covariance[outputs, :] = 0.; posterior_covariance[:, outputs] = 0.
    return {'prior_covariance': covariance, 'prior_mean': prior_mean, 'mean': mean,
            'covariance': posterior_covariance, 'outputs': outputs, 'values': values,
            'factor': factor, 'cross': cross, 'ids': np.asarray(ids, int), 'paired': paired,
            'n': n, 'incumbent': float(np.max(y))}

def algorithmic_worlds(context, fantasies, seed):
    """Deterministic replay of algorithm normals, never scientific-library RNG."""
    rng = np.random.Generator(np.random.PCG64(seed))
    normals = rng.normal(size=(fantasies//2, len(context['prior_mean'])))
    normals = np.vstack([normals, -normals])
    factor = context['prior_factor'] if 'prior_factor' in context else np.linalg.cholesky(context['prior_covariance'])
    worlds = context['prior_mean']+normals@factor.T
    residual = context['values'][None, :]-worlds[:, context['outputs']]
    worlds += cho_solve(context['factor'], residual.T).T@context['cross'].T
    worlds[:, context['outputs']] = context['values']
    return worlds

def independent_shortlist(context, region_ids):
    n = context['n']; covariance = context['covariance']; variance = np.diag(covariance)[:n]
    eligible = np.setdiff1d(np.arange(n), context['ids'])
    ei = improvement(context['mean'][:n], variance, context['incumbent'])
    tiny = np.finfo(float).tiny; cross_y = covariance[:n, :n]
    reduction = np.sum(cross_y**2, axis=0)/np.maximum(variance, tiny)
    if context['paired']:
        same_cross = np.diag(covariance[:n, n:])
        residual_cov = covariance[:n, n:]-cross_y*(same_cross/np.maximum(variance, tiny))[None, :]
        residual_var = np.diag(covariance)[n:]-same_cross**2/np.maximum(variance, tiny)
        reduction += np.sum(residual_cov**2, axis=0)/np.maximum(residual_var, tiny)
    def ranked(ids, score):
        return ids[np.lexsort((ids, -score[ids]))]
    values = list(ranked(eligible, ei)[:8])
    for score in (variance, reduction):
        for region in (0, 1):
            values.extend(ranked(eligible[region_ids[eligible] == region], score)[:4])
    unique = list(dict.fromkeys(map(int, values)))
    for candidate in ranked(eligible, ei):
        if len(unique) >= min(24, len(eligible)):
            break
        if int(candidate) not in unique:
            unique.append(int(candidate))
    return np.asarray(sorted(unique[:24]), int)


def checked_path(root,name):
    path=(Path(root)/name).resolve()
    require(path.is_relative_to(Path(root).resolve()),'Saved path escapes output')
    return path


def assert_moments(actual,expected,label):
    require(int(actual['count'])==int(expected['count']),label+' independent-pair count')
    for key in ('mean','m2'):
        a,e=np.asarray(actual[key],float),np.asarray(expected[key],float)
        require(a.shape==e.shape and np.isfinite(a).all(),label+' moment schema')
        require(np.allclose(a,e,rtol=1e-11,atol=1e-12),label+' '+key)


def audit_retained_block(context,prior,phase,block,data_file,candidates,comparisons,losses):
    with np.load(data_file,allow_pickle=False) as archive:data={key:archive[key] for key in archive.files}
    expected={'paths','terminal_utility','candidates','world_ids','conditional_worlds','conditional_worlds_sha256'}
    witness_keys={'candidates','world_ids','conditional_worlds','conditional_worlds_sha256','witness_paths','witness_terminal_utility',
        'audit_scope','full_paths_sha256','full_terminal_returns_sha256','full_worlds_sha256'}
    if set(data)==witness_keys:
        require(str(data['audit_scope'].item())=='two_predeclared_world_rows_only' and
                str(data['full_paths_sha256'].item())==block['paths_sha256'] and
                str(data['full_terminal_returns_sha256'].item())==block['terminal_returns_sha256'] and
                str(data['full_worlds_sha256'].item())==block['worlds_sha256'],'Explicit witness-only scope and full producing-host provenance')
        data={key:data[key] for key in ('candidates','world_ids','conditional_worlds','conditional_worlds_sha256')} | {
            'paths':data['witness_paths'],'terminal_utility':data['witness_terminal_utility']}
    require(set(data)==expected,'Retained phase witness schema')
    pairs=int(block['pairs']);world_ids=np.asarray(data['world_ids'],int)
    require(np.array_equal(data['candidates'],candidates) and np.array_equal(world_ids,[0,pairs]),'Fixed audited actions/raw antithetic pair')
    columns=data['paths'].shape[1];full=columns==2*pairs
    require(columns in (2,2*pairs) and data['paths'].dtype==np.uint16 and data['paths'].shape==(len(candidates),columns,phase['horizon']),
            'Declared full bank or two-world retained path columns')
    require(data['terminal_utility'].shape==(len(candidates),columns) and np.isfinite(data['terminal_utility']).all(),'Retained RB utility shape')
    if full:
        require(array_digest(data['paths'])==block['paths_sha256'] and array_digest(data['terminal_utility'])==block['terminal_returns_sha256'],
                'Complete stored-bank producing-host digests')
    require(array_digest(data['conditional_worlds'])==str(data['conditional_worlds_sha256'].item()),'Saved raw-world-pair byte digest')
    worlds=algorithmic_worlds(context,2*pairs,int(block['seed']))
    close(data['conditional_worlds'],worlds[world_ids],'Independent block-seed/Matheron witness worlds')
    close(data['conditional_worlds'].mean(axis=0),context['mean'],'Antithetic witness center')
    for action,row in enumerate(candidates):
        path=data['paths'][action]
        require(np.all(path<context['n']) and np.all(path[:,0]==row),'Valid forced first hypothetical action')
        full_ids=np.concatenate((np.broadcast_to(context['ids'],(columns,len(context['ids']))),path),axis=1)
        require(np.all(np.diff(np.sort(full_ids,axis=1),axis=1)!=0),'Unique counted hypothetical path')
    if full:
        candidate_pairs=(data['terminal_utility'][:,:pairs]+data['terminal_utility'][:,pairs:])/2
        assert_moments(block['moments'],moments(candidate_pairs),'Retained complete candidate moments')
        if comparisons:
            require(np.array_equal(np.asarray([candidate_pairs[a]-candidate_pairs[b] for a,b in comparisons]),losses),'Retained complete raw pair losses')
    elif comparisons:
        witness_means=data['terminal_utility'].mean(axis=1)
        close(np.asarray([witness_means[a]-witness_means[b] for a,b in comparisons]),losses[:,0],'Saved first antithetic pair loss witness')
    checked=0;gap=0.
    for action in range(len(candidates)):
        for position,world_id in enumerate(world_ids):
            column=int(world_id) if full else position
            expected_value,local_gap=replay_rb_path(prior,context['ids'],context['values'][:len(context['ids'])],
                context['values'][len(context['ids']):] if context['paired'] else None,
                data['conditional_worlds'][position],data['paths'][action,column],context['paired'])
            close(np.asarray(data['terminal_utility'][action,column]),np.asarray(expected_value),'Independent final RB utility witness')
            checked+=len(data['paths'][action,column]);gap=max(gap,local_gap)
    return {'retained_paths_checked_for_legality':int(len(candidates)*columns),'independent_full_block_RB_decisions':checked,
            'maximum_EI_gap':gap,'complete64_world_paths_retained':full,
            'full_world_bank_digest_independently_reconstructed':False,
            'scope':'Saved raw antithetic pair independently replayed; unstored branches only frozen-source/full-producing-host-digest provenance.'}


def audit_phase(folder,name,context,prior,expected_candidates,expected_fantasies,stream_seed,*,comparisons=(),pair_losses=None,payload=None,required_audits=None):
    phase=load_json(Path(folder)/(name+'.json')) if payload is None else payload
    candidates=np.asarray(phase['candidates'],int)
    require(np.array_equal(candidates,expected_candidates),'Registered '+name+' candidate set')
    require(phase['fantasies']==expected_fantasies and phase['stream_seed']==stream_seed and phase['pairs_per_block']==32 and
            phase['horizon']==20-len(context['ids']) and phase['start_pair']==0,'Registered '+name+' stream/horizon')
    count=expected_fantasies//2;blocks=phase['blocks'];require(len(blocks)==count//32,'Complete '+name+' block prefix')
    merged=None;loss_merged=None;audits={int(row['block_id']):row for row in phase['audit_files']};checked=[]
    require(len(audits)==len(phase['audit_files']),'Unique retained audit blocks')
    for index,block in enumerate(blocks):
        require(block['block_id']==index and block['pair_start']==index*32 and block['pairs']==32 and
                block['seed']==expected_block_seed(stream_seed,index) and block['antithetic_order']=='positive_rows_then_negative_rows' and
                block['return_semantics']=='RB_final_expected_confirmed_best','Ordered exact independent blocks')
        require(int(block['moments']['count'])==32 and np.asarray(block['moments']['mean']).shape==(len(candidates),) and
                np.asarray(block['moments']['m2']).shape==(len(candidates),) and np.isfinite(block['moments']['mean']).all() and
                np.isfinite(block['moments']['m2']).all() and np.all(np.asarray(block['moments']['m2'])>=0),'Candidate moment units')
        merged=merge_moments(merged,block['moments'])
        loss_slice=None
        if comparisons:
            loss_slice=pair_losses[:,index*32:(index+1)*32]
            require(array_digest(loss_slice)==block['pair_losses_sha256'],'Loss-prefix byte binding')
            expected=moments(loss_slice);assert_moments(block['loss_moments'],expected,'Independent loss block')
            candidate_means=np.asarray(block['moments']['mean'],float)
            close(np.asarray([candidate_means[a]-candidate_means[b] for a,b in comparisons]),np.asarray(expected['mean']),'Candidate means versus retained pair differences')
            loss_merged=merge_moments(loss_merged,expected)
        else:require(block['loss_moments'] is None,'No invented loss comparisons')
        if index in audits:
            binding=audits[index];data_file=checked_path(folder,binding['path'])
            require(digest(data_file)==binding['sha256'],'Retained block artifact hash')
            checked.append(audit_retained_block(context,prior,phase,block,data_file,candidates,comparisons,loss_slice))
    assert_moments(phase['moments'],merged,'Ordered candidate aggregate')
    if comparisons:assert_moments(loss_merged,moments(pair_losses),'Ordered loss aggregate')
    require(set(audits).issubset(range(len(blocks))),'Audit block outside computed prefix')
    if required_audits is None:
        required_audits=({0,len(blocks)-1} if name!='validation' else {i for i in (0,255,1023,4095) if i<len(blocks)})
    require(set(audits)==required_audits,'All predeclared retained blocks')
    return phase,{'block_count':len(blocks),'independent_pairs':count,'retained_block_audits':checked,
        'candidate_moments_sha256':array_digest(np.asarray(merged['mean'],float))}


def audit_look_certifications(state,fidelities,pair_losses,development):
    looks=(16384,65536,262144);family=10;first={};first_all=None
    require(state['completed'] is True and state['family_size']==family and state['look_fantasies']==list(looks),'Registered completed state/look family')
    require(1<=len(state['looks'])<=3,'Nonempty fixed look prefix')
    require(pair_losses.shape==(len(fidelities),state['actual_validation_independent_pairs']) and
            state['actual_validation_fantasies']==2*pair_losses.shape[1] and np.isfinite(pair_losses).all(),'Complete actual pair-loss tape')
    for index,look in enumerate(state['looks']):
        fantasies=looks[index];n=fantasies//2
        require(look['fantasies']==fantasies and look['completed_block_prefix']==fantasies//64 and n<=pair_losses.shape[1],'Exact registered complete look prefix')
        rows={int(key):value for key,value in look['comparisons'].items()}
        require(set(rows)==set(fidelities),'Every predeclared fidelity comparison')
        for position,fidelity in enumerate(fidelities):
            row=rows[fidelity];loss=pair_losses[position,:n];expected=loss_upper_from_pairs(loss,family)
            require(row['independent_pairs']==n and row['fantasies']==fantasies and row['student_t_df']==n-1 and
                    row['pair_loss_prefix_sha256']==array_digest(loss),'Certified pair prefix binding')
            for key,value in [('mean_reference_minus_production',expected['mean']),('standard_error',expected['standard_error']),
                              ('student_t_critical',expected['critical']),('upper',expected['upper'])]:
                require(np.isclose(float(row[key]),float(value),rtol=1e-11,atol=1e-12),'Independent one-sided validation '+key)
            passed=bool(expected['upper']<=.01)
            require(row['passed'] is passed,'Fixed numerical upper-bound decision')
            if passed and fidelity not in first:first[fidelity]=(row,fantasies//64)
        if len(first)==len(fidelities) and first_all is None:first_all=index
    last=looks[len(state['looks'])-1]
    require(state['actual_validation_fantasies']==last,'No unpublished trailing validation samples')
    require((first_all is None and last==262144) or first_all==len(state['looks'])-1,'Stop only at first complete pass or final nonpass')
    certifications={int(key):value for key,value in state['certifications'].items()}
    require(set(certifications)==set(first),'Exactly first-certified fidelities')
    for fidelity,(row,blocks) in first.items():
        certificate=certifications[fidelity]
        require(certificate['certified_block_prefix']==blocks and all(certificate[key]==value for key,value in row.items()),'Immutable first certification')
    require(state['certified_fidelities']==sorted(first) and state['unpassed_fidelities']==[f for f in fidelities if f not in first] and
            state['all_comparisons_certified'] is (len(first)==len(fidelities)),'State outcome/fidelity classification')
    return {'certified_fidelities':sorted(first),'actual_fantasies':last,'first_certified_pairs':{str(f):first[f][0]['independent_pairs'] for f in first},
            'one_sided_family':family*3,'tolerance':.01}


def ternary_geometry():
    return np.array([[i/25,j/25,(25-i-j)/25] for i in range(26) for j in range(26-i)],float)


def known_initial_ids(base):
    chosen=[int(np.random.Generator(np.random.PCG64(2026120509)).permutation(len(base))[0])]
    distance=np.sqrt(np.sum((base[:,None]-base[None,:])**2,axis=2))
    while len(chosen)<3:
        remaining=np.setdiff1d(np.arange(len(base)),chosen)
        chosen.append(int(remaining[np.argmax(distance[np.ix_(remaining,chosen)].min(axis=1))]))
    return [candidate for row in chosen for candidate in (row,len(base)+row)]


def audit_known_priors(path):
    from types import SimpleNamespace
    with np.load(path,allow_pickle=False) as archive:m={key:archive[key] for key in archive.files}
    base=ternary_geometry();n=702;zero=np.zeros((351,351))
    if 'base_composition' in m:require(np.array_equal(m['base_composition'],base),'Complete public geometry')
    if 'composition' in m:require(np.array_equal(m['composition'],np.vstack((base,base))),'Regional public geometry')
    require(np.array_equal(m['region_ids'],np.r_[np.zeros(351,int),np.ones(351,int)]) and
            np.array_equal(m['y_mean'],np.r_[np.ones(351),np.zeros(351)]),'Fixed region identity/known mean')
    def kernel(length):
        r=np.sqrt(5.)*np.sqrt(np.sum((base[:,None]-base[None,:])**2,axis=2))/length
        return (1+r+r*r/3)*np.exp(-r)+1e-10*np.eye(351)
    kz,ku=kernel(.12),kernel(.45)
    for key,value in [('kz_base',kz),('ku_base',ku),('ky',np.block([[kz+ku,zero],[zero,kz+ku]])),
                      ('ks',np.block([[kz,zero],[zero,kz]])),('kys',np.block([[kz,zero],[zero,zero]]))]:
        close(m[key],value,'Independent registered '+key)
    full=np.block([[m['ky'],m['kys']],[m['kys'].T,m['ks']]])
    for key,value in [('factor_z',m['kz_base']),('factor_u',m['ku_base']),('factor_target',m['ky']),('factor_joint',full)]:
        require(np.array_equal(m[key],np.tril(m[key])) and np.all(np.diag(m[key])>0),'Declared lower factor '+key)
        close(m[key]@m[key].T,value,'Saved factor reconstructs known covariance '+key)
    target=sha256('|'.join(array_digest(value) for value in (np.vstack((base,base)),m['region_ids'],m['y_mean'],m['ky'])).encode()).hexdigest()
    fingerprint=sha256((target+'|'+array_digest(m['ks'])+'|'+array_digest(m['kys'])).encode()).hexdigest()
    prior=SimpleNamespace(y_mean=m['y_mean'],ky=m['ky'],ks=m['ks'],kys=m['kys'],fingerprint=fingerprint,target_fingerprint=target,region_ids=m['region_ids'])
    return m,prior,known_initial_ids(base)


def audit_fields(path,matrices):
    with np.load(path,allow_pickle=False) as archive:f={key:archive[key] for key in archive.files}
    components=[component+'_'+region for region in ('A','B') for component in ('z','u','v')]
    require(set(f)==set(components+['xi_'+key for key in components]+['y','s_near','s_far','s_null']),'Full sealed field/innovation schema')
    for name,value in f.items():
        require(value.dtype==np.float64 and value.shape==((702,) if name in ('y','s_near','s_far','s_null') else (351,)) and
                np.isfinite(value).all(),'Finite float64 field shape')
    for key in components:
        close(f[key],matrices['factor_u' if key.startswith('u_') else 'factor_z']@f['xi_'+key],'Saved latent L@innovation')
    require(np.array_equal(f['y'],np.r_[1.+f['z_A']+f['u_A'],f['z_B']+f['u_B']]) and
            np.array_equal(f['s_near'],np.r_[f['z_A'],f['v_B']]) and np.array_equal(f['s_far'],np.r_[f['v_A'],f['z_B']]) and
            np.array_equal(f['s_null'],np.r_[f['v_A'],f['v_B']]),'Unchanged target/readout law')
    return f


def state_context(matrices,ids,fields,paired):
    context=independent_context(matrices,ids,fields['y'][ids],fields['s_near'][ids] if paired else None,paired)
    context['prior_factor']=matrices['factor_joint' if paired else 'factor_target']
    return context


def audit_screen_state(folder,matrices,prior,fields,initial,*,development,chosen_fantasies=None,expected_ids=None):
    folder=Path(folder);state=load_json(folder/'state_result.json');commit=load_json(folder/'state_commitment.json')
    require(all(state[key]==value for key,value in commit.items() if key!='completed') and commit['completed'] is False,'Original state commitment preserved')
    count,model=state['observed_count'],state['model'];paired=model=='near'
    require(model in ('composition','near') and state['prior_sha256']==prior.fingerprint and state['development'] is development and
            state['production_policy']==REPAIR_POLICY,'Registered repaired state model/prior/stage/policy')
    require(chosen_fantasies in (None,2048),'No alternative production fidelity')
    ids=list(initial)
    if expected_ids is None:
        while len(ids)<count:
            mean,var=block_posterior(prior.ky,prior.ks,prior.kys,prior.y_mean,ids,fields['y'][ids],fields['s_near'][ids] if paired else None)
            ei=improvement(mean,var,float(fields['y'][ids].max()));ei[ids]=-np.inf;ids.append(int(np.argmax(ei)))
    else:ids=list(expected_ids)
    context=state_context(matrices,ids,fields,paired)
    require(len(ids)==count and state['observed_candidates']==ids and state['observed_outputs']==context['outputs'].tolist() and
            state['observed_values']==context['values'].tolist(),'Acquired-only state history/data')
    library=state['library_seed'];fidelities=[2048]
    nominees={int(k):v for k,v in state['production_nominees'].items()}
    require(set(nominees)=={2048},'Exactly one repaired production nominee')
    production=load_json(folder/'production.json')
    pa=audit_planning_metadata(folder,production,nominees[2048],production['audit_files'],context,prior,2048,library,model)
    with np.load(checked_path(folder,production['numerical_tables']['path']),allow_pickle=False) as archive:
        production_fine=archive['fine_candidates']
    available=np.setdiff1d(np.arange(702),ids)
    broad,ba=audit_phase(folder,'broad',context,prior,available,512,expected_stream_seed(library,model,count,'broad'))
    rank=available[np.lexsort((available,-np.asarray(broad['moments']['mean'])))];fine_ids=np.array(sorted(set(rank[:16])|set(production_fine.tolist())),int)
    fine,fa=audit_phase(folder,'fine',context,prior,fine_ids,4096,expected_stream_seed(library,model,count,'fine'))
    reference=int(fine_ids[np.argmax(fine['moments']['mean'])]);seal_path=folder/'nominees_before_validation.json';seal=load_json(seal_path)
    require(digest(seal_path)==state['nomination_commitment_sha256'] and {int(k):v for k,v in seal['production_nominees'].items()}==nominees and
            seal['fine_reference_nominee']==reference and seal['fine_candidates']==fine_ids.tolist() and seal['validation_not_opened'] is True and
            seal['return_semantics']=='RB_final_expected_confirmed_best' and seal['production_policy']==REPAIR_POLICY and
            seal['production_fine_candidates']==production_fine.tolist(),'Nominations and complete refinement union sealed before independent validation')
    for phase in ('production_coarse','production_fine','broad','fine'):
        require(seal[phase+'_stream_seed']==expected_stream_seed(library,model,count,phase),'Independent phase seed commitment')
    require(state['reference_nominee']==reference,'Saved reference nominee')
    with np.load(folder/'validation_pair_losses.npz',allow_pickle=False) as archive:
        require(set(archive.files)=={'fidelity','pair_losses','validation_candidates'},'Pair loss artifact schema')
        require(np.array_equal(archive['fidelity'],fidelities),'No heldout alternative-fidelity evaluation')
        losses=archive['pair_losses'];actions=archive['validation_candidates']
    expected_actions=np.array(sorted(set(nominees.values())|{reference}),int)
    require(np.array_equal(actions,expected_actions) and losses.dtype==np.float64,'Fixed validation action/comparison tape')
    ref_position=int(np.flatnonzero(actions==reference)[0]);comparisons=[(ref_position,int(np.flatnonzero(actions==nominees[2048])[0]))]
    _,va=audit_phase(folder,'validation',context,prior,actions,state['actual_validation_fantasies'],
        expected_stream_seed(library,model,count,'validation'),comparisons=comparisons,pair_losses=losses)
    look_audit=audit_look_certifications(state,fidelities,losses,development)
    return state,{'model':model,'observed_count':count,'library_seed':library,'development':development,
        'phases':{'production':pa,'broad':ba,'fine':fa,'validation':va},'certification':look_audit}


REPAIR_POLICY={'id':'allpool64-k16-fine2048','coarse_fantasies':64,'refinement_candidates':16,'fine_fantasies':2048,
    'mean_slots':8,'optimistic_slots':6,'paired_SE_multiplier':2.,'SE_reference':'coarse_mean_leader',
    'anchors':['current_EI_max','global_legitimate_receipt_IVR_max'],'tie_policy':'lowest_global_ID',
    'fill':'coarse_mean_order','terminal_boundary':'exact_all_eligible_EI','tail':'all_eligible_full_remaining_to20',
    'return_semantics':'RB_final_expected_confirmed_best'}


def independent_ivr(context):
    n=context['n'];q=context['covariance'];v=np.diag(q)[:n];tiny=np.finfo(float).tiny
    cross=q[:n,:n];reduction=np.sum(cross*cross,axis=0)/np.maximum(v,tiny)
    if context['paired']:
        same=np.diag(q[:n,n:]);residual=q[:n,n:]-cross*(same/np.maximum(v,tiny))[None,:]
        sv=np.diag(q)[n:]-same*same/np.maximum(v,tiny)
        reduction+=np.sum(residual*residual,axis=0)/np.maximum(sv,tiny)
    return reduction


def independent_refinement(candidates,means,difference_mean,difference_SE,ei_anchor,ivr_anchor):
    candidates=np.asarray(candidates,int);means=np.asarray(means,float);optimistic=np.asarray(difference_mean)+2*np.asarray(difference_SE)
    by_mean=sorted(range(len(candidates)),key=lambda i:(-means[i],int(candidates[i])))
    by_opt=sorted(range(len(candidates)),key=lambda i:(-optimistic[i],int(candidates[i])))
    chosen=set(map(int,candidates[by_mean[:8]]))|set(map(int,candidates[by_opt[:6]]))|{int(ei_anchor),int(ivr_anchor)}
    for index in by_mean:
        if len(chosen)>=min(16,len(candidates)):break
        chosen.add(int(candidates[index]))
    return np.asarray(sorted(chosen),int),int(candidates[by_mean[0]])


def audit_repaired_witness(folder,binding,block,context,prior,expected_candidates,*,all_candidates=None,tables=None):
    path=checked_path(folder,binding['path']);require(digest(path)==binding['sha256'],'Predeclared repaired-policy witness file')
    with np.load(path,allow_pickle=False) as archive:data={key:archive[key] for key in archive.files}
    keys={'world_ids','conditional_worlds','conditional_worlds_sha256','candidates','paths','terminal_utility'}
    extras={'all_candidates','all_antithetic_pair_mean_utilities'} if all_candidates is not None else set()
    if 'witness_paths' in data:
        declared={'world_ids','conditional_worlds','conditional_worlds_sha256','candidates','witness_paths','witness_terminal_utility',
            'audit_scope','full_paths_sha256','full_terminal_returns_sha256','full_worlds_sha256'}|extras
        require(set(data)==declared and str(data['audit_scope'].item())=='two_predeclared_world_rows_only' and
                str(data['full_paths_sha256'].item())==block['paths_sha256'] and
                str(data['full_terminal_returns_sha256'].item())==block['terminal_returns_sha256'] and
                str(data['full_worlds_sha256'].item())==block['worlds_sha256'],'Explicit repaired raw-pair scope and full producing-host provenance')
        data={key:data[key] for key in {'world_ids','conditional_worlds','conditional_worlds_sha256','candidates'}|extras}|{
            'paths':data['witness_paths'],'terminal_utility':data['witness_terminal_utility']}
    keys|=extras
    require(set(data)==keys and np.array_equal(data['candidates'],expected_candidates) and np.array_equal(data['world_ids'],[0,32]),'Fixed repaired-policy raw pair/action subset')
    q=len(expected_candidates);h=20-len(context['ids'])
    require(data['paths'].dtype==np.uint16 and data['paths'].shape==(q,2,h) and data['terminal_utility'].shape==(q,2),'Two-world repaired-policy witness shape')
    require(array_digest(data['conditional_worlds'])==str(data['conditional_worlds_sha256'].item()),'Repaired-policy witness world bytes')
    worlds=algorithmic_worlds(context,64,int(block['seed']))[[0,32]];close(data['conditional_worlds'],worlds,'Repaired-policy block normal/Matheron replay')
    if all_candidates is not None:
        pairs=data['all_antithetic_pair_mean_utilities'];require(np.array_equal(data['all_candidates'],all_candidates) and
            pairs.shape==(len(all_candidates),32) and pairs.dtype==np.float64 and np.isfinite(pairs).all(),'Complete coarse antithetic pair-mean matrix')
        measured=moments(pairs);close(measured['mean'],tables['coarse_mean'],'All-candidate coarse means from saved32 pairs')
        close(measured['m2'],tables['coarse_m2'],'All-candidate coarse M2 from saved32 pairs')
        leader=int(np.lexsort((all_candidates,-measured['mean']))[0]);differences=pairs-pairs[leader]
        close(differences.mean(axis=1),tables['paired_difference_mean'],'Paired coarse mean differences')
        close(differences.std(axis=1,ddof=1)/np.sqrt(32),tables['paired_difference_SE'],'Paired coarse ranking MCSE')
        for position,candidate in enumerate(expected_candidates):
            source=int(np.flatnonzero(all_candidates==candidate)[0]);close(np.asarray(data['terminal_utility'][position].mean()),np.asarray(pairs[source,0]),'Coarse raw-pair utility links to full pair matrix')
    checked=0
    for i,candidate in enumerate(expected_candidates):
        for column in (0,1):
            require(int(data['paths'][i,column,0])==candidate,'Forced repaired-policy witness first action')
            value,_=replay_rb_path(prior,context['ids'],context['values'][:len(context['ids'])],context['values'][len(context['ids']):] if context['paired'] else None,
                data['conditional_worlds'][column],data['paths'][i,column],context['paired'])
            close(np.asarray(value),np.asarray(data['terminal_utility'][i,column]),'Independent repaired-policy full-horizon RB witness')
            checked+=h
    return {'saved_paths':2*q,'independent_full_block_RB_decisions':checked,'complete_coarse_pair_matrix_checked':all_candidates is not None,
        'unstored64_world_bank_independently_reconstructed':False}


def audit_planning_metadata(folder,metadata,chosen,audit_files,context,prior,fantasies,library,model,*,require_audit=True):
    count=len(context['ids']);n=context['n'];available=np.setdiff1d(np.arange(n),context['ids'])
    ei=improvement(context['mean'][:n],np.diag(context['covariance'])[:n],context['incumbent']);ei_choice=int(available[np.argmax(ei[available])])
    if count==19:
        require(chosen==ei_choice and metadata['criterion']=='exact_terminal_EI' and metadata['ei_candidate']==ei_choice and not audit_files,'Exact final counted assay EI boundary')
        return {'terminal_exact_EI':True}
    ivr=independent_ivr(context);ivr_choice=int(available[np.argmax(ivr[available])])
    require(fantasies==2048 and metadata['criterion']=='full_remaining_horizon_EI_base_rollout' and metadata['production_policy']==REPAIR_POLICY and
            metadata['return_semantics']=='RB_final_expected_confirmed_best' and metadata['fantasies']==2048 and metadata['ei_candidate']==ei_choice and metadata['IVR_candidate']==ivr_choice and
            metadata['independent_coarse_pairs']==32 and metadata['independent_fine_pairs']==1024,'Fixed all-pool repaired policy and acquired-only anchors')
    descriptor=metadata['numerical_tables'];path=checked_path(folder,descriptor['path']);require(digest(path)==descriptor['sha256'],'Pre-query lossless policy tables')
    with np.load(path,allow_pickle=False) as archive:t={key:archive[key] for key in archive.files}
    expected={'coarse_candidates','coarse_mean','coarse_m2','paired_difference_mean','paired_difference_SE','optimistic_score','fine_candidates','fine_mean','fine_m2','fine_block_mean','fine_block_m2'}
    require(set(t)==expected and np.array_equal(t['coarse_candidates'],available),'Complete eligible-domain coarse screening')
    for key in expected-{'coarse_candidates','fine_candidates'}:require(t[key].dtype==np.float64 and np.isfinite(t[key]).all(),'Lossless finite policy-table array '+key)
    for key in ('coarse_mean','coarse_m2','paired_difference_mean','paired_difference_SE','optimistic_score'):require(t[key].shape==(len(available),),'Coarse table dimension')
    require(np.all(t['coarse_m2']>=0) and np.all(t['paired_difference_SE']>=0),'Nonnegative coarse uncertainty')
    leader_pos=int(np.lexsort((available,-t['coarse_mean']))[0]);close(t['paired_difference_mean'],t['coarse_mean']-t['coarse_mean'][leader_pos],'Coarse mean difference identity')
    close(t['optimistic_score'],t['paired_difference_mean']+2*t['paired_difference_SE'],'Paired-MC optimistic heuristic')
    marginal_SE=np.sqrt(t['coarse_m2']/31/32);diff_SE=t['paired_difference_SE']
    require(np.all(diff_SE+1e-10>=np.abs(marginal_SE-marginal_SE[leader_pos])) and
            np.all(diff_SE<=marginal_SE+marginal_SE[leader_pos]+1e-10),'Paired versus marginal uncertainty covariance bounds')
    fine,leader=independent_refinement(available,t['coarse_mean'],t['paired_difference_mean'],t['paired_difference_SE'],ei_choice,ivr_choice)
    require(metadata['coarse_leader']==leader and np.array_equal(t['fine_candidates'],fine) and metadata['fine_candidates']==fine.tolist(),'Exact fixed16 union, fill and tie rules')
    k=len(fine);require(t['fine_mean'].shape==t['fine_m2'].shape==(k,) and t['fine_block_mean'].shape==t['fine_block_m2'].shape==(32,k) and
            np.all(t['fine_m2']>=0) and np.all(t['fine_block_m2']>=0),'Independent2048-world fine moments')
    merged=None
    for i in range(32):merged=merge_moments(merged,{'count':32,'mean':t['fine_block_mean'][i],'m2':t['fine_block_m2'][i]})
    assert_moments({'count':1024,'mean':t['fine_mean'],'m2':t['fine_m2']},merged,'Ordered fine moment aggregation')
    require(chosen==int(fine[np.argmax(t['fine_mean'])]) and metadata['exact_argmax_tie_count']==int(np.sum(t['fine_mean']==t['fine_mean'].max())),'Exact final fine-value selection/ties')
    if 'arrays' in descriptor:
        require(set(descriptor['arrays'])==set(t),'Every policy table bound before query')
        for key,array in t.items():require(descriptor['arrays'][key]=={'dtype':str(array.dtype),'shape':list(array.shape),'sha256':array_digest(array)},'Per-array policy commitment')
    blocks={}
    for phase,label,total in [('production_coarse','coarse',1),('production_fine','fine',32)]:
        seed=expected_stream_seed(library,model,count,phase);require(metadata[label+'_stream_seed']==seed,'Independent repaired-policy phase seed')
        sequence=metadata[label+'_blocks'];require(len(sequence)==total,'Complete repaired-policy block prefix')
        for i,row in enumerate(sequence):
            require(row['block_id']==i and row['pair_start']==i*32 and row['pairs']==32 and row['seed']==expected_block_seed(seed,i) and
                    row['antithetic_order']=='positive_rows_then_negative_rows' and row['return_semantics']=='RB_final_expected_confirmed_best','Ordered lean repaired-policy block provenance')
            for key in ('paths_sha256','terminal_returns_sha256','worlds_sha256'):require(isinstance(row[key],str) and len(row[key])==64,'Full producing-host digest provenance')
            blocks[label+'-'+str(i)]=row
    bindings={str(row.get('id',row.get('block_id',row.get('block')))):row for row in audit_files}
    require(len(bindings)==len(audit_files) and set(bindings)==({'coarse-0','fine-0','fine-31'} if require_audit else set()),'Predetermined repaired-policy witness blocks')
    witnesses=[];ids=sorted(set([leader,chosen,ei_choice,ivr_choice]+available[:3].tolist()))
    for label,binding in bindings.items():
        is_coarse=label=='coarse-0';expected_ids=np.asarray(ids if is_coarse else [value for value in ids if value in fine],int)
        witnesses.append(audit_repaired_witness(folder,binding,blocks[label],context,prior,expected_ids,
            all_candidates=available if is_coarse else None,tables=t))
    return {'coarse_candidates':len(available),'fine_candidates':fine.tolist(),'coarse_leader':leader,'chosen':chosen,
        'all_candidate_selection_tables_verified':True,'retained_witnesses':witnesses,
        'paired_MCScreen_is_not_a_formal_UCB_guarantee':True}


def audit_rollout_history(folder,matrices,prior,fields,initial,fantasies,library,model):
    folder=Path(folder);seal=load_json(folder/'history_prefix_seal.json');ids=list(initial);evidence=[]
    require(len(seal)==6,'Six recorded rollout-context decisions')
    for count,binding in zip(range(6,12),seal):
        require(binding['path']==f'count-{count}-before-query.json','Ordered heldout rollout history')
        path=checked_path(folder,binding['path']);require(digest(path)==binding['sha256'],'History prefix commitment')
        row=load_json(path);paired=model=='near'
        require(row['observed_candidates']==ids and row['observed_y']==fields['y'][ids].tolist() and
                row['observed_s']==(fields['s_near'][ids].tolist() if paired else None) and
                row['unselected_actual_characterization_available'] is False,'Acquired-only rollout-history observations')
        context=state_context(matrices,ids,fields,paired);chosen=row['selected_candidate']
        require(chosen not in ids and 0<=chosen<702,'Unique rollout-history synthesis')
        evidence.append(audit_planning_metadata(folder,row['planning'],chosen,row['audit_files'],context,prior,fantasies,library,model))
        ids.append(chosen)
    return ids,evidence


def audit_profile(profile_path,implementation):
    profile=profile_path if isinstance(profile_path,dict) else load_json(profile_path)
    arms=('composition_ei','joint_near_ei','composition_rollout','joint_near_rollout')
    require(profile['completed'] is True and profile['workers']==8 and profile['copies_per_arm']==8 and profile['pool_size']==702 and
            profile['all_source_pins_unchanged'] is True and profile['implementation_sha256_before']==profile['implementation_sha256_after']==implementation,
            'Complete source-bound target profile protocol')
    require(profile['profiled_fidelities']==[2048] and profile['resource_admission_mode']=='target_only_all_pool_coarse_refine' and
            {int(key) for key in profile['by_fidelity']}=={2048},'Fixed target-only fidelity; no local mask')
    require(profile['completed_arm_rejection_rule']=='P32>6600 OR elapsedStage+remainingNumericalBound+P32>12000','Prospective combined resource censor')
    row=profile['by_fidelity'].get('2048',profile['by_fidelity'].get(2048));times=row['four_arm_service_wall_seconds']
    complete=row['completed_arms'];unrun=row['unrun_arms'];partial=bool(unrun)
    require(1<=len(complete)<=4 and complete==list(arms[:len(complete)]) and unrun==list(arms[len(complete):]) and
            set(times)==set(complete),'Ordered completed arms and explicit unrun timing copies')
    require(row['full_four_arm_measurement_complete'] is (not partial) and row['resource_rejected_after_completed_arms'] is partial and
            row['projection_is_lower_bound'] is partial,'Partial timing cannot approve a cohort')
    measurements=profile['measurements'];require(len(measurements)==len(complete),'One eight-copy measurement per completed arm')
    for arm,measurement in zip(complete,measurements):
        wall=measurement['batch_wall_seconds'];service=measurement['effective_eight_CPU_service_wall_seconds_per_episode']
        require(measurement['arm']==arm and measurement['fantasies']==2048 and measurement['copies']==measurement['completed_episodes']==8 and
                np.isfinite(wall) and wall>0 and np.isclose(service,wall/8,rtol=1e-12,atol=1e-12) and
                np.isclose(times[arm],service,rtol=1e-12,atol=1e-12),'Measured complete eight-copy service contribution')
    total=sum(times.values());bound=profile['remaining_numerical_bound_seconds']
    require(np.isfinite(bound) and bound>0 and row['remaining_numerical_bound_seconds']==bound,'Fixed remaining numerical bound')
    for key in ('sum_four_arm_service_wall_seconds','sum_completed_arm_service_wall_seconds'):
        require(np.isclose(row[key],total,rtol=1e-12,atol=1e-12),'Completed service sum')
    projection={};combined={}
    for libraries in (32,64):
        projection[libraries]=120+1.25*libraries*total
        stored=row['projected_science_seconds'].get(str(libraries),row['projected_science_seconds'].get(libraries))
        combined[libraries]=row['combined_stage_lower_bound_seconds'].get(str(libraries),row['combined_stage_lower_bound_seconds'].get(libraries))
        require(np.isclose(stored,projection[libraries],rtol=1e-12,atol=1e-10) and np.isfinite(combined[libraries]) and
                combined[libraries]>=bound+projection[libraries],'Combined stage and target study lower bounds')
    require(not partial or projection[32]>6600 or combined[32]>12000,'Partial measurement must already prove combined infeasibility')
    require(0<profile['aggregate_peak_rss_bytes']<=12*1024**3 and 0<profile['elapsed_seconds']<=12600,'Target timing resource safety')
    return {'projections':projection,'complete':not partial,'numerical_bound':bound,'combined_lower_bounds':combined}


def profile_alias_map(root,aliases):
    root=Path(root).resolve();physical={path.relative_to(root).as_posix():path for path in root.rglob('*') if path.is_file()}
    names=[row['path'] for row in aliases]
    require(len(names)==len(set(names)),'Unique logical profile aliases')
    resolved=dict(physical)
    for row in aliases:
        original=checked_path(root,row['path']);canonical=checked_path(root,row['canonical_path'])
        require(row['path']!='production_profile.json' and original!=canonical and not original.exists() and
                row['canonical_path'] not in names and canonical.is_file(),'One-hop immutable physical profile canonical target')
        require(digest(canonical)==row['sha256'] and canonical.stat().st_size==row['bytes'],'Exact profile alias bytes/digest')
        resolved[row['path']]=canonical
    return resolved


def audit_profile_aliases(profile_path):
    profile_path=Path(profile_path);root=profile_path.parent.resolve();profile=load_json(profile_path)
    resolved=profile_alias_map(root,profile['artifact_aliases'])
    def lookup(path):
        logical=Path(path).resolve().relative_to(root).as_posix()
        require(logical in resolved,'Every logical timing-copy artifact is reconstructible')
        return resolved[logical]
    seed=902612075003;require(profile['fixture_library_seed']==seed,'Fixed target-profile fake namespace')
    source=lookup(root/'profile_source_fields.npz');source_sha=digest(source)
    with np.load(source,allow_pickle=False) as archive:fields={key:archive[key] for key in ('y','s_near')}
    require(all(value.dtype==np.float64 and value.shape==(702,) and np.isfinite(value).all() for value in fields.values()),'Profile source readout schema')
    row=profile['by_fidelity'].get('2048',profile['by_fidelity'].get(2048));copies=0;receipts=0
    for arm in row['completed_arms']:
        paired=arm.startswith('joint_near');planning=arm.endswith('rollout')
        for copy in range(8):
            prefix=root/f'F2048-{arm}-copy{copy}';folder=prefix/f'episodes/{seed}-{arm}'
            require(digest(lookup(prefix/'evaluator_only/profile_source_fields.npz'))==source_sha,'Exact logical timing-copy source')
            record=load_json(lookup(folder/'sealed_episode_summary.json'));logical_history=folder/'history.json'
            history_path=lookup(logical_history);history=load_json(history_path)
            require(record['library_seed']==seed and record['arm']==arm and record['property_count']==record['experiments_used']==20 and
                    record['characterization_count']==(20 if paired else 0) and record['history_sha256']==digest(history_path) and
                    record['sourcefieldhash']==source_sha and record['elapsed_seconds']>0,'Eight unique completed timing receipts retained')
            decisions,_=resolve_canonical_decisions(history,logical_history,resolve_path=lookup)
            require(len(history['events'])==20 and len(history['observed_candidates'])==len(set(history['observed_candidates']))==20 and
                    [event['candidate'] for event in history['events']]==history['observed_candidates'],'Complete logical timing histories')
            for index,event in enumerate(history['events']):
                candidate=event['candidate'];receipt=event['observation_receipt']
                require(0<=candidate<702 and event['experiment_index']==index+1 and event['observed_y']==float(fields['y'][candidate]) and
                        receipt['source_fields_sha256']==source_sha and receipt['y_value_sha256']==array_digest(np.array([fields['y'][candidate]])),
                        'Exact paid profile-property receipt')
                require(event['characterization_observed'] is paired and (not paired or event['observed_s']==float(fields['s_near'][candidate])),
                        'Paid profile-structure channel')
                if index>=6:require(event['decision_sha256']==decisions[index-6]['decision_sha256'],'Profile receipt follows canonical commitment')
            require(lookup(folder/'forecasts.npz').is_file(),'Logical full-precision timing forecasts retained')
            if planning:
                for count in (6,12,18):
                    for block in ('coarse-0','fine-0','fine-31'):
                        require(lookup(folder/f'planning-audit-{count}-{block}.npz').is_file(),'Logical repaired profile fantasy audits retained')
                for count in range(6,19):require(lookup(folder/f'policy-tables-{count}.npz').is_file(),'Logical complete repaired policy tables retained')
            copies+=1;receipts+=20
    return {'alias_count':len(profile['artifact_aliases']),'physical_files':len({path for path in resolved.values()}),
        'logical_files':len(resolved),'completed_timing_episodes':copies,'property_receipts':receipts,
        'scope':'One-hop exact-byte reconstruction of all declared aliases and all eight logical copies per completed arm; receipt/commitment continuity, no redundant full-GP replay of timing copies.'}


def audit_cohort_admission(decisions,profile_info,max_science_libraries_by_io=32):
    require(max_science_libraries_by_io==32,'Prospective combined-output cohort cap')
    require({int(key) for key in decisions}=={32,64},'Both prospective cohort choices reported')
    elapsed=[];eligible=[]
    for libraries in (64,32):
        row=decisions.get(str(libraries),decisions.get(libraries));predicted=profile_info['projections'][libraries]
        require(np.isclose(row['projected_rehearsal_seconds'],predicted,rtol=1e-12,atol=1e-10),'Cohort target projection')
        combined=row['combined_worst_case_seconds'];delta=combined-profile_info['numerical_bound']-predicted
        require(np.isfinite(delta) and delta>=0,'Profile elapsed admission snapshot')
        require(row['io_admissible'] is (libraries<=max_science_libraries_by_io) and
                row['exclusion_reason']==(None if libraries<=max_science_libraries_by_io else 'prospective_combined_IO_bound'),
                'Prospective IO exclusion is distinct from target runtime')
        expected=bool(libraries<=max_science_libraries_by_io and profile_info['complete'] and predicted<=6600 and combined<=12000)
        require(row['eligible'] is expected,'Complete profile plus combined-budget admission')
        if expected:eligible.append(libraries)
        elapsed.append(delta)
    require(np.isclose(elapsed[0],elapsed[1],rtol=1e-10,atol=1e-6),'One common pre-DEV elapsed admission snapshot')
    return (eligible[0] if eligible else None),float(elapsed[0])


def audit_manifest(output,config_path):
    output=Path(output).resolve();config_path=Path(config_path).resolve();config=load_json(config_path)
    manifest_path=output/'artifact_manifest.json';manifest=load_json(manifest_path)
    require(manifest['config_sha256']==digest(config_path) and manifest['implementation_sha256']==config['implementation_sha256'] and
            manifest['input_sha256']==config['inputs_sha256'] and manifest['completed_episodes']==config['expected_episodes'] and
            manifest['new_physical_measurements']==0,'Manifest/config/provenance/count binding')
    for name,item in manifest['artifacts'].items():
        path=checked_path(output,name)
        require(digest(path)==item['sha256'] and path.stat().st_size==item['bytes'],'Exact artifact '+name)
    require({path.relative_to(output).as_posix() for path in output.rglob('*') if path.is_file()}==
            set(manifest['artifacts'])|{'artifact_manifest.json','execution_environment.json'},'Exact output inventory')
    environment=load_json(output/'execution_environment.json')
    require(environment['artifact_manifest_sha256']==digest(manifest_path) and environment['worker_processes_maximum']==8 and
            environment['BLAS_threads_per_process']==1 and 0<environment['aggregate_peak_rss_bytes']<=12*1024**3,'Environment/resource binding')
    for name,expected in config['implementation_sha256'].items():
        require(digest(config_path.parent/name)==expected,'Frozen runtime source '+name)
    for name,expected in config['inputs_sha256'].items():
        require(digest(checked_path(config_path.parent,name))==expected,'Frozen stage input '+name)
    limit={'diagnostic':2400,'validation':12600,'science':7200}[config['phase']]
    require(0<environment['elapsed_seconds']<=limit,'Stage worker elapsed bound')
    return config,manifest,environment


def audit_rehearsal(proof_path,implementation,settings,libraries,snapshot_sha,maximum_elapsed):
    proof_path=Path(proof_path);proof=load_json(proof_path);folder=proof_path.parent;output=folder/'output'
    require(proof['completed'] is True and proof['complete_full_cohort_rehearsal'] is True and
            proof['chosen_shape']=={'pool_size':702,'library_count':libraries,'starts':1} and
            proof['library_count']==libraries and proof['fantasies']==2048 and
            proof['completed_episodes']==proof['expected_episodes']==4*libraries,'Complete same-cohort target rehearsal')
    require(proof['implementation_sha256_before']==proof['implementation_sha256_after']==proof['implementation_sha256']==implementation and
            proof['settings']==settings and proof['validation_summary_sha256']==snapshot_sha,'Rehearsal source and immutable numerical snapshot')
    require(proof['maximum_elapsed_seconds']==maximum_elapsed and 0<maximum_elapsed<=6600 and
            proof['temporary_size_zip_retained'] is False and len(proof['temporary_size_zip_sha256'])==64,'Rehearsal elapsed criterion and temporary ZIP provenance')
    require(all(np.isfinite(proof[key]) and proof[key]>0 for key in ('elapsed_seconds','aggregate_peak_rss_bytes','output_upper_bound_bytes','zip_upper_bound_bytes')),
            'Finite positive rehearsal resource measurements')
    passed=bool(proof['elapsed_seconds']<=maximum_elapsed and proof['aggregate_peak_rss_bytes']<=12*1024**3 and
                proof['output_upper_bound_bytes']<=256*1024**2 and proof['zip_upper_bound_bytes']<=256*1024**2)
    require(proof['all_resource_checks_pass'] is passed,'Independent rehearsal resource classification')
    actual=sum(path.stat().st_size for path in folder.rglob('*') if path.is_file())
    require(actual<=proof['output_upper_bound_bytes'] and proof['output_upper_bound_bytes']-actual<=65536,'Measured complete rehearsal raw tree plus metadata allowance')
    minimal={'implementation_sha256':implementation,'inputs_sha256':{}}
    manifest=load_json(output/'artifact_manifest.json');environment=load_json(output/'execution_environment.json')
    require(manifest['implementation_sha256']==implementation and manifest['input_sha256']=={} and
            manifest['config_sha256']==sha256(json.dumps(minimal,sort_keys=True).encode()).hexdigest() and
            manifest['completed_episodes']==4*libraries and manifest['new_physical_measurements']==0,'Inner rehearsal manifest/config/count lineage')
    for name,binding in manifest['artifacts'].items():
        path=checked_path(output,name)
        require(digest(path)==binding['sha256'] and path.stat().st_size==binding['bytes'],'Exact inner rehearsal artifact '+name)
    require({path.relative_to(output).as_posix() for path in output.rglob('*') if path.is_file()}==
            set(manifest['artifacts'])|{'artifact_manifest.json','execution_environment.json'},'Exact inner rehearsal inventory')
    require(environment['artifact_manifest_sha256']==digest(output/'artifact_manifest.json') and environment['worker_processes_maximum']==8 and
            environment['BLAS_threads_per_process']==1 and 0<environment['aggregate_peak_rss_bytes']<=proof['aggregate_peak_rss_bytes'] and
            0<environment['elapsed_seconds']<=proof['elapsed_seconds'],'Inner runtime and full measured rehearsal')
    details=audit_study_payload(output,libraries,2048,902612075000)
    return proof,{'all_resource_checks_pass':passed,'full_rehearsal_sha256':digest(proof_path),**details,
        'temporary_size_ZIP_scope':'Producing-host size/hash provenance; temporary archive not retained or independently recreated.'}


def diagnostic_seed(master,state_sha,phase):
    return int.from_bytes(sha256(f'E65-diagnostic|{master}|{state_sha}|{phase}'.encode()).digest()[:8],'little')


def audit_diagnostic(output,config_path):
    output=Path(output).resolve();config_path=Path(config_path).resolve();config,manifest,environment=audit_manifest(output,config_path);bundle=config_path.parent
    require(config['phase']=='diagnostic' and config['library_count']==config['expected_episodes']==0,'Saved-state diagnostic only')
    binding=config['stage_binding'];proof_path=checked_path(bundle,binding['resource_profile_path']);proof=load_json(proof_path)
    require(digest(proof_path)==binding['resource_profile_sha256'] and proof['implementation_sha256']==config['implementation_sha256'] and
            proof['all_resource_checks_pass'] is True and proof['new_scientific_fields_generated']==0 and
            0<proof['conservative_runtime_seconds']<=2100 and 0<proof['aggregate_peak_rss_bytes']<=12*1024**3 and
            0<proof['output_upper_bound_bytes']<=256*1024**2 and 0<proof['zip_upper_bound_bytes']<=128*1024**2,
            'Frozen bounded diagnostic resource proof')
    names={'E64_known_priors.npz','E64_comp12_state.json','E64_comp12_production.json','E64_near6_state.json',
        'E64_artifact_manifest.json','E64_validation_audit.json','saved_input_provenance.json'}
    require(set(config['inputs_sha256'])=={'data/'+name for name in names},'Exact saved-prior/acquired-label diagnostic allowlist')
    prior_keys={'base_composition','region_ids','y_mean','ky','ks','kys','factor_target','factor_joint','kz_base','ku_base','factor_z','factor_u'}
    prior_path=bundle/'data/E64_known_priors.npz'
    with np.load(prior_path,allow_pickle=False) as archive:require(set(archive.files)==prior_keys,'Public priors only; no hidden truth arrays')
    matrices,prior,initial=audit_known_priors(prior_path)
    source=load_json(bundle/'data/E64_artifact_manifest.json');old_audit=load_json(bundle/'data/E64_validation_audit.json');provenance=load_json(bundle/'data/saved_input_provenance.json')
    require(old_audit['audit_integrity_verified'] is True and old_audit['validation_manifest_sha256']==digest(bundle/'data/E64_artifact_manifest.json')==
            provenance['source_manifest_sha256'] and provenance['source_experiment']==64 and provenance['includes_unobserved_scientific_truth'] is False,
            'Audited Experiment64 saved-input lineage')
    require(set(provenance['files'])=={'E64_known_priors.npz','E64_comp12_state.json','E64_comp12_production.json','E64_near6_state.json'},'Exactly four archived data packets')
    for name,binding in provenance['files'].items():
        path=bundle/'data'/name;original=source['artifacts'][binding['source_relative_path']]
        require(binding['source_experiment']==64 and binding['sha256']==original['sha256']==digest(path) and
                binding['bytes']==original['bytes']==path.stat().st_size,'Exact historical data packet '+name)
    state=load_json(bundle/'data/E64_comp12_state.json');near=load_json(bundle/'data/E64_near6_state.json');old=load_json(bundle/'data/E64_comp12_production.json')
    ids=np.asarray(state['observed_candidates'],int);y=np.asarray(state['observed_values'],float);near_ids=np.asarray(near['observed_candidates'],int);near_values=np.asarray(near['observed_values'],float)
    require(state['library_seed']==near['library_seed']==902612064001 and state['model']=='composition' and state['observed_count']==12 and
            state['observed_outputs']==ids.tolist() and ids.shape==y.shape==(12,) and len(set(ids.tolist()))==12 and
            np.all((ids>=0)&(ids<702)) and np.isfinite(y).all() and state['prior_sha256']==prior.fingerprint,
            'Exact acquired composition12 state')
    require(ids[:6].tolist()==initial and near['model']=='near' and near['observed_count']==6 and np.array_equal(near_ids,ids[:6]) and
            near_values.shape==(12,) and near['observed_outputs']==np.r_[near_ids,702+near_ids].tolist() and
            np.array_equal(near_values[:6],y[:6]) and np.isfinite(near_values).all(),'Already-acquired matched first-six Near observations')
    candidates=np.asarray(old['candidates'],int)
    require(candidates.shape==(24,) and candidates.tolist()==sorted(set(candidates.tolist())) and
            np.all((candidates>=0)&(candidates<702)) and not set(candidates)&set(ids) and 572 in candidates and 416 not in candidates and
            state['production_nominees']=={'1024':572} and state['reference_nominee']==416 and 416 not in ids,
            'Historical24/572/416 roles, no oracle in refined nomination')
    context=independent_context(matrices,ids,y,None,False);context['prior_factor']=matrices['factor_target']
    state_sha=digest(bundle/'data/E64_comp12_state.json');summary=load_json(output/'diagnostic_summary.json')
    require(summary['completed'] is True and summary['all_fixed_looks_completed'] is True and summary['all_structural_checks_pass'] is True and
            summary['new_scientific_fields_generated']==summary['new_GP_fields_generated']==0 and summary['saved_state_sha256']==state_sha and
            summary['production_policy_frozen_before_diagnostic']==REPAIR_POLICY and
            summary['implementation_sha256_before']==summary['implementation_sha256_after']==config['implementation_sha256'],
            'Complete fixed-source diagnostic, no new ground-truth fields')
    keys=['refined24_minus_572','416_minus_refined24','416_minus_572']
    require(summary['contrasts']==keys and summary['family']=='two-sided3contrastsx3fixedlooks','Prespecified dependent diagnostic contrasts/family')
    nomination,nom_evidence=audit_phase(output,'nomination',context,prior,candidates,16384,diagnostic_seed(2026120704,state_sha,'refine_all_saved24'))
    winner=int(candidates[np.argmax(nomination['moments']['mean'])]);actions=np.array(sorted({winner,572,416}),int)
    seal_path=output/'nominees_before_validation.json';seal=load_json(seal_path)
    require(summary['nomination_commitment_sha256']==digest(seal_path) and all(summary[key]==value for key,value in seal.items()) and
            seal['independently_refined_old24_nominee']==winner and seal['old_production_nominee']==572 and seal['historical_reference_nominee']==416 and
            seal['nomination_stream_seed']==diagnostic_seed(2026120704,state_sha,'refine_all_saved24') and
            seal['validation_stream_seed']==diagnostic_seed(2026120705,state_sha,'validate_fixed_three') and
            seal['validation_actions']==actions.tolist() and seal['new_validation_not_opened'] is True,'Independent nominee seal before validation')
    with np.load(output/'paired_validation_tape.npz',allow_pickle=False) as archive:
        require(set(archive.files)=={'pair_differences','candidates','contrasts'} and np.array_equal(archive['candidates'],actions) and archive['contrasts'].tolist()==keys,'Complete diagnostic pair tape roles')
        losses=archive['pair_differences']
    require(losses.dtype==np.float64 and losses.shape==(3,131072) and np.isfinite(losses).all(),'All registered diagnostic validation pairs retained')
    positions={int(value):i for i,value in enumerate(actions)}
    comparisons=[(positions[winner],positions[572]),(positions[416],positions[winner]),(positions[416],positions[572])]
    _,val_evidence=audit_phase(output,'validation',context,prior,actions,262144,seal['validation_stream_seed'],comparisons=comparisons,pair_losses=losses)
    require(len(summary['looks'])==3,'No favorable-result early diagnostic stopping')
    all_looks=[]
    for look,fantasies in zip(summary['looks'],(16384,65536,262144)):
        n=fantasies//2;expected=diagnostic_interval(losses[:,:n])
        require(look['fantasies']==fantasies and look['completed_block_prefix']==fantasies//64 and set(look['contrasts'])==set(keys),'All fixed complete diagnostic prefixes')
        checked={}
        for index,key in enumerate(keys):
            row=look['contrasts'][key]
            require(row['independent_pairs']==n and row['fantasies']==fantasies and row['student_t_df']==n-1,'Diagnostic antithetic pair units/df')
            for field,value in [('mean',expected['mean'][index]),('SE',expected['standard_error'][index]),('critical',expected['critical'])]:
                require(np.isclose(row[field],value,rtol=1e-11,atol=1e-12),'Independent diagnostic '+field)
            close(np.asarray(row['approximate_simultaneous_interval']),expected['interval'][index],'Two-sided3contrastx3look adjusted interval')
            checked[key]={'mean':float(expected['mean'][index]),'SE':float(expected['standard_error'][index]),'interval':expected['interval'][index].tolist()}
        all_looks.append({'fantasies':fantasies,'independent_pairs':n,'contrasts':checked})
    micro=summary['H14_policy_microbenchmarks'];require(set(micro)=={'composition','near'},'Both source-pinned H14 feasibility benchmarks completed')
    micro_evidence={}
    for model in ('composition','near'):
        row=micro[model];paired=model=='near';mic_ids=near_ids if paired else ids[:6];mic_y=near_values[:6] if paired else y[:6]
        mic=independent_context(matrices,mic_ids,mic_y,near_values[6:] if paired else None,paired);mic['prior_factor']=matrices['factor_joint' if paired else 'factor_target']
        require(row['elapsed_seconds']>0 and row['history_acquired_count']==6 and row['full_remaining_horizon']==14 and
                row['planner_workers']==row['policy_workers']==row['BLAS_threads']==1 and
                row['implementation_sha256_before']==row['implementation_sha256_after']==config['implementation_sha256'] and
                row['metadata_file']==f'H14-{model}-policy.json','Already-acquired single-CPU H14 resource context')
        metadata=load_json(output/row['metadata_file'])
        micro_evidence[model]={'elapsed_seconds':row['elapsed_seconds'],'audit':audit_planning_metadata(output,metadata,row['candidate'],metadata['audit_files'],mic,prior,2048,902612075001,model)}
    diagnostics=load_json(output/'diagnostics.json')
    require(diagnostics['all_structural_checks_pass'] is True and diagnostics['all_fixed_looks_completed'] is True and diagnostics['new_scientific_fields_generated']==0,
            'Diagnostic completion flags, independent of comparison signs')
    return {'schema_version':'p5_candidate_selection_repair_diagnostic_audit_v1','phase':'diagnostic','status':'pass','audit_integrity_verified':True,
        'diagnostic_protocol_completed':True,'all_registered_looks_complete':True,'favorable_result_required':False,
        'diagnostic_manifest_sha256':digest(output/'artifact_manifest.json'),'diagnostic_summary_sha256':digest(output/'diagnostic_summary.json'),
        'diagnostic_config_sha256':digest(config_path),'diagnostic_resource_proof_sha256':digest(proof_path),'implementation_sha256':config['implementation_sha256'],'input_sha256':config['inputs_sha256'],
        'independently_refined_old24_nominee':winner,'nomination_commitment_sha256':digest(seal_path),'saved_state_sha256':state_sha,
        'nomination_audit':nom_evidence,'validation_audit':val_evidence,'independent_recomputed_looks':all_looks,'H14_microbenchmark_audits':micro_evidence,
        'new_scientific_field_draws':0,'hyperparameter_fits':0,'algorithmic_fantasy_replay':True,
        'interpretation':'Finite refined-old24 nominee diagnosis, not true best-of24/global-optimum proof or optimizer efficacy. All comparisons/looks retained irrespective of signs.',
        'branch_scope':'Only saved raw antithetic world-pair branches independently replayed; full producing-host statistics/digests and every pair-difference tape checked; unstored arithmetic source/hash-bound.',
        'verifier_sha256':digest(__file__)}


def audit_delivery_bridge(bundle,prospective,implementation):
    bundle=Path(bundle).resolve()
    require(prospective['archive_format']=='p5_bounded_result_parts_v1' and
            prospective['max_part_zip_bytes']==128*1024**2 and prospective['max_aggregate_zip_bytes']==256*1024**2 and
            prospective['maximum_parts']==5 and prospective['logical_group_bytes']==64*1024**2 and
            prospective['inner_rehearsal_max_zip_bytes']==256*1024**2,'Explicit prospective multipart caps')
    approval_path=checked_path(bundle,prospective['source_equivalence_approval_path']);approval=load_json(approval_path)
    require(digest(approval_path)==prospective['source_equivalence_approval_sha256'] and approval['status']=='approved' and
            approval['schema_version']=='p5_delivery_source_equivalence_v1' and
            approval['allowed_transform_id']=='delivery_guards_128_to_256_and_exact_diagnostic_delegate_v1' and
            approval['new_implementation_sha256']==implementation and
            approval['source_equivalence_sha256']==digest(bundle/'source_equivalence.py')==prospective['source_equivalence_sha256'] and
            approval['lineage_source_directory']=='lineage_source','Reviewed exact-source bridge receipt')
    summary_path=checked_path(bundle,prospective['diagnostic_summary_path']);summary=load_json(summary_path)
    original=summary['implementation_sha256_before']
    require(digest(summary_path)==prospective['diagnostic_summary_sha256']==approval['diagnostic_summary_sha256']==
            'e9863e7d869cdc611de653f234ae791db6f06232bd307a409d615de0c2181d72' and
            original==summary['implementation_sha256_after']==approval['old_implementation_sha256']==prospective['diagnostic_implementation_sha256'] and
            set(original)==set(implementation) and len(original)==8,'Immutable completed diagnostic original source map')
    negative_path=checked_path(bundle,prospective['original_negative_resource_profile_path']);negative=load_json(negative_path)
    require(digest(negative_path)==prospective['original_negative_resource_profile_sha256']==approval['original_negative_resource_profile_sha256']==
            '125e7e0969041acff436a03ce09063c0dad597c5c11a034c7f90c4ff68cbd886' and negative['all_resource_checks_pass'] is False and
            negative['failed_resource_checks']==['ZIP_within128MiB'],'Original whole-archive delivery nonpass preserved')
    # Deliberately reconstruct allowed bytes without importing the bridge helper.
    previous=("            or diagnostic['production_policy_frozen_before_diagnostic'] != ctl.PRODUCTION_POLICY\n"
              "            or diagnostic['implementation_sha256_before'] != common.source_pins()\n"
              "            or diagnostic['implementation_sha256_after'] != common.source_pins()):\n"
              "        raise ValueError('The source-identical diagnostic is incomplete or changed policy.')")
    following=("            or diagnostic['production_policy_frozen_before_diagnostic'] != ctl.PRODUCTION_POLICY):\n"
               "        raise ValueError('The source-identical diagnostic is incomplete or changed policy.')\n"
               "    from source_equivalence import require_diagnostic_binding\n"
               "    require_diagnostic_binding(root, prospective, diagnostic, common.source_pins())")
    changed=[]
    for name in original:
        old_path=checked_path(bundle,'lineage_source/'+name);current_path=checked_path(bundle,name)
        require(digest(old_path)==original[name] and digest(current_path)==implementation[name],'Exact old/new runtime hashes')
        expected=old_path.read_bytes()
        edits=[]
        if name=='validation_worker.py':
            edits=[(b"or prospective['zip_upper_bound_bytes'] > 128*1024**2):",b"or prospective['zip_upper_bound_bytes'] > 256*1024**2):"),
                   (previous.replace('\n','\r\n').encode(),following.replace('\n','\r\n').encode())]
        elif name=='resource_fixture.py':
            edits=[(b"and row['result_zip_bytes'] <= 128*1024**2)",b"and row['result_zip_bytes'] <= 256*1024**2)")]
        for before,after in edits:
            require(expected.count(before)==1,'Independent unique original IO edit fragment')
            expected=expected.replace(before,after,1)
        require(expected==current_path.read_bytes(),'Independent exact delivery-only byte transform '+name)
        if implementation[name]!=original[name]:changed.append(name)
    require(set(changed)=={'validation_worker.py','resource_fixture.py'},'Only two reviewed delivery/lineage files differ')
    for key in ('output_upper_bound_bytes','conservative_runtime_seconds','fixed_remaining_numerical_bound_seconds','entropy_ZIP_fixture','budget_arithmetic_seconds'):
        require(prospective[key]==negative[key],'No projection/padding/statistical-evidence retuning '+key)
    require(prospective['base_original_padded_zip_bytes']==negative['zip_upper_bound_bytes'] and
            prospective['common_metadata_per_part_max_bytes']==2*1024**2 and prospective['outer_descriptor_max_bytes']==4*1024**2 and
            prospective['multipart_metadata_allowance_bytes']==5*2*1024**2 and
            prospective['zip_upper_bound_bytes']==negative['zip_upper_bound_bytes']+prospective['multipart_metadata_allowance_bytes'],
            'Explicit repeated part metadata allowance without content-estimate retuning')
    require(0<prospective['output_upper_bound_bytes']<=256*1024**2 and 0<prospective['zip_upper_bound_bytes']<=256*1024**2 and
            0<prospective['conservative_runtime_seconds']<=12000,'Prospective aggregate caps and unchanged runtime arithmetic')
    for name,expected in prospective['bootstrap_source_sha256'].items():
        require(digest(checked_path(bundle,name))==expected,'Exact amended bootstrap dependency '+name)
    return {'source_equivalence_approval_sha256':digest(approval_path),'source_equivalence_sha256':digest(bundle/'source_equivalence.py'),
            'original_negative_resource_profile_sha256':digest(negative_path),'old_implementation_sha256':original,'new_implementation_sha256':implementation,
            'independently_verified_exact_byte_whitelist':True,'changed_files':sorted(changed),'scientific_and_statistical_functions_unchanged':True}


def audit_validation(output,config_path):
    output=Path(output).resolve();config_path=Path(config_path).resolve();config,manifest,environment=audit_manifest(output,config_path)
    require(config['phase']=='validation' and config['library_count']==config['expected_episodes']==0,'Combined fake-only phase1 configuration')
    summary_path=output/'validation_summary.json';summary=load_json(summary_path);implementation=config['implementation_sha256']
    require(summary['completed'] is True and summary['scientific_fields_generated']==0 and summary['science_authorized'] is False and
            summary['chosen_fantasies']==summary['fixed_production_fantasies']==2048 and
            summary['resource_admission_mode']=='target_only_all_pool_coarse_refine' and
            summary['implementation_sha256_before']==summary['implementation_sha256_after']==implementation,'Complete fixed-fidelity source-bound phase1')
    prospective_path=checked_path(config_path.parent,config['stage_binding']['resource_profile_path']);prospective=load_json(prospective_path)
    require(digest(prospective_path)==config['stage_binding']['resource_profile_sha256'] and prospective['all_resource_checks_pass'] is True and
            prospective['implementation_sha256_before']==prospective['implementation_sha256_after']==prospective['implementation_sha256']==implementation and
            prospective['resource_admission_mode']=='target_only_all_pool_coarse_refine' and prospective['fixed_production_fantasies']==2048 and
            prospective['max_science_libraries_by_io']==32 and summary['max_science_libraries_by_io']==32,
            'Frozen target-only prospective resource proof')
    bridge_audit=audit_delivery_bridge(config_path.parent,prospective,implementation)
    bound=prospective['fixed_remaining_numerical_bound_seconds']
    require(np.isfinite(bound) and bound>0 and summary['fixed_remaining_numerical_bound_seconds']==bound,'Fixed all-context maximum-look numerical bound')
    profile_path=checked_path(output,summary['resource_profile_file']);require(digest(profile_path)==summary['resource_profile_sha256'],'Target profile output binding')
    info=audit_profile(profile_path,implementation);profile_alias_audit=audit_profile_aliases(profile_path)
    require(info['numerical_bound']==bound,'Same predeclared resource allowance during target profile')
    measured_profile=load_json(profile_path)
    require(summary['target_profile_unique_raw_bytes']==measured_profile['output_bytes'],'Recorded unique profile IO measurement')
    profile_io_rejected=measured_profile['output_bytes']>prospective['cohort_io_bounds']['32']['target_profile_unique_raw_upper']
    if profile_io_rejected:
        libraries=None;admitted_elapsed=None
        require('target_cohort_admission' not in summary,'IO rejection precedes numerical cohort admission')
    else:
        libraries,admitted_elapsed=audit_cohort_admission(summary['target_cohort_admission'],info)
        require(admitted_elapsed>=measured_profile['elapsed_seconds'],'Pre-DEV elapsed admission follows target profile')
    require(summary['chosen_library_count']==libraries,'Pre-DEV target-only cohort selection')
    states=[];histories=[];fields={};seal_sha=None;num_pass=False;rehearsal_evidence=None;proof_sha=None;snapshot_sha=None
    descriptions=[(0,'development',model,6,False) for model in ('composition','near')]
    descriptions += [(1,'heldout',model,count,False) for count in (6,12,18) for model in ('composition','near')]
    descriptions += [(2,'heldout',model,12,True) for model in ('composition','near')]
    bindings=summary['development']+summary['heldout'];successes=[]
    if libraries is None:
        require(not bindings and not (output/'cohort_seal_before_development.json').exists() and not (output/'known_priors.npz').exists() and
                not (output/'evaluator_only').exists(),'No numerical fields/states after resource rejection')
        expected_status='resource_rejected_before_development'
        expected_stop='target_profile_unique_evidence_exceeds_prospective_IO_bound' if profile_io_rejected else 'no_target_cohort_fits_rehearsal_and_combined_stage_before_DEV'
    else:
        seal_path=checked_path(output,summary['cohort_seal_file']);require(seal_path==output/'cohort_seal_before_development.json','Explicit pre-DEV cohort seal path')
        seal=load_json(seal_path);seal_sha=digest(seal_path)
        require(summary['cohort_seal_sha256']==seal_sha and seal['chosen_fantasies']==2048 and seal['chosen_library_count']==libraries and
                seal['resource_admission_mode']=='target_only_all_pool_coarse_refine' and seal['max_science_libraries_by_io']==32 and seal['target_cohort_admission']==summary['target_cohort_admission'] and
                seal['fixed_remaining_numerical_bound_seconds']==bound and seal['resource_profile_file']==summary['resource_profile_file'] and
                seal['resource_profile_sha256']==summary['resource_profile_sha256'] and seal['implementation_sha256']==implementation and
                seal['DEV_or_HELDOUT_fields_generated_or_opened'] is False,'Immutable target cohort/fidelity before any DEV access')
        require(1<=len(bindings)<=10 and len(summary['development'])==min(2,len(bindings)),'One ordered numerical context prefix')
        matrices,prior,initial=audit_known_priors(output/'known_priors.npz')
        for index,binding in enumerate(bindings):
            offset,group,model,count,is_rollout=descriptions[index]
            label=f'development-{model}-{count}' if group=='development' else f'heldout-{"rollout" if is_rollout else "EI"}-{model}-{count}'
            require(binding['path']==label+'/state_result.json','Fixed fresh numerical context order')
            path=checked_path(output,binding['path']);require(digest(path)==binding['sha256'],'Saved numerical result binding')
            if offset not in fields:fields[offset]=audit_fields(output/f'evaluator_only/library-{902612075000+offset}.npz',matrices)
            ids=None
            if is_rollout:
                ids,evidence=audit_rollout_history(output/f'heldout-rollout-history-{model}',matrices,prior,fields[offset],initial,2048,902612075000+offset,model)
                histories.append({'model':model,'decisions':evidence})
            state,evidence=audit_screen_state(path.parent,matrices,prior,fields[offset],initial,development=group=='development',chosen_fantasies=2048,expected_ids=ids)
            require(state['library_seed']==902612075000+offset and state['model']==model and state['observed_count']==count and
                    binding['certified_fidelities']==state['certified_fidelities'],'Registered fresh fixed-F2048 context/outcome')
            passed=state['certified_fidelities']==[2048];successes.append(passed);states.append(evidence)
            require(passed or index==len(bindings)-1,'No new context after final numerical nonpass')
        num_pass=len(successes)==10 and all(successes)
        require(num_pass or successes[-1] is False,'An incomplete numerical prefix is not a completed phase1 stop')
        expected_status='numerical_nonpass';expected_stop='fixed_repaired_policy_final_numerical_nonpass_no_replacement_or_retuning'
    require(summary['all_numerical_checks_pass'] is num_pass,'All-ten fixed-context numerical result')
    resource_pass=False
    if num_pass:
        snapshot_path=checked_path(output,summary['numerical_pass_seal_file']);snapshot=load_json(snapshot_path);snapshot_sha=digest(snapshot_path)
        require(snapshot_path==output/'numerical_pass_before_rehearsal.json' and snapshot_sha==summary['numerical_pass_seal_sha256'] and
                snapshot['all_numerical_checks_pass'] is True and snapshot['completed'] is False and snapshot['phase1_status']=='running' and
                snapshot['development']==summary['development'] and snapshot['heldout']==summary['heldout'] and
                snapshot['chosen_fantasies']==2048 and snapshot['chosen_library_count']==libraries and snapshot['cohort_seal_sha256']==seal_sha and
                snapshot['implementation_sha256_before']==snapshot['implementation_sha256_after']==implementation,
                'Immutable all-ten numerical pass before rehearsal')
        elapsed=summary['full_rehearsal_admission_elapsed_seconds'];remaining=summary['full_rehearsal_admission_remaining_seconds'];predicted=summary['full_rehearsal_projected_seconds']
        require(np.isclose(elapsed+remaining,12600,rtol=0,atol=1e-6) and elapsed>=snapshot['elapsed_seconds'] and
                np.isclose(predicted,info['projections'][libraries],rtol=1e-12,atol=1e-8),'Common live rehearsal admission clock and target projection')
        if summary.get('full_rehearsal_file') is None:
            require(remaining<predicted+600 and summary.get('full_rehearsal_started',False) is False and
                    not (output/'full_rehearsal').exists(),'No rehearsal after inadequate live remaining budget')
            expected_status='rehearsal_not_started_time_budget';expected_stop='all_ten_passed_but_live_remaining_budget_cannot_cover_sealed_cohort_plus600'
        else:
            require(remaining>=predicted+600 and summary['full_rehearsal_started'] is True and
                    summary['full_rehearsal_acceptance_elapsed_limit_seconds']==min(6600.,remaining-600.),'Rehearsal live admission and elapsed criterion')
            proof_path=checked_path(output,summary['full_rehearsal_file']);proof_sha=digest(proof_path)
            require(proof_path==output/'full_rehearsal/resource_fixture_result.json' and proof_sha==summary['full_rehearsal_sha256'],'Exact same-stage rehearsal proof')
            proof,rehearsal_evidence=audit_rehearsal(proof_path,implementation,config['settings'],libraries,snapshot_sha,summary['full_rehearsal_acceptance_elapsed_limit_seconds'])
            resource_pass=proof['all_resource_checks_pass']
            require(summary['elapsed_seconds']>=elapsed+proof['elapsed_seconds'],'Rehearsal inside combined phase1 elapsed budget')
            for offset in fields:
                with np.load(proof_path.parent/f'output/evaluator_only/library-{902612075000+offset}.npz',allow_pickle=False) as archive:
                    require(set(archive.files)==set(fields[offset]) and all(np.array_equal(archive[key],fields[offset][key]) for key in archive.files),
                            'Registered fake fields reused unchanged only after sealed numerical pass')
            for model,arm in [('composition','composition_rollout'),('near','joint_near_rollout')]:
                state=load_json(output/f'heldout-rollout-{model}-12/state_result.json')
                history=load_json(proof_path.parent/f'output/episodes/902612075002-{arm}/history.json')
                require(history['observed_candidates'][:12]==state['observed_candidates'],
                        'Same fixed algorithmic policy prefix under serial versus parallel rollout contexts')
            expected_status='pass' if resource_pass else 'rehearsal_resource_nonpass'
            expected_stop='all_ten_and_same_cohort_rehearsal_passed' if resource_pass else 'numerical_pass_but_sealed_cohort_rehearsal_or_combined_time_failed'
    else:
        require(summary.get('full_rehearsal_file') is None and not (output/'full_rehearsal').exists() and
                not (output/'numerical_pass_before_rehearsal.json').exists(),'No full rehearsal or numerical-pass seal after numerical/resource nonpass')
    all_pass=bool(num_pass and resource_pass)
    require(summary['all_phase1_checks_pass'] is all_pass and summary['full_rehearsal_all_resource_checks_pass'] is resource_pass and
            summary['full_fake_rehearsal_passed'] is resource_pass and summary['phase1_status']==expected_status and summary['stop_reason']==expected_stop,
            'Distinct numerical/resource/combined phase1 result and exact stopping rule')
    diagnostics=load_json(output/'diagnostics.json')
    require(diagnostics['all_structural_checks_pass'] is True and diagnostics['all_numerical_checks_pass'] is num_pass and
            diagnostics['all_phase1_checks_pass'] is all_pass and diagnostics['phase1_status']==expected_status and
            diagnostics['full_rehearsal_all_resource_checks_pass'] is resource_pass and diagnostics['complete_validation_stage'] is True and
            diagnostics['scientific_fields_generated']==0,'Combined phase1 diagnostics')
    algorithms={name:implementation[name] for name in ('generator.py','joint_gp.py','rollout.py','controller.py')}
    return {'schema_version':'p5_candidate_selection_repair_validation_audit_v1','phase':'validation','status':'pass' if all_pass else 'not_passed',
        'audit_integrity_verified':True,'all_independent_checks_pass':all_pass,'all_numerical_checks_pass':num_pass,'all_phase1_checks_pass':all_pass,
        'chosen_fantasies':2048,'library_count':libraries,'max_science_libraries_by_io':32,'source_algorithm_hashes':algorithms,'validated_algorithm_sha256':algorithms,
        'validation_manifest_sha256':digest(output/'artifact_manifest.json'),'validation_summary_sha256':digest(summary_path),
        'validation_config_sha256':digest(config_path),'cohort_seal_sha256':seal_sha,'resource_profile_sha256':digest(profile_path),
        'full_rehearsal_sha256':proof_sha,'full_rehearsal_all_resource_checks_pass':resource_pass,'numerical_pass_seal_sha256':snapshot_sha,
        'development_states_checked':len(summary['development']),'heldout_states_checked':len(summary['heldout']),
        'heldout_complete':len(summary['heldout'])==8,'stop_reason':summary['stop_reason'],'phase1_status':expected_status,
        'state_audits':states,'rollout_history_audits':histories,'full_rehearsal_audit':rehearsal_evidence,'profile_alias_audit':profile_alias_audit,'delivery_bridge_audit':bridge_audit,
        'unrun_contexts':[{'group':group,'model':model,'count':count,'rollout_history':roll} for _,group,model,count,roll in descriptions[len(bindings):]],
        'scientific_gp_redraws':0,'hyperparameter_fits':0,'scientific_episodes':0,'algorithmic_fantasy_replay':True,
        'branch_scope':'Every retained path legality/producing-host digests checked; full-block Gaussian/RB checks for the saved raw antithetic pair per retained block. Unretained branch arithmetic source/hash-bound only.',
        'reference_scope':'Finite broad/fine nomination, not the true702-action optimum or a uniform future-state error guarantee.',
        'verifier_sha256':digest(__file__)}


def policy_fingerprint(prior,ids,y,s,paired):
    payload={'prior':prior.fingerprint if paired else prior.target_fingerprint,'indices':list(map(int,ids)),
             'y':array_digest(np.asarray(y,float)),'paired':paired}
    if paired:payload['s']=array_digest(np.asarray(s,float))
    return sha256(json.dumps(payload,sort_keys=True).encode()).hexdigest()


def forecast_digest(vectors):
    return sha256('|'.join(key+':'+array_digest(vectors[key]) for key in ('mean','variance','ei','eligible')).encode()).hexdigest()


def resolve_canonical_decisions(history,history_file,resolve_path=None):
    descriptor=history['decision_payload_storage'];path=checked_path(Path(history_file).parent,descriptor['path'])
    if resolve_path is not None:path=resolve_path(path)
    require(descriptor['format']=='canonical_prequery_jsonl_v1' and descriptor['path']=='prequery_decisions.jsonl' and
            descriptor['line_indexing']=='1-based' and descriptor['line_digest']=='SHA256 UTF8 complete line excluding newline' and
            descriptor['sha256']==digest(path),'Canonical commitment storage format/path/file digest')
    lines=path.read_text(encoding='utf-8').splitlines();references=history['decisions']
    require(len(lines)==descriptor['line_count']==len(references)==14,'Every adaptive decision has one ordered canonical line')
    complete=[];keys={'step','next_experiment_index','candidate','state_before_sha256','vectors_sha256','decision_sha256','evidence_line_1based'}
    for index,(line,reference) in enumerate(zip(lines,references)):
        require(set(reference)==keys and reference['evidence_line_1based']==index+1,'Exact ordered history reference headers')
        row=json.loads(line);line_sha=sha256(line.encode()).hexdigest()
        require(reference['decision_sha256']==line_sha and all(row[key]==value for key,value in reference.items()
                if key not in ('decision_sha256','evidence_line_1based')),'Canonical line and history reference roundtrip')
        complete.append(row|{'decision_sha256':line_sha})
    return complete,lines


def audit_science_episode(root,record,matrices,prior,fields,initial,fantasies):
    root=Path(root);paired=record['arm'].startswith('joint_near');planning=record['arm'].endswith('rollout')
    seed=record['library_seed'];path=checked_path(root,record['history_file']);history=load_json(path)
    require(digest(path)==record['history_sha256'],'Sealed scientific history')
    require(record['production_policy']==REPAIR_POLICY and history['arm']==record['arm'] and history['property_count']==record['property_count']==20 and
            history['characterization_count']==record['characterization_count']==(20 if paired else 0) and
            history['candidate_characterization_available_before_choice'] is False,'Scientific arm/channel/count')
    field_path=checked_path(root,record['evaluator_field_file'])
    require(record['evaluator_field_file']==f'evaluator_only/library-{seed}.npz' and record['sourcefieldhash']==digest(field_path),'Same sealed field across all policies')
    with np.load(checked_path(root,record['snapshot_file']),allow_pickle=False) as archive:vectors={key:archive[key] for key in archive.files}
    require(set(vectors)=={'mean','variance','ei','eligible'} and all(value.shape==(14,702) for value in vectors.values()) and
            vectors['eligible'].dtype==bool and all(vectors[key].dtype==np.float64 and np.isfinite(vectors[key]).all() for key in ('mean','variance','ei')),
            'Full precision actual-decision forecasts')
    decisions,lines=resolve_canonical_decisions(history,path)
    require(len(lines)==14 and len(history['events'])==20,'Fourteen adaptive commitments/twenty receipts')
    ids=[];y=[];s=[];branch_audits=[];errors={'mean':0.,'variance':0.,'ei':0.}
    for index,event in enumerate(history['events']):
        candidate=event['candidate'];require(isinstance(candidate,int) and 0<=candidate<702 and candidate not in ids,'Unique actual synthesis')
        require(event['experiment_index']==index+1 and event['characterization_observed'] is paired,'Actual counted order/observation channel')
        if index<6:
            require(candidate==initial[index] and event['phase']=='initialization' and event['decision_sha256'] is None and
                    event['state_before_sha256'] is None,'Fixed initial paid observations')
        else:
            decision=decisions[index-6];row={key:vectors[key][index-6] for key in vectors}
            before=policy_fingerprint(prior,ids,y,s,paired)
            require(decision['step']==index-6 and decision['next_experiment_index']==index+1 and decision['candidate']==candidate and
                    decision['paired'] is paired and decision['candidate_characterization_available_before_choice'] is False,'Actual prequery metadata')
            require(event['decision_sha256']==sha256(lines[index-6].encode()).hexdigest() and decision['state_before_sha256']==event['state_before_sha256']==before and
                    decision['vectors_sha256']==forecast_digest(row),'Prequery decision/forecast/state commitment')
            eligible=np.ones(702,bool);eligible[ids]=False
            require(np.array_equal(row['eligible'],eligible) and np.all(row['ei'][~eligible]==0.) and np.all(row['variance']>=0.) and
                    decision['incumbent']==max(y) and decision['selected_ei']==float(row['ei'][candidate]),'Eligible set/actual incumbent')
            mean,var=block_posterior(prior.ky,prior.ks,prior.kys,prior.y_mean,ids,y,s if paired else None)
            ei=improvement(mean,var,max(y));ei[~eligible]=0.
            for key,expected in [('mean',mean),('variance',var),('ei',ei)]:
                close(row[key],expected,'Actual independent GP '+key);errors[key]=max(errors[key],float(np.max(np.abs(row[key]-expected))))
            if planning:
                context=state_context(matrices,ids,fields,paired)
                audits=decision.get('planning_audit',[])
                require((index in (6,12,18))==bool(audits),'Exactly predeclared scientific retained planning states')
                branch_audits.append(audit_planning_metadata(root,decision['planning'],candidate,audits,context,prior,fantasies,seed,
                    'near' if paired else 'composition',require_audit=index in (6,12,18)))
            else:
                choices=np.flatnonzero(eligible)
                require(candidate==int(choices[np.argmax(row['ei'][choices])]) and decision['planning']=={'criterion':'analytic_EI'},'Exact scientific EI baseline selection')
            require(event['phase']==decision['planning']['criterion'],'Recorded actual policy action phase')
        receipt=event['observation_receipt']
        require(receipt['candidate']==candidate and receipt['region']==int(prior.region_ids[candidate]) and receipt['source_fields_sha256']==digest(field_path),
                'Actual material/source receipt')
        require(event['observed_y']==float(fields['y'][candidate]) and receipt['y_value_sha256']==array_digest(np.array([fields['y'][candidate]])),
                'Paid property from fixed source')
        if paired:
            require(event['observed_s']==float(fields['s_near'][candidate]) and receipt['s_value_sha256']==array_digest(np.array([fields['s_near'][candidate]])),
                    'Paid co-located supporting structure after commitment')
            s.append(event['observed_s'])
        else:require('observed_s' not in event and 's_value_sha256' not in receipt,'No free structure in composition arm')
        ids.append(candidate);y.append(event['observed_y'])
        require(event['state_after_sha256']==policy_fingerprint(prior,ids,y,s,paired) and event['confirmed_best_observed']==max(y),'Receipt-updated scientific state')
    require(history['observed_candidates']==ids and history['terminal_best_observed']==record['terminal_best_observed']==max(y) and
            history['stop_reason']=='exactly20_counted_experiments' and record['experiments_used']==20,'Exact completed endpoint')
    mean,_=block_posterior(prior.ky,prior.ks,prior.kys,prior.y_mean,ids,y,s if paired else None)
    close(np.asarray(history['final_mean']),mean,'Final acquired-data posterior')
    require(history['final_posterior_recommendation']==int(np.argmax(history['final_mean'])),'Separate posterior recommendation')
    maximum=float(fields['y'].max());minimum=float(fields['y'].min());regret=maximum-max(y)
    require(record['terminal_confirmed_simple_regret']==regret and record['pool_maximum_evaluator_only']==maximum and
            record['pool_minimum_evaluator_only']==minimum and record['experiments_A']==int(np.sum(prior.region_ids[ids]==0)),
            'Confirmed evaluator outcome/region counts')
    trajectory=load_json(checked_path(root,record['trajectory_file']))
    require(trajectory==[{'experiment_count':event['experiment_index'],'confirmed_best_observed':event['confirmed_best_observed'],
        'confirmed_simple_regret':maximum-event['confirmed_best_observed']} for event in history['events']],'All twenty confirmed curve points')
    return {'library_seed':seed,'arm':record['arm'],'maximum_GP_errors':errors,'planning_audits':branch_audits,
        'initial_optimum':bool(max(fields['y'][initial])==maximum),'terminal_optimum':bool(regret==0.),
        'actual_optimum_region':int(prior.region_ids[int(np.argmax(fields['y']))])}


def registered_contrast_values(records,seeds):
    lookup={(row['library_seed'],row['arm']):float(row['terminal_confirmed_simple_regret']) for row in records}
    values={key:[] for key in ('joint_near_rollout-minus-composition_rollout','joint_near_rollout-minus-joint_near_ei','policy_information_interaction')}
    for seed in seeds:
        ce,ne,cr,nr=(lookup[seed,arm] for arm in ('composition_ei','joint_near_ei','composition_rollout','joint_near_rollout'))
        values['joint_near_rollout-minus-composition_rollout'].append(nr-cr)
        values['joint_near_rollout-minus-joint_near_ei'].append(nr-ne)
        values['policy_information_interaction'].append((nr-cr)-(ne-ce))
    return {key:np.asarray(value,float) for key,value in values.items()}


def audit_primary_summary(primary,records,seeds):
    indices=np.random.Generator(np.random.PCG64(2026120703)).integers(0,len(seeds),size=(20000,len(seeds)),dtype=np.int64)
    quantiles=[1/120,119/120]
    require(primary['library_seeds']==seeds and primary['bootstrap_seed']==2026120703 and
            primary['resample_indices_sha256']==array_digest(indices) and primary['approximate_simultaneous_quantiles']==quantiles and
            primary['primary_family_size']==3 and primary['practical_delta']==.05,'Registered three-family independent-library bootstrap')
    values=registered_contrast_values(records,seeds)
    require(set(primary['contrasts'])==set(values),'Exactly three registered primary contrasts')
    recomputed={}
    for key,delta in values.items():
        threshold=0. if key=='policy_information_interaction' else -.05
        interval=np.quantile(delta[indices].mean(axis=1),quantiles,method='linear');row=primary['contrasts'][key]
        close(np.asarray(row['mean']),np.asarray(delta.mean()),'Independent primary mean')
        close(np.asarray(row['approximate_simultaneous_interval']),interval,'Independent primary interval')
        require(row['registered_threshold']==threshold and row['seed_level_deltas']==delta.tolist() and
                row['registered_effect_supported'] is bool(interval[1]<threshold),'Registered primary threshold and decision')
        if key=='policy_information_interaction':require(row['negative_interaction_supported'] is bool(interval[1]<0.),'Interaction directional claim')
        else:require(row['registered_worthwhile_effect_supported'] is bool(interval[1]<-.05) and
                row['registered_worthwhile_effect_excluded_at_approximate_precision'] is bool(interval[0]>-.05),'Worthwhile effect claim/exclusion')
        recomputed[key]={'mean':float(delta.mean()),'interval':interval.tolist(),'threshold':threshold,'per_library_delta':delta.tolist()}
    both=all(recomputed[key]['interval'][1]<-.05 for key in values if key!='policy_information_interaction')
    interaction=bool(recomputed['policy_information_interaction']['interval'][1]<0.)
    require(primary['both_registered_worthwhile_effects_supported'] is both and primary['policy_information_interaction_supported'] is interaction and
            primary['ei_specific_interaction_supported'] is (both and interaction) and
            primary['EI_specific_structural_increment_supported'] is (both and interaction),'Combined claim versus EI-specific interaction')
    return recomputed


def audit_study_payload(root,library_count,fantasies,library_seed_base):
    from itertools import product
    root=Path(root).resolve()
    require(library_count==32 and fantasies==2048,'Complete fixed-fidelity cohort')
    matrices,prior,initial=audit_known_priors(root/'known_priors.npz')
    geometry=load_json(root/'geometry_and_initial_sets.json')
    require(geometry['initial_by_case']==[initial] and geometry['start_seed']==2026120509 and geometry['pool_size']==702 and
            np.array_equal(np.asarray(geometry['base_composition']),ternary_geometry()) and geometry['region_ids']==prior.region_ids.tolist(),
            'Unchanged full geometry and fixed start')
    seeds=list(range(library_seed_base,library_seed_base+library_count));seal=load_json(root/'source_fields_seal_before_episodes.json')
    require(set(seal)=={f'library-{seed}.npz' for seed in seeds},'Exact fresh scientific field prefix')
    fields={}
    for seed in seeds:
        path=root/f'evaluator_only/library-{seed}.npz';item=seal[path.name]
        require(digest(path)==item['sha256'] and path.stat().st_size==item['bytes'],'Source fields sealed before any actual policy')
        fields[seed]=audit_fields(path,matrices)
    records=load_json(root/'records.json');arms=('composition_ei','joint_near_ei','composition_rollout','joint_near_rollout')
    require(len(records)==4*len(seeds) and {(row['library_seed'],row['arm']) for row in records}==set(product(seeds,arms)) and
            all(row['case_index']==0 for row in records),'Every predeclared independent library/four-arm episode retained')
    require(load_json(root/'all_histories_sealed_before_evaluation.json')==
            [{'history_file':row['history_file'],'history_sha256':row['history_sha256']} for row in records],'All policy histories sealed before evaluator truth')
    episode_audits=[audit_science_episode(root,row,matrices,prior,fields[row['library_seed']],initial,fantasies) for row in records]
    primary=load_json(root/'primary_contrasts.json');summary=load_json(root/'summary.json')
    recomputed=audit_primary_summary(primary,records,seeds)
    require(summary['independent_gp_libraries']==len(seeds) and set(summary['arms'])==set(arms),'Independent library and absolute-arm summary scope')
    for arm in arms:
        group=[row for row in records if row['arm']==arm]
        require(summary['arms'][arm]['episodes']==len(seeds),'Absolute scientific arm count')
        close(np.asarray(summary['arms'][arm]['mean_terminal_confirmed_simple_regret']),np.asarray(np.mean([row['terminal_confirmed_simple_regret'] for row in group])),'Absolute arm mean regret')
    diagnostics=load_json(root/'diagnostics.json')
    require(diagnostics['all_structural_checks_pass'] is True and diagnostics['completed_episodes']==len(records) and
            diagnostics['production_fantasies']==fantasies and diagnostics['new_physical_measurements']==0,'Scientific diagnostic scope')
    return {'episodes':len(records),'property_receipts':20*len(records),'structural_receipts':10*len(records),
        'adaptive_decisions':14*len(records),'independent_gp_libraries':len(seeds),'starts_per_library':1,
        'episode_audits':episode_audits,'primary_recomputed':recomputed,
        'initial_optimum_episodes':sum(row['initial_optimum'] for row in episode_audits),
        'terminal_optimum_episodes':sum(row['terminal_optimum'] for row in episode_audits),
        'actual_optimum_region_by_library':{str(seed):int(prior.region_ids[int(np.argmax(fields[seed]['y']))]) for seed in seeds}}


def audit_science(output,config_path):
    root=Path(output).resolve();config_path=Path(config_path).resolve();config,manifest,environment=audit_manifest(root,config_path)
    require(config['phase']=='science' and config['library_count']==32 and config['expected_episodes']==4*config['library_count'],'Scientific cohort configuration')
    binding=config['stage_binding'];validation_path=checked_path(config_path.parent,binding['validation_certificate_path']);validation=load_json(validation_path)
    require(digest(validation_path)==binding['validation_certificate_sha256'] and validation['status']=='pass' and
            validation['all_independent_checks_pass'] is True and validation['all_numerical_checks_pass'] is True and
            validation['all_phase1_checks_pass'] is True and validation['chosen_fantasies']==binding['chosen_fantasies']==2048 and
            config['library_count']==validation['library_count'],'Complete independently validated fixed fidelity/exact cohort')
    algorithms={name:config['implementation_sha256'][name] for name in ('generator.py','joint_gp.py','rollout.py','controller.py')}
    require(validation['validated_algorithm_sha256']==validation['source_algorithm_hashes']==algorithms,'Unchanged validated production algorithms')
    rehearsal_path=checked_path(config_path.parent,binding['full_rehearsal_path']);rehearsal=load_json(rehearsal_path)
    require(digest(rehearsal_path)==binding['full_rehearsal_sha256']==validation['full_rehearsal_sha256'] and
            rehearsal['all_resource_checks_pass'] is True and rehearsal['fantasies']==2048 and
            rehearsal['library_count']==config['library_count'] and rehearsal['completed_episodes']==config['expected_episodes'] and
            rehearsal['implementation_sha256_before']==rehearsal['implementation_sha256_after']==config['implementation_sha256'],
            'Exact phase1 target-rehearsal lineage')
    result=audit_study_payload(root,config['library_count'],2048,202612075000)
    return {'schema_version':'p5_candidate_selection_repair_science_audit_v1','phase':'science','status':'pass','all_independent_checks_pass':True,
        **result,'chosen_fantasies':2048,'registered_delta':.05,'science_manifest_sha256':digest(root/'artifact_manifest.json'),
        'science_config_sha256':digest(config_path),'validation_certificate_sha256':digest(validation_path),
        'full_rehearsal_sha256':digest(rehearsal_path),'validated_algorithm_sha256':algorithms,
        'scientific_gp_redraws':0,'hyperparameter_fits':0,'algorithmic_fantasy_replay':True,
        'hypothetical_branch_scope':'Full-block Gaussian/RB checks of the saved raw antithetic world pair in each retained planning block; all stored paths checked for legality/hash and all candidate aggregates/actual selections checked. Unretained branch arithmetic source/hash-bound only.',
        'verifier_sha256':digest(__file__)}


if __name__=='__main__':
    from argparse import ArgumentParser
    from threadpoolctl import threadpool_limits
    parser=ArgumentParser();parser.add_argument('--phase',choices=['diagnostic','validation','science'],required=True)
    parser.add_argument('--output',required=True);parser.add_argument('--config',required=True);parser.add_argument('--certificate',required=True)
    args=parser.parse_args()
    with threadpool_limits(limits=1):certificate={'diagnostic':audit_diagnostic,'validation':audit_validation,'science':audit_science}[args.phase](args.output,args.config)
    Path(args.certificate).write_text(json.dumps(certificate,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    keys=('status','diagnostic_protocol_completed','all_registered_looks_complete','independently_refined_old24_nominee') if args.phase=='diagnostic' else (('status','all_numerical_checks_pass','chosen_fantasies','library_count','heldout_states_checked') if args.phase=='validation' else ('status','episodes','property_receipts','adaptive_decisions'))
    print(json.dumps({key:certificate[key] for key in keys}))
