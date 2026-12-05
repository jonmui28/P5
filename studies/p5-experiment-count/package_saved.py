"""Package completed verified fixed-experiment-count results without fitting."""
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
DESTINATION = HERE.parents[1] / 'output/p5-experiment-count-v1.zip'


def main():
    state = json.loads((HERE/'build_state.json').read_text())
    audit = json.loads((HERE/'final_audit.json').read_text())
    trajectories = json.loads((HERE/'trajectory_audit.json').read_text())
    if state['status'] != 'complete' or not audit['all_checks_pass'] or trajectories['status'] != 'pass':
        raise ValueError('Completed job and both passing audits are required.')
    for name in ['FINDINGS.md', 'POST_RUN_REVIEW.md']:
        if not (HERE/name).is_file():
            raise ValueError('Required analysis/review missing: ' + name)
    if DESTINATION.exists():
        raise ValueError('Preserve existing delivery; do not overwrite.')
    (HERE/'PACKAGE_NOTES.md').write_text(
        '# Fixed synthesis/property experiment-count optimization study\n\n'
        'Start with FINDINGS.md and POST_RUN_REVIEW.md. Complete observation '
        'histories, decisions and experiment-count trajectories are under '
        'result/output/episodes/. Exact reviewed sources are under frozen/. '
        'Input data archives are excluded; preexisting Locust paths and hashes '
        'are in remote_inputs.json. Code/configuration only was uploaded.\n\n'
        'This study evaluates composition EI, paired EI and repeated paired KG '
        'with a registered terminal EI boundary, at matched synthesis/property '
        'experiment counts. Characterization arrives with the selected experiment; '
        'no advance candidate-wide spectra or characterization-price investigation '
        'is part of this study. See the design for exact approximate-model scope. '
        'Its single scientific-start authorization is consumed; no automatic '
        'follow-on or replacement is authorized.\n', encoding='utf-8')
    files = [p for p in HERE.iterdir() if p.is_file() and p.suffix in {'.py','.md','.json','.png'}]
    for name in ['result', 'frozen']:
        files.extend(p for p in (HERE/name).rglob('*') if p.is_file() and '__pycache__' not in p.parts)
    DESTINATION.parent.mkdir(exist_ok=True)
    with ZipFile(DESTINATION, 'x', ZIP_DEFLATED) as archive:
        for path in sorted(files):
            archive.write(path, path.relative_to(HERE).as_posix())
    with ZipFile(DESTINATION) as archive:
        if archive.testzip() is not None or len(archive.namelist()) != len(set(archive.namelist())):
            raise ValueError('Delivery CRC/inventory failure.')
        review = json.loads(archive.read('review_approval.json'))
        for name, expected in review['sha256'].items():
            if sha256(archive.read(name)).hexdigest() != expected:
                raise ValueError('Reviewed source differs in package: ' + name)
    receipt = {'path': str(DESTINATION.resolve()), 'bytes': DESTINATION.stat().st_size,
               'sha256': sha256(DESTINATION.read_bytes()).hexdigest(), 'files': len(files),
               'source_archives_included': False,
               'verified_complete_episodes': trajectories['verified_full_episodes']}
    (HERE/'delivery_receipt.json').write_text(json.dumps(receipt, indent=2)+'\n')
    print(json.dumps(receipt))


if __name__ == '__main__':
    main()
