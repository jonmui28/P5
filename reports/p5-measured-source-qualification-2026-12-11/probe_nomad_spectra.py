"""Fixed target-blind spot check of measured Sm-Fe-V spectrum arrays."""
from hashlib import sha256
import json
from pathlib import Path

import h5py
import numpy as np

from inspect_nomad_hdf5 import NomadFile


HERE = Path(__file__).resolve().parent
PROBES = ((-30.0, -20.0), (0.0, 0.0), (30.0, 20.0))


def main():
    with NomadFile(HERE / 'private' / 'nomad_hdf5_blocks', 80) as source, h5py.File(source, 'r', driver='fileobj') as data:
        axes = []
        rows = []
        for x, y in PROBES:
            position = f'({x:.1f},{y:.1f})'
            group = data[f'/ESRF_3378_SmFeV/{position}/measurement/integrated']
            angle = group['tth'][()]
            intensity = group['intensity'][()]
            axes.append(angle)
            rows.append({'position_mm': [x, y], 'channels': len(angle),
                         'intensity_finite': bool(np.isfinite(intensity).all()),
                         'intensity_nonnegative': bool((intensity >= 0).all()),
                         'intensity_positive_sum': bool(intensity.sum() > 0),
                         'two_theta_finite_increasing': bool(np.isfinite(angle).all() and (np.diff(angle) > 0).all()),
                         'two_theta_sha256': sha256(angle.tobytes()).hexdigest()})
        same = all(np.array_equal(axis, axes[0]) for axis in axes)
        receipt = {'probes': rows, 'all_three_axes_identical': same, 'full_spectral_cohort_verified': False,
                   'property_values_read': False, **source.receipt()}
    with (HERE / 'NOMAD_HDF5_XRD_SPOT_QA.json').open('x', encoding='utf-8') as output:
        json.dump(receipt, output, indent=2)
        output.write('\n')
    print(json.dumps({'probes': rows, 'all_three_axes_identical': same}))


if __name__ == '__main__':
    main()
