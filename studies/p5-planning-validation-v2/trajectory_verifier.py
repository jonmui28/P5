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
    message=f'planning-v2|2026120521|{library}|{model}|{count}|{phase}'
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
    require(set(data)==expected,'Retained block schema')
    pairs=int(block['pairs']);world_ids=np.asarray(data['world_ids'],int)
    require(np.array_equal(data['candidates'],candidates) and np.array_equal(world_ids,[0,pairs]),'Fixed audited action/world IDs')
    require(data['paths'].dtype==np.uint16 and data['paths'].shape==(len(candidates),2*pairs,phase['horizon']),'Full retained block paths')
    require(data['terminal_utility'].shape==(len(candidates),2*pairs) and np.isfinite(data['terminal_utility']).all(),'Retained RB utility shape')
    require(array_digest(data['paths'])==block['paths_sha256'] and array_digest(data['terminal_utility'])==block['terminal_returns_sha256'],'Producing-host path/utility digests')
    require(array_digest(data['conditional_worlds'])==str(data['conditional_worlds_sha256'].item()),'Exact saved audited-world digest')
    worlds=algorithmic_worlds(context,2*pairs,int(block['seed']))
    close(data['conditional_worlds'],worlds[world_ids],'Independent block-seed/Matheron worlds')
    close(data['conditional_worlds'].mean(axis=0),context['mean'],'Antithetic audited pair center')
    for action,row in enumerate(candidates):
        path=data['paths'][action]
        require(np.all(path<context['n']),'Valid hypothetical IDs')
        require(np.all(path[:,0]==row),'Forced first candidate')
        full=np.concatenate((np.broadcast_to(context['ids'],(2*pairs,len(context['ids']))),path),axis=1)
        require(np.all(np.diff(np.sort(full,axis=1),axis=1)!=0),'Unique counted hypothetical path')
    candidate_pairs=(data['terminal_utility'][:,:pairs]+data['terminal_utility'][:,pairs:])/2
    assert_moments(block['moments'],moments(candidate_pairs),'Retained candidate moments')
    if comparisons:
        recomputed=np.asarray([candidate_pairs[a]-candidate_pairs[b] for a,b in comparisons])
        require(np.array_equal(recomputed,losses),'Retained raw pair losses')
    checked=0;gap=0.
    for action in range(len(candidates)):
        for position,world_id in enumerate(world_ids):
            expected_value,local_gap=replay_rb_path(prior,context['ids'],context['values'][:len(context['ids'])],
                context['values'][len(context['ids']):] if context['paired'] else None,
                data['conditional_worlds'][position],data['paths'][action,world_id],context['paired'])
            close(np.asarray(data['terminal_utility'][action,world_id]),np.asarray(expected_value),'Independent final RB utility')
            checked+=len(data['paths'][action,world_id]);gap=max(gap,local_gap)
    return {'retained_paths_checked_for_legality':int(data['paths'].shape[0]*data['paths'].shape[1]),
            'independent_full_block_RB_decisions':checked,'maximum_EI_gap':gap,
            'full_world_bank_digest_independently_reconstructed':False}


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
    looks=(16384,65536,262144);family=6 if development else 8;first={};first_all=None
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
    require(model in ('composition','near') and state['prior_sha256']==prior.fingerprint and state['development'] is development,'Registered state model/prior/stage')
    ids=list(initial)
    if expected_ids is None:
        while len(ids)<count:
            mean,var=block_posterior(prior.ky,prior.ks,prior.kys,prior.y_mean,ids,fields['y'][ids],fields['s_near'][ids] if paired else None)
            ei=improvement(mean,var,float(fields['y'][ids].max()));ei[ids]=-np.inf;ids.append(int(np.argmax(ei)))
    else:ids=list(expected_ids)
    context=state_context(matrices,ids,fields,paired)
    require(len(ids)==count and state['observed_candidates']==ids and state['observed_outputs']==context['outputs'].tolist() and
            state['observed_values']==context['values'].tolist(),'Acquired-only state history/data')
    fidelities=[64,256,1024] if development else [int(chosen_fantasies)]
    f=1024 if development else int(chosen_fantasies);library=state['library_seed']
    candidates=independent_shortlist(context,prior.region_ids)
    production,pa=audit_phase(folder,'production',context,prior,candidates,f,expected_stream_seed(library,model,count,'production'))
    nominees={}
    for fidelity in fidelities:
        combined=None
        for block in production['blocks'][:fidelity//64]:combined=merge_moments(combined,block['moments'])
        require(combined['count']==fidelity//2,'Nested production fidelity prefix')
        nominees[fidelity]=int(candidates[np.argmax(combined['mean'])])
    available=np.setdiff1d(np.arange(702),ids)
    broad,ba=audit_phase(folder,'broad',context,prior,available,512,expected_stream_seed(library,model,count,'broad'))
    rank=available[np.lexsort((available,-np.asarray(broad['moments']['mean'])))];fine_ids=np.array(sorted(set(rank[:16])|set(nominees.values())),int)
    fine,fa=audit_phase(folder,'fine',context,prior,fine_ids,4096,expected_stream_seed(library,model,count,'fine'))
    reference=int(fine_ids[np.argmax(fine['moments']['mean'])]);seal_path=folder/'nominees_before_validation.json';seal=load_json(seal_path)
    require(digest(seal_path)==state['nomination_commitment_sha256'] and {int(k):v for k,v in seal['production_nominees'].items()}==nominees and
            seal['fine_reference_nominee']==reference and seal['fine_candidates']==fine_ids.tolist() and seal['validation_not_opened'] is True and
            seal['return_semantics']=='RB_final_expected_confirmed_best','Nominations sealed before independent validation')
    for phase in ('production','broad','fine'):
        require(seal[phase+'_stream_seed']==expected_stream_seed(library,model,count,phase),'Independent phase seed commitment')
    require({int(k):v for k,v in state['production_nominees'].items()}==nominees and state['reference_nominee']==reference,'Saved phase nominees')
    with np.load(folder/'validation_pair_losses.npz',allow_pickle=False) as archive:
        require(set(archive.files)=={'fidelity','pair_losses','validation_candidates'},'Pair loss artifact schema')
        require(np.array_equal(archive['fidelity'],fidelities),'No heldout alternative-fidelity evaluation')
        losses=archive['pair_losses'];actions=archive['validation_candidates']
    expected_actions=np.array(sorted(set(nominees.values())|{reference}),int)
    require(np.array_equal(actions,expected_actions) and losses.dtype==np.float64,'Fixed validation action/comparison tape')
    ref_position=int(np.flatnonzero(actions==reference)[0]);comparisons=[(ref_position,int(np.flatnonzero(actions==nominees[fidelity])[0])) for fidelity in fidelities]
    _,va=audit_phase(folder,'validation',context,prior,actions,state['actual_validation_fantasies'],
        expected_stream_seed(library,model,count,'validation'),comparisons=comparisons,pair_losses=losses)
    look_audit=audit_look_certifications(state,fidelities,losses,development)
    return state,{'model':model,'observed_count':count,'library_seed':library,'development':development,
        'phases':{'production':pa,'broad':ba,'fine':fa,'validation':va},'certification':look_audit}


def audit_planning_metadata(folder,metadata,chosen,audit_files,context,prior,fantasies,library,model,*,require_audit=True):
    count=len(context['ids']);ei=improvement(context['mean'][:702],np.diag(context['covariance'])[:702],context['incumbent'])
    available=np.setdiff1d(np.arange(702),context['ids']);ei_choice=int(available[np.argmax(ei[available])])
    if count==19:
        require(chosen==ei_choice and metadata['criterion']=='exact_terminal_EI' and metadata['ei_candidate']==ei_choice,'Exact final actual EI boundary')
        return {'terminal_exact_EI':True}
    require(metadata['criterion']=='full_remaining_horizon_EI_base_rollout' and metadata['return_semantics']=='RB_final_expected_confirmed_best' and
            metadata['ei_candidate']==ei_choice and metadata['fantasies']==fantasies,'Registered full-horizon planning semantics')
    candidates=independent_shortlist(context,prior.region_ids)
    require(metadata['first_action_shortlist']==candidates.tolist() and metadata['mean_terminal_utility']==metadata['moments']['mean'],'Planner shortlist/value identity')
    values=np.asarray(metadata['moments']['mean'],float)
    require(chosen==int(candidates[np.argmax(values)]) and metadata['exact_argmax_tie_count']==int(np.sum(values==values.max())),'Actual rollout mean-value argmax')
    phase={'candidates':candidates.tolist(),'fantasies':fantasies,'stream_seed':metadata['stream_seed'],
        'pairs_per_block':metadata['pairs_per_block'],'horizon':20-count,'start_pair':0,'moments':metadata['moments'],
        'blocks':metadata['blocks'],'audit_files':[{'block_id':row.get('block_id',row.get('block')),'path':row['path'],'sha256':row['sha256']} for row in audit_files]}
    _,evidence=audit_phase(folder,'planning',context,prior,candidates,fantasies,expected_stream_seed(library,model,count,'production'),
        payload=phase,required_audits={0} if require_audit else set())
    return evidence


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
    require(profile['completed'] is True and profile['workers']==8 and profile['copies_per_arm']==8 and
            profile['implementation_sha256_before']==profile['implementation_sha256_after']==implementation,'Source-bound complete profile protocol')
    arms=('composition_ei','joint_near_ei','composition_rollout','joint_near_rollout');ladder=[64,256,1024]
    profiled=profile['profiled_fidelities'];excluded=profile['local_excluded_target_fidelities']
    require(profiled==sorted(set(profiled)) and set(profiled)<=set(ladder) and excluded==[f for f in ladder if f not in profiled] and
            profile['local_excluded_target_status']=='unrun_not_required' and
            profile['completed_arm_rejection_rule']=='120+1.25*32*sum(completed8copybatchwalls/8)>2000' and
            {int(key) for key in profile.get('by_fidelity',{})}==set(profiled),'Explicit profiled versus locally excluded target fidelities')
    measured={};measurements=profile['measurements'];ei_measurements={}
    for row in measurements:
        key=(row['fantasies'],row['arm'])
        require(key not in measured and key[0] in profiled and key[1] in arms,'Unique registered profile measurement')
        require(row['copies']==8 and row['completed_episodes']==8 and np.isfinite(row['batch_wall_seconds']) and row['batch_wall_seconds']>0,'Full eight-copy timing evidence')
        require(np.isclose(row['effective_eight_CPU_service_wall_seconds_per_episode'],row['batch_wall_seconds']/8,rtol=1e-12,atol=1e-12),'Eight-CPU service timing')
        measured[key]=row['batch_wall_seconds']/8
        if key[1].endswith('_ei'):
            require(key[1] not in ei_measurements and key[0]==profiled[0],'EI timing batch first measured then reused, not remeasured')
            ei_measurements[key[1]]=key
    projections={f:{32:float('inf'),64:float('inf')} for f in excluded};used=set()
    for fidelity in profiled:
        row=profile['by_fidelity'].get(str(fidelity),profile['by_fidelity'].get(fidelity));times=row['four_arm_service_wall_seconds']
        complete=row['completed_arms'];unrun=row['unrun_arms']
        require(1<=len(complete)<=4 and complete==list(arms[:len(complete)]) and unrun==list(arms[len(complete):]) and
                set(times)==set(complete),'Completed-arm ordered prefix and explicit unrun arms')
        partial=bool(unrun)
        require(row['full_four_arm_measurement_complete'] is (not partial) and row['resource_rejected_after_completed_arms'] is partial and
                row['projection_is_lower_bound'] is partial,'Partial timing is explicitly a rejection lower bound')
        for arm in complete:
            key=ei_measurements.get(arm) if arm.endswith('_ei') else (fidelity,arm)
            require(key in measured and np.isclose(times[arm],measured[key],rtol=1e-12,atol=1e-12),'Reused EI or completed matching rollout profile time')
            used.add(key)
        total=sum(times.values())
        for key in ('sum_four_arm_service_wall_seconds','sum_completed_arm_service_wall_seconds'):
            require(np.isclose(row[key],total,rtol=1e-12,atol=1e-12),'Sum of completed arm services')
        require(not partial or 120+1.25*32*total>2000,'Partial timing can only prove resource ineligibility')
        projections[fidelity]={}
        for libraries in (32,64):
            projected=120+1.25*libraries*total;stored=row['projected_science_seconds'].get(str(libraries),row['projected_science_seconds'].get(libraries))
            require(np.isclose(stored,projected,rtol=1e-12,atol=1e-10),'Prospective full-study projection or rejection lower bound')
            projections[fidelity][libraries]=projected
    require(used==set(measured),'No unaccounted profile measurements')
    require(0<profile['aggregate_peak_rss_bytes']<=12*1024**3,'Aggregate profile memory bound')
    return projections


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
    limit=7200 if config['phase']=='validation' else 2400
    require(0<environment['elapsed_seconds']<=limit,'Stage worker elapsed bound')
    return config,manifest,environment


def audit_validation(output,config_path):
    output=Path(output).resolve();config_path=Path(config_path).resolve()
    config,manifest,environment=audit_manifest(output,config_path)
    require(config['phase']=='validation' and config['library_count']==config['expected_episodes']==0,'Numerical-stage config')
    summary_path=output/'validation_summary.json';summary=load_json(summary_path)
    require(summary['completed'] is True and summary['scientific_fields_generated']==0 and summary['science_authorized'] is False and
            summary['implementation_sha256_before']==summary['implementation_sha256_after']==config['implementation_sha256'],'Complete fake-only source-bound validation')
    profile_path=checked_path(output,summary['resource_profile_file'])
    require(digest(profile_path)==summary['resource_profile_sha256'],'Profile result binding')
    projections=audit_profile(profile_path,config['implementation_sha256'])
    prospective_path=checked_path(config_path.parent,config['stage_binding']['resource_profile_path'])
    require(digest(prospective_path)==config['stage_binding']['resource_profile_sha256'],'Bound prospective validation resource profile')
    prospective=load_json(prospective_path);local_profile=prospective['local_production_profile']
    local_sha=sha256(json.dumps(local_profile,sort_keys=True,allow_nan=False).encode()).hexdigest()
    local_projections=audit_profile(local_profile,config['implementation_sha256'])
    require(local_profile['profiled_fidelities']==[64,256,1024],'All local fidelities profiled or rejected by completed-arm lower bounds')
    local_feasible={f for f,row in local_projections.items() if row[32]<=2000}
    target_feasible={f for f,row in projections.items() if row[32]<=2000};feasible=local_feasible&target_feasible
    require(load_json(profile_path)['profiled_fidelities']==sorted(local_feasible),'Target profiles exactly the LOCAL-eligible fidelities before DEV')
    require(summary['local_profile_canonical_sha256']==local_sha and
            summary['local_resource_feasible_fidelities_at32']==sorted(local_feasible) and
            summary['target_resource_feasible_fidelities_at32']==sorted(target_feasible) and
            summary['resource_feasible_fidelities_at32']==sorted(feasible),'Prospective LOCAL and TARGET feasibility intersection')
    states=[];histories=[];matrices=None;prior=None;initial=None;fields={}
    if feasible:
        matrices,prior,initial=audit_known_priors(output/'known_priors.npz')
        fields[0]=audit_fields(output/'evaluator_only/library-902612051000.npz',matrices)
        require(len(summary['development'])==2,'Both development states retained')
        common=set(feasible)
        for position,model in enumerate(('composition','near')):
            binding=summary['development'][position]
            require(binding['path']==f'development-{model}-6/state_result.json','Fixed development state order')
            path=checked_path(output,binding['path']);require(digest(path)==binding['sha256'],'Development state binding')
            state,evidence=audit_screen_state(path.parent,matrices,prior,fields[0],initial,development=True)
            require(state['library_seed']==902612051000 and state['model']==model and state['observed_count']==6 and
                    binding['certified_fidelities']==state['certified_fidelities'],'Development fixture namespace/outcome')
            states.append(evidence);common &= set(state['certified_fidelities'])
    else:
        common=set();require(summary['development']==[],'No DEV after complete resource infeasibility')
    chosen=max(common) if common else None
    libraries=(64 if projections[chosen][64]<=2000 and local_projections[chosen][64]<=2000 else 32) if chosen else None
    require(summary['chosen_fantasies']==chosen and summary['chosen_library_count']==libraries,'Highest jointly accurate/resource-feasible selection')
    held_expected=[(1,'EI',model,count) for count in (6,12,18) for model in ('composition','near')]+[(2,'rollout',model,12) for model in ('composition','near')]
    held_certified=[];seal_sha=None
    if chosen is not None:
        seal_path=output/'selection_seal_before_heldout.json';seal=load_json(seal_path);seal_sha=digest(seal_path)
        require(summary['selection_seal_sha256']==seal_sha and seal['chosen_fantasies']==chosen and seal['chosen_library_count']==libraries and
                seal['development']==summary['development'] and seal['resource_profile_sha256']==summary['resource_profile_sha256'] and
                seal['local_profile_canonical_sha256']==local_sha and
                seal['local_resource_feasible_fidelities_at32']==sorted(local_feasible) and
                seal['target_resource_feasible_fidelities_at32']==sorted(target_feasible) and
                seal['heldout_fields_generated_or_opened'] is False and seal['implementation_sha256']==config['implementation_sha256'],
                'Immutable fidelity/cohort seal before heldout access')
        require(1<=len(summary['heldout'])<=8,'Nonempty fixed heldout prefix')
        for index,binding in enumerate(summary['heldout']):
            offset,kind,model,count=held_expected[index]
            require(binding['path']==f'heldout-{kind}-{model}-{count}/state_result.json','Fixed heldout order/context type')
            path=checked_path(output,binding['path']);require(digest(path)==binding['sha256'],'Heldout state binding')
            if offset not in fields:fields[offset]=audit_fields(output/f'evaluator_only/library-{902612051000+offset}.npz',matrices)
            ids=None
            if kind=='rollout':
                ids,history_audit=audit_rollout_history(output/f'heldout-rollout-history-{model}',matrices,prior,fields[offset],initial,chosen,902612051000+offset,model)
                histories.append({'model':model,'decisions':history_audit})
            state,evidence=audit_screen_state(path.parent,matrices,prior,fields[offset],initial,development=False,chosen_fantasies=chosen,expected_ids=ids)
            require(state['library_seed']==902612051000+offset and state['model']==model and state['observed_count']==count and
                    binding['certified_fidelities']==state['certified_fidelities'],'Untouched fixed heldout fixture/outcome')
            success=chosen in state['certified_fidelities'];held_certified.append(success);states.append(evidence)
            if not success:require(index==len(summary['heldout'])-1,'No evaluation after final heldout nonpass')
    else:
        require(summary['heldout']==[] and not (output/'selection_seal_before_heldout.json').exists(),'No heldout opening without chosen feasible fidelity')
    passed=chosen is not None and len(held_certified)==8 and all(held_certified)
    require(summary['all_numerical_checks_pass'] is passed,'Global numerical outcome')
    expected_stop=('all_eight_heldout_states_certified_at_frozen_fidelity' if passed else
                   'no_production_fidelity_resource_feasible_at32_libraries' if not feasible else
                   'no_resource_feasible_fidelity_certified_in_both_development_states' if chosen is None else
                   'heldout_final_nonpass_no_fidelity_fallback')
    require(summary['stop_reason']==expected_stop,'Predeclared stopping outcome/no fallback')
    if chosen is not None and not passed:require(held_certified[-1] is False,'Incomplete heldout cannot masquerade as final pass')
    algorithms={name:config['implementation_sha256'][name] for name in ('generator.py','joint_gp.py','rollout.py','controller.py')}
    diagnostics=load_json(output/'diagnostics.json')
    require(diagnostics['all_structural_checks_pass'] is True and diagnostics['all_numerical_checks_pass'] is passed and
            diagnostics['complete_validation_stage'] is True and diagnostics['scientific_fields_generated']==0,'Stage diagnostic outcome')
    return {'schema_version':'p5_planning_v2_validation_audit_v1','phase':'validation','status':'pass' if passed else 'not_passed',
        'audit_integrity_verified':True,'all_independent_checks_pass':passed,'all_numerical_checks_pass':passed,
        'chosen_fantasies':chosen,'library_count':libraries,'source_algorithm_hashes':algorithms,'validated_algorithm_sha256':algorithms,
        'validation_manifest_sha256':digest(output/'artifact_manifest.json'),'validation_summary_sha256':digest(summary_path),
        'validation_config_sha256':digest(config_path),'selection_seal_sha256':seal_sha,'resource_profile_sha256':digest(profile_path),
        'local_profile_canonical_sha256':local_sha,
        'development_states_checked':len(summary['development']),'heldout_states_checked':len(summary['heldout']),
        'heldout_complete':len(held_certified)==8,'stop_reason':summary['stop_reason'],'state_audits':states,'rollout_history_audits':histories,
        'scientific_gp_redraws':0,'hyperparameter_fits':0,'algorithmic_fantasy_replay':True,
        'branch_scope':'Every retained path checked for legality and exact producing-host hash; full-block Gaussian/RB checks for saved raw antithetic world pair in each retained block. Unretained branches bound by producing-host digests/source provenance only.',
        'reference_scope':'Finite full-domain broad screening and fine-set nomination, not true702-action optimum or uniform future-state accuracy guarantee.',
        'numerical_atol':ATOL,'numerical_rtol':RTOL,'verifier_sha256':digest(__file__)}


def policy_fingerprint(prior,ids,y,s,paired):
    payload={'prior':prior.fingerprint if paired else prior.target_fingerprint,'indices':list(map(int,ids)),
             'y':array_digest(np.asarray(y,float)),'paired':paired}
    if paired:payload['s']=array_digest(np.asarray(s,float))
    return sha256(json.dumps(payload,sort_keys=True).encode()).hexdigest()


def forecast_digest(vectors):
    return sha256('|'.join(key+':'+array_digest(vectors[key]) for key in ('mean','variance','ei','eligible')).encode()).hexdigest()


def audit_science_episode(root,record,matrices,prior,fields,initial,fantasies):
    root=Path(root);paired=record['arm'].startswith('joint_near');planning=record['arm'].endswith('rollout')
    seed=record['library_seed'];path=checked_path(root,record['history_file']);history=load_json(path)
    require(digest(path)==record['history_sha256'],'Sealed scientific history')
    require(history['arm']==record['arm'] and history['property_count']==record['property_count']==20 and
            history['characterization_count']==record['characterization_count']==(20 if paired else 0) and
            history['candidate_characterization_available_before_choice'] is False,'Scientific arm/channel/count')
    field_path=checked_path(root,record['evaluator_field_file'])
    require(record['evaluator_field_file']==f'evaluator_only/library-{seed}.npz' and record['sourcefieldhash']==digest(field_path),'Same sealed field across all policies')
    with np.load(checked_path(root,record['snapshot_file']),allow_pickle=False) as archive:vectors={key:archive[key] for key in archive.files}
    require(set(vectors)=={'mean','variance','ei','eligible'} and all(value.shape==(14,702) for value in vectors.values()) and
            vectors['eligible'].dtype==bool and all(vectors[key].dtype==np.float64 and np.isfinite(vectors[key]).all() for key in ('mean','variance','ei')),
            'Full precision actual-decision forecasts')
    lines=(path.parent/'prequery_decisions.jsonl').read_text(encoding='utf-8').splitlines()
    require(len(lines)==14 and len(history['events'])==20,'Fourteen adaptive commitments/twenty receipts')
    ids=[];y=[];s=[];branch_audits=[];errors={'mean':0.,'variance':0.,'ei':0.}
    for index,event in enumerate(history['events']):
        candidate=event['candidate'];require(isinstance(candidate,int) and 0<=candidate<702 and candidate not in ids,'Unique actual synthesis')
        require(event['experiment_index']==index+1 and event['characterization_observed'] is paired,'Actual counted order/observation channel')
        if index<6:
            require(candidate==initial[index] and event['phase']=='initialization' and event['decision_sha256'] is None and
                    event['state_before_sha256'] is None,'Fixed initial paid observations')
        else:
            decision=json.loads(lines[index-6]);row={key:vectors[key][index-6] for key in vectors}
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


def audit_science(output,config_path):
    from itertools import product
    root=Path(output).resolve();config_path=Path(config_path).resolve();config,manifest,environment=audit_manifest(root,config_path)
    require(config['phase']=='science' and config['library_count'] in (32,64) and config['expected_episodes']==4*config['library_count'],'Scientific cohort configuration')
    binding=config['stage_binding'];validation_path=checked_path(config_path.parent,binding['validation_certificate_path']);validation=load_json(validation_path)
    require(digest(validation_path)==binding['validation_certificate_sha256'] and validation['status']=='pass' and
            validation['all_independent_checks_pass'] is True and validation['all_numerical_checks_pass'] is True and
            validation['chosen_fantasies']==binding['chosen_fantasies'] and config['library_count']<=validation['library_count'],
            'Independent validated fidelity/allowed cohort downgrade')
    algorithms={name:config['implementation_sha256'][name] for name in ('generator.py','joint_gp.py','rollout.py','controller.py')}
    require(validation['validated_algorithm_sha256']==validation['source_algorithm_hashes']==algorithms,'Unchanged validated production algorithms')
    matrices,prior,initial=audit_known_priors(root/'known_priors.npz')
    geometry=load_json(root/'geometry_and_initial_sets.json')
    require(geometry['initial_by_case']==[initial] and geometry['start_seed']==2026120509 and geometry['pool_size']==702 and
            np.array_equal(np.asarray(geometry['base_composition']),ternary_geometry()) and geometry['region_ids']==prior.region_ids.tolist(),
            'Unchanged full geometry and fixed start')
    seeds=list(range(202612051000,202612051000+config['library_count']));seal=load_json(root/'source_fields_seal_before_episodes.json')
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
    episode_audits=[audit_science_episode(root,row,matrices,prior,fields[row['library_seed']],initial,binding['chosen_fantasies']) for row in records]
    lookup={(row['library_seed'],row['arm']):row for row in records};primary=load_json(root/'primary_contrasts.json');summary=load_json(root/'summary.json')
    rng=np.random.Generator(np.random.PCG64(2026120522));indices=rng.integers(0,len(seeds),size=(20000,len(seeds)),dtype=np.int64)
    require(primary['library_seeds']==seeds and primary['bootstrap_seed']==2026120522 and primary['resample_indices_sha256']==array_digest(indices) and
            primary['approximate_simultaneous_quantiles']==[.0125,.9875] and primary['practical_delta']==.05,'Registered independent-library bootstrap')
    expected_keys={'joint_near_rollout-minus-'+arm for arm in ('composition_rollout','joint_near_ei')}
    require(set(primary['contrasts'])==expected_keys,'Exactly the two registered primary comparisons')
    recomputed={}
    for reference in ('composition_rollout','joint_near_ei'):
        values=np.asarray([lookup[seed,'joint_near_rollout']['terminal_confirmed_simple_regret']-lookup[seed,reference]['terminal_confirmed_simple_regret'] for seed in seeds])
        interval=np.quantile(values[indices].mean(axis=1),[.0125,.9875],method='linear');row=primary['contrasts']['joint_near_rollout-minus-'+reference]
        close(np.asarray(row['mean']),np.asarray(values.mean()),'Independent primary mean');close(np.asarray(row['approximate_simultaneous_interval']),interval,'Independent primary interval')
        require(row['seed_level_deltas']==values.tolist() and row['registered_worthwhile_effect_supported'] is bool(interval[1]<-.05) and
                row['registered_worthwhile_effect_excluded_at_approximate_precision'] is bool(interval[0]>-.05),'Unchanged registered worthwhile-effect classification')
        recomputed[reference]={'mean':float(values.mean()),'interval':interval.tolist(),'per_library_delta':values.tolist()}
    require(primary['both_registered_worthwhile_effects_supported'] is all(row['interval'][1]<-.05 for row in recomputed.values()) and
            summary['independent_gp_libraries']==len(seeds) and set(summary['arms'])==set(arms),'Primary family outcome and summary scope')
    for arm in arms:
        group=[row for row in records if row['arm']==arm]
        require(summary['arms'][arm]['episodes']==len(seeds),'Absolute scientific arm count')
        close(np.asarray(summary['arms'][arm]['mean_terminal_confirmed_simple_regret']),np.asarray(np.mean([row['terminal_confirmed_simple_regret'] for row in group])),'Absolute arm mean regret')
    diagnostics=load_json(root/'diagnostics.json')
    require(diagnostics['all_structural_checks_pass'] is True and diagnostics['completed_episodes']==len(records) and
            diagnostics['production_fantasies']==binding['chosen_fantasies'] and diagnostics['new_physical_measurements']==0,'Scientific diagnostic scope')
    return {'schema_version':'p5_planning_v2_science_audit_v1','phase':'science','status':'pass','all_independent_checks_pass':True,
        'episodes':len(records),'property_receipts':20*len(records),'structural_receipts':10*len(records),'adaptive_decisions':14*len(records),
        'independent_gp_libraries':len(seeds),'starts_per_library':1,'chosen_fantasies':binding['chosen_fantasies'],
        'episode_audits':episode_audits,'primary_recomputed':recomputed,'registered_delta':.05,
        'initial_optimum_episodes':sum(row['initial_optimum'] for row in episode_audits),'terminal_optimum_episodes':sum(row['terminal_optimum'] for row in episode_audits),
        'actual_optimum_region_by_library':{str(seed):int(prior.region_ids[int(np.argmax(fields[seed]['y']))]) for seed in seeds},
        'science_manifest_sha256':digest(root/'artifact_manifest.json'),'science_config_sha256':digest(config_path),
        'validation_certificate_sha256':digest(validation_path),'validated_algorithm_sha256':algorithms,
        'scientific_gp_redraws':0,'hyperparameter_fits':0,'algorithmic_fantasy_replay':True,
        'hypothetical_branch_scope':'Full-block Gaussian/RB verification of the retained raw antithetic world pair for saved blocks at actual counts6/12/18; all candidate aggregate/selection metadata checked. Unretained branches have producing-host hash/source provenance, not independent full replay.',
        'verifier_sha256':digest(__file__)}


if __name__=='__main__':
    from argparse import ArgumentParser
    from threadpoolctl import threadpool_limits
    parser=ArgumentParser();parser.add_argument('--phase',choices=['validation','science'],required=True)
    parser.add_argument('--output',required=True);parser.add_argument('--config',required=True);parser.add_argument('--certificate',required=True)
    args=parser.parse_args()
    with threadpool_limits(limits=1):certificate=(audit_validation if args.phase=='validation' else audit_science)(args.output,args.config)
    Path(args.certificate).write_text(json.dumps(certificate,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    keys=('status','all_numerical_checks_pass','chosen_fantasies','library_count','heldout_states_checked') if args.phase=='validation' else ('status','episodes','property_receipts','adaptive_decisions')
    print(json.dumps({key:certificate[key] for key in keys}))
