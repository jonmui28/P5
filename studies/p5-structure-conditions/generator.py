"""Sealed known-Gaussian structural-information worlds.

Scientific seed namespaces require the reviewed Locust worker environment.
Local correctness/resource fixtures have a separate explicit seed namespace.
"""
from hashlib import sha256
import os

import numpy as np

import joint_gp as gp


SCIENCE_MASTER_SEED = 2026120506
SCIENCE_LIBRARY_BASE = 202612050100
FIXTURE_MASTER_SEED = 9026120506
FIXTURE_LIBRARY_BASE = 902612050100
MAX_LIBRARIES = 32


def stream(master_seed, library_seed, name):
    value = int.from_bytes(sha256(f'{master_seed}|{library_seed}|{name}'.encode()).digest()[:8], 'little')
    return np.random.Generator(np.random.PCG64(value))


def sampling_factors(priors):
    return {'z': np.linalg.cholesky(priors['proportional'].kz),
            'u_proportional': np.linalg.cholesky(priors['proportional'].ku),
            'u_distinct': np.linalg.cholesky(priors['distinct_scales'].ku)}


def generate_library(priors, factors, library_seed, *, purpose, master_seed):
    if purpose == 'scientific':
        job = os.environ.get('SLURM_JOB_ID', '')
        if (master_seed != SCIENCE_MASTER_SEED or not SCIENCE_LIBRARY_BASE <= library_seed < SCIENCE_LIBRARY_BASE+MAX_LIBRARIES
                or not job.isdigit() or int(job) <= 0):
            raise ValueError('Scientific Gaussian-field generation requires its registered Locust seed namespace/job.')
    elif purpose == 'fabricated_fixture':
        if master_seed != FIXTURE_MASTER_SEED or not FIXTURE_LIBRARY_BASE <= library_seed < FIXTURE_LIBRARY_BASE+MAX_LIBRARIES:
            raise ValueError('Local fixtures must use their separate registered fabricated seed namespace.')
    else:
        raise ValueError('Explicit scientific or fabricated-fixture purpose is required.')
    n = len(priors['proportional'].composition)
    z_standard = stream(master_seed, library_seed, 'z').normal(size=n)
    u_standard = stream(master_seed, library_seed, 'u').normal(size=n)
    v_standard = stream(master_seed, library_seed, 'v').normal(size=n)
    z = factors['z']@z_standard
    v = factors['z']@v_standard
    u_proportional = factors['u_proportional']@u_standard
    u_distinct = factors['u_distinct']@u_standard
    return {'xi_z': z_standard, 'xi_u': u_standard, 'xi_v': v_standard,
            'z': z, 'v': v, 'u_proportional': u_proportional, 'u_distinct': u_distinct,
            'y_proportional': z+u_proportional, 'y_distinct_scales': z+u_distinct}


def source_field(fields, rho):
    if rho == 0.:
        return fields['v'].copy()
    if rho == 1.:
        return fields['z'].copy()
    if rho != .5:
        raise ValueError('Unregistered structural coupling.')
    return rho*fields['z']+np.sqrt(1-rho**2)*fields['v']
