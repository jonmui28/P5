"""Small fabricated mathematical fixtures; never scientific or preflight worlds."""
import io
import unittest
from unittest.mock import patch
import numpy as np
from scipy.linalg import block_diag
from scipy.special import logsumexp
from scipy.stats import multivariate_normal
from threadpoolctl import threadpool_limits
import joint_gp as gp
import controller as ctl
import generator as gen

class Observer:
    def __init__(self,fields):self.fields=fields;self.seen=[]
    def query(self,candidate,channel):
        if candidate in self.seen:raise ValueError('Duplicate')
        self.seen.append(candidate)
        value={'y':float(self.fields['y'][candidate]),'receipt':{'candidate':candidate,'channel':channel}}
        if channel:value['s']=float(self.fields['s_shared' if channel=='shared' else 's_independent'][candidate])
        return value

class MathematicalTests(unittest.TestCase):
    def setUp(self):
        self.bank=gp.build_priors(gp.ternary_grid()[np.linspace(0,350,30,dtype=int)])
        self.ids=np.array([0,5,10,15,20,25]);self.y=np.linspace(-.4,.3,6);self.s=np.array([.1,.8,-.2,.6,-.1,.4])
    def fields(self,offset=0):
        return gen.generate_library(self.bank,gen.sampling_factors(self.bank),gen.TOY_LIBRARY_BASE+offset,purpose='mathematical_fixture',master_seed=gen.TOY_MASTER_SEED)

    def test_component_likelihood_posterior_and_exact_weighted_EI(self):
        post=gp.posterior(self.bank,self.ids,self.y,self.s,mode='shared_pattern');ly=[];ls=[]
        for i,k in enumerate(self.bank.covariance):
            c=k[np.ix_(self.ids,self.ids)];cross=k[:,self.ids];mean=cross@np.linalg.solve(c,self.y)
            variance=np.maximum(np.diag(k)-np.sum(cross*np.linalg.solve(c,cross.T).T,axis=1),0.);mean[self.ids]=self.y;variance[self.ids]=0.
            np.testing.assert_allclose(post['component_mean'][i],mean,atol=1e-12)
            np.testing.assert_allclose(post['component_variance'][i],variance,atol=1e-12)
            ly.append(multivariate_normal.logpdf(self.y,cov=c));ls.append(multivariate_normal.logpdf(self.s,cov=c))
            np.testing.assert_allclose(post['component_ei'][i],gp.expected_improvement(mean,variance,max(self.y)),atol=1e-12)
        np.testing.assert_allclose(post['log_y_likelihood'],ly,atol=1e-12);np.testing.assert_allclose(post['log_s_likelihood'],ls,atol=1e-12)
        logp=np.log(.5)+np.array(ly)+np.array(ls);expected=np.exp(logp-logsumexp(logp))
        np.testing.assert_allclose(post['weights'],expected,atol=1e-13);np.testing.assert_allclose(post['ei'],expected@post['component_ei'],atol=1e-13)
    def test_S_changes_weights_only(self):
        a=gp.posterior(self.bank,self.ids,self.y,np.zeros(6),mode='shared_pattern')
        b=gp.posterior(self.bank,self.ids,self.y,np.array([10.,-10.]*3),mode='shared_pattern')
        for key in ['component_mean','component_variance','component_ei','log_y_likelihood']:np.testing.assert_array_equal(a[key],b[key])
        self.assertGreater(np.max(np.abs(a['weights']-b['weights'])),.1)
    def test_four_state_independent_null_factorization(self):
        post=gp.posterior(self.bank,self.ids,self.y,self.s,mode='independent_source_null');base=gp.posterior(self.bank,self.ids,self.y,mode='property_only')
        logp=np.log(.25)+post['log_y_likelihood'][:,None]+post['log_s_likelihood'][None,:];joint=np.exp(logp-logsumexp(logp))
        np.testing.assert_allclose(joint.sum(axis=1),base['weights'],atol=1e-14);np.testing.assert_allclose(joint.sum(axis=0),post['source_weights'],atol=1e-14)
        for key in ['weights','component_mean','component_variance','component_ei','ei']:np.testing.assert_array_equal(post[key],base[key])
    def test_known_pattern_source_identity_and_generic_block_solve(self):
        for theta in [0,1]:
            a=gp.posterior(self.bank,self.ids,self.y,mode='known_pattern_oracle',oracle_index=theta)
            b=gp.posterior(self.bank,self.ids,self.y,self.s,mode='known_pattern_oracle',oracle_index=theta)
            for key in ['weights','component_mean','component_variance','component_ei','ei']:np.testing.assert_array_equal(a[key],b[key])
            k=self.bank.covariance[theta];c=k[np.ix_(self.ids,self.ids)];cov=block_diag(c,c);cross=np.c_[k[:,self.ids],np.zeros((30,6))]
            np.testing.assert_allclose(cross@np.linalg.solve(cov,np.r_[self.y,self.s]),a['component_mean'][theta],atol=1e-12)
            np.testing.assert_allclose(np.diag(k)-np.sum(cross*np.linalg.solve(cov,cross.T).T,axis=1),a['component_variance'][theta],atol=1e-12)
    def test_EI_is_not_moment_matched_Gaussian_and_deterministic_boundary(self):
        mixture=float(np.array([.5,.5])@gp.expected_improvement(np.zeros(2),np.array([1.,9.]),0.))
        self.assertAlmostEqual(mixture,2/np.sqrt(2*np.pi));self.assertGreater(abs(mixture-gp.expected_improvement(np.zeros(1),np.array([5.]),0.)[0]),.05)
        np.testing.assert_array_equal(gp.expected_improvement(np.array([2.,-1.,0.]),np.zeros(3),0.),[2.,0.,0.])
    def test_logsumexp_stability_and_role_shape_guards(self):
        a=gp.weights_from_log_likelihood([-100000.,-100001.]);b=gp.weights_from_log_likelihood([0.,-1.]);np.testing.assert_allclose(a,b,atol=1e-11);self.assertAlmostEqual(a.sum(),1.)
        for bad in [[float('nan'),0.],[float('inf'),0.]]:
            with self.assertRaises(ValueError):gp.weights_from_log_likelihood(bad)
        with self.assertRaises(ValueError):gp.posterior(self.bank,self.ids,self.y,mode='property_only',oracle_index=0)
        with self.assertRaises(ValueError):gp.posterior(self.bank,[0,0],[1.,2.],mode='property_only')
        with self.assertRaises(ValueError):gp.posterior(self.bank,self.ids,self.y,self.s[:2],mode='shared_pattern')
    def test_null_full20_forecasts_choices_and_Y_paths_identical(self):
        fields=self.fields();a,va=ctl.run_episode(self.bank,self.ids,Observer(fields),'property_only_ei',io.StringIO());b,vb=ctl.run_episode(self.bank,self.ids,Observer(fields),'independent_source_null_ei',io.StringIO())
        self.assertEqual(len(a['events']),20);self.assertEqual([e['candidate'] for e in a['events']],[e['candidate'] for e in b['events']]);self.assertEqual([e['observed_y'] for e in a['events']],[e['observed_y'] for e in b['events']])
        for key in ctl.VECTOR_KEYS:np.testing.assert_array_equal(va[key],vb[key])
        self.assertNotEqual(a['final_state_sha256'],b['final_state_sha256']);self.assertTrue(all(e['characterization_observed'] for e in b['events']))
    def test_known_pattern_full20_path_matches_generic_source_on_and_off(self):
        fields=self.fields(3);theta=int(fields['theta_y']);k=self.bank.covariance[theta]
        reference,_=ctl.run_episode(self.bank,self.ids,Observer(fields),'known_pattern_oracle_ei',oracle_index=theta)
        expected=[event['candidate'] for event in reference['events']]
        for source in [False,True]:
            ids=self.ids.tolist()
            while len(ids)<20:
                c=k[np.ix_(ids,ids)];cross=k[:,ids]
                if source:
                    c=block_diag(c,c);cross=np.c_[cross,np.zeros_like(cross)];values=np.r_[fields['y'][ids],fields['s_shared'][ids]]
                else:values=fields['y'][ids]
                mean=cross@np.linalg.solve(c,values)
                variance=np.maximum(np.diag(k)-np.sum(cross*np.linalg.solve(c,cross.T).T,axis=1),0.)
                score=gp.expected_improvement(mean,variance,max(fields['y'][ids]));available=np.setdiff1d(np.arange(30),ids)
                ids.append(int(available[np.argmax(score[available])]))
            self.assertEqual(ids,expected)

    def test_prequery_seal_and_unselected_fields_do_not_affect_operational_choice(self):
        fields=self.fields(1)
        class Capture(Observer):
            def __init__(self,values,stream):super().__init__(values);self.stream=stream
            def query(self,candidate,channel):
                if len(self.seen)==6:
                    if not self.stream.getvalue():raise AssertionError('Choice unsealed')
                    raise RuntimeError('Captured before query')
                return super().query(candidate,channel)
        def first(arm,values):
            stream=io.StringIO()
            with self.assertRaises(RuntimeError):ctl.run_episode(self.bank,self.ids,Capture(values,stream),arm,stream)
            return stream.getvalue()
        changed={k:v.copy() for k,v in fields.items()};hidden=np.setdiff1d(np.arange(30),self.ids)
        for key in ['y','s_shared','s_independent']:changed[key][hidden]+=1000.
        changed['theta_y']=1-changed['theta_y'];changed['theta_s_independent']=1-changed['theta_s_independent']
        for arm in ctl.ARMS[:3]:self.assertEqual(first(arm,fields),first(arm,changed))
    def test_factor_innovations_and_disjoint_generation_guards(self):
        factors=gen.sampling_factors(self.bank);fields=self.fields();iy=int(fields['theta_y']);is_=int(fields['theta_s_independent'])
        for i in [0,1]:np.testing.assert_allclose(factors[i]@factors[i].T,self.bank.covariance[i],atol=1e-12)
        np.testing.assert_array_equal(fields['y'],factors[iy]@fields['xi_y']);np.testing.assert_array_equal(fields['s_shared'],factors[iy]@fields['xi_s']);np.testing.assert_array_equal(fields['s_independent'],factors[is_]@fields['xi_s'])
        with patch.dict('os.environ',{'SLURM_JOB_ID':''}):
            for purpose,master,base in [('scientific',gen.SCIENCE_MASTER_SEED,gen.SCIENCE_LIBRARY_BASE),('development',gen.DEVELOPMENT_MASTER_SEED,gen.DEVELOPMENT_LIBRARY_BASE),('resource_fixture',gen.RESOURCE_MASTER_SEED,gen.RESOURCE_LIBRARY_BASE)]:
                with self.assertRaises(ValueError):gen.generate_library(self.bank,factors,base,purpose=purpose,master_seed=master)
        with self.assertRaises(ValueError):gen.generate_library(self.bank,factors,gen.SCIENCE_LIBRARY_BASE,purpose='mathematical_fixture',master_seed=gen.SCIENCE_MASTER_SEED)

if __name__=='__main__':
    with threadpool_limits(limits=1):unittest.main()
