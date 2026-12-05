"""Cost-aware KG for a conditional GP network with observed property parents.

Property-only actions require a previously observed spectrum. Paired actions
are allowed elsewhere. This is an algorithmic action restriction, not a claim
that physical property assays require XRD. Composition-only controls may avoid
spectra. Fixed initial hyperparameters and encoder are not fully Bayesian.
"""
from copy import copy
from dataclasses import dataclass
import numpy as np
from scipy.linalg import cho_factor,cho_solve
from scipy.spatial.distance import cdist
from scipy.special import logsumexp,ndtri
from scipy.stats import qmc
from conditional_network import ConditionalNetwork
from diagnostic import matern


@dataclass
class NetworkKG:
    action:object
    expected_property_gain:float
    gain_per_cost:float
    fantasies:int


class ParentKnownNetwork(ConditionalNetwork):
    def __init__(self,x,initial,observed_y,observed_g):
        super().__init__(x,initial,observed_y,observed_g)
        self.original_initial=self.initial.copy()
        self.h_noise=np.full(len(self.initial),self.parameters['downstream']['nugget'])
        self.c_noise=np.full(len(self.initial),self.parameters['composition']['nugget'])
        self.comp_length=self.parameters['composition']['composition_length']
        self.class_log_weights=np.log([self.independence_mass,1-self.independence_mass])
        self._rebuild()

    def _rebuild(self):
        z=(self.y-self.location)/self.scale;train_x=self.x[self.initial]
        h=matern(train_x,train_x,self.lx)+self.weight*np.exp(-.5*(cdist(self.g,self.g)/self.lg)**2)
        self.factor=cho_factor(h+np.diag(self.h_noise),lower=True);self.alpha=cho_solve(self.factor,z)
        c=matern(train_x,train_x,self.comp_length)
        self.comp_factor=cho_factor(c+np.diag(self.c_noise),lower=True);self.comp_alpha=cho_solve(self.comp_factor,z)
        cross=matern(self.x,train_x,self.comp_length)
        self.comp_mean=self.location+self.scale*(cross@self.comp_alpha)
        self.comp_cov=self.scale**2*(matern(self.x,self.x,self.comp_length)-cross@cho_solve(self.comp_factor,cross.T))
        self.comp_cov=(self.comp_cov+self.comp_cov.T)/2
        self.comp_mean[self.initial]=self.y;self.comp_cov[self.initial,:]=0;self.comp_cov[:,self.initial]=0
        self.comp_variance=np.maximum(np.diag(self.comp_cov),0)

    def with_property(self,index,value):
        if index not in self.scanned:raise NotImplementedError('This policy must observe the spectrum before a property-only update.')
        if index in self.initial:raise ValueError('Property is already observed.')
        g=self.g_mean[index].copy();hmean,hvar=self.conditional_values([index],g[None,:])
        means=np.array([self.comp_mean[index],hmean[0]]);variances=np.array([self.comp_variance[index],hvar[0]])
        if np.min(variances)<=1e-12:raise ValueError('Unsupported near-deterministic new property channel.')
        logs=self.class_log_weights-.5*(np.log(2*np.pi*variances)+(float(value)-means)**2/variances)
        post=copy(self);post.class_log_weights=logs-logsumexp(logs);post.independence_mass=float(np.exp(post.class_log_weights[0]))
        post.initial=np.r_[self.initial,int(index)];post.y=np.r_[self.y,float(value)];post.g=np.vstack([self.g,g])
        post.h_noise=np.r_[self.h_noise,0.];post.c_noise=np.r_[self.c_noise,0.];post.incumbent=float(post.y.max())
        post.parameters=self.parameters|{'observed_property_count':len(post.initial),'property_parent_observed':True}
        post._rebuild()
        return post

    def with_paired(self,index,scores,value):
        state=self if index in self.scanned else self.with_scan(index,scores)
        return state.with_property(index,value)

    def _source_moments_after(self,index,observed_scores):
        observed_scores=np.asarray(observed_scores,float);f=len(observed_scores)
        means=np.broadcast_to(self.g_mean,(f,*self.g_mean.shape)).copy()
        variance=np.column_stack([np.maximum(np.diag(c),0) for c in self.g_cov])
        if index in self.scanned:return means,variance
        for j,cov in enumerate(self.g_cov):
            v=float(cov[index,index])
            if v<=1e-12:raise ValueError('Unsupported near-deterministic future score channel.')
            means[:,:,j]+=np.outer(observed_scores[:,j]-self.g_mean[index,j],cov[:,index]/v)
            variance[:,j]=np.maximum(variance[:,j]-cov[:,index]**2/v,0)
            means[:,index,j]=observed_scores[:,j];variance[index,j]=0
        return means,variance

    def _kernel_expectation(self,means,variance):
        """Exact Gaussian-input RBF first moment; score dimensions independent."""
        denominator=self.lg**2+variance
        norm=np.prod(np.sqrt(self.lg**2/denominator),axis=1)
        delta=means[:,:,None,:]-self.g[None,None,:,:]
        spectral=norm[None,:,None]*np.exp(-.5*np.sum(delta**2/denominator[None,:,None,:],axis=-1))
        return matern(self.x,self.x[self.initial],self.lx)[None,:,:]+self.weight*spectral

    def _component_marginal_means(self,means,variance):
        cross=self._kernel_expectation(means,variance)
        hmean=self.location+self.scale*np.einsum('fnt,t->fn',cross,self.alpha)
        hmean[:,self.initial]=self.y
        return hmean,cross

    def analytic_mean(self):
        variance=np.column_stack([np.maximum(np.diag(c),0) for c in self.g_cov])
        hmean,_=self._component_marginal_means(self.g_mean[None,:,:],variance)
        mean=self.independence_mass*self.comp_mean+(1-self.independence_mass)*hmean[0]
        mean[self.initial]=self.y
        return mean

    def _observation_property_moments(self,index,scores):
        hmean,hvar=self.conditional_values(np.full(len(scores),index),scores)
        if self.comp_variance[index]<=1e-12 or np.min(hvar)<=1e-12:raise ValueError('Unsupported property predictive variance.')
        return hmean,hvar

    def future_means(self,index,mode,scores,property_values=None):
        scores=np.asarray(scores,float);means,variance=self._source_moments_after(index,scores)
        hmean,cross=self._component_marginal_means(means,variance)
        if mode=='xrd':return self.independence_mass*self.comp_mean[None,:]+(1-self.independence_mass)*hmean
        values=np.asarray(property_values,float);hobs,hvar=self._observation_property_moments(index,scores)
        denominator=self.lg**2+variance;norm=np.prod(np.sqrt(self.lg**2/denominator),axis=1)
        spectral=norm[None,:]*np.exp(-.5*np.sum((means-scores[:,None,:])**2/denominator[None,:,:],axis=-1))
        prior_cross=matern(self.x,self.x[[index]],self.lx).T+self.weight*spectral
        kobs=matern(self.x[[index]],self.x[self.initial],self.lx)+self.weight*np.exp(-.5*(cdist(scores,self.g)/self.lg)**2)
        solved=cho_solve(self.factor,kobs.T).T
        hcross=self.scale**2*(prior_cross-np.einsum('fnt,ft->fn',cross,solved))
        hcross[:,self.initial]=0
        hfuture=hmean+hcross*(values-hobs)[:,None]/hvar[:,None]
        cfuture=self.comp_mean[None,:]+self.comp_cov[:,index][None,:]*(values-self.comp_mean[index])[:,None]/self.comp_variance[index]
        logs=np.column_stack([self.class_log_weights[0]-.5*(np.log(2*np.pi*self.comp_variance[index])+(values-self.comp_mean[index])**2/self.comp_variance[index]),
            self.class_log_weights[1]-.5*(np.log(2*np.pi*hvar)+(values-hobs)**2/hvar)])
        weights=np.exp(logs-logsumexp(logs,axis=1)[:,None])
        future=weights[:,0,None]*cfuture+weights[:,1,None]*hfuture
        future[:,self.initial]=self.y;future[:,index]=values
        return future

    def kg(self,action,fantasies=256,seed=0,points=None):
        action.outputs(len(self.x))
        index=action.candidate;mode=action.mode
        if index in self.initial or mode not in {'xrd','property','paired'} or any(action.noise_variances):raise ValueError('Only new noiseless channels in this policy are supported.')
        if mode=='property' and index not in self.scanned:raise ValueError('Property action lacks its observed parent.')
        if mode in {'xrd','paired'} and index in self.scanned:raise ValueError('Spectrum already observed; use property-only.')
        pairs=fantasies//2
        if fantasies%2 or pairs<2 or pairs&(pairs-1):raise ValueError('Use power-of-two antithetic Sobol pair counts.')
        if points is None:points=qmc.Sobol(d=4,scramble=True,rng=np.random.default_rng(seed)).random_base2(int(np.log2(pairs)))
        points=np.asarray(points,float)
        if points.shape!=(pairs,4):raise ValueError('Sobol point shape mismatch.')
        z=ndtri(np.clip(points[:,1:],np.nextafter(0.,1.),np.nextafter(1.,0.)));normals=np.r_[z,-z];u=np.r_[points[:,0],points[:,0]]
        if mode=='property':scores=np.broadcast_to(self.g_mean[index],(fantasies,2)).copy()
        else:
            variance=np.array([c[index,index] for c in self.g_cov])
            if np.min(variance)<=1e-12:raise ValueError('Unsupported score predictive variance.')
            scores=self.g_mean[index]+normals[:,:2]*np.sqrt(variance)
        values=None
        if mode!='xrd':
            hmean,hvar=self._observation_property_moments(index,scores);independent=u<self.independence_mass
            mean=np.where(independent,self.comp_mean[index],hmean);variance=np.where(independent,self.comp_variance[index],hvar)
            values=mean+np.sqrt(variance)*normals[:,2]
        future=self.future_means(index,mode,scores,values);incumbent=int(np.argmax(self.analytic_mean()))
        opportunities=np.maximum(future.max(axis=1)-future[:,incumbent],0)
        gain=float(np.mean((opportunities[:pairs]+opportunities[pairs:])/2))
        return NetworkKG(action,gain,gain/action.cost,fantasies)

    def rank_actions(self,actions,remaining_budget,reserve=0.,fantasies=256,seed=0):
        points=qmc.Sobol(d=4,scramble=True,rng=np.random.default_rng(seed)).random_base2(int(np.log2(fantasies//2)))
        ranked=[self.kg(a,fantasies,points=points) for a in actions if a.cost+reserve<=remaining_budget+1e-12]
        return sorted(ranked,key=lambda r:(-r.gain_per_cost,r.action.cost,r.action.candidate,r.action.mode))
