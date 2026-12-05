"""Pinned utilities for the prospective P5 nonlinear auxiliary-information study."""
from hashlib import sha256
import json
from pathlib import Path
import numpy as np
from scipy.spatial.distance import cdist


def seed(*parts):
    return int.from_bytes(sha256('|'.join(map(str, parts)).encode()).digest()[:8], 'little')


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def write(path, value):
    path=Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, allow_nan=False)+'\n', encoding='utf-8')


def initial_set(x, anchor, count):
    distances=cdist(x,x); chosen=[int(anchor)]
    while len(chosen)<count:
        available=np.array(sorted(set(range(len(x)))-set(chosen)))
        chosen.append(int(available[np.argmax(distances[np.ix_(available,chosen)].min(axis=1))]))
    return np.array(chosen)


def paired_summary(rows, libraries, cells, arms, reference, metrics, bootstrap_seed):
    """Three starts are nested; independent units are complete libraries."""
    resamples=np.random.default_rng(bootstrap_seed).integers(len(libraries),size=(20000,len(libraries)))
    family=len(cells)*(len(arms)-1)*len(metrics); tail=.05/(2*family)
    contrasts={}; means={}
    for cell in cells:
        means[cell]={}
        def values(arm, metric):
            return np.array([np.mean([r[metric] for r in rows if r['cell']==cell and r['arm']==arm and r['library']==name]) for name in libraries])
        for arm in arms:
            means[cell][arm]={m:float(values(arm,m).mean()) for m in metrics}
            if arm!=reference:
                for metric in metrics:
                    delta=values(arm,metric)-values(reference,metric)
                    contrasts[f'{cell}/{arm}-minus-{reference}/{metric}']={
                        'mean':float(delta.mean()),'simultaneous_interval':np.quantile(delta[resamples].mean(axis=1),[tail,1-tail]).tolist()}
    return {'means':means,'contrasts':contrasts,'primary_family_size':family,
            'interval_method':'20000 paired whole-library percentile bootstrap; Bonferroni family; finite-sample descriptive coverage.'}
