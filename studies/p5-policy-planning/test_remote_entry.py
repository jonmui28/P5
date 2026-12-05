"""Fabricated witnesses that scratch staging cannot expose or alter sources."""
from hashlib import sha256
import json
from io import BytesIO
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import remote_entry

class PrivateScratch(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
        self.source=self.root/'source';self.source.mkdir()
        self.scratch=self.root/'scratch';self.scratch.mkdir()
        (self.source/'worker.py').write_text('fabricated code')
        self.pins={'remote_inputs':{},'inputs_sha256':{'worker.py':sha256((self.source/'worker.py').read_bytes()).hexdigest()}}
        self.write()
    def tearDown(self):self.temp.cleanup()
    def write(self):(self.source/'freeze.json').write_text(json.dumps(self.pins))
    def test_private_source_verified_copy(self):
        work,pins=remote_entry.private_stage(self.source,self.scratch)
        self.assertEqual((work/'worker.py').read_bytes(),(self.source/'worker.py').read_bytes())
        self.assertTrue(work.is_relative_to(self.scratch))
        self.assertNotEqual(work,self.source)
    def test_tampered_source_rejected_before_stage(self):
        (self.source/'worker.py').write_text('tampered')
        with self.assertRaises(ValueError):remote_entry.private_stage(self.source,self.scratch)
        self.assertEqual(list(self.scratch.iterdir()),[])
    def test_no_external_numeric_input(self):
        self.pins['remote_inputs']={'data.npz':{}};self.write()
        with self.assertRaises(ValueError):remote_entry.private_stage(self.source,self.scratch)
    def test_quota_checked_before_staging(self):
        with patch.object(remote_entry.shutil,'disk_usage') as usage:
            usage.return_value.free=1024
            with self.assertRaises(ValueError):remote_entry.private_stage(self.source,self.scratch)
        self.assertEqual(list(self.scratch.iterdir()),[])
    def test_path_escape_rejected(self):
        (self.root/'escape.py').write_text('escape')
        self.pins['inputs_sha256']={'../escape.py':sha256((self.root/'escape.py').read_bytes()).hexdigest()};self.write()
        with self.assertRaises(ValueError):remote_entry.private_stage(self.source,self.scratch)

class ArchiveBound(unittest.TestCase):
    def test_overflow_rejected_before_bytes_written(self):
        raw=BytesIO();writer=remote_entry.BoundedWriter(raw,5)
        writer.write(b'1234')
        with self.assertRaises(ValueError):writer.write(b'xx')
        self.assertEqual(raw.getvalue(),b'1234')
    def test_seek_rewrite_respects_physical_bound(self):
        raw=BytesIO();writer=remote_entry.BoundedWriter(raw,5)
        writer.write(b'12345');writer.seek(0);writer.write(b'xy')
        self.assertEqual(raw.getvalue(),b'xy345')
        with self.assertRaises(ValueError):writer.seek(6)
    def test_wrapper_failure_preserves_small_receipt(self):
        with tempfile.TemporaryDirectory() as temporary:
            source=Path(temporary)/'stage';source.mkdir();(source/'freeze.json').write_text('{}')
            with (patch.object(remote_entry,'__file__',str(source/'remote_entry.py')),
                  patch.object(remote_entry,'execute',side_effect=OSError('fabricated ZIP I/O error'))):
                self.assertEqual(remote_entry.main(),1)
            receipt=json.loads((source.parent/'terminal_failure.json').read_text())
            self.assertEqual(receipt['status'],'terminal_wrapper_failure')
            self.assertFalse(receipt['worker_was_launched'])
            self.assertTrue(receipt['no_retry_authorized'])

if __name__=='__main__':unittest.main()
