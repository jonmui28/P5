"""Matched target and characterization-marginal worlds for two independent regions."""
from hashlib import sha256
import os

import numpy as np

import joint_gp as gp


SCIENCE_MASTER_SEED = 2026120601
SCIENCE_LIBRARY_BASE = 202612064000
FIXTURE_MASTER_SEED = 9026120601
FIXTURE_LIBRARY_BASE = 902612064000
MAX_LIBRARIES = 64


def stream(master_seed, library_seed, name):
    value = int.from_bytes(sha256(f'location|{master_seed}|{library_seed}|{name}'.encode()).digest()[:8], 'little')
    return np.random.Generator(np.random.PCG64(value))


def generate_library(factors, library_seed, *, purpose, master_seed):
    if purpose == 'scientific':
        job = os.environ.get('SLURM_JOB_ID', '')
        if (master_seed != SCIENCE_MASTER_SEED or not SCIENCE_LIBRARY_BASE <= library_seed < SCIENCE_LIBRARY_BASE+MAX_LIBRARIES
                or not job.isdigit() or int(job) <= 0):
            raise ValueError('Scientific field generation requires its registered Locust job and seed namespace.')
    elif purpose == 'fabricated_fixture':
        if master_seed != FIXTURE_MASTER_SEED or not FIXTURE_LIBRARY_BASE <= library_seed < FIXTURE_LIBRARY_BASE+MAX_LIBRARIES:
            raise ValueError('Local fixtures require the separate registered toy seed namespace.')
    else:
        raise ValueError('Explicit scientific or fabricated-fixture generation purpose required.')
    n = len(factors['kz_base']); fields = {}
    for region in ['A', 'B']:
        for component in ['z', 'u', 'v']:
            xi = stream(master_seed, library_seed, region+'/'+component).normal(size=n)
            fields['xi_'+component+'_'+region] = xi
            factor = factors['factor_u'] if component == 'u' else factors['factor_z']
            fields[component+'_'+region] = factor@xi
    fields['y'] = np.r_[gp.MEAN_A+fields['z_A']+fields['u_A'], gp.MEAN_B+fields['z_B']+fields['u_B']]
    fields['s_near'] = np.r_[fields['z_A'], fields['v_B']]
    fields['s_far'] = np.r_[fields['v_A'], fields['z_B']]
    fields['s_null'] = np.r_[fields['v_A'], fields['v_B']]
    return fields
