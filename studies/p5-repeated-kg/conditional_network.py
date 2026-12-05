"""Quadrature reference for paired initial data → one XRD → final property.

Integrates the nonlinear downstream GP at uncertain inputs without particles
or a local Jacobian. Hyperparameters/PCA are still frozen empirical fits.
General sequential conditioning on a property with unobserved parent is NOT
implemented; this reference must not be presented as a complete BO surrogate.
"""
from copy import copy
import numpy as np
from numpy.polynomial.hermite import hermgauss
from scipy.linalg import cho_factor,cho_solve
from scipy.spatial.distance import cdist
from scipy.special import ndtr,expit,logsumexp
from nonlinear import upstream,downstream
from diagnostic import matern


def normal_ei(mean,variance,incumbent):
    sd=np.sqrt(np.maximum(variance,0));delta=np.asarray(mean)-incumbent
    z=np.divide(delta,sd,out=np.zeros_like(delta),where=sd>0)
    return np.where(sd>0,delta*ndtr(z)+sd*np.exp(-.5*z*z)/np.sqrt(2*np.pi),np.maximum(delta,0))


class ConditionalNetwork:
    def __init__(self,x,initial,observed_y,observed_g):
        self.x=np.asarray(x,float);self.initial=np.asarray(initial,int);self.y=np.asarray(observed_y,float);self.g=np.asarray(observed_g,float)
        if self.y.shape!=(len(self.initial),) or self.g.shape!=(len(self.initial),2) or len(self.initial)<6:raise ValueError('Paired initial data required.')
        self.g_mean,self.g_cov,up=upstream(self.x,self.initial,self.g)
        _,_,_,fit,likelihood=downstream(self.x,self.initial,self.y,self.g,self.g_mean)
        comp_mean,comp_cov,_,compfit,comp_likelihood=downstream(self.x,self.initial,self.y,self.g,self.g_mean,mode='composition')
        self.comp_mean=comp_mean;self.comp_variance=np.maximum(np.diag(comp_cov),0)
        self.independence_mass=float(np.clip(expit(comp_likelihood-likelihood),.01,.99))
        self.location=float(np.mean(self.y));self.scale=max(float(np.std(self.y)),.05);z=(self.y-self.location)/self.scale
        self.lx=fit['composition_length'];bits=fit['kernel'].split('-');self.lg=float(bits[1]);self.weight=float(bits[3])
        kernel=matern(self.x[self.initial],self.x[self.initial],self.lx)
        kernel+=self.weight*np.exp(-.5*(cdist(self.g,self.g)/self.lg)**2)
        self.factor=cho_factor(kernel+fit['nugget']*np.eye(len(self.initial)),lower=True);self.alpha=cho_solve(self.factor,z)
        self.scanned=set(map(int,self.initial));self.incumbent=float(self.y.max())
        self.parameters={'upstream':up,'downstream':fit,'composition':compfit,'independence_mass':self.independence_mass,
            'initial_indices':self.initial.tolist(),'reference_scope':'Paired starting data; XRD-only conditioning; one final property assay. Conditional fitted GP reference, not fully Bayesian hyperparameter inference.',
            'initial_nugget':'Same initial regularized GP posterior as local-mixture comparator; no claim of simulator observation noise or correct calibration.'}

    def conditional_values(self,indices,scores):
        indices=np.asarray(indices,int);scores=np.asarray(scores,float)
        if scores.shape!=(len(indices),2):raise ValueError('Each query needs its material coordinate and two scores.')
        cross=matern(self.x[indices],self.x[self.initial],self.lx)
        cross+=self.weight*np.exp(-.5*(cdist(scores,self.g)/self.lg)**2)
        mean=self.location+self.scale*(cross@self.alpha)
        variance=self.scale**2*np.maximum(1+self.weight-np.sum(cross*cho_solve(self.factor,cross.T).T,axis=1),0)
        # Initial material values are known exactly; the conditional reference
        # over unmeasured materials is the same fitted downstream process.
        known={int(i):float(v) for i,v in zip(self.initial,self.y)}
        for j,index in enumerate(indices):
            if int(index) in known:mean[j]=known[int(index)];variance[j]=0.
        return mean,variance

    @staticmethod
    def quadrature(order):
        if order<2:raise ValueError('At least two Hermite nodes per score required.')
        nodes,weights=hermgauss(order)
        first,second=np.meshgrid(nodes,nodes,indexing='ij');points=np.column_stack([first.ravel(),second.ravel()])
        mass=np.outer(weights,weights).ravel()/np.pi
        return points,mass

    def _integrate(self,indices,order,kind,observed=None):
        ids=np.asarray(indices,int);points,weights=self.quadrature(order)
        variances=np.column_stack([np.maximum(np.diag(c)[ids],0) for c in self.g_cov])
        scores=self.g_mean[ids,None,:]+np.sqrt(2*variances)[:,None,:]*points[None,:,:]
        repeated=np.repeat(ids,len(points));flat=scores.reshape(-1,2)
        # Batch allocations so 49×48² reference points stay below worker memory.
        means=[];variances_y=[]
        for offset in range(0,len(flat),16384):
            mean,var=self.conditional_values(repeated[offset:offset+16384],flat[offset:offset+16384])
            means.append(mean);variances_y.append(var)
        mean=np.concatenate(means).reshape(len(ids),-1);var=np.concatenate(variances_y).reshape(len(ids),-1)
        mass=self.independence_mass
        if kind=='ei':
            nonlinear=normal_ei(mean,var,self.incumbent)@weights
            return mass*normal_ei(self.comp_mean[ids],self.comp_variance[ids],self.incumbent)+(1-mass)*nonlinear
        if kind=='score':
            actual=np.asarray(observed,float)
            if actual.shape!=(len(ids),) or any(int(i) in self.initial for i in ids):raise ValueError('Score only unmeasured property predictions.')
            residual=actual[:,None]-mean;safe_var=np.maximum(var,1e-12)
            nonlinear_cdf=ndtr(residual/np.sqrt(safe_var))@weights
            nonlinear_logp=logsumexp(np.log(weights)[None,:]-.5*(np.log(2*np.pi*safe_var)+residual**2/safe_var),axis=1)
            comp_var=np.maximum(self.comp_variance[ids],1e-12);comp_residual=actual-self.comp_mean[ids]
            cdf=mass*ndtr(comp_residual/np.sqrt(comp_var))+(1-mass)*nonlinear_cdf
            log_mass=-np.inf if mass==0 else np.log(mass)
            log_other=-np.inf if mass==1 else np.log1p(-mass)
            if hasattr(self,'class_log_weights'):log_mass,log_other=self.class_log_weights
            logp=logsumexp(np.vstack([log_mass-.5*(np.log(2*np.pi*comp_var)+comp_residual**2/comp_var),
                log_other+nonlinear_logp]),axis=0)
            predicted=mass*self.comp_mean[ids]+(1-mass)*(mean@weights)
            return {'rmse':float(np.sqrt(np.mean((actual-predicted)**2))),
                'coverage90':float(np.mean((cdf>=.05)&(cdf<=.95))), 'nlpd':float(-np.mean(logp)),
                'cdf':cdf.tolist(),'log_density':logp.tolist()}
        nonlinear_mean=mean@weights;nonlinear_second=(var+mean**2)@weights
        total_mean=mass*self.comp_mean[ids]+(1-mass)*nonlinear_mean
        total_second=mass*(self.comp_variance[ids]+self.comp_mean[ids]**2)+(1-mass)*nonlinear_second
        return total_mean,np.maximum(total_second-total_mean**2,0)

    def expected_improvement(self,indices,order=32):return self._integrate(indices,order,'ei')

    def moments(self,indices,order=32):return self._integrate(indices,order,'moments')

    def predictive_metrics(self,indices,observed,order=32):return self._integrate(indices,order,'score',observed)

    def with_scan(self,index,values):
        if index in self.scanned:raise ValueError('Spectrum is already known.')
        values=np.asarray(values,float)
        if values.shape!=(2,) or not np.isfinite(values).all():raise ValueError('A spectrum reveals two frozen scores.')
        post=copy(self);post.g_mean=self.g_mean.copy();post.g_cov=[];post.scanned=self.scanned|{int(index)}
        for j,cov in enumerate(self.g_cov):
            variance=float(cov[index,index])
            if variance<=1e-12:raise ValueError('Unsupported near-deterministic new spectral channel.')
            column=cov[:,index];post.g_mean[:,j]+=column*(values[j]-self.g_mean[index,j])/variance
            updated=cov-np.outer(column,column)/variance;updated=(updated+updated.T)/2
            updated[index,:]=0;updated[:,index]=0;post.g_mean[index,j]=values[j];post.g_cov.append(updated)
        # Shared source likelihood means an XRD alone cannot alter class odds.
        return post

    def with_property(self,index,value):
        raise NotImplementedError('General property-only parent integration is outside this one-terminal-assay reference.')
