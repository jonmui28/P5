"""Finite mixture of local Gaussian approximations to a nonlinear auxiliary GP.

This is NOT exact function-network inference. Upstream score-function draws
represent between-component uncertainty; within-component score covariance is
propagated through the downstream GP mean's Jacobian. A composition-only branch
allows zero cross-source value. All post-initial observations reweight/condition
every component, including property-only observations with no spectrum.
"""
import numpy as np
from scipy.linalg import cho_factor,cho_solve
from scipy.spatial.distance import cdist
from scipy.special import logsumexp
from cost_aware_kg import Action
from kg_precision import AuditedGaussian
from kg_mixture import FiniteGaussianMixture
from diagnostic import matern,regression


def upstream(x,initial,g):
    n=len(x); initial=np.asarray(initial,int); mean=[];cov=[];parameters=[]
    d=cdist(x,x); train=cdist(x[initial],x[initial])
    for j in range(2):
        location=float(g[:,j].mean());scale=max(float(g[:,j].std()),.05);z=(g[:,j]-location)/scale
        candidates=[]
        for length in (.1,.25,.6):
            k=np.exp(-.5*(train/length)**2)+.01*np.eye(len(initial))
            factor=cho_factor(k,lower=True);precision=cho_solve(factor,np.eye(len(initial)));alpha=precision@z
            diagonal=np.diag(precision);error=alpha/diagonal
            criterion=float(.5*np.mean(np.log(2*np.pi/diagonal)+error**2*diagonal))
            candidates.append((criterion,length,factor,alpha))
        criterion,length,factor,alpha=min(candidates,key=lambda a:a[:2])
        k=np.exp(-.5*(d/length)**2);cross=k[:,initial]
        m=location+scale*cross@alpha
        c=scale**2*(k-cross@cho_solve(factor,cross.T));c=(c+c.T)/2
        m[initial]=g[:,j];c[initial,:]=0;c[:,initial]=0
        mean.append(m);cov.append(c);parameters.append({'length':length,'loo':criterion,'scale':scale})
    return np.column_stack(mean),cov,parameters


def downstream(x,initial,y,g_train,g_all,mode='nonlinear',settings=None):
    initial=np.asarray(initial,int); n=len(x); location=float(np.mean(y));scale=max(float(np.std(y)),.05);z=(y-location)/scale
    if settings is None:
        _,_,settings=regression(x[initial],y,x,g_train,g_all,mode)
    lx=settings['composition_length'];noise=settings['nugget'];label=settings['kernel']
    k=matern(x,x,lx);kt=matern(x[initial],x[initial],lx);cross=matern(x,x[initial],lx)
    derivative=np.zeros((n,2,len(initial)))
    if mode=='nonlinear':
        bits=label.split('-');lg=float(bits[1]);weight=float(bits[3])
        k+=weight*np.exp(-.5*(cdist(g_all,g_all)/lg)**2)
        kt+=weight*np.exp(-.5*(cdist(g_train,g_train)/lg)**2)
        sg=weight*np.exp(-.5*(cdist(g_all,g_train)/lg)**2);cross+=sg
        derivative=-np.einsum('ni,nij->nji',sg,g_all[:,None,:]-g_train[None,:,:])/lg**2
    elif mode=='linear':
        weight=float(label.split('-')[1]);k+=weight*g_all@g_all.T;kt+=weight*g_train@g_train.T;cross+=weight*g_all@g_train.T
        derivative=np.broadcast_to((weight*g_train.T)[None,:,:],(n,2,len(initial))).copy()
    factor=cho_factor(kt+noise*np.eye(len(initial)),lower=True);alpha=cho_solve(factor,z)
    mean=location+scale*(cross@alpha)
    covariance=scale**2*(k-cross@cho_solve(factor,cross.T));covariance=(covariance+covariance.T)/2
    jacobian=scale*np.einsum('nji,i->nj',derivative,alpha)
    mean[initial]=y;covariance[initial,:]=0;covariance[:,initial]=0;jacobian[initial]=0
    log_evidence=float(-.5*(z@alpha+2*np.log(np.diag(factor[0])).sum()+len(y)*np.log(2*np.pi)))
    return mean,covariance,jacobian,settings,log_evidence


def component(y_mean,y_cov,g_mean,g_cov,jacobian):
    n=len(y_mean);means=np.concatenate([y_mean,g_mean[:,0],g_mean[:,1]])
    covariance=np.zeros((3*n,3*n));covariance[:n,:n]=y_cov
    for j in range(2):
        sl=slice((j+1)*n,(j+2)*n);cross=jacobian[:,j,None]*g_cov[j]
        covariance[:n,sl]=cross;covariance[sl,:n]=cross.T;covariance[sl,sl]=g_cov[j]
        covariance[:n,:n]+=jacobian[:,j,None]*g_cov[j]*jacobian[None,:,j]
    return AuditedGaussian(means,covariance,n)


def build(x,initial,observed_y,observed_g,particles=16,within_fraction=.35,random_seed=0,
          independence_mass=.5,shrinkage='fixed'):
    """Only observed initial outputs are accepted. No hidden full-spectrum array."""
    x=np.asarray(x,float);ids=np.asarray(initial,int);y=np.asarray(observed_y,float);g=np.asarray(observed_g,float)
    if len(ids)<6 or g.shape!=(len(ids),2) or y.shape!=(len(ids),) or len(set(ids))!=len(ids):
        raise ValueError('Unique observed initial paired values required.')
    if particles<2 or particles%2 or not 0<within_fraction<=1 or not 0<independence_mass<1:
        raise ValueError('Even particle count, positive within-component fraction and nondegenerate independence mass required.')
    gm,gc,up=upstream(x,ids,g)
    ym,yc,jac,settings,evidence=downstream(x,ids,y,g,gm)
    pm,pc,_,pfit,pevidence=downstream(x,ids,y,g,gm,mode='composition')
    mass=independence_mass
    if shrinkage=='empirical_evidence':
        # Empirical-Bayes heuristic after initial-only kernel selection, not a
        # fully integrated Bayes factor. Freeze before any adaptive observation.
        logs=np.array([np.log(mass)+pevidence,np.log1p(-mass)+evidence]);mass=float(np.exp(logs-logsumexp(logs))[0])
        mass=float(np.clip(mass,.01,.99))
    elif shrinkage!='fixed':raise ValueError('Unknown shrinkage rule.')
    # Both relationship classes use IDENTICAL upstream particle distributions.
    # Otherwise an XRD observation could change class odds merely by detecting
    # finite-particle versus full-Gaussian approximation differences.
    pieces=[];weights=[];labels=[]
    factors=[]
    for c in gc:
        vals,vec=np.linalg.eigh(c)
        if vals.min()<-1e-8:raise ValueError('Upstream covariance lost positive semidefiniteness.')
        factors.append(vec*np.sqrt(np.maximum(vals,0))[None,:])
    rng=np.random.default_rng(random_seed)
    draws=rng.normal(size=(particles//2,2,len(x)));draws=np.concatenate([draws,-draws])
    for p in range(particles):
        draw=gm.copy()
        for j in range(2):draw[:,j]+=np.sqrt(1-within_fraction)*(factors[j]@draws[p,j])
        draw[ids]=g
        mean,cov,jac,_,_=downstream(x,ids,y,g,draw,settings=settings)
        pieces.append(component(pm,pc,draw,[within_fraction*c for c in gc],np.zeros_like(jac)))
        weights.append(mass/particles);labels.append(f'independent-draw-{p}')
        pieces.append(component(mean,cov,draw,[within_fraction*c for c in gc],jac))
        weights.append((1-mass)/particles);labels.append(f'latent-draw-{p}')
    model=FiniteGaussianMixture(pieces,weights,labels)
    parameters={'particles':particles,'within_fraction':within_fraction,'independence_mass':mass,'shrinkage':shrinkage,
        'upstream':up,'downstream':settings,'composition':pfit,'initial_only':True,'initial_indices':ids.tolist(),
        'approximation':'Antithetic upstream-function draws plus within-component GP-mean Jacobian propagation. Downstream GP covariance evaluated at each draw; finite mixture conditioning exact for this approximation, not exact nonlinear-network inference.',
        'unintegrated':'Frozen initial PCA and empirically selected kernels/scales; no continuous hyperparameter or encoder posterior.',
        'mean_spectral_covariance_trace':float(np.mean([np.trace(c) for c in gc])),
        'component_log_evidence_initial':{'nonlinear':evidence,'composition':pevidence}}
    return model,parameters


def composition_model(x,initial,y,observed_g=None):
    n=len(x);g=np.zeros((len(initial),2)) if observed_g is None else observed_g
    mean,cov,_,fit,_=downstream(x,initial,np.asarray(y),g,np.zeros((n,2)),mode='composition')
    # Independent spectral channels are not supplied to or queried by this arm.
    return component(mean,cov,np.zeros((n,2)),[np.eye(n),np.eye(n)],np.zeros((n,2))),fit
