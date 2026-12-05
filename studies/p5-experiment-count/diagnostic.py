"""Registered, held-out decision diagnostic. Oracle spectra are never BO evidence."""
from pathlib import Path
import json
import sys
from time import perf_counter
import numpy as np
from scipy.linalg import cho_factor, cho_solve
from scipy.spatial.distance import cdist
from scipy.stats import spearmanr
from threadpoolctl import threadpool_limits
from common import seed,digest,write,initial_set,paired_summary
from kg_materials import geometric_pool,fit_initial_encoder,make_library
import transfer_models as generator

ROOT=Path(__file__).resolve().parents[1]
ARMS=('composition','linear_oracle','nonlinear_oracle','nonlinear_predicted')


def matern(x,z,length):
    radius=np.sqrt(5)*cdist(x,z)/length
    return (1+radius+radius**2/3)*np.exp(-radius)


def regression(train_x,train_y,test_x,train_scores=None,test_scores=None,mode='composition'):
    """Kernel choice by initial-data LOO predictive density, never test labels.

    Empirical centering/scaling uses training data once (empirical-Bayes LOO,
    not fully nested validation). Predictive variances are conditional plug-in.
    """
    location=float(np.mean(train_y)); scale=max(float(np.std(train_y)),.05)
    y=(np.asarray(train_y)-location)/scale; n=len(y); choices=[]
    for lx in (.1,.25,.6):
        base=matern(train_x,train_x,lx); cross=matern(test_x,train_x,lx)
        if mode=='composition':
            candidates=[(base,cross,1.,'composition')]
        elif mode=='linear':
            candidates=[(base+w*train_scores@train_scores.T,
                cross+w*test_scores@train_scores.T,1+w*np.sum(test_scores**2,axis=1),f'linear-{w}') for w in (.25,1.,4.)]
        elif mode=='nonlinear':
            candidates=[]
            for lg in (.5,1.5,4.):
                # Additive direct composition path + nonlinear spectral path.
                spectral=np.exp(-.5*(cdist(train_scores,train_scores)/lg)**2)
                spectral_cross=np.exp(-.5*(cdist(test_scores,train_scores)/lg)**2)
                for weight in (.5,2.):
                    candidates.append((base+weight*spectral,cross+weight*spectral_cross,
                                       1+weight,f'rbf-{lg}-weight-{weight}'))
        else:
            raise ValueError('Unknown registered model.')
        for kernel,kt,diagonal,label in candidates:
            for noise in (.01,.1):
                factor=cho_factor(kernel+noise*np.eye(n),lower=True)
                precision=cho_solve(factor,np.eye(n)); alpha=precision@y
                d=np.diag(precision); errors=alpha/d
                loo=.5*np.mean(np.log(2*np.pi/d)+errors**2*d)
                choices.append((float(loo),lx,label,noise,factor,kt,diagonal,alpha))
    selected=min(choices,key=lambda q:q[:4]); loo,lx,label,noise,factor,kt,diag,alpha=selected
    mean=location+scale*(kt@alpha)
    variance=scale**2*np.maximum(np.asarray(diag)-np.sum(kt*cho_solve(factor,kt.T).T,axis=1),1e-10)
    return mean,variance,{'composition_length':lx,'kernel':label,'nugget':noise,'empirical_bayes_loo_nlpd':loo,
                          'uses_test_property_labels':False,'conditional_plugin_only':True}


def run(manifest,response_path):
    begin=perf_counter()
    with np.load(ROOT/'grid_and_basis.npz',allow_pickle=False) as data:
        grid,basis=data['composition'],data['fingerprints']
    pool=geometric_pool(grid,manifest['pool_size']); grid=grid[pool]; x=grid@generator.SIMPLEX
    commitments=[]; truth={}; archive={'composition':grid,'pool_indices':pool,'fingerprints':basis}
    for library in manifest['libraries']:
        anchors=np.random.default_rng(library['start_seed']).permutation(len(grid))[:manifest['starts']]
        for condition in manifest['conditions']:
            scans,y=make_library(grid,basis,library,condition)
            key=library['id']+'/'+condition; truth[key]=y
            archive[key.replace('/','_')+'_raw_scans']=scans;archive[key.replace('/','_')+'_property']=y
            for start,anchor in enumerate(anchors):
                nested=initial_set(x,anchor,max(manifest['label_counts']))
                # Encoder fit to the first six geometry-selected spectra only.
                encoder=fit_initial_encoder(nested[:6],scans[nested[:6]].copy())
                for count in manifest['label_counts']:
                    initial=nested[:count]; heldout=np.array(sorted(set(range(len(x)))-set(initial)))
                    observed_scores=encoder.transform(scans[initial].copy())
                    # Explicit oracle diagnostic: candidate spectra supplied to these two arms.
                    oracle_scores=encoder.transform(scans[heldout].copy())
                    score_kernel=np.exp(-.5*(cdist(x[initial],x[initial])/.25)**2)+.01*np.eye(count)
                    predicted_scores=np.exp(-.5*(cdist(x[heldout],x[initial])/.25)**2)@np.linalg.solve(score_kernel,observed_scores)
                    for arm in ARMS:
                        mode='composition' if arm=='composition' else ('linear' if arm=='linear_oracle' else 'nonlinear')
                        scores=None if arm=='composition' else (predicted_scores if arm=='nonlinear_predicted' else oracle_scores)
                        mean,var,fit=regression(x[initial],y[initial].copy(),x[heldout],
                            None if arm=='composition' else observed_scores,scores,mode)
                        commitments.append({'library':library['id'],'condition':condition,'start':start,'labels':count,
                            'cell':f'{condition}/labels-{count}','arm':arm,'initial':initial.tolist(),'heldout':heldout.tolist(),
                            'predicted_mean':mean.tolist(),'predicted_variance':var.tolist(),'fit':fit,
                            'encoder':encoder.summary(),'recommendation':int(heldout[np.argmax(mean)]),
                            'oracle_test_spectra':arm.endswith('oracle'),
                            'training_property_count':count,'training_xrd_count':count})
    path=response_path.with_name('prediction_commitments.json');write(path,commitments);pin=digest(path)
    np.savez_compressed(response_path.with_name('diagnostic_evaluator_truth.npz'),**archive)
    rows=[]
    for public in commitments:
        y=truth[public['library']+'/'+public['condition']];ids=np.array(public['heldout'])
        mean=np.array(public['predicted_mean']);variance=np.array(public['predicted_variance']); residual=y[ids]-mean
        row={k:v for k,v in public.items() if k not in {'predicted_mean','predicted_variance'}}
        correlation=spearmanr(mean,y[ids]).statistic
        row.update(recommendation_regret=float(y.max()-y[public['recommendation']]),
            heldout_recommendation_regret=float(y[ids].max()-y[public['recommendation']]),
            rmse=float(np.sqrt(np.mean(residual**2))),spearman=float(correlation) if np.isfinite(correlation) else 0.,
            coverage90=float(np.mean(np.abs(residual)<=1.6448536269514722*np.sqrt(variance))),
            nlpd=float(np.mean(.5*(np.log(2*np.pi*variance)+residual**2/variance))))
        rows.append(row)
    if digest(path)!=pin:raise ValueError('Committed predictions changed during scoring.')
    cells=sorted({r['cell'] for r in rows});libraries=[r['id'] for r in manifest['libraries']]
    summary=paired_summary(rows,libraries,cells,ARMS,'composition',('heldout_recommendation_regret',),manifest['bootstrap_seed'])
    gate={}
    for condition in manifest['conditions']:
        cell=f'{condition}/labels-{manifest["gate_labels"]}'
        contrast=summary['contrasts'][f'{cell}/nonlinear_oracle-minus-composition/heldout_recommendation_regret']
        gate[condition]={'contrast':contrast,'passes':contrast['mean']<=-.01 and contrast['simultaneous_interval'][1]<0}
    diagnostics={cell:{arm:{m:float(np.mean([r[m] for r in rows if r['cell']==cell and r['arm']==arm])) for m in ('rmse','spearman','coverage90','nlpd')}
                      for arm in ARMS} for cell in cells}
    return {'observations':{'completed_trajectories':len(rows),'independent_libraries':len(libraries),
            'assay_actions':sum(r['training_property_count']+r['training_xrd_count'] for r in rows),
            'physical_measurements':0,'elapsed_seconds':perf_counter()-begin},
        'primary_decision':{'experiment_kind':'heldout_nonlinear_information_diagnostic',**summary,'gate':gate,
            'diagnostics':diagnostics,'independent_libraries':len(libraries),'starts_per_library':manifest['starts'],
            'commit_sha256':pin,'prediction_commitment_before_scoring':True,'pool_indices':pool.tolist(),
            'limits':'Oracle arms receive all heldout spectra and are NOT feasible cost-accounted BO policies or mathematical upper bounds. No claim of net XRD value. Predicted-score arm is plug-in and omits missing-score uncertainty. Model selection uses training-only empirical-Bayes LOO, not fully nested validation. Whole libraries are independent; starts and label counts are nested. Gate is prespecified at one label count. All condition/count/control contrasts form one family.'},
        'rows':rows,'acquisition_commit':{'file':path.name,'sha256':pin}}


def measure(request_path,response_path):
    manifest=json.loads((ROOT/'manifest.json').read_text(encoding='utf-8'))
    request=json.loads(request_path.read_text(encoding='utf-8'))
    if request!={'schema_version':1,'measurement_id':manifest['charter_id']+':1','inputs':{'block':0}}:
        raise ValueError('Unexpected diagnostic request.')
    for relative,expected in manifest['source_sha256'].items():
        if digest(ROOT/relative)!=expected:raise ValueError('Pinned source changed.')
    with threadpool_limits(limits=1):result=run(manifest,response_path)
    write(response_path,{'measurement_id':request['measurement_id'],**result})


if __name__=='__main__':measure(Path(sys.argv[1]),Path(sys.argv[2]))
