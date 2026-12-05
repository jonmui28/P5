"""Reject scientific preparation unless the fixed numerical screen passed."""
from hashlib import sha256
import json
import math
from pathlib import Path

REQUIRED_SOURCES={'generator.py','joint_gp.py','rollout.py','prototype.py','accuracy.py','test_planning.py'}

def digest(path):return sha256(Path(path).read_bytes()).hexdigest()

def validate_accuracy(root,verify_numeric_artifacts=False):
    root=Path(root)
    plan=json.loads((root/'NUMERICAL_SCREEN.json').read_text())
    result=json.loads((root/'accuracy_result.json').read_text())
    if (result.get('completed') is not True or result.get('all_numerical_checks_pass') is not True
            or result.get('stopped_on_first_failure') is not False
            or result.get('scientific_start_permitted') is False
            or result.get('scientific_fields_generated')!=0
            or result.get('plan')!=plan or result.get('plan_sha256')!=digest(root/'NUMERICAL_SCREEN.json')):
        raise ValueError('Fixed fabricated numerical screen has not completely passed.')
    before=result['implementation_sha256_before'];after=result['implementation_sha256_after']
    if before!=after or set(before)!=REQUIRED_SOURCES or result.get('all_source_pins_unchanged') is not True:
        raise ValueError('Numerical screen sources changed or are incomplete.')
    for name,expected in before.items():
        if digest(root/name)!=expected:raise ValueError('Numerically screened source changed: '+name)
    expected=[{'observed_count':count,'model':model} for count in [6,12,18] for model in ['composition','near']]
    if (plan['state_order']!=expected or plan['production_fantasies']!=64
            or plan['nomination_fantasies']!=512 or plan['validation_fantasies']!=4096
            or plan['maximum_reference_minus_production_loss_upper']!=.01):
        raise ValueError('Numerical screen differs from the registered gate.')
    states=result['states']
    if len(states)!=6:raise ValueError('All six fixed numerical states are required.')
    for state,specification in zip(states,expected):
        validation=state['validation'];upper=validation['one_sided_simultaneous_loss_upper']
        if (any(state[key]!=value for key,value in specification.items()) or state['status']!='passed'
                or not isinstance(upper,(int,float)) or not math.isfinite(upper) or upper>.01
                or validation['F']!=4096 or validation['independent_antithetic_pairs']!=2048):
            raise ValueError('Numerical state does not satisfy the fixed accuracy gate.')
    if verify_numeric_artifacts:
        artifact_root=(root/'accuracy_output').resolve()
        for name,item in result['output_artifacts'].items():
            path=(artifact_root/name).resolve()
            if (not path.is_relative_to(artifact_root) or path.stat().st_size!=item['bytes']
                    or digest(path)!=item['sha256']):
                raise ValueError('Saved numerical proof differs: '+name)
    return result
