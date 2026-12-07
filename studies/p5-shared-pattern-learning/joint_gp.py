"""Exact two-component Bayesian GP inference for shared-pattern learning.
Y and S are conditionally independent given their registered pattern index.
No continuous fitting, empirical scaling, jitter retry, or moment-matched EI.
"""
from dataclasses import dataclass, field
from hashlib import sha256
import json
import numpy as np
from scipy.linalg import cho_factor, cho_solve
from scipy.special import logsumexp, ndtr
from scipy.spatial.distance import cdist

KERNEL_SETTINGS={'kernel':'matern52','lengthscales':[.12,.45],'component_variance':1.,
    'latent_diagonal_residual':1e-10,'observation_noise_variance':0.,'known_mean':0.}
PATTERN_PRIOR=np.array([.5,.5])
MODES=('property_only','shared_pattern','independent_source_null','known_pattern_oracle')


def array_digest(values):
    values=np.ascontiguousarray(values)
    prefix=json.dumps({'shape':list(values.shape),'dtype':str(values.dtype)},sort_keys=True).encode()
    return sha256(prefix+values.tobytes()).hexdigest()


def numeric(values,name):
    values=np.asarray(values)
    if values.dtype.kind not in 'iuf' or not np.isfinite(values).all():
        raise ValueError(name+' must be finite real numeric values.')
    return np.asarray(values,float)


def ternary_grid(denominator=25):
    if denominator!=25:raise ValueError('Full registered geometry has denominator25.')
    return np.array([[i/25,j/25,(25-i-j)/25] for i in range(26) for j in range(26-i)],float)


def matern52(x,length):
    radius=np.sqrt(5)*cdist(x,x)/length
    return (1+radius+radius**2/3)*np.exp(-radius)+1e-10*np.eye(len(x))


@dataclass(frozen=True)
class PriorBank:
    composition:np.ndarray
    covariance:np.ndarray
    metadata:dict
    fingerprint:str=field(init=False)
    def __post_init__(self):
        self.composition.setflags(write=False);self.covariance.setflags(write=False)
        object.__setattr__(self,'fingerprint',sha256((array_digest(self.composition)+'|'+array_digest(self.covariance)).encode()).hexdigest())


def build_priors(composition):
    x=numeric(composition,'Public composition')
    if x.ndim!=2 or x.shape[1]!=3 or np.any(x<0) or not np.allclose(x.sum(axis=1),1.,rtol=0,atol=1e-12):
        raise ValueError('Invalid ternary geometry.')
    matrices=np.stack([matern52(x,length) for length in KERNEL_SETTINGS['lengthscales']])
    return PriorBank(x.copy(),matrices,dict(KERNEL_SETTINGS,pattern_prior=PATTERN_PRIOR.tolist(),empirical_normalization=False))


def validate_observations(bank,indices,y,s=None):
    ids=np.asarray(indices);y=numeric(y,'Acquired property')
    if (ids.ndim!=1 or ids.dtype.kind not in 'iu' or not len(ids) or len(set(ids.tolist()))!=len(ids)
            or np.any(ids<0) or np.any(ids>=len(bank.composition)) or y.shape!=ids.shape):
        raise ValueError('Unique acquired candidate IDs and matching values required.')
    if s is not None:
        s=numeric(s,'Acquired structure')
        if s.shape!=ids.shape:raise ValueError('Structure must be acquired at exactly the property rows.')
    return ids.astype(int),y,s


def conditional_component(covariance,ids,values):
    observed=covariance[np.ix_(ids,ids)];factor=cho_factor(observed,lower=True)
    alpha=cho_solve(factor,values);cross=covariance[:,ids]
    mean=cross@alpha
    variance=np.diag(covariance).copy()-np.sum(cross*cho_solve(factor,cross.T).T,axis=1)
    log_likelihood=-.5*(values@alpha+2*np.log(np.diag(factor[0])).sum()+len(ids)*np.log(2*np.pi))
    if not np.isfinite(log_likelihood) or not np.isfinite(mean).all() or not np.isfinite(variance).all() or variance.min() < -1e-8:
        raise ValueError('Invalid exact Gaussian result; no numerical jitter/refit fallback.')
    variance=np.maximum(variance,0.);mean[ids]=values;variance[ids]=0.
    return mean,variance,float(log_likelihood)


def gaussian_log_likelihood(covariance,ids,values):
    factor=cho_factor(covariance[np.ix_(ids,ids)],lower=True)
    result=-.5*(values@cho_solve(factor,values)+2*np.log(np.diag(factor[0])).sum()+len(ids)*np.log(2*np.pi))
    if not np.isfinite(result):raise ValueError('Nonfinite exact likelihood.')
    return float(result)


def weights_from_log_likelihood(log_likelihood):
    log_likelihood=numeric(log_likelihood,'Component log likelihood')
    if log_likelihood.shape!=(2,):raise ValueError('Exactly two models required.')
    log_weights=np.log(PATTERN_PRIOR)+log_likelihood
    weights=np.exp(log_weights-logsumexp(log_weights))
    weights=weights/weights.sum()
    if not np.isfinite(weights).all() or np.any(weights<0) or not np.isclose(weights.sum(),1.,atol=1e-14):
        raise ValueError('Invalid normalized Bayesian model weights.')
    return weights


def expected_improvement(mean,variance,incumbent):
    mean=numeric(mean,'Predictive mean');variance=numeric(variance,'Predictive variance')
    if mean.shape!=variance.shape or np.any(variance<0) or not np.isfinite(incumbent):raise ValueError('Invalid EI inputs.')
    sd=np.sqrt(variance);delta=mean-float(incumbent)
    z=np.divide(delta,sd,out=np.zeros_like(delta),where=sd>0)
    return np.maximum(np.where(sd>0,delta*ndtr(z)+sd*np.exp(-.5*z*z)/np.sqrt(2*np.pi),np.maximum(delta,0.)),0.)


def posterior(bank,indices,y,s=None,*,mode,oracle_index=None):
    if mode not in MODES:raise ValueError('Unregistered information model.')
    ids,y,s=validate_observations(bank,indices,y,s)
    if mode in ['shared_pattern','independent_source_null'] and s is None:raise ValueError('Acquired structure required.')
    if mode!='known_pattern_oracle' and oracle_index is not None:raise ValueError('True pattern cannot enter an unknown-pattern arm.')
    components=[conditional_component(k,ids,y) for k in bank.covariance]
    means=np.stack([item[0] for item in components]);variances=np.stack([item[1] for item in components])
    log_y=np.array([item[2] for item in components]);log_s=np.zeros(2)
    if s is not None:log_s=np.array([gaussian_log_likelihood(k,ids,s) for k in bank.covariance])
    if mode=='known_pattern_oracle':
        if oracle_index not in [0,1]:raise ValueError('Oracle diagnostic requires an explicit pattern index.')
        weights=np.zeros(2);weights[oracle_index]=1.
        log_weights=[0. if i==oracle_index else None for i in range(2)]
    else:
        score=np.log(PATTERN_PRIOR)+(log_y+log_s if mode=='shared_pattern' else log_y)
        log_weights=(score-logsumexp(score)).tolist()
        weights=weights_from_log_likelihood(log_y+log_s if mode=='shared_pattern' else log_y)
    source_weights=weights.copy() if mode=='shared_pattern' else weights_from_log_likelihood(log_s)
    component_ei=expected_improvement(means,variances,float(y.max()))
    mixture_ei=weights@component_ei
    mean=weights@means;variance=weights@(variances+means**2)-mean**2
    if not np.isfinite(mixture_ei).all() or variance.min() < -1e-8:raise ValueError('Invalid mixture prediction.')
    return {'component_mean':means,'component_variance':variances,'component_ei':component_ei,
        'weights':weights,'log_weights':log_weights,'source_weights':source_weights,'log_y_likelihood':log_y,'log_s_likelihood':log_s,
        'ei':mixture_ei,'mean':mean,'variance':np.maximum(variance,0.),
        'model_scope':'Exact finite GP mixture; EI is weighted component EI, not moment-matched Gaussian EI',
        'conditional_source_changes_component_Y_posterior':False}


def covariance_identifiability(bank,indices):
    """Prior-only exact Gaussian KLs; no random fields or observed values."""
    ids=np.asarray(indices,int);n=len(ids)
    if len(set(ids.tolist()))!=n or n<1 or np.any(ids<0) or np.any(ids>=len(bank.composition)):raise ValueError('Invalid prior-only rows.')
    matrices=[k[np.ix_(ids,ids)] for k in bank.covariance]
    factors=[cho_factor(k,lower=True) for k in matrices]
    logdets=[float(2*np.log(np.diag(f[0])).sum()) for f in factors]
    kl=[float(.5*(np.trace(cho_solve(factors[1-i],matrices[i]))-n+logdets[1-i]-logdets[i])) for i in range(2)]
    average=(matrices[0]+matrices[1])/2
    average_factor=cho_factor(average,lower=True)
    average_logdet=float(2*np.log(np.diag(average_factor[0])).sum())
    affinity=float(np.exp(.25*(logdets[0]+logdets[1])-.5*average_logdet))
    if not np.isfinite(affinity) or not 0 < affinity <= 1.+1e-12:raise ValueError('Invalid prior Gaussian affinity.')
    affinity=min(1.,affinity)
    return {'bhattacharyya_affinity':affinity,'shared_paired_affinity':affinity**2,
        'affinity_reduction_with_shared_replica':affinity-affinity**2,
        'equal_prior_bayes_error_lower_bound':float((1-np.sqrt(max(0.,1-affinity**2)))/2),
        'equal_prior_bayes_error_upper_bound':affinity/2,
        'property_KL_0_to_1':kl[0],'property_KL_1_to_0':kl[1],
        'shared_paired_KL_0_to_1':2*kl[0],'shared_paired_KL_1_to_0':2*kl[1],
        'source_information_given_known_pattern':0.,'observed_count':n,
        'scope':'Known zero-mean Gaussian law before any field draws; no empirical identifiability estimate'}
