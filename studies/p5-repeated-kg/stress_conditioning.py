"""Fabricated smooth-source full-scan state-update stress; no performance gate."""
import json
from pathlib import Path
from time import perf_counter

import numpy as np
from threadpoolctl import threadpool_limits

import controller as ctl
from common import initial_set
from kg_materials import fit_initial_encoder
from test_controller import fabricated_pool


def stress(ridge):
    x, raw, y = fabricated_pool(count=49, smooth=True)
    initial = initial_set(x, 0, 6)
    normalized = np.array([ctl.normalize_observed_row(row) for row in raw])
    encoder = fit_initial_encoder(initial, normalized[initial])
    encoded = encoder.transform(normalized)
    model = ctl.make_network(x, initial, y[initial], encoded[initial], ridge)
    scanned = 0; minimum = np.inf
    try:
        for index in sorted(set(range(49))-set(initial)):
            minimum = min(minimum, *(cov[index, index] for cov in model.g_cov))
            model = model.with_scan(index, encoded[index]); scanned += 1
        for index in sorted(set(range(49))-set(initial))[:14]:
            model = model.with_property(index, y[index])
        return {'ridge': ridge, 'all_43_new_scans_and_14_new_properties_pass': True,
                'minimum_pre_scan_variance': float(minimum), 'new_scans_completed': scanned}
    except Exception as error:
        return {'ridge': ridge, 'all_43_new_scans_and_14_new_properties_pass': False,
                'minimum_pre_scan_variance': float(minimum), 'new_scans_completed': scanned,
                'failure': type(error).__name__+': '+str(error)}


if __name__ == '__main__':
    begin = perf_counter()
    with threadpool_limits(limits=1):
        results = [stress(0.), stress(1e-8)]
    payload = {'scope': 'Fabricated source-conditioning numerical stress only; no actual scientific inputs',
               'results': results, 'elapsed_seconds': perf_counter()-begin}
    Path(__file__).with_name('stress_conditioning_result.json').write_text(json.dumps(payload, indent=2)+'\n')
    print(json.dumps(payload))
