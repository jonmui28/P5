"""Run one reviewed policy comparison in private compute-node scratch."""
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from zipfile import ZipFile,ZIP_DEFLATED

MIB=1024**2

class BoundedWriter:
    """Enforce the physical archive cap before writing any bytes."""
    def __init__(self,raw,limit):self.raw=raw;self.limit=limit
    def write(self,data):
        if self.raw.tell()+len(data)>self.limit:
            raise ValueError('Returned ZIP would exceed reviewed byte cap before write.')
        return self.raw.write(data)
    def seek(self,offset,whence=0):
        current=self.raw.tell()
        if whence==0:target=offset
        elif whence==1:target=current+offset
        elif whence==2:
            self.raw.seek(0,2);target=self.raw.tell()+offset;self.raw.seek(current)
        else:raise ValueError('Invalid seek origin.')
        if not 0<=target<=self.limit:raise ValueError('Archive seek exceeds reviewed byte cap.')
        return self.raw.seek(target)
    def tell(self):return self.raw.tell()
    def flush(self):return self.raw.flush()
    def seekable(self):return True

def private_stage(source,scratch_parent=Path('/scratch'),stage_receipt=None):
    source=Path(source).resolve();scratch_parent=Path(scratch_parent)
    if not scratch_parent.is_absolute() or not scratch_parent.is_dir():
        raise ValueError('Compute scratch directory unavailable.')
    if shutil.disk_usage(scratch_parent).free < 1024*MIB:
        raise ValueError('Compute scratch needs at least1GiB free before any fields.')
    pins=json.loads((source/'freeze.json').read_text())
    if pins['remote_inputs']:
        raise ValueError('Scratch profile admits no external numerical inputs.')
    for name,expected in pins['inputs_sha256'].items():
        path=(source/name).resolve()
        if not path.is_relative_to(source) or sha256(path.read_bytes()).hexdigest()!=expected:
            raise ValueError('Frozen source differs or escapes source root: '+name)
    work=Path(tempfile.mkdtemp(prefix='p5-policy-planning-',dir=scratch_parent))
    work.chmod(0o700)
    if stage_receipt is not None:stage_receipt['private_compute_scratch']=str(work)
    for name in list(pins['inputs_sha256'])+['freeze.json']:
        path=work/name;path.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(source/name,path)
    for name,expected in pins['inputs_sha256'].items():
        if sha256((work/name).read_bytes()).hexdigest()!=expected:
            raise ValueError('Scratch copy changed: '+name)
    return work,pins

def execute(source,context):
    started=time.monotonic();status,code='failed',None;work=source
    try:
        work,pins=private_stage(source,stage_receipt=context)
        with (work/'worker.stdout.txt').open('wb') as out,(work/'worker.stderr.txt').open('wb') as err:
            context['worker_launch_attempted']=True
            result=subprocess.run([sys.executable,'worker.py','--config','config.json','--output','output'],
                cwd=work,stdout=out,stderr=err,timeout=2400,check=False)
        context['worker_was_launched']=True
        code=result.returncode;status='complete' if code==0 else 'failed'
    except subprocess.TimeoutExpired:
        status='timeout'
        context['worker_was_launched']=True
    except Exception as exc:
        (work/'entry_error.txt').write_text(repr(exc))
        context['worker_or_stage_error']=repr(exc)
    context.update(worker_status=status,worker_returncode=code)
    files=[p for p in (work/'output').rglob('*') if p.is_file()] if (work/'output').exists() else []
    files += [work/name for name in ['worker.stdout.txt','worker.stderr.txt','entry_error.txt'] if (work/name).exists()]
    if sum(p.stat().st_size for p in files)>64*MIB:
        raise ValueError('Scratch output exceeds reviewed64MiB cap; preserved in '+str(work))
    envelope={'status':status,'returncode':code,'elapsed_seconds':time.monotonic()-started,
        'slurm_job_id':os.environ.get('SLURM_JOB_ID'),'host':socket.gethostname(),'python':sys.version,
        'freeze_sha256':sha256((source/'freeze.json').read_bytes()).hexdigest(),
        'files_sha256':{p.relative_to(work).as_posix():sha256(p.read_bytes()).hexdigest() for p in files},
        'scope':'one reviewed policy-planning comparison at twenty synthesis/property experiments',
        'private_compute_scratch':context.get('private_compute_scratch'),
        'worker_was_launched':context.get('worker_was_launched',False),
        'raw_outputs_in_home':work==source and (source/'output').exists()}
    (work/'remote_result.json').write_text(json.dumps(envelope,indent=2)+'\n')
    temporary=source.parent/'result.zip.tmp'
    with temporary.open('xb') as raw:
        with ZipFile(BoundedWriter(raw,64*MIB),'w',ZIP_DEFLATED) as archive:
            for path in files+[work/'remote_result.json']:
                archive.write(path,path.relative_to(work).as_posix())
    if temporary.stat().st_size>64*MIB:raise ValueError('Returned ZIP directory exceeds64MiB cap.')
    temporary.replace(source.parent/'result.zip')
    return 0 if status=='complete' else 1

def main():
    source=Path(__file__).resolve().parent
    context={'slurm_job_id':os.environ.get('SLURM_JOB_ID'),'host':socket.gethostname(),
        'freeze_sha256':sha256((source/'freeze.json').read_bytes()).hexdigest(),
        'worker_was_launched':False,'worker_status':'not_started','worker_returncode':None}
    try:return execute(source,context)
    except Exception as exc:
        context.update(status='terminal_wrapper_failure',error=repr(exc),
            scratch_and_partial_archive_preserved=True,no_retry_authorized=True)
        with (source.parent/'terminal_failure.json').open('x',encoding='utf-8') as stream:
            json.dump(context,stream,indent=2);stream.write('\n')
        print(json.dumps(context),file=sys.stderr)
        return 1

if __name__=='__main__':raise SystemExit(main())
