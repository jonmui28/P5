"""Fixed20-count EI with characterization available only after selected synthesis."""
from hashlib import sha256
import json
import numpy as np
import joint_gp as gp

ARMS=('property_only_ei','shared_pattern_ei','independent_source_null_ei','known_pattern_oracle_ei')
ARM_MODES=dict(zip(ARMS,gp.MODES))
EXPERIMENT_BUDGET=20
INITIAL_EXPERIMENTS=6
VECTOR_KEYS=('component_mean','component_variance','component_ei','weights','ei','eligible')


def plain(value):
    if isinstance(value,np.ndarray):return value.tolist()
    if isinstance(value,np.generic):return value.item()
    if isinstance(value,dict):return {k:plain(v) for k,v in value.items()}
    if isinstance(value,(list,tuple)):return [plain(v) for v in value]
    return value


def vector_digest(vectors):
    return sha256('|'.join(key+':'+gp.array_digest(vectors[key]) for key in VECTOR_KEYS).encode()).hexdigest()


def state_fingerprint(bank,indices,y,s,mode,oracle_index):
    state={'prior':bank.fingerprint,'mode':mode,'indices':list(map(int,indices)),
        'y_sha256':gp.array_digest(np.asarray(y,float))}
    if mode in ['shared_pattern','independent_source_null']:state['s_sha256']=gp.array_digest(np.asarray(s,float))
    if mode=='known_pattern_oracle':state['oracle_pattern_index']=int(oracle_index)
    return sha256(json.dumps(state,sort_keys=True).encode()).hexdigest()


def entropy(weights):
    weights=np.asarray(weights,float);positive=weights>0
    return float(-np.sum(weights[positive]*np.log(weights[positive])))


def run_episode(bank,initial,observer,arm,decisions_file=None,*,oracle_index=None,heartbeat=None):
    if arm not in ARMS:raise ValueError('Unregistered information arm.')
    mode=ARM_MODES[arm]
    if mode!='known_pattern_oracle' and oracle_index is not None:raise ValueError('True pattern forbidden in unknown-pattern arms.')
    if mode=='known_pattern_oracle' and oracle_index not in [0,1]:raise ValueError('Oracle arm requires its explicitly disclosed index.')
    initial=np.asarray(initial);n=len(bank.composition)
    if (initial.ndim!=1 or initial.dtype.kind not in 'iu' or len(initial)!=6 or len(set(initial.tolist()))!=6
            or initial.min()<0 or initial.max()>=n or n<20):raise ValueError('Six unique legal initial rows and at least20 candidates required.')
    channel={'shared_pattern':'shared','independent_source_null':'independent'}.get(mode)
    ids=[];y=[];s=[];events=[];decisions=[];rows=[]
    def fingerprint():return state_fingerprint(bank,ids,y,s,mode,oracle_index)
    def observe(candidate,phase,before=None,decision_sha=None):
        observation=observer.query(int(candidate),channel)
        ids.append(int(candidate));y.append(float(observation['y']))
        if channel is not None:s.append(float(observation['s']))
        if not np.isfinite(y[-1]) or (channel is not None and not np.isfinite(s[-1])):raise ValueError('Nonfinite actual receipt.')
        event={'experiment_index':len(ids),'candidate':int(candidate),'phase':phase,'observed_y':y[-1],
            'characterization_observed':channel is not None,'source_channel':channel,
            'observation_receipt':observation['receipt'],'decision_sha256':decision_sha,
            'state_before_sha256':before,'state_after_sha256':fingerprint(),'confirmed_best_observed':float(max(y))}
        if channel is not None:event['observed_s']=s[-1]
        events.append(event)
        if heartbeat is not None:heartbeat(len(ids))
    for candidate in initial:observe(candidate,'initialization')
    while len(ids)<20:
        post=gp.posterior(bank,ids,y,s if channel else None,mode=mode,oracle_index=oracle_index)
        eligible=np.ones(n,bool);eligible[ids]=False
        ei=post['ei'].copy();ei[~eligible]=0.
        available=np.flatnonzero(eligible);candidate=int(available[np.argmax(ei[available])])
        vectors={key:post[key].copy() for key in VECTOR_KEYS if key not in ['eligible','ei']}
        vectors.update(ei=ei,eligible=eligible)
        before=fingerprint()
        row={'step':len(decisions),'next_experiment_index':len(ids)+1,'candidate':candidate,
            'state_before_sha256':before,'vectors_sha256':vector_digest(vectors),'selected_ei':float(ei[candidate]),
            'incumbent':float(max(y)),'property_pattern_weights':post['weights'].tolist(),
            'source_pattern_weights':post['source_weights'].tolist(),'normalized_log_property_pattern_weights':post['log_weights'],
            'zero_oracle_log_weight_encoding':'null means negative infinity; exact known-pattern reference only','property_pattern_entropy':entropy(post['weights']),
            'log_y_likelihood':post['log_y_likelihood'].tolist(),'log_s_likelihood':post['log_s_likelihood'].tolist(),
            'exact_argmax_tie_count':int(np.sum(ei[available]==ei[candidate])),
            'near_argmax_count_relative_1e_12':int(np.sum(np.abs(ei[available]-ei[candidate])<=1e-12*max(1.,abs(float(ei[candidate]))))),
            'mode':mode,'candidate_structure_available_before_choice':False,'true_pattern_available_to_policy':mode=='known_pattern_oracle',
            'criterion':'exact_posterior_weighted_component_EI'}
        serialized=json.dumps(plain(row),sort_keys=True,allow_nan=False)
        decision_sha=sha256(serialized.encode()).hexdigest()
        if decisions_file is not None:decisions_file.write(serialized+'\n');decisions_file.flush()
        decisions.append(row|{'decision_sha256':decision_sha});rows.append(vectors)
        if fingerprint()!=before:raise ValueError('State changed after commitment before observation.')
        observe(candidate,'mixture_ei_adaptive_experiment',before,decision_sha)
    final=gp.posterior(bank,ids,y,s if channel else None,mode=mode,oracle_index=oracle_index)
    best=min(range(20),key=lambda j:(-y[j],ids[j]));recommendation=int(np.argmax(final['mean']))
    stacks={key:np.stack([row[key] for row in rows]) for key in VECTOR_KEYS}
    return {'arm':arm,'mode':mode,'initial':initial.tolist(),'events':events,'decisions':decisions,
        'experiments_used':20,'property_measured':sorted(ids),'characterization_measured':sorted(ids) if channel else [],
        'source_channel':channel,'confirmed_best_observed':float(y[best]),'confirmed_recommendation':ids[best],
        'final_property_pattern_weights':final['weights'].tolist(),'final_normalized_log_property_pattern_weights':final['log_weights'],
        'final_source_pattern_weights':final['source_weights'].tolist(),
        'source_weights_semantics':{'shared_pattern':'sharedtheta posterior','independent_source_null':'separate independentthetaS posterior','property_only':'unobservedsource prior placeholder','known_pattern_oracle':'unobservedsource prior placeholder'}[mode],
        'final_posterior_recommendation':recommendation,'final_recommendation_confirmed':recommendation in ids,
        'final_state_sha256':fingerprint(),'stop_reason':'exactly20_synthesis_property_experiments_completed',
        'model_scope':'Correctly specified finite two-model Bayesian GP; source affects shared-pattern weights only; exact weighted component EI',
        'true_pattern_available_to_policy':mode=='known_pattern_oracle'},stacks
