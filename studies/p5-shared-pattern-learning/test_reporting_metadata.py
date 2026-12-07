"""Pure E66 report schema/claim tests; no scientific imports or numerical gates."""
import importlib.util
from pathlib import Path

root=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('e66_saved_report',root/'report_saved.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

def rejected(call):
    try:call()
    except ValueError:return
    raise AssertionError('Contradictory metadata accepted')

for status in m.STOPS:
    assert m.preflight_outcome({'completed':True,'preflight_status':status,
        'all_preflight_checks_pass':False,'scientific_admission_pass':False,
        'selected_library_count':None})==(status,None)
for n in (128,256):
    assert m.preflight_outcome({'completed':True,'preflight_status':'pass',
        'all_preflight_checks_pass':True,'scientific_admission_pass':True,
        'selected_library_count':n})==('pass',n)
rejected(lambda:m.preflight_outcome({'completed':True,'preflight_status':'pass',
    'all_preflight_checks_pass':True,'scientific_admission_pass':True,'selected_library_count':32}))
rejected(lambda:m.preflight_outcome({'completed':True,'preflight_status':'prior_gate_nonpass',
    'scientific_admission_pass':True,'selected_library_count':128}))
for lo,hi,supported,excluded in [(-.2,-.06,True,False),(-.04,.1,False,True),
    (-.1,.1,False,False),(-.1,-.05,False,False),(-.05,.1,False,False)]:
    row={'mean':(lo+hi)/2,'approximate_95_percent_interval':[lo,hi],
        'registered_threshold':-.05,'worthwhile_effect_supported':supported,
        'worthwhile_effect_excluded':excluded}
    primary={'confirmatory':True,'purpose':'scientific','bootstrap_seed':2026120713,
        'bootstrap_replicates':20000,'quantile_method':'linear','contrasts':{m.PRIMARY:row}}
    assert m.primary_outcome(primary)[1:]==(supported,excluded)
    rejected(lambda:m.primary_outcome({**primary,'confirmatory':False}))
assert 'unresolved' in m.conclusion(False,False)
assert 'not universal' in m.conclusion(False,True)
assert 'fixedEI/count20' in m.conclusion(True,False)
print('PASS E66 report metadata/strict thresholds/stops; no GP import, gate, RNG, field or report execution.')
