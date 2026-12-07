"""Lossless, bounded multipart result delivery; no scientific computation."""
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import threading
import queue
import time
from zipfile import ZipFile, ZIP_DEFLATED

MIB = 1024**2
LIMITS = {'raw_group_bytes':64*MIB, 'part_zip_bytes':128*MIB,
          'total_zip_bytes':256*MIB, 'maximum_parts':5}
SCHEMA = 'p5_bounded_result_parts_v1'
PART = re.compile(r'result-part-[0-9]{3}\.zip\Z')
META = 'RESULT_DELIVERY.json'
MAX_METADATA_BYTES = 2*MIB

def digest(path):
    value=sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(MIB),b''):value.update(block)
    return value.hexdigest()

def encoded(value):return (json.dumps(value,sort_keys=True,separators=(',',':'))+'\n').encode()

def strict_loads(raw):
    def pairs(items):
        result={}
        for key,value in items:
            if key in result:raise ValueError('Duplicate JSON inventory key.')
            result[key]=value
        return result
    return json.loads(raw,object_pairs_hook=pairs)

def safe_name(name):
    path=PurePosixPath(name)
    if (not name or path.is_absolute() or '..' in path.parts or '.' in name.split('/')
            or ':' in name or '\\' in name or str(path)!=name):
        raise ValueError('Unsafe result member: '+name)
    return path

class BoundedWriter:
    def __init__(self,raw,limit):self.raw=raw;self.limit=limit
    def write(self,data):
        if self.raw.tell()+len(data)>self.limit:raise ValueError('Physical ZIP cap would be exceeded.')
        return self.raw.write(data)
    def tell(self):return self.raw.tell()
    def seek(self,offset,whence=0):
        current=self.raw.tell()
        if whence==0:target=offset
        elif whence==1:target=current+offset
        elif whence==2:
            self.raw.seek(0,2);target=self.raw.tell()+offset;self.raw.seek(current)
        else:raise ValueError('Invalid seek origin.')
        if not 0<=target<=self.limit:raise ValueError('Physical ZIP seek cap exceeded.')
        return self.raw.seek(target)
    def flush(self):return self.raw.flush()
    def seekable(self):return True

def pack(root,files,destination,binding,limits=None):
    limits=dict(LIMITS if limits is None else limits)
    root=Path(root).resolve();destination=Path(destination)
    inventory={}; groups=[];group=[];size=0
    for path in sorted(map(Path,files),key=lambda p:p.relative_to(root).as_posix()):
        if not path.resolve().is_relative_to(root):raise ValueError('Result file leaves scratch.')
        name=path.relative_to(root).as_posix();safe_name(name)
        if name==META or name in inventory:raise ValueError('Duplicate/reserved result member.')
        length=path.stat().st_size
        if length>limits['raw_group_bytes']:raise ValueError('A result member exceeds the registered raw group size.')
        if group and size+length>limits['raw_group_bytes']:groups.append(group);group=[];size=0
        group.append(name);size+=length
        inventory[name]={'bytes':length,'sha256':digest(path)}
    if group:groups.append(group)
    if not groups or len(groups)>limits['maximum_parts']:raise ValueError('Result part count exceeds registered cap.')
    names=[f'result-part-{i:03d}.zip' for i in range(1,len(groups)+1)]
    common={'schema':SCHEMA,'binding':binding,'limits':limits,'inventory':inventory,
            'groups':[{'name':name,'members':members} for name,members in zip(names,groups)]}
    metadata=encoded(common);closed=0;parts=[]
    if len(metadata)>MAX_METADATA_BYTES:raise ValueError('Delivery inventory exceeds registered metadata cap.')
    for name,members in zip(names,groups):
        temporary=destination/(name+'.partial')
        cap=min(limits['part_zip_bytes'],limits['total_zip_bytes']-closed)
        if cap<=0:raise ValueError('Aggregate returned ZIP cap exhausted.')
        with temporary.open('xb') as raw:
            with ZipFile(BoundedWriter(raw,cap),'w',ZIP_DEFLATED) as archive:
                archive.writestr(META,metadata)
                for member in members:archive.write(root/member,member)
        length=temporary.stat().st_size
        if length>cap:raise ValueError('Physical part cap exceeded.')
        final=destination/name
        if final.exists():raise ValueError('Preserve existing result part.')
        temporary.rename(final);closed+=length
        parts.append({'name':name,'bytes':length,'sha256':digest(final)})
    descriptor={'delivery':common,'delivery_sha256':sha256(metadata).hexdigest(),
                'parts':parts,'total_zip_bytes':closed}
    target=destination/'result_parts.json'
    if target.exists():raise ValueError('Preserve existing result descriptor.')
    temporary=destination/'result_parts.json.partial'
    descriptor_bytes=encoded(descriptor)
    if len(descriptor_bytes)>4*MIB:raise ValueError('Delivery descriptor exceeds registered cap.')
    with temporary.open('xb') as stream:stream.write(descriptor_bytes)
    temporary.rename(target)
    return descriptor

def validate_descriptor(value,expected_binding,limits=None):
    limits=LIMITS if limits is None else limits
    common=value['delivery'];metadata=encoded(common)
    if len(metadata)>MAX_METADATA_BYTES:raise ValueError('Delivery inventory exceeds registered metadata cap.')
    if (common['schema']!=SCHEMA or common['binding']!=expected_binding or common['limits']!=limits
            or sha256(metadata).hexdigest()!=value['delivery_sha256']):
        raise ValueError('Wrong result delivery/source/job binding.')
    groups=common['groups'];parts=value['parts'];inventory=common['inventory']
    if not 1<=len(parts)<=limits['maximum_parts'] or len(parts)!=len(groups):raise ValueError('Missing/extra result parts.')
    names=[row['name'] for row in parts]
    if names!=[f'result-part-{i:03d}.zip' for i in range(1,len(parts)+1)] or names!=[row['name'] for row in groups]:
        raise ValueError('Duplicate, unordered or unsafe part names.')
    members=[name for row in groups for name in row['members']]
    if len(members)!=len(set(members)) or set(members)!=set(inventory):raise ValueError('Overlapping/incomplete aggregate inventory.')
    for name,item in inventory.items():
        safe_name(name)
        if name==META or not 0<=item['bytes']<=limits['raw_group_bytes']:raise ValueError('Invalid result member size/name.')
    if sum(item['bytes'] for name,item in inventory.items() if name!='remote_result.json')>256*MIB:
        raise ValueError('Aggregate expanded raw result cap exceeded.')
    if inventory.get('remote_result.json',{}).get('bytes',0)>4*MIB:raise ValueError('Worker envelope exceeds its metadata cap.')
    for group in groups:
        if not group['members'] or sum(inventory[n]['bytes'] for n in group['members'])>limits['raw_group_bytes']:
            raise ValueError('Oversized/empty logical part.')
    for row in parts:
        if not PART.fullmatch(row['name']) or not 0<row['bytes']<=limits['part_zip_bytes']:raise ValueError('Invalid physical part bound.')
    total=sum(row['bytes'] for row in parts)
    if total!=value['total_zip_bytes'] or total>limits['total_zip_bytes']:raise ValueError('Aggregate ZIP bound mismatch.')
    return metadata

def extract(value,part_directory,destination,expected_binding,limits=None):
    """Verify the complete set first, then stream verified members to a new tree."""
    metadata=validate_descriptor(value,expected_binding,limits)
    common=value['delivery'];parts=Path(part_directory);destination=Path(destination)
    expected={row['name'] for row in value['parts']}
    present={p.name for p in parts.glob('*.zip')}
    if present!=expected:raise ValueError('Missing or extra physical result parts.')
    for row,group in zip(value['parts'],common['groups']):
        path=parts/row['name']
        if path.stat().st_size!=row['bytes'] or digest(path)!=row['sha256']:raise ValueError('Result part SHA/size differs.')
        with ZipFile(path) as archive:
            names=archive.namelist()
            if len(names)!=len(set(names)) or set(names)!=set(group['members'])|{META}:raise ValueError('Duplicate/extra ZIP members.')
            if archive.getinfo(META).file_size!=len(metadata) or archive.read(META)!=metadata:raise ValueError('Part inventory binding differs.')
            for name in group['members']:
                if archive.getinfo(name).file_size!=common['inventory'][name]['bytes']:raise ValueError('ZIP member size differs.')
    destination.mkdir(parents=True,exist_ok=False)
    for row,group in zip(value['parts'],common['groups']):
        with ZipFile(parts/row['name']) as archive:
            for name in group['members']:
                target=destination/name;target.parent.mkdir(parents=True,exist_ok=True);value_hash=sha256();written=0
                with archive.open(name) as source,target.open('xb') as sink:
                    for block in iter(lambda:source.read(MIB),b''):
                        written+=len(block)
                        if written>common['inventory'][name]['bytes']:raise ValueError('Expanded member exceeds its bound.')
                        value_hash.update(block);sink.write(block)
                if written!=common['inventory'][name]['bytes'] or value_hash.hexdigest()!=common['inventory'][name]['sha256']:
                    raise ValueError('Expanded result member SHA/size differs.')
    return common['inventory']

def download_part(target,remote_command,destination,expected_bytes,expected_sha256,timeout=120):
    """Stream bounded SSH output; keep partial files on failure, never buffer a ZIP."""
    if not 0<expected_bytes<=LIMITS['part_zip_bytes']:raise ValueError('Unreviewed download size.')
    identity=Path.home()/'.ssh/id_ed25519'
    args=['ssh','-T','-a','-i',str(identity),'-o','IdentitiesOnly=yes','-o','BatchMode=yes',
          '-o','StrictHostKeyChecking=yes','-o','ConnectTimeout=10',f"{target['user']}@{target['host']}",remote_command]
    destination=Path(destination);events=queue.Queue(maxsize=2);began=time.monotonic()
    error_path=destination.with_suffix(destination.suffix+'.stderr')
    with error_path.open('xb') as error,destination.open('xb') as output:
        process=subprocess.Popen(args,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=error)
        def read_chunks():
            try:
                for block in iter(lambda:process.stdout.read(128*1024),b''):events.put(block)
                events.put(None)
            except BaseException as exc:events.put(exc)
        reader=threading.Thread(target=read_chunks,daemon=True);reader.start();written=0;value_hash=sha256()
        try:
            while True:
                remaining=timeout-(time.monotonic()-began)
                if remaining<=0:raise TimeoutError('Bounded result transfer timed out.')
                try:block=events.get(timeout=min(1,remaining))
                except queue.Empty:continue
                if isinstance(block,BaseException):raise block
                if block is None:break
                if written+len(block)>expected_bytes:raise ValueError('Transfer would exceed declared physical size.')
                output.write(block);value_hash.update(block);written+=len(block)
            process.wait(timeout=max(.1,timeout-(time.monotonic()-began)))
            if process.returncode:raise RuntimeError('Result SSH transfer failed; stderr preserved locally.')
            if written!=expected_bytes or value_hash.hexdigest()!=expected_sha256:raise ValueError('Transferred part SHA/size differs.')
        finally:
            if process.poll() is None:process.kill()
            process.wait();process.stdout.close();reader.join(timeout=1)
    return destination
