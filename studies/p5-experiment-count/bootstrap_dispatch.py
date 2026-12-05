"""Create fresh orchestration files without touching completed experiments."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / 'p5-repeated-kg'


def create(name, content):
    destination = HERE / name
    if destination.exists():
        raise ValueError('Preserve existing study file: ' + name)
    destination.write_text(content, encoding='utf-8')


def main():
    dispatch = (OLD/'dispatch.py').read_text(encoding='utf-8')
    dispatch = dispatch.replace('repeated-KG study', 'experiment-count optimization study')
    dispatch = dispatch.replace('p5-repeated-kg-', 'p5-experiment-count-')
    dispatch = dispatch.replace('--job-name=p5-repeated-kg', '--job-name=p5-experiment-count')
    dispatch = dispatch.replace('full_budget_study_blocks_authorized', 'experiment_count_study_blocks_authorized')
    dispatch = dispatch.replace('terminal confirmed best-observed simple regret at matched total cost',
                                'terminal confirmed best-observed simple regret at matched synthesis/property experiment count')
    dispatch = dispatch.replace("'remote_entry.py', 'remote_inputs.json'}", "'remote_entry.py', 'remote_inputs.json', 'AUTHORIZATION.md', 'SCIENTIFIC_SPEC.json', 'EVALUATION_POLICY.md', 'trajectory_verifier.py', 'resource_fixture_result.json'}")
    create('dispatch.py', dispatch)
    entry = (OLD/'remote_entry.py').read_text(encoding='utf-8')
    entry = entry.replace('Bounded full-budget repeated-KG study', 'Bounded fixed-experiment-count optimization study')
    entry = entry.replace('one reviewed five-arm full-budget repeated-KG study',
                          'one reviewed five-arm fixed-synthesis-property-experiment-count study')
    create('remote_entry.py', entry)
    for name in ['remote_inputs.json', 'verify_remote_inputs.py', 'progress.py', 'test_dispatch.py']:
        create(name, (OLD/name).read_text(encoding='utf-8'))
    create('EVALUATION_POLICY.md', (HERE.parents[1]/'docs/p5-evaluation-policy.md').read_text(encoding='utf-8'))
    print('Created fresh guarded dispatch, remote wrapper, input bindings, policy snapshot and dispatch tests.')


if __name__ == '__main__':
    main()
