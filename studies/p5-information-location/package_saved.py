"""Deliver the verified complete information-location study without reruns."""
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED

HERE=Path(__file__).resolve().parent
DESTINATION=HERE.parents[1]/'output/p5-information-location-v1.zip'


def main():
    state=json.loads((HERE/'build_state.json').read_text())
    artifacts=json.loads((HERE/'final_audit.json').read_text())
    trajectories=json.loads((HERE/'trajectory_audit.json').read_text())
    config=json.loads((HERE/'frozen/config.json').read_text())
    if state['status']!='complete' or not artifacts['all_checks_pass'] or trajectories['status']!='pass':
        raise ValueError('Completed scientific job and both passing audits required.')
    episodes=trajectories['episodes']
    if episodes!=config['expected_episodes']:
        raise ValueError('Verified episode count differs from frozen plan.')
    for name in ['FINDINGS.md','POST_RUN_REVIEW.md','DESIGN_INTERPRETATION.md']:
        if not (HERE/name).is_file():raise ValueError('Missing interpretation: '+name)
    if DESTINATION.exists():raise ValueError('Preserve existing delivery; do not overwrite.')
    (HERE/'PACKAGE_NOTES.md').write_text(
        '# Structural information location and optimization\n\n'
        'Start with FINDINGS.md and POST_RUN_REVIEW.md. Full observations, '
        'pre-query decisions, exact float64 forecast snapshots, count curves '
        'and sealed field-generation records are under result/output/. Exact '
        'reviewed sources/configuration are under frozen/. There are no external '
        'numeric inputs: scientific fields were generated on Locust.\n\n'
        'The controlled two-region model shares its realized property landscape '
        'across every arm. Known prior mean makes region A more promising before '
        'field generation; characterization information is assigned to A, B or '
        'neither region with the same structural marginal law. Initial global '
        'information is balanced, without assuming equality after adaptive '
        'paths diverge. All actual B-optimum cases are retained. This is a '
        'scalar known-prior mechanism benchmark, not calibrated XRD or physical '
        'validation. The single scientific-start authorization is consumed; '
        'no automatic repeat, replacement or further study follows.\n',encoding='utf-8')
    files=[p for p in HERE.iterdir() if p.is_file() and p.suffix in {'.py','.md','.json','.png','.csv'}]
    for folder in ['result','frozen']:
        files.extend(p for p in (HERE/folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts)
    DESTINATION.parent.mkdir(exist_ok=True)
    with ZipFile(DESTINATION,'x',ZIP_DEFLATED) as archive:
        for path in sorted(files):archive.write(path,path.relative_to(HERE).as_posix())
    with ZipFile(DESTINATION) as archive:
        if archive.testzip() is not None or len(archive.namelist())!=len(set(archive.namelist())):
            raise ValueError('Delivery CRC/path validation failed.')
        review=json.loads(archive.read('review_approval.json'))
        for name,expected in review['sha256'].items():
            if sha256(archive.read(name)).hexdigest()!=expected:
                raise ValueError('Reviewed source changed in delivery: '+name)
    receipt={'path':str(DESTINATION.resolve()),'bytes':DESTINATION.stat().st_size,
        'sha256':sha256(DESTINATION.read_bytes()).hexdigest(),'files':len(files),
        'external_numeric_inputs':False,'scientific_fields_generated_on_locust':True,
        'verified_complete_episodes':episodes}
    (HERE/'delivery_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt))


if __name__=='__main__':main()
