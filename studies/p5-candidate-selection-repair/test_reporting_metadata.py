"""Pure metadata regression checks: no fields, GP runtime, reports or random draws."""
import importlib.util
import json
from pathlib import Path

root = Path(__file__).resolve().parent
module_spec = importlib.util.spec_from_file_location('saved_reporting', root/'report_saved.py')
m = importlib.util.module_from_spec(module_spec)
module_spec.loader.exec_module(m)
json.loads((root/'SCIENTIFIC_SPEC.json').read_text())

def expect_rejected(call):
    try:
        call()
    except ValueError:
        return
    raise AssertionError('Contradictory metadata accepted')

base = {'production_policy': m.POLICY, 'chosen_fantasies': 2048,
    'chosen_library_count': 32, 'phase1_status': 'resource_rejected_before_development'}
assert m.validation_outcome(base) == 'predev_resource_stop'
expect_rejected(lambda: m.validation_outcome({**base, 'chosen_fantasies': 1024}))
expect_rejected(lambda: m.validation_outcome({**base, 'production_policy': {'fine_fantasies': 2048}}))
expect_rejected(lambda: m.validation_outcome({**base, 'development': [{}]}))
passing = {**base, 'phase1_status': 'pass', 'all_numerical_checks_pass': True,
    'full_rehearsal_all_resource_checks_pass': True, 'development': [{}, {}], 'heldout': [{}]*8}
assert m.validation_outcome(passing) == 'validation_pass_science_pending'
expect_rejected(lambda: m.validation_outcome({**passing, 'heldout': [{}]*7}))
for phase, outcome in [('numerical_nonpass', 'numerical_nonpass'),
    ('rehearsal_not_started_time_budget', 'fake_rehearsal_admission_stop'),
    ('rehearsal_resource_nonpass', 'fake_rehearsal_resource_nonpass')]:
    row = {**base, 'phase1_status': phase, 'all_numerical_checks_pass': phase != 'numerical_nonpass'}
    assert m.validation_outcome(row) == outcome

# All3 claims can pass while composition EI remains best: never imply adoption.
arms = {arm: {'mean_terminal_confirmed_simple_regret': value}
    for arm, value in zip(m.ARMS, [.1, .6, .6, .4])}
delta = m.baseline_deltas(arms)['joint_near_rollout-minus-composition_ei']
assert abs(delta-.3) < 1e-12
assert 'composition EI has lower' in m.scientific_conclusion(True, True, delta)
primary = {'primary_family_size': 3, 'bootstrap_seed': 2026120703, 'practical_delta': .05,
    'approximate_simultaneous_quantiles': [1/120, 119/120],
    'both_registered_worthwhile_effects_supported': True,
    'policy_information_interaction_supported': True, 'ei_specific_interaction_supported': True,
    'contrasts': {key: {'mean': -.2, 'approximate_simultaneous_interval': [-.3, -.1],
        'registered_threshold': threshold, 'registered_effect_supported': True}
        for key, _, threshold in m.CONTRASTS}}
assert m.primary_outcomes(primary) == (True, True, True)
expect_rejected(lambda: m.primary_outcomes({**primary, 'bootstrap_seed': 2026120603}))
print('PASS: reporting metadata, stop classifications, policy identity and baseline caveat; no scientific execution.')
