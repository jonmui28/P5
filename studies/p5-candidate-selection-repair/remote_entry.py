"""Bounded three-stage P5 repair execution in private compute scratch."""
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
RAW_LIMIT=256*MIB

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
    work=Path(tempfile.mkdtemp(prefix='p5-repair-e65-',dir=scratch_parent));work.chmod(0o700)
    context['private_compute_scratch']=str(work)
    for name in list(freeze['inputs_sha256'])+['freeze.json']:
        path=work/name;path.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source/name,path)
    for name,expected in freeze['inputs_sha256'].items():
        if sha256((work/name).read_bytes()).hexdigest()!=expected:raise ValueError('Scratch source differs: '+name)
    return work,freeze

def execute(source,context):
    work,freeze=private_stage(source,context)
    guard=descendant_timeout_test(work)
    (work/'process_group_guard.json').write_text(json.dumps(guard,indent=2)+'\n')
    phase=freeze['phase']
    if phase not in {'diagnostic','validation','science'}:raise ValueError('Unregistered execution phase.')
    program={'diagnostic':'diagnostic_worker.py','validation':'validation_worker.py','science':'worker.py'}[phase]
    config=phase+'_config.json'
    context.update(worker_launch_attempted=True,phase=phase)
    env_progress=source.parent/'progress.json'
    os.environ['P5_PROGRESS_PATH']=str(env_progress)
    previous_progress=None;last_progress_read=0.
    def progress_tick():
        nonlocal previous_progress,last_progress_read
        if phase not in {'diagnostic','validation'} or time.monotonic()-last_progress_read<5:return
        last_progress_read=time.monotonic();output=work/'output'
        try:
            summary_path=output/(phase+'_summary.json')
            if not summary_path.exists():return
            summary=json.loads(summary_path.read_text())
            if phase=='diagnostic':
                progress={'kind':'diagnostic_progress','completed_registered_looks':len(summary.get('looks',[])),
                    'completed_H14_microbenchmarks':len(summary.get('H14_policy_microbenchmarks',{})),
                    'completed':summary.get('completed',False)}
            else:
                progress={'kind':'validation_progress','completed_development_states':len(summary.get('development',[])),
                    'completed_heldout_states':len(summary.get('heldout',[])),
                    'chosen_fantasies':summary.get('chosen_fantasies'),'chosen_library_count':summary.get('chosen_library_count'),
                    'phase1_status':summary.get('phase1_status'),
                    'full_rehearsal_all_resource_checks_pass':summary.get('full_rehearsal_all_resource_checks_pass'),
                    'completed':summary.get('completed',False)}
                states=list(output.glob('*/state_result.json'))
                if states:
                    latest=max(states,key=lambda path:path.stat().st_mtime);state=json.loads(latest.read_text())
                    progress.update(last_state_model=state['model'],last_state_observed_count=state['observed_count'],
                        last_state_validation_fantasies=state.get('actual_validation_fantasies'))
            encoded=json.dumps(progress,sort_keys=True)
            if encoded!=previous_progress:
                handle=os.open(env_progress,os.O_WRONLY|os.O_CREAT|os.O_APPEND,0o600)
                try:os.write(handle,(encoded+'\n').encode())
                finally:os.close(handle)
                previous_progress=encoded
        except (OSError,ValueError,KeyError):pass # Telemetry cannot change scientific outcomes.
    expected_seconds={'diagnostic':2400,'validation':12600,'science':7200}[phase]
    if freeze['limits']['worker_seconds']!=expected_seconds:raise ValueError('Unreviewed phase timeout.')
    result=run_guarded([sys.executable,program,'--config',config,'--output','output'],work,
        work/'worker.stdout.txt',work/'worker.stderr.txt',expected_seconds,
        on_launch=lambda pid:context.update(worker_was_launched=True,worker_pid=pid),on_tick=progress_tick)
    context.update(worker_was_launched=True,worker_status=result['status'],worker_returncode=result['returncode'])
    files=[path for path in (work/'output').rglob('*') if path.is_file()] if (work/'output').exists() else []
    files.extend(work/name for name in ['worker.stdout.txt','worker.stderr.txt','process_group_guard.json'])
    if sum(path.stat().st_size for path in files)>RAW_LIMIT:raise ValueError('Scratch output exceeds256MiB cap.')
    envelope=result|{'phase':phase,'slurm_job_id':os.environ.get('SLURM_JOB_ID'),'host':socket.gethostname(),
        'python':sys.version,'freeze_sha256':sha256((source/'freeze.json').read_bytes()).hexdigest(),
        'private_compute_scratch':str(work),'raw_outputs_in_home':False,
        'files_sha256':{path.relative_to(work).as_posix():sha256(path.read_bytes()).hexdigest() for path in files}}
    (work/'remote_result.json').write_text(json.dumps(envelope,indent=2)+'\n')
    if phase=='diagnostic':
        temporary=source.parent/'result.zip.tmp'
        with temporary.open('xb') as raw:
            with ZipFile(BoundedWriter(raw,ZIP_LIMIT),'w',ZIP_DEFLATED) as archive:
                for path in files+[work/'remote_result.json']:archive.write(path,path.relative_to(work).as_posix())
        temporary.replace(source.parent/'result.zip')
    else:
        from result_transport import LIMITS as delivery_limits,pack
        if freeze.get('archive_layout')!={'format':'p5_bounded_result_parts_v1',**delivery_limits}:
            raise ValueError('Unreviewed multipart delivery limits.')
        pack(work,files+[work/'remote_result.json'],source.parent,
            {'phase':phase,'slurm_job_id':os.environ.get('SLURM_JOB_ID'),
             'freeze_sha256':sha256((source/'freeze.json').read_bytes()).hexdigest()})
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
