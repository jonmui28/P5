"""Create fresh guarded infrastructure, leaving completed studies unchanged."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD = HERE.parent/'p5-experiment-count'


def create(name, content):
    path = HERE/name
    if path.exists():
        raise ValueError('Preserve existing new-study file: '+name)
    path.write_text(content, encoding='utf-8')


def main():
    dispatch = (OLD/'dispatch.py').read_text(encoding='utf-8')
    dispatch = dispatch.replace('experiment-count optimization study', 'controlled structural-information study')
    dispatch = dispatch.replace('p5-experiment-count-', 'p5-structure-conditions-')
    dispatch = dispatch.replace('--job-name=p5-experiment-count', '--job-name=p5-structure-conditions')
    dispatch = dispatch.replace('experiment_count_study_blocks_authorized', 'controlled_information_study_blocks_authorized')
    dispatch = dispatch.replace("SOURCE_SHA = '868eb94a5e7a55be736e30076217c8b0d06a455068a95c2233860d9a8131cf16'\n", '')
    create('dispatch.py', dispatch)
    entry = (OLD/'remote_entry.py').read_text(encoding='utf-8')
    entry = entry.replace('Bounded fixed-experiment-count optimization study using existing Locust input files.',
                          'Bounded controlled-information generation and full optimization study.')
    entry = entry.replace('one reviewed five-arm fixed-synthesis-property-experiment-count study',
                          'one reviewed controlled structural-information study at fixed synthesis/property counts')
    create('remote_entry.py', entry)
    for name in ['progress.py', 'test_dispatch.py', 'test_storage_profile.py']:
        create(name, (OLD/name).read_text(encoding='utf-8'))
    profile = json.loads((OLD/'STORAGE_PROFILE.json').read_text(encoding='utf-8'))
    profile['profile'] = 'p5_structural_information_conditions_bounded_trace_v1'
    profile['scope'] = ('Prospective new controlled-information study storage planning. '
                        'Require complete source/settings/cohort-matched fabricated output below80MiB '
                        'and fresh per-user hard-quota headroom256MiB. No historical changes.')
    create('STORAGE_PROFILE.json', json.dumps(profile, indent=2)+'\n')
    storage = (OLD/'storage_profile.py').read_text(encoding='utf-8')
    storage = storage.replace('p5_fixed20_count_bounded_trace_v1', profile['profile'])
    storage = storage.replace('this fixed-count study only', 'this controlled-information study only')
    create('storage_profile.py', storage)
    create('remote_inputs.json', '{}\n')
    create('remote_input_verification.json', json.dumps({
        'all_pins_match': True, 'data_upload_required': False, 'inputs': {},
        'scope': 'No external numeric inputs. Public geometry and registered scientific GP fields are generated from frozen code/configuration on Locust; empty input bindings are intentional.'
    }, indent=2)+'\n')
    create('EVALUATION_POLICY.md', (HERE.parents[1]/'docs/p5-evaluation-policy.md').read_text(encoding='utf-8'))
    print('Created fresh one-job guarded infrastructure with no external numeric inputs.')


if __name__ == '__main__':
    main()
