"""Independent physical evidence audit, adapted from the frozen E71 transport check."""
from pathlib import Path
from e107_audit_math import require, digest, load_json


def audit_transport(bundle):
    """Read-only independent source/job/ZIP audit; never queries the network."""
    from zipfile import ZipFile
    from pathlib import PurePosixPath
    from hashlib import sha256
    bundle=Path(bundle).resolve();state=load_json(bundle/'run_state.json');frozen=bundle/'frozen';result=bundle/'result'
    freeze=load_json(frozen/'freeze.json');delivery=load_json(bundle/'delivery_receipt.json');scheduler=load_json(bundle/'scheduler_receipt.json')
    require(state['experiment_number']==107 and state['status'] in ('collected','complete') and state['submitted_jobs']==1 and
        str(state['job_id']).isascii() and str(state['job_id']).isdecimal() and int(state['job_id'])>0,'Exactly one completed recorded allocation')
    require(digest(frozen/'freeze.json')==state['freeze_sha256']==delivery['freeze_sha256'] and delivery['job_id']==state['job_id'] and
        freeze['experiment_number']==107,'Exact source/job/delivery lineage')
    known={p.relative_to(frozen).as_posix():digest(p) for p in frozen.rglob('*') if p.is_file() and p!=frozen/'freeze.json'}
    require(known==freeze['files'],'Every frozen input unchanged, no unknown files')
    limits={'experiment_number':107,'max_allocations':1,'slurm_minutes':45,'cpus':8,'memory_mib':16384,
        'worker_timeout_seconds':2400,'worker_rss_mib':8192,'minimum_home_headroom_mib':192,'minimum_compute_scratch_mib':4096,
        'maximum_input_mib':8,'maximum_raw_output_mib':62,'maximum_result_zip_mib':64}
    require(freeze['transport']==limits==load_json(frozen/'transport_spec.json'),'Exact approved E107 resource profile')
    input_path=bundle/'locust_input.zip';require(digest(input_path)==state['input_sha256'],'Original submitted source ZIP')
    with ZipFile(input_path) as z:
        names=z.namelist();require(len(names)==len(set(names)) and set(names)==set(freeze['files'])|{'freeze.json'},'Exact source ZIP inventory')
        for name in names:require(sha256(z.read(name)).hexdigest()==(state['freeze_sha256'] if name=='freeze.json' else freeze['files'][name]),'Exact source ZIP member bytes')
    path=bundle/'returned_result.zip';require(0<path.stat().st_size==delivery['bytes']<=64*1024**2 and digest(path)==delivery['sha256'],'Physical returned ZIP byte cap and SHA')
    with ZipFile(path) as z:
        names=z.namelist();require(len(names)==len(set(names))<=100 and 'TRANSPORT_ENVELOPE.json' in names,'Bounded unique archive members')
        for name in names:
            p=PurePosixPath(name);require(name and p.as_posix()==name and not p.is_absolute() and ':' not in name and '\\' not in name and
                all(part not in ('.','..') for part in name.split('/')) and not z.getinfo(name).is_dir(),'Safe regular relative result member')
        # Parse through the independent duplicate/nonfinite rejecting loader.
        env=load_json(result/'TRANSPORT_ENVELOPE.json')
        require(z.read('TRANSPORT_ENVELOPE.json')==(result/'TRANSPORT_ENVELOPE.json').read_bytes(),'Unchanged transport envelope bytes')
        require(env['experiment_number']==107 and env['job_id']==state['job_id'] and env['freeze_sha256']==state['freeze_sha256'] and
            env['worker']==delivery['worker'] and set(names)==set(env['files'])|{'TRANSPORT_ENVELOPE.json'},'Complete payload/envelope binding')
        require({p.relative_to(result).as_posix() for p in result.rglob('*') if p.is_file()}==set(names),'Exact collected result inventory')
        require(sum(row['bytes'] for row in env['files'].values())<=limits['maximum_raw_output_mib']*1024**2 and z.getinfo('TRANSPORT_ENVELOPE.json').file_size<=1024**2,'Raw/metadata expansion bounds')
        for name,row in env['files'].items():
            require(z.getinfo(name).file_size==row['bytes'],'Declared member size')
            h=sha256();count=0
            with z.open(name) as stream:
                for chunk in iter(lambda:stream.read(1024**2),b''):
                    count+=len(chunk);require(count<=row['bytes'],'No expanded member overrun');h.update(chunk)
            require(count==row['bytes'] and h.hexdigest()==row['sha256'] and digest(result/name)==row['sha256'] and
                (result/name).stat().st_size==count,'Complete streamed CRC/SHA and extracted file equality')
    worker=env['worker'];require(worker['status']=='complete' and worker['returncode']==0 and worker['whole_process_group_stopped'] is True and
        0<=worker['elapsed_seconds']<=2410 and 0<worker['peak_process_group_rss_bytes']<=limits['worker_rss_mib']*1024**2,'Successful contained and bounded worker')
    rows=[line.strip().split('|') for line in scheduler['accounting'].splitlines() if line.strip()]
    require(scheduler['job_id']==state['job_id'] and len(rows)==1 and rows[0][0]==state['job_id'] and rows[0][1:3]==['COMPLETED','0:0'] and
        int(rows[0][3])<=2700 and rows[0][4] in ('16G','16384M') and rows[0][5:7]==['8','45'],'Saved exact terminal scheduler receipt')
    return {'status':'pass','job_id':state['job_id'],'freeze_sha256':state['freeze_sha256'],'returned_zip_sha256':delivery['sha256'],
        'returned_zip_bytes':delivery['bytes'],'verified_members':len(names),'delivery_receipt_sha256':digest(bundle/'delivery_receipt.json'),
        'scheduler_receipt_sha256':digest(bundle/'scheduler_receipt.json'),'remote_queries':0,'scope':'Complete physical/source/job/CRC/SHA/inventory audit from saved terminal receipts.'}


def verify_private_input_receipt(bundle, binding):
    """Verify the hash-pinned private snapshot was staged before the one job."""
    bundle=Path(bundle)
    path=bundle/'input_preflight_receipt.json'
    pre=load_json(path)
    require(pre['experiment_number']==107 and pre['sha256']==binding['sha256'] and pre['bytes']==binding['bytes'] and
            pre['verified'] is True and pre['stage_scope']=='Exact private measured-input snapshot, separate from the source ZIP.',
            'Saved private-input staging identity before the sole submission')
    return digest(path)
