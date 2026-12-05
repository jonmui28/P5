"""Package verified complete optimization episodes, reviews and exact code."""
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
DESTINATION = HERE.parents[1] / 'output/p5-repeated-kg-full-budget-v1.zip'


def main():
    state = json.loads((HERE/'build_state.json').read_text())
    audit = json.loads((HERE/'final_audit.json').read_text())
    trajectories = json.loads((HERE/'trajectory_audit.json').read_text())
    if state['status'] != 'complete' or not audit['all_checks_pass'] or trajectories['status'] != 'pass':
        raise ValueError('Completed data and both passing audits are required.')
    if DESTINATION.exists():
        raise ValueError('Preserve the existing completed delivery bundle.')
    (HERE/'PACKAGE_NOTES.md').write_text(
        '# Repeated KG full-budget study bundle\n\n'
        'Start with FINDINGS.md and POST_RUN_REVIEW.md. Complete paid observation '
        'histories and cost curves are under result/output/episodes/. Exact reviewed '
        'sources/configuration are under frozen/. Source input archives are not '
        'included; their preexisting Locust paths and checksums are recorded in '
        'remote_inputs.json. No new input data were uploaded for this study.\n\n'
        'This is the completed, constrained approximate repeated-KG comparison '
        'described in DESIGN.md. It is not the historical one-action KG/EI controller. '
        'Its one scientific study authorization is consumed; do not reset the guard '
        'or automatically launch further work.\n', encoding='utf-8')
    files = [p for p in HERE.iterdir() if p.is_file() and p.suffix in {'.py','.md','.json','.png'}]
    for name in ['result', 'frozen']:
        files.extend(p for p in (HERE/name).rglob('*') if p.is_file() and '__pycache__' not in p.parts)
    DESTINATION.parent.mkdir(exist_ok=True)
    with ZipFile(DESTINATION, 'w', ZIP_DEFLATED) as archive:
        for path in sorted(files):
            archive.write(path, path.relative_to(HERE).as_posix())
    with ZipFile(DESTINATION) as archive:
        if archive.testzip() is not None or len(archive.namelist()) != len(set(archive.namelist())):
            raise ValueError('Delivery bundle CRC or path inventory failed.')
        review = json.loads(archive.read('review_approval.json'))
        for name, expected in review['sha256'].items():
            if sha256(archive.read(name)).hexdigest() != expected:
                raise ValueError('Reviewed file differs in delivery: '+name)
    receipt = {'path': str(DESTINATION.resolve()), 'bytes': DESTINATION.stat().st_size,
               'sha256': sha256(DESTINATION.read_bytes()).hexdigest(), 'files': len(files),
               'source_archives_included': False, 'verified_complete_episodes': trajectories['verified_full_episodes']}
    (HERE/'delivery_receipt.json').write_text(json.dumps(receipt, indent=2)+'\n')
    print(json.dumps(receipt))


if __name__ == '__main__':
    main()
