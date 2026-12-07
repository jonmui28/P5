"""Fabricated bytes only; exercise lossless delivery and fail-closed caps."""
from copy import deepcopy
from hashlib import sha256
import io
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile
import result_transport as delivery

class RegisteredBounds(unittest.TestCase):
    def test_e66_literal_bounds(self):
        self.assertEqual(delivery.MAX_METADATA_BYTES,3*1024**2)
        self.assertEqual(delivery.LIMITS,{'raw_group_bytes':64*1024**2,'part_zip_bytes':128*1024**2,
            'total_zip_bytes':384*1024**2,'maximum_parts':9})

class Transport(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
        self.source=self.root/'source';self.source.mkdir();self.parts=self.root/'parts';self.parts.mkdir()
        self.binding={'phase':'validation','slurm_job_id':'123','freeze_sha256':'fixed'}
        self.limits={'raw_group_bytes':16384,'part_zip_bytes':100000,'total_zip_bytes':300000,'maximum_parts':5}
        self.files=[]
        for index in range(3):
            path=self.source/f'output/packet{index}.bin';path.parent.mkdir(exist_ok=True)
            path.write_bytes(os.urandom(12000));self.files.append(path)
    def tearDown(self):self.temp.cleanup()
    def packed(self):return delivery.pack(self.source,self.files,self.parts,self.binding,self.limits)
    def extract(self,packet):return delivery.extract(packet,self.parts,self.root/'result',self.binding,self.limits)
    def rebind(self,packet):packet['delivery_sha256']=sha256(delivery.encoded(packet['delivery'])).hexdigest()
    def test_complete_streamed_roundtrip(self):
        packet=self.packed();self.assertEqual(len(packet['parts']),3)
        original_read=ZipFile.read
        def metadata_only(archive,name,*args,**kwargs):
            self.assertEqual(name,delivery.META)
            return original_read(archive,name,*args,**kwargs)
        with patch.object(ZipFile,'read',metadata_only):inventory=self.extract(packet)
        self.assertEqual(len(inventory),3)
        for path in self.files:self.assertEqual(path.read_bytes(),(self.root/'result'/path.relative_to(self.source)).read_bytes())
    def test_wrong_job_binding_rejected(self):
        packet=self.packed();packet['delivery']['binding']['slurm_job_id']='other';self.rebind(packet)
        with self.assertRaises(ValueError):self.extract(packet)
        self.assertFalse((self.root/'result').exists())
    def test_missing_or_extra_declared_part_rejected(self):
        packet=self.packed()
        for mutate in [lambda p:p['parts'].pop(),lambda p:p['parts'].append(p['parts'][0])]:
            changed=deepcopy(packet);mutate(changed)
            with self.assertRaises(ValueError):delivery.validate_descriptor(changed,self.binding,self.limits)
    def test_duplicate_part_and_overlap_rejected(self):
        packet=self.packed();packet['parts'][1]['name']=packet['parts'][0]['name']
        with self.assertRaises(ValueError):self.extract(packet)
        packet=self.packed_retry();packet['delivery']['groups'][1]['members'].append(packet['delivery']['groups'][0]['members'][0]);self.rebind(packet)
        with self.assertRaises(ValueError):self.extract(packet)
    def packed_retry(self):
        # Read the already saved immutable descriptor rather than repack/overwrite.
        return delivery.strict_loads((self.parts/'result_parts.json').read_bytes())
    def test_path_traversal_rejected(self):
        packet=self.packed();old=packet['delivery']['groups'][0]['members'][0]
        packet['delivery']['inventory']['../escape']=packet['delivery']['inventory'].pop(old)
        packet['delivery']['groups'][0]['members'][0]='../escape';self.rebind(packet)
        with self.assertRaises(ValueError):self.extract(packet)
    def test_missing_and_extra_physical_parts_rejected(self):
        packet=self.packed();part=self.parts/packet['parts'][0]['name'];saved=part.read_bytes();part.unlink()
        with self.assertRaises(ValueError):self.extract(packet)
        part.write_bytes(saved);(self.parts/'unexpected.zip').write_bytes(b'extra')
        with self.assertRaises(ValueError):self.extract(packet)
    def test_part_tamper_rejected_before_output_tree(self):
        packet=self.packed();part=self.parts/packet['parts'][0]['name']
        with part.open('r+b') as stream:stream.seek(30);stream.write(b'changed')
        with self.assertRaises(ValueError):self.extract(packet)
        self.assertFalse((self.root/'result').exists())
    def test_extra_zip_member_rejected_even_with_updated_container_hash(self):
        packet=self.packed();row=packet['parts'][0];part=self.parts/row['name']
        with ZipFile(part,'a') as archive:archive.writestr('extra',b'not inventoried')
        row.update(bytes=part.stat().st_size,sha256=delivery.digest(part));packet['total_zip_bytes']=sum(r['bytes'] for r in packet['parts'])
        with self.assertRaises(ValueError):self.extract(packet)
    def test_per_part_cap_enforced_before_write(self):
        limits=self.limits|{'part_zip_bytes':4000}
        with self.assertRaises(ValueError):delivery.pack(self.source,self.files,self.parts,self.binding,limits)
        self.assertTrue(all(p.stat().st_size<=4000 for p in self.parts.glob('*.partial')))
        self.assertFalse((self.parts/'result_parts.json').exists())
    def test_aggregate_cap_enforced_before_write(self):
        limits=self.limits|{'total_zip_bytes':20000}
        with self.assertRaises(ValueError):delivery.pack(self.source,self.files,self.parts,self.binding,limits)
        self.assertLessEqual(sum(p.stat().st_size for p in self.parts.iterdir()),20000)
        self.assertFalse((self.parts/'result_parts.json').exists())
    def test_oversized_member_and_too_many_groups_rejected(self):
        with self.assertRaises(ValueError):delivery.pack(self.source,self.files,self.parts,self.binding,self.limits|{'raw_group_bytes':100})
        with self.assertRaises(ValueError):delivery.pack(self.source,self.files,self.parts,self.binding,self.limits|{'maximum_parts':2})
        self.assertEqual(list(self.parts.iterdir()),[])
    def test_duplicate_json_inventory_keys_rejected(self):
        with self.assertRaises(ValueError):delivery.strict_loads('{"inventory":{},"inventory":{}}')
    def test_manifest_and_aggregate_bytes_tamper_rejected(self):
        packet=self.packed();packet['total_zip_bytes']+=1
        with self.assertRaises(ValueError):self.extract(packet)
        packet=self.packed_retry();packet['delivery']['inventory'][self.files[0].relative_to(self.source).as_posix()]['bytes']+=1
        with self.assertRaises(ValueError):self.extract(packet)

class Transfer(unittest.TestCase):
    def process(self,data):
        class Process:
            stdout=io.BytesIO(data);returncode=0
            def poll(self):return 0
            def wait(self,timeout=None):return 0
            def kill(self):pass
        return Process()
    def test_streaming_transfer_and_sha(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/'part';data=b'fabricated packet'
            with patch.object(delivery.subprocess,'Popen',return_value=self.process(data)):
                delivery.download_part({'host':'fixture','user':'fixture'},'readonly',path,len(data),sha256(data).hexdigest())
            self.assertEqual(path.read_bytes(),data)
    def test_transfer_cannot_write_past_declared_cap(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/'part';data=b'x'*130000
            with patch.object(delivery.subprocess,'Popen',return_value=self.process(data)):
                with self.assertRaises(ValueError):delivery.download_part({'host':'fixture','user':'fixture'},'readonly',path,129000,'wrong')
            self.assertLessEqual(path.stat().st_size,129000)
    def test_wrong_transfer_hash_retains_partial(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/'partial'
            with patch.object(delivery.subprocess,'Popen',return_value=self.process(b'bytes')):
                with self.assertRaises(ValueError):delivery.download_part({'host':'fixture','user':'fixture'},'readonly',path,5,'wrong')
            self.assertEqual(path.read_bytes(),b'bytes')

if __name__=='__main__':unittest.main()
