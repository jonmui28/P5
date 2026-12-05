"""Prepare fresh guarded infrastructure without modifying completed studies."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD = HERE.parent/'p5-structure-conditions'


def create(name, content):
    path = HERE/name
    if path.exists():
        raise ValueError('Preserve existing study file: '+name)
    path.write_text(content, encoding='utf-8')


def main():
    dispatch = (OLD/'dispatch.py').read_text(encoding='utf-8')
    dispatch = dispatch.replace('controlled structural-information study', 'structural information-location study')
    dispatch = dispatch.replace('p5-structure-conditions-', 'p5-information-location-')
    dispatch = dispatch.replace('--job-name=p5-structure-conditions', '--job-name=p5-information-location')
    dispatch = dispatch.replace('controlled_information_study_blocks_authorized','information_location_study_blocks_authorized')
    dispatch = dispatch.replace("'test_bridge.py'", "'test_location.py'")
    create('dispatch.py',dispatch)
    entry = (OLD/'remote_entry.py').read_text(encoding='utf-8')
    entry = entry.replace('controlled-information generation and full optimization study',
                          'information-location generation and full optimization study')
    entry = entry.replace('one reviewed controlled structural-information study at fixed synthesis/property counts',
                          'one reviewed structural information-location study at fixed synthesis/property counts')
    create('remote_entry.py',entry)
    for name in ['progress.py','test_dispatch.py']:
        create(name,(OLD/name).read_text(encoding='utf-8'))
    create('remote_inputs.json','{}\n')
    create('remote_input_verification.json',json.dumps({
        'all_pins_match':True,'data_upload_required':False,'inputs':{},
        'scope':'No external numeric inputs. Public geometry and scientific fields generated on Locust from frozen configuration.'
    },indent=2)+'\n')
    create('EVALUATION_POLICY.md',(HERE.parents[1]/'docs/p5-evaluation-policy.md').read_text(encoding='utf-8'))
    print('Created fresh one-job infrastructure; no external numerical inputs.')


if __name__ == '__main__':
    main()
