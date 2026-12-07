"""Isolated real-packet prepare witness; no network or field generation."""
from pathlib import Path
import contextlib
from hashlib import sha256
import io
import json
import shutil
import tempfile
import time
from unittest.mock import patch
from zipfile import ZipFile
import dispatch

ROOT=Path(__file__).resolve().parent

def digest(path):return sha256(Path(path).read_bytes()).hexdigest()

def main():
    source_review=ROOT/'preparation_attempts/validation-pass1/validation_review_approval.json'
    review=json.loads(source_review.read_text())
    names=set(review['sha256'])|{'REVIEW.md','diagnostic_state.json'}
    before={name:digest(ROOT/name) for name in sorted(names)}
    if (ROOT/'validation_state.json').exists() or (ROOT/'frozen_validation').exists() or (ROOT/'validation_input.zip').exists():
        raise ValueError('Actual stage must remain unprepared/unsubmitted during isolated witness.')
    began=time.perf_counter()
    with tempfile.TemporaryDirectory(prefix='p5-e65-prepare-witness-') as directory:
        clone=Path(directory).resolve()
        for name in sorted(names):
            destination=clone/name;destination.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(ROOT/name,destination)
        temporary_review=dict(review)
        temporary_review.update(formal_review_pass=2,review_scope='FABRICATED REVIEW RECEIPT FOR ISOLATED PREPARE INTEGRATION ONLY; NOT EXECUTION APPROVAL',
            sha256={name:digest(clone/name) for name in sorted(review['sha256'])})
        (clone/'validation_review_approval.json').write_text(json.dumps(temporary_review,indent=2)+'\n')
        captured=io.StringIO()
        with patch.object(dispatch,'HERE',clone),patch.object(dispatch,'network',side_effect=AssertionError('Network forbidden during isolated prepare witness')),contextlib.redirect_stdout(captured):
            dispatch.prepare('validation')
        state=json.loads((clone/'validation_state.json').read_text())
        assert state['status']=='prepared' and state['submitted_jobs']==0 and state['job_id'] is None
        frozen=clone/'frozen_validation';bundle=clone/'validation_input.zip';freeze=json.loads((frozen/'freeze.json').read_text())
        assert state['freeze_sha256']==digest(frozen/'freeze.json') and state['input_zip_sha256']==digest(bundle)
        assert freeze['maximum_submitted_jobs']==1
        for name,h in freeze['inputs_sha256'].items():assert digest(frozen/name)==h
        with ZipFile(bundle) as archive:
            members=archive.namelist();assert len(members)==len(set(members))
            assert set(members)=={x.relative_to(frozen).as_posix() for x in frozen.rglob('*') if x.is_file()}
            for name in members:assert sha256(archive.read(name)).hexdigest()==digest(frozen/name)
            numeric=sorted(name for name in members if Path(name).suffix.lower() in {'.npz','.npy','.mat','.zip'})
            expected=sorted('diagnostic_result/output/H14-'+model+'-'+suffix+'.npz' for model in ('composition','near') for suffix in ('tables','audit-coarse-0','audit-fine-0','audit-fine-31'))
            assert numeric==expected
        facts={'status':'pass','temporary_prepared_state':'prepared','temporary_submitted_jobs':0,'temporary_job_id':None,
            'temporary_frozen_files':len(freeze['inputs_sha256'])+1,'temporary_bundle_bytes':bundle.stat().st_size,
            'temporary_bundle_members':len(members),'exact_allowed_saved_binary_paths':numeric,
            'temporary_bundle_sha256':digest(bundle),'temporary_freeze_sha256':digest(frozen/'freeze.json'),
            'all_frozen_and_archived_file_hashes_verified':True,'network_forbidden_by_mock':True}
    after={name:digest(ROOT/name) for name in sorted(names)};assert before==after
    assert not (ROOT/'validation_state.json').exists() and not (ROOT/'frozen_validation').exists() and not (ROOT/'validation_input.zip').exists()
    facts.update(schema_version='p5_e65_isolated_full_prepare_integration_v1',formal_review_pass=2,
        actual_stage_mutated=False,remote_attempts=0,scientific_field_draws=0,hyperparameter_fits=0,
        elapsed_seconds=time.perf_counter()-began,script_sha256=digest(__file__),
        source_review_sha256=digest(source_review),review_packet_sha256_before=before,review_packet_sha256_after=after,
        dispatch_sha256=digest(ROOT/'dispatch.py'),test_dispatch_sha256=digest(ROOT/'test_dispatch.py'),
        scope='Full real reviewed dependency packet, saved metadata and existing numerical audit packets; temporary review receipt was only a local fixture. No actual execution approval or submission created.')
    (ROOT/'validation_prepare_integration.json').write_text(json.dumps(facts,indent=2)+'\n')
    print(json.dumps({k:v for k,v in facts.items() if k not in ('review_packet_sha256_before','review_packet_sha256_after')},indent=2))

if __name__=='__main__':main()
