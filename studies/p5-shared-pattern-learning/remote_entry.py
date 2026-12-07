"""Bounded two-stage P5 shared-pattern execution in private compute scratch."""
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
from zipfile import ZipFile,ZIP_DEFLATED

MIB=1024**2
ZIP_LIMIT=128*MIB
RAW_LIMIT=512*MIB

class BoundedWriter:
    def __init__(self,raw,limit):self.raw=raw;self.limit=limit
    def write(self,data):
        if self.raw.tell()+len(data)>self.limit:raise ValueError('Archive byte cap would be exceeded.')
        return self.raw.write(data)
    def tell(self):return self.raw.tell()
    def seek(self,offset,whence=0):
        current=self.raw.tell()
        if whence==0:target=offset
        elif whence==1:target=current+offset
        elif whence==2:
            self.raw.seek(0,2);target=self.raw.tell()+offset;self.raw.seek(current)
        else:raise ValueError('Invalid seek origin.')
        if not 0<=target<=self.limit:raise ValueError('Archive seek exceeds cap.')
        return self.raw.seek(target)
    def flush(self):return self.raw.flush()
    def seekable(self):return True

def group_usage(pgid):
    """Read Linux process-group RSS without confusing individual-child maxima."""
    members=[];rss=0
    for path in Path('/proc').glob('[0-9]*'):
        try:
            text=(path/'stat').read_text();fields=text[text.rfind(')')+2:].split()
            if int(fields[2])!=pgid or fields[0]=='Z':continue
            status=(path/'status').read_text()
            value=next((line.split()[1] for line in status.splitlines() if line.startswith('VmRSS:')),'0')
            rss+=int(value)*1024;members.append(int(path.name))
        except (OSError,ValueError,IndexError,StopIteration):continue
    return {'rss_bytes':rss,'members':members}

def terminate_group(process):
    for sig,grace in [(signal.SIGTERM,2.),(signal.SIGKILL,2.)]:
        try:os.killpg(process.pid,sig)
        except ProcessLookupError:pass
        try:process.wait(timeout=grace)
        except subprocess.TimeoutExpired:pass
        deadline=time.monotonic()+grace
        while group_usage(process.pid)['members'] and time.monotonic()<deadline:time.sleep(.05)
        if not group_usage(process.pid)['members']:return
    raise RuntimeError('Worker descendants remain live after whole-group kill.')

def run_guarded(args,cwd,stdout_path,stderr_path,timeout,on_launch=None,on_tick=None):
    began=time.monotonic();peak=0;maximum_processes=0;timed_out=False
    with Path(stdout_path).open('wb') as out,Path(stderr_path).open('wb') as err:
        process=subprocess.Popen(args,cwd=cwd,stdout=out,stderr=err,start_new_session=True)
        try:
            if on_launch is not None:on_launch(process.pid)
            while process.poll() is None:
                usage=group_usage(process.pid);peak=max(peak,usage['rss_bytes'])
                maximum_processes=max(maximum_processes,len(usage['members']))
                if on_tick is not None:on_tick()
                if time.monotonic()-began>=timeout:
                    timed_out=True;terminate_group(process);break
                time.sleep(.2)
            process.wait()
        finally:
            if process.poll() is None or group_usage(process.pid)['members']:terminate_group(process)
    return {'status':'timeout' if timed_out else ('complete' if process.returncode==0 else 'failed'),
        'returncode':process.returncode,'elapsed_seconds':time.monotonic()-began,
        'peak_process_group_rss_bytes':peak,'maximum_live_processes':maximum_processes,
        'whole_process_group_stopped':not group_usage(process.pid)['members']}

def descendant_timeout_test(work):
    pidfile=Path(work)/'descendant_test.pid'
    child='import os,time;from pathlib import Path;Path('+repr(str(pidfile))+').write_text(str(os.getpid()));time.sleep(30)'
    parent='import subprocess,sys,time;subprocess.Popen([sys.executable,"-c",'+repr(child)+']);time.sleep(30)'
    result=run_guarded([sys.executable,'-c',parent],work,Path(work)/'guard.stdout.txt',Path(work)/'guard.stderr.txt',1.)
    if result['status']!='timeout' or not pidfile.exists() or not result['whole_process_group_stopped']:
        raise ValueError('Actual descendant-timeout guard test failed.')
    return result|{'passed':True,'scientific_fields_generated':0}

def private_stage(source,context,scratch_parent=Path('/scratch')):
    source=Path(source).resolve();scratch_parent=Path(scratch_parent)
    if not scratch_parent.is_absolute() or not scratch_parent.is_dir() or shutil.disk_usage(scratch_parent).free<4096*MIB:
        raise ValueError('Private compute scratch requires at least4GiB free.')
    freeze=json.loads((source/'freeze.json').read_text())
    if freeze['remote_inputs']:raise ValueError('This generated-world study has no external numeric inputs.')
    for name,expected in freeze['inputs_sha256'].items():
        path=(source/name).resolve()
        if not path.is_relative_to(source) or sha256(path.read_bytes()).hexdigest()!=expected:
            raise ValueError('Frozen input changed or escapes root: '+name)
    work=Path(tempfile.mkdtemp(prefix='p5-shared-pattern-e66-',dir=scratch_parent));work.chmod(0o700)
    context['private_compute_scratch']=str(work)
    for name in list(freeze['inputs_sha256'])+['freeze.json']:
        path=work/name;path.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source/name,path)
    for name,expected in freeze['inputs_sha256'].items():
        if sha256((work/name).read_bytes()).hexdigest()!=expected:raise ValueError('Scratch source differs: '+name)
    return work,freeze


def execute(source,context):
    work,freeze=private_stage(source,context)
    phase=freeze.get('phase')
    expected={'cpus':8,'memory_mib':16384,'slurm_minutes':90 if phase=='preflight' else 45,
        'worker_seconds':4800 if phase=='preflight' else 2400}
    if (freeze.get('experiment_number')!=66 or phase not in {'preflight','development','science'} or freeze['limits']!=expected):
        raise ValueError('Unreviewed experiment/phase/allocation.')
    guard=descendant_timeout_test(work)
    (work/'process_group_guard.json').write_text(json.dumps(guard,indent=2)+'\n')
    os.environ['P5_PROGRESS_PATH']=str(source.parent/'progress.json')
    context.update(worker_launch_attempted=True,phase=phase)
    program='worker.py' if phase=='preflight' else 'continuation_driver.py'
    result=run_guarded([sys.executable,program,'--config',phase+'_config.json','--output','output'],
        work,work/'worker.stdout.txt',work/'worker.stderr.txt',expected['worker_seconds'],
        on_launch=lambda pid:context.update(worker_was_launched=True,worker_pid=pid))
    context.update(worker_was_launched=True,worker_status=result['status'],worker_returncode=result['returncode'])
    files=[p for p in (work/'output').rglob('*') if p.is_file()] if (work/'output').exists() else []
    files.extend(work/name for name in ['worker.stdout.txt','worker.stderr.txt','process_group_guard.json'])
    if sum(p.stat().st_size for p in files)>RAW_LIMIT:raise ValueError('Scratch outputs exceed512MiB.')
    envelope=result|{'phase':phase,'slurm_job_id':os.environ.get('SLURM_JOB_ID'),'host':socket.gethostname(),
        'python':sys.version,'freeze_sha256':sha256((source/'freeze.json').read_bytes()).hexdigest(),
        'private_compute_scratch':str(work),'raw_outputs_in_home':False,
        'files_sha256':{p.relative_to(work).as_posix():sha256(p.read_bytes()).hexdigest() for p in files}}
    (work/'remote_result.json').write_text(json.dumps(envelope,indent=2)+'\n')
    from result_transport import LIMITS as delivery_limits,pack
    if freeze['archive_layout']!={'format':'p5_bounded_result_parts_v1',**delivery_limits}:
        raise ValueError('Wrong source-bound delivery limits.')
    pack(work,files+[work/'remote_result.json'],source.parent,
        {'phase':phase,'slurm_job_id':os.environ.get('SLURM_JOB_ID'),'freeze_sha256':envelope['freeze_sha256']})
    return 0 if result['status']=='complete' else 1


def main():
    source=Path(__file__).resolve().parent
    context={'slurm_job_id':os.environ.get('SLURM_JOB_ID'),'host':socket.gethostname(),
        'freeze_sha256':sha256((source/'freeze.json').read_bytes()).hexdigest(),
        'worker_was_launched':False,'worker_status':'not_started','worker_returncode':None}
    try:return execute(source,context)
    except Exception as exc:
        context.update(status='terminal_wrapper_failure',error=repr(exc),scratch_and_partial_archive_preserved=True)
        with (source.parent/'terminal_failure.json').open('x') as stream:json.dump(context,stream,indent=2);stream.write('\n')
        print(json.dumps(context),file=sys.stderr);return 1

if __name__=='__main__':raise SystemExit(main())

