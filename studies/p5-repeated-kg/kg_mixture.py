"""Finite joint-Gaussian posterior with likelihood-reweighted fantasy KG.

This integrates uncertainty over the DECLARED finite models only. It is not
continuous hyperparameter integration, encoder learning, or PIMA.
"""
import numpy as np
from scipy.linalg import cho_solve, solve_triangular
from scipy.special import logsumexp, ndtr
from cost_aware_kg import KGEstimate


class FiniteGaussianMixture:
    def __init__(self, components, weights, labels=None, log_weights=None):
        self.components=tuple(components)
        self.weights=np.asarray(weights,float)
        if (not self.components or self.weights.shape!=(len(components),)
                or not np.isfinite(self.weights).all() or np.any(self.weights<0) or self.weights.sum()<=0):
            raise ValueError("A finite mixture needs components and nonnegative normalized mass.")
        logs=(np.log(self.weights,where=self.weights>0,out=np.full_like(self.weights,-np.inf))
              if log_weights is None else np.asarray(log_weights,float))
        if logs.shape!=self.weights.shape or np.isnan(logs).any() or np.isposinf(logs).any() or not np.isfinite(logs).any():
            raise ValueError("Invalid finite-model log weights.")
        self.log_weights=logs-logsumexp(logs)
        self.weights=np.exp(self.log_weights)
        self.candidate_count=self.components[0].candidate_count
        if any(c.candidate_count!=self.candidate_count for c in self.components):
            raise ValueError("All mixture components need the same output layout.")
        self.labels=tuple(labels or map(str,range(len(components))))

    @property
    def mean(self):
        return np.einsum("k,kn->n",self.weights,np.array([c.mean for c in self.components]))

    @property
    def covariance(self):
        means=np.array([c.mean for c in self.components]); centered=means-self.mean
        return np.einsum("k,knm->nm",self.weights,np.array([c.covariance for c in self.components]))+np.einsum("k,kn,km->nm",self.weights,centered,centered)

    def diagnostics(self):
        return {"finite_model_weights":dict(zip(self.labels,self.weights.tolist())),
                "finite_model_log_weights":dict(zip(self.labels,[float(v) if np.isfinite(v) else None for v in self.log_weights])),
                "effective_model_count":float(1/np.sum(self.weights**2)),
                "finite_model_uncertainty_integrated":True,
                "limits":"Only declared finite loadings; all component means/kernel/scales are known."}

    def _moments(self,action):
        moments=[]
        for component in self.components:
            ids,mean,predictive=component.observation_moments(action)
            # Legal actions measure new noiseless channels; known exact outputs
            # are excluded by the worker rather than jittered into information.
            factor=np.linalg.cholesky(predictive)
            moments.append((ids,mean,factor))
        return moments

    def condition(self,action,values):
        values=np.asarray(values,float)
        moments=self._moments(action)
        log_likelihood=[]
        for _,mean,factor in moments:
            residual=solve_triangular(factor,values-mean,lower=True)
            log_likelihood.append(-0.5*(len(mean)*np.log(2*np.pi)+2*np.log(np.diag(factor)).sum()+residual@residual))
        log_weights=self.log_weights+log_likelihood
        weights=np.exp(log_weights-logsumexp(log_weights))
        return FiniteGaussianMixture([c.condition(action,values) for c in self.components],weights,self.labels,log_weights)

    def expected_improvement(self,candidates,incumbent):
        total=np.zeros(len(candidates))
        for weight,component in zip(self.weights,self.components):
            mean=component.mean[candidates]; sd=np.sqrt(np.maximum(np.diag(component.covariance)[candidates],0))
            delta=mean-incumbent; z=np.divide(delta,sd,out=np.zeros_like(delta),where=sd>0)
            score=np.where(sd>0,delta*ndtr(z)+sd*np.exp(-0.5*z*z)/np.sqrt(2*np.pi),np.maximum(delta,0))
            total+=weight*score
        return total

    def kg(self,action,fantasies=256,seed=0,standard_normals=None,component_uniforms=None):
        if fantasies<4 or fantasies%2:
            raise ValueError("Use even antithetic mixture fantasies.")
        active=np.flatnonzero(np.isfinite(self.log_weights))
        if len(active)==1:
            return self.components[int(active[0])].kg(action,fantasies,seed,standard_normals)
        moments=self._moments(action)
        dimension=len(moments[0][0]); pairs=fantasies//2
        rng=np.random.default_rng(seed)
        normals=rng.normal(size=(pairs,dimension)) if standard_normals is None else np.asarray(standard_normals)
        uniforms=rng.random(pairs) if component_uniforms is None else np.asarray(component_uniforms)
        if normals.shape!=(pairs,dimension) or uniforms.shape!=(pairs,):
            raise ValueError("Mixture fantasy random variates have incorrect dimensions.")
        cumulative=np.cumsum(self.weights); cumulative[-1]=1.0
        chosen=np.searchsorted(cumulative,uniforms,side="right")
        observed=np.empty((fantasies,dimension))
        for k,(_,mean,factor) in enumerate(moments):
            at=np.flatnonzero(chosen==k)
            movement=normals[at]@factor.T
            observed[at]=mean+movement
            observed[at+pairs]=mean-movement
        log_likelihood=np.empty((fantasies,len(self.components)))
        future_component_mean=np.empty((fantasies,len(self.components),self.candidate_count))
        for k,(component,(ids,mean,factor)) in enumerate(zip(self.components,moments)):
            residual=observed-mean
            solved=cho_solve((factor,True),residual.T)
            log_likelihood[:,k]=-0.5*(dimension*np.log(2*np.pi)+2*np.log(np.diag(factor)).sum()+np.sum(residual.T*solved,axis=0))
            future_component_mean[:,k,:]=component.mean[:self.candidate_count]+solved.T@component.covariance[:self.candidate_count,ids].T
        log_weights=log_likelihood+self.log_weights[None,:]
        updated_weights=np.exp(log_weights-logsumexp(log_weights,axis=1)[:,None])
        updated_mean=np.einsum("fk,fkn->fn",updated_weights,future_component_mean)
        maximum=updated_mean.max(axis=1)
        incumbent=int(np.argmax(self.mean[:self.candidate_count]))
        # Martingale control variate: E[mu^+(incumbent)] = mu(incumbent).
        # Pointwise max(mu^+) - mu^+(incumbent) is nonnegative. This has the
        # same expectation as canonical KG without the noisy zero-mean shift
        # of the incumbent that can dominate small auxiliary information gains.
        opportunity=maximum-updated_mean[:,incumbent]
        gains=(opportunity[:pairs]+opportunity[pairs:])/2
        legacy_gains=(maximum[:pairs]+maximum[pairs:])/2-self.mean[:self.candidate_count].max()
        raw=float(gains.mean()); se=float(gains.std(ddof=1)/np.sqrt(pairs))
        result=KGEstimate(action,max(raw,0.0),max(raw,0.0)/action.cost,se,fantasies)
        result.unclipped_mc_gain=raw
        result.legacy_unclipped_mc_gain=float(legacy_gains.mean())
        result.legacy_mc_standard_error=float(legacy_gains.std(ddof=1)/np.sqrt(pairs))
        return result

    def rank_actions(self,actions,remaining_budget,reserve_property_cost=0,fantasies=256,seed=0):
        rng=np.random.default_rng(seed); normals=rng.normal(size=(fantasies//2,3)); uniforms=rng.random(fantasies//2)
        result=[self.kg(a,fantasies,standard_normals=normals[:,:len(a.outputs(self.candidate_count))],component_uniforms=uniforms)
                for a in actions if a.cost+reserve_property_cost<=remaining_budget+1e-12]
        return sorted(result,key=lambda r:(-r.gain_per_cost,r.action.cost,r.action.candidate,r.action.mode))
