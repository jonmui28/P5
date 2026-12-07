"""Sealed finite-pattern worlds; only disjoint small mathematical fixtures run locally."""
from hashlib import sha256
import os
import numpy as np

SCIENCE_MASTER_SEED=2026120710
SCIENCE_LIBRARY_BASE=202612076000
DEVELOPMENT_MASTER_SEED=2026120711
DEVELOPMENT_LIBRARY_BASE=202612076300
RESOURCE_MASTER_SEED=9026120712
RESOURCE_LIBRARY_BASE=902612076500
TOY_MASTER_SEED=9026120799
TOY_LIBRARY_BASE=902612079900
MAX_SCIENCE_LIBRARIES=256
MAX_DEVELOPMENT_LIBRARIES=64
MAX_RESOURCE_LIBRARIES=256


def stream_seed(master,library,name):
    return int.from_bytes(sha256(f'E66|{master}|{library}|{name}'.encode()).digest()[:8],'little')


def stream(master,library,name):
    return np.random.Generator(np.random.PCG64(stream_seed(master,library,name)))


def require_generation_scope(bank,library_seed,purpose,master_seed):
    choices={'scientific':(SCIENCE_MASTER_SEED,SCIENCE_LIBRARY_BASE,MAX_SCIENCE_LIBRARIES),
        'development':(DEVELOPMENT_MASTER_SEED,DEVELOPMENT_LIBRARY_BASE,MAX_DEVELOPMENT_LIBRARIES),
        'resource_fixture':(RESOURCE_MASTER_SEED,RESOURCE_LIBRARY_BASE,MAX_RESOURCE_LIBRARIES),
        'mathematical_fixture':(TOY_MASTER_SEED,TOY_LIBRARY_BASE,8)}
    if purpose not in choices:raise ValueError('Explicit registered field purpose required.')
    master,base,count=choices[purpose]
    if master_seed!=master or not base<=library_seed<base+count:raise ValueError('Wrong disjoint generation namespace.')
    if purpose=='mathematical_fixture':
        if len(bank.composition)>40:raise ValueError('Local mathematical fixtures are limited to40 fabricated rows.')
    else:
        job=os.environ.get('SLURM_JOB_ID','')
        if not job.isdigit() or int(job)<=0:raise ValueError('Registered preflight/scientific worlds require reviewed Locust execution.')
        if len(bank.composition)!=351:raise ValueError('Full351-row geometry required; no easier-domain fallback.')


def sampling_factors(bank):
    return np.stack([np.linalg.cholesky(k) for k in bank.covariance])


def generate_library(bank,factors,library_seed,*,purpose,master_seed):
    require_generation_scope(bank,library_seed,purpose,master_seed)
    factors=np.asarray(factors,float);n=len(bank.composition)
    if factors.shape!=(2,n,n) or not np.isfinite(factors).all():raise ValueError('Registered finite component factors required.')
    theta_y=int(stream(master_seed,library_seed,'theta_y').integers(0,2))
    theta_s=int(stream(master_seed,library_seed,'theta_s_independent').integers(0,2))
    xi_y=stream(master_seed,library_seed,'xi_y').normal(size=n)
    xi_s=stream(master_seed,library_seed,'xi_s').normal(size=n)
    return {'theta_y':np.array(theta_y,dtype=np.int64),'theta_s_independent':np.array(theta_s,dtype=np.int64),
        'xi_y':xi_y,'xi_s':xi_s,'y':factors[theta_y]@xi_y,
        's_shared':factors[theta_y]@xi_s,'s_independent':factors[theta_s]@xi_s}
