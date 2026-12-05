"""Observed-only spectral encoding for a prospective Synthetic D KG replay.

make_library generates scientific data and must be called only inside a reviewed
registered worker execution. Unit fixtures exercise encoding/geometry only.
"""
from dataclasses import dataclass
from hashlib import sha256
import numpy as np
from scipy.spatial.distance import cdist
import transfer_models as generator


def geometric_pool(compositions,count):
    x=np.asarray(compositions,float)
    if not 1<=count<=len(x):
        raise ValueError("Invalid candidate-pool size.")
    coordinates=x@generator.SIMPLEX
    distances=cdist(coordinates,coordinates)
    chosen=[int(np.argmin(np.linalg.norm(coordinates-coordinates.mean(axis=0),axis=1)))]
    while len(chosen)<count:
        available=np.array(sorted(set(range(len(x)))-set(chosen)))
        chosen.append(int(available[np.argmax(distances[np.ix_(available,chosen)].min(axis=1))]))
    return np.array(sorted(chosen),int)


@dataclass
class InitialEncoder:
    origin:np.ndarray
    basis:np.ndarray
    scale:np.ndarray
    indices:tuple
    rank_deficient:bool

    def transform(self,queried_scans):
        scans=np.asarray(queried_scans,float)
        if scans.ndim!=2 or scans.shape[1]!=len(self.origin) or not np.isfinite(scans).all():
            raise ValueError("Spectra do not match the frozen initial encoder.")
        return (scans-self.origin)@self.basis.T/self.scale

    def summary(self):
        packed=np.concatenate([self.origin,self.basis.ravel(),self.scale])
        return {"fit_indices":list(self.indices),"sha256":sha256(packed.tobytes()).hexdigest(),
                "rank_deficient_property_only_fallback":self.rank_deficient,
                "frozen_after_initial_pairs":True,"uses_unmeasured_spectra":False}


def fit_initial_encoder(observed_indices,observed_scans):
    scans=np.asarray(observed_scans,float); ids=tuple(map(int,observed_indices))
    if (scans.ndim!=2 or len(ids)<6 or len(set(ids))!=len(ids) or scans.shape[0]!=len(ids)
            or scans.shape[1]<2 or not np.isfinite(scans).all()):
        raise ValueError("Encoder accepts six or more unique revealed initial spectra only.")
    origin=scans.mean(axis=0); _,singular,basis=np.linalg.svd(scans-origin,full_matrices=False)
    deficient=len(singular)<2 or singular[1]<=1e-10*max(1.0,float(singular[0]))
    if deficient:
        return InitialEncoder(origin,np.zeros((2,scans.shape[1])),np.ones(2),ids,True)
    basis=basis[:2]; encoded=(scans-origin)@basis.T
    return InitialEncoder(origin,basis,np.maximum(encoded.std(axis=0),1e-12),ids,False)


def make_library(compositions,basis,metadata,case):
    fractions=generator.phase_map(compositions,metadata["phase_seed"])
    y,_,_,_=generator.property_values(compositions,fractions,metadata["property_seed"])
    if case=="null":
        fractions=np.random.default_rng(metadata["spectra_null_seed"]).dirichlet(np.ones(3),size=len(compositions))
    elif case!="native":
        raise ValueError("Unregistered Synthetic D condition.")
    scans=fractions@basis
    if not np.isfinite(y).all() or not np.isfinite(scans).all() or np.ptp(y)<=0:
        raise ValueError("Invalid registered library; do not select/redraw by performance.")
    return scans,y
