"""Package completed saved results and reviewed code without original archives."""
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
DESTINATION = HERE.parents[1] / 'output/p5-representation-diagnostic-v1.zip'


def main():
    state = json.loads((HERE / 'build_state.json').read_text())
    audit = json.loads((HERE / 'final_audit.json').read_text())
    saved = json.loads((HERE / 'saved_result_audit.json').read_text())
    if state['status'] != 'complete' or not audit['all_checks_pass'] or saved['status'] != 'pass':
        raise ValueError('Completed results and both passing audits are required.')
    if DESTINATION.exists():
        raise ValueError('Preserve the existing delivery bundle.')
    (HERE / 'PACKAGE_NOTES.md').write_text(
        '# Diagnostic bundle\n\n'
        'Start with FINDINGS.md and POST_RUN_REVIEW.md. The original E54 saved '
        'audit is under e54-saved-audit/. New globally sealed predictions and '
        'scored results are under result/output/. Exact reviewed source and '
        'configuration snapshots are under frozen/.\n\n'
        'The original measured and semisynthetic input archives are not included; '
        'their exact existing Locust paths and hashes are in remote_inputs.json. '
        'The completed job uploaded code/configuration and reused those existing '
        'inputs in the same account. No full BO episode or physical assay was run. '
        'The one-job authorization is consumed; do not reset or restart its state.\n', encoding='utf-8')
    files = [p for p in HERE.iterdir() if p.is_file() and p.suffix in {'.py', '.md', '.json', '.png'}]
    for directory in ['result', 'frozen', 'e54-saved-audit', 'data']:
        files += [p for p in (HERE / directory).rglob('*') if p.is_file() and '__pycache__' not in p.parts]
    DESTINATION.parent.mkdir(exist_ok=True)
    with ZipFile(DESTINATION, 'w', ZIP_DEFLATED) as archive:
        for path in sorted(files):
            archive.write(path, path.relative_to(HERE).as_posix())
    with ZipFile(DESTINATION) as archive:
        if archive.testzip() is not None or len(archive.namelist()) != len(set(archive.namelist())):
            raise ValueError('Delivery archive integrity failed.')
        review = json.loads(archive.read('review_approval.json'))
        for name, expected in review['sha256'].items():
            if sha256(archive.read(name)).hexdigest() != expected:
                raise ValueError('Reviewed source differs in package: ' + name)
    receipt = {'path': str(DESTINATION.resolve()), 'bytes': DESTINATION.stat().st_size,
               'sha256': sha256(DESTINATION.read_bytes()).hexdigest(), 'files': len(files),
               'source_archives_included': False, 'results_and_reviewed_code_included': True}
    (HERE / 'delivery_receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt))


if __name__ == '__main__':
    main()
