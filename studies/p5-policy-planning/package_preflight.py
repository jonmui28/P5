"""Package an independently verified numerical stop without claiming efficacy."""
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED

HERE=Path(__file__).resolve().parent
DESTINATION=HERE.parents[1]/'output/p5-policy-planning-preflight-v1.zip'

def digest(path):return sha256(Path(path).read_bytes()).hexdigest()

def main():
    state=json.loads((HERE/'preflight_state.json').read_text())
    result=json.loads((HERE/'accuracy_result.json').read_text())
    tests=json.loads((HERE/'final_test_result.json').read_text())
    if (state['status']!='preflight_stopped_accuracy' or state['scientific_jobs_submitted']!=0
            or not state['independent_stop_verified'] or not result['completed']
            or result['all_numerical_checks_pass'] or not result['stopped_on_first_failure']
            or not tests['all_tests_pass']):
        raise ValueError('Verified numerical stop, zero scientific jobs and passing correctness tests required.')
    if any((HERE/name).exists() for name in ['build_state.json','frozen','result','worker.py']):
        raise ValueError('Unexpected scientific-execution artifact in preflight-only delivery.')
    for name in ['FINDINGS.md','DESIGN_INTERPRETATION.md','PREFLIGHT_REVIEW.md','accuracy_audit.json']:
        if not (HERE/name).is_file():raise ValueError('Missing closeout evidence: '+name)
    for name,expected in result['implementation_sha256_before'].items():
        if result['implementation_sha256_after'][name]!=expected or digest(HERE/name)!=expected:
            raise ValueError('Numerically screened source changed: '+name)
    for name,item in result['output_artifacts'].items():
        path=HERE/'accuracy_output'/name
        if digest(path)!=item['sha256'] or path.stat().st_size!=item['bytes']:
            raise ValueError('Numerical evidence changed: '+name)
    if DESTINATION.exists():raise ValueError('Preserve existing delivery; do not overwrite.')
    (HERE/'PACKAGE_NOTES.md').write_text(
        '# Numerical preflight stop; no scientific experiment ran\n\n'
        'Start with FINDINGS.md, PREFLIGHT_REVIEW.md and DESIGN_INTERPRETATION.md. '
        'accuracy_output contains fabricated numerical validation only. There '
        'are no scientific optimizer results, approved worker or submitted job. '
        'Preparation stopped at the fixed fidelity gate without altering it.\n',encoding='utf-8')
    files=[path for path in HERE.iterdir() if path.is_file() and path.suffix in {'.py','.md','.json','.txt','.png','.csv'}]
    files.extend(path for path in (HERE/'accuracy_output').rglob('*') if path.is_file())
    inventory={path.relative_to(HERE).as_posix():{'sha256':digest(path),'bytes':path.stat().st_size} for path in files}
    (HERE/'delivery_manifest.json').write_text(json.dumps(inventory,indent=2)+'\n')
    files.append(HERE/'delivery_manifest.json')
    DESTINATION.parent.mkdir(exist_ok=True)
    with ZipFile(DESTINATION,'x',ZIP_DEFLATED) as archive:
        for path in sorted(files):archive.write(path,path.relative_to(HERE).as_posix())
    with ZipFile(DESTINATION) as archive:
        if archive.testzip() is not None or len(archive.namelist())!=len(set(archive.namelist())):
            raise ValueError('ZIP validation failed.')
        for name,item in inventory.items():
            data=archive.read(name)
            if sha256(data).hexdigest()!=item['sha256'] or len(data)!=item['bytes']:
                raise ValueError('Delivery inventory mismatch: '+name)
    receipt={'path':str(DESTINATION.resolve()),'bytes':DESTINATION.stat().st_size,
        'sha256':digest(DESTINATION),'files':len(files),'scientific_jobs_submitted':0,
        'scientific_optimization_episodes':0,'status':'preflight_stopped_accuracy'}
    (HERE/'delivery_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt))

if __name__=='__main__':main()
