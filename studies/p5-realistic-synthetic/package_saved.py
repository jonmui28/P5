"""Package completed saved data, code and reviews; no scientific computation."""
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
DESTINATION = HERE.parents[1] / 'output/p5-experimental-style-synthetic-v1.zip'


def main():
    state = json.loads((HERE / 'build_state.json').read_text())
    audit = json.loads((HERE / 'final_audit.json').read_text())
    if state['status'] != 'complete' or not audit['all_checks_pass']:
        raise ValueError('Completed, audited data are required.')
    if DESTINATION.exists():
        raise ValueError('Preserve the existing delivery bundle.')
    (HERE / 'PACKAGE_NOTES.md').write_text(
        '# Bundle contents\n\n'
        'Generated data are under `result/output/`; start with SUMMARY.md and '
        'POST_BUILD_REVIEW.md. generator.py, worker.py and config.json define '
        'the data generator, with exact reviewed snapshots under frozen/. '
        'The original measured source archive is not included. Rebuilding requires '
        'the existing checksum-matched FeCoNi archive named in DESIGN.md and '
        'config.json; that input already resides in the researcher’s Locust account. '
        'The frozen source manifest records its checksum.\n\n'
        'The recorded dispatch has completed its one authorized dataset build. '
        'Do not reset its state or infer authorization for BO experiments. '
        'Future policies receive only public geometry and queried observations, '
        'never full assay stores or evaluator truth.\n', encoding='utf-8')
    files = [p for p in HERE.iterdir() if p.is_file() and p.suffix in {'.py', '.md', '.json', '.png'}]
    files += [p for p in (HERE / 'result').rglob('*') if p.is_file()]
    files += [p for p in (HERE / 'frozen').rglob('*') if p.is_file() and 'data' not in p.relative_to(HERE / 'frozen').parts]
    DESTINATION.parent.mkdir(exist_ok=True)
    with ZipFile(DESTINATION, 'w', ZIP_DEFLATED) as archive:
        for path in sorted(files):
            archive.write(path, path.relative_to(HERE).as_posix())
    receipt = {'path': str(DESTINATION.resolve()), 'bytes': DESTINATION.stat().st_size,
               'sha256': sha256(DESTINATION.read_bytes()).hexdigest(), 'files': len(files),
               'source_archive_included': False, 'generated_data_and_generator_included': True}
    (HERE / 'delivery_receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt))


if __name__ == '__main__':
    main()
