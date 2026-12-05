"""Full-domain algebra equivalence on a fabricated mean-valued context."""
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import sys

import numpy as np
from threadpoolctl import threadpool_limits

import joint_gp as gp
import rollout
import worker


def main():
    root = Path(__file__).parent; before = worker.source_pins()
    old_path = root/'resource_attempts/pre_layout/rollout.py'
    spec = importlib.util.spec_from_file_location('pre_layout_rollout', old_path)
    old = importlib.util.module_from_spec(spec); sys.modules[spec.name] = old; spec.loader.exec_module(old)
    base = gp.ternary_grid(); priors, _ = gp.build_priors(base); prior = priors['near']
    ids = worker.initial_sets(base); rows = []
    for paired in [False, True]:
        model = rollout.GaussianModel(prior, paired)
        context = model.condition(ids, prior.y_mean[ids], np.zeros(6) if paired else None)
        worlds = rollout.sample_worlds(context, 64, 9026120529)
        candidates = rollout.shortlist(context, prior.region_ids)
        expected = old.evaluate_actions(context, worlds, candidates, 14)
        actual = rollout.evaluate_actions(context, worlds, candidates, 14)
        np.testing.assert_array_equal(expected['paths'], actual['paths'])
        np.testing.assert_allclose(expected['terminal_utility'], actual['terminal_utility'], rtol=1e-11, atol=1e-11)
        rows.append({'paired': paired, 'worlds': 64, 'first_candidates': 24, 'horizon': 14,
            'all_full_domain_paths_identical': True,
            'maximum_absolute_RB_utility_difference': float(np.max(np.abs(expected['terminal_utility']-actual['terminal_utility'])))})
    after = worker.source_pins(); assert after == before
    result = {'source_before': before, 'source_after': after, 'old_rollout_sha256': sha256(old_path.read_bytes()).hexdigest(),
              'measurements': rows, 'scope': 'Known-prior mean-valued fabricated receipts; no field generation'}
    (root/'layout_equivalence_result.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(rows))


if __name__ == '__main__':
    with threadpool_limits(limits=1):
        main()
