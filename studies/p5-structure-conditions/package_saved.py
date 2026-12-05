"""Deliver a completed, source-bound controlled-information mechanism study."""
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
DESTINATION = HERE.parents[1]/'output/p5-structure-conditions-v1.zip'


def main():
    state = json.loads((HERE/'build_state.json').read_text())
    audit = json.loads((HERE/'final_audit.json').read_text())
    trajectories = json.loads((HERE/'trajectory_audit.json').read_text())
    if state['status'] != 'complete' or not audit['all_checks_pass'] or trajectories['status'] != 'pass':
        raise ValueError('Completed job and passing artifact/trajectory audits are required.')
    config = json.loads((HERE/'frozen/config.json').read_text())
    verified_episodes = trajectories['episodes']
    if verified_episodes != config['expected_episodes']:
        raise ValueError('Verified episode count differs from registered cohort.')
    for name in ['FINDINGS.md','POST_RUN_REVIEW.md']:
        if not (HERE/name).is_file():
            raise ValueError('Required interpretation missing: '+name)
    if DESTINATION.exists():
        raise ValueError('Preserve existing delivery; do not overwrite.')
    (HERE/'PACKAGE_NOTES.md').write_text(
        '# Controlled structural-information conditions study\n\n'
        'Start with FINDINGS.md and POST_RUN_REVIEW.md. Complete numerical '
        'observations, pre-query decisions, content-addressed float64 posterior '
        'snapshots and twenty-experiment trajectories are under result/output/. '
        'Exact reviewed sources/configuration are under frozen/. No external '
        'numeric dataset was used: geometry and the registered independent GP '
        'libraries were generated on Locust from frozen code/configuration.\n\n'
        'This is a controlled mechanism benchmark with scalar characterization, '
        'known matched property priors and noiseless paired observations. It is '
        'not calibrated experimental spectra or a universal set of necessary '
        'and sufficient conditions for real materials. All latent fields are '
        'evaluator-owned; controllers observe only selected material outputs. '
        'The scientific-start authorization is consumed. No automatic new '
        'study, replacement, historical reset or physical assay follows.\n', encoding='utf-8')
    files = [p for p in HERE.iterdir() if p.is_file() and p.suffix in {'.py','.md','.json','.png','.csv'}]
    for folder in ['result','frozen']:
        files.extend(p for p in (HERE/folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts)
    DESTINATION.parent.mkdir(exist_ok=True)
    with ZipFile(DESTINATION,'x',ZIP_DEFLATED) as archive:
        for path in sorted(files):
            archive.write(path,path.relative_to(HERE).as_posix())
    with ZipFile(DESTINATION) as archive:
        if archive.testzip() is not None or len(archive.namelist()) != len(set(archive.namelist())):
            raise ValueError('Delivery CRC/path validation failed.')
        review = json.loads(archive.read('review_approval.json'))
        for name,expected in review['sha256'].items():
            if sha256(archive.read(name)).hexdigest() != expected:
                raise ValueError('Reviewed source changed in delivery: '+name)
    receipt = {'path':str(DESTINATION.resolve()),'bytes':DESTINATION.stat().st_size,
               'sha256':sha256(DESTINATION.read_bytes()).hexdigest(),'files':len(files),
               'external_numeric_inputs':False,'scientific_fields_generated_on_locust':True,
               'verified_complete_episodes':verified_episodes}
    (HERE/'delivery_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt))


if __name__ == '__main__':
    main()
