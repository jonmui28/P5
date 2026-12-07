"""Fabricated storage, source and whole-worker-group guard witnesses."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import tempfile
import types
import unittest
from unittest.mock import patch,Mock
import remote_entry as entry

class Bounds(unittest.TestCase):
    def test_write_rejected_before_exceeding_cap(self):
        raw=BytesIO();writer=entry.BoundedWriter(raw,5);writer.write(b'1234')
        with self.assertRaises(ValueError):writer.write(b'xx')
        self.assertEqual(raw.getvalue(),b'1234')
    def test_seek_rewrite_and_final_directory_bound(self):
        raw=BytesIO();writer=entry.BoundedWriter(raw,5);writer.write(b'12345');writer.seek(0);writer.write(b'ab')
        self.assertEqual(raw.getvalue(),b'ab345')
        with self.assertRaises(ValueError):writer.seek(6)

class Scratch(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
        self.source=self.root/'source';self.source.mkdir();self.scratch=self.root/'scratch';self.scratch.mkdir()
        (self.source/'worker.py').write_text('fabricated code')
        self.freeze={'remote_inputs':{},'inputs_sha256':{'worker.py':sha256((self.source/'worker.py').read_bytes()).hexdigest()}}
        self.save()
        self.space=patch.object(entry.shutil,'disk_usage',return_value=types.SimpleNamespace(free=8*1024**3));self.space.start()
    def tearDown(self):self.space.stop();self.temp.cleanup()
    def save(self):(self.source/'freeze.json').write_text(json.dumps(self.freeze))
    def test_private_exact_source_copy(self):
        context={};work,_=entry.private_stage(self.source,context,self.scratch)
        self.assertTrue(work.is_relative_to(self.scratch));self.assertEqual(context['private_compute_scratch'],str(work))
        self.assertEqual((work/'worker.py').read_bytes(),(self.source/'worker.py').read_bytes())
    def test_tamper_fails_before_scratch_creation(self):
        (self.source/'worker.py').write_text('changed')
        with self.assertRaises(ValueError):entry.private_stage(self.source,{},self.scratch)
        self.assertEqual(list(self.scratch.iterdir()),[])
    def test_external_numeric_inputs_rejected(self):
        self.freeze['remote_inputs']={'input.npz':{}};self.save()
        with self.assertRaises(ValueError):entry.private_stage(self.source,{},self.scratch)
    def test_insufficient_scratch_rejected(self):
        with patch.object(entry.shutil,'disk_usage',return_value=types.SimpleNamespace(free=1024)):
            with self.assertRaises(ValueError):entry.private_stage(self.source,{},self.scratch)
    def test_path_escape_rejected(self):
        (self.root/'escape.py').write_text('escape')
        self.freeze['inputs_sha256']={'../escape.py':sha256((self.root/'escape.py').read_bytes()).hexdigest()};self.save()
        with self.assertRaises(ValueError):entry.private_stage(self.source,{},self.scratch)

class WholeGroup(unittest.TestCase):
    def test_timeout_signals_entire_group_and_waits(self):
        process=Mock(pid=456)
        with (patch.object(entry.os,'killpg',create=True) as kill,
              patch.object(entry.signal,'SIGKILL',9,create=True),
              patch.object(entry,'group_usage',return_value={'members':[],'rss_bytes':0})):
            entry.terminate_group(process)
        kill.assert_called_once_with(456,entry.signal.SIGTERM);process.wait.assert_called()
    def test_guard_starts_new_session_and_tracks_aggregate_rss(self):
        with tempfile.TemporaryDirectory() as temporary:
            root=Path(temporary);process=Mock(pid=123,returncode=0)
            process.poll.side_effect=[None,0,0]
            with (patch.object(entry.subprocess,'Popen',return_value=process) as popen,
                  patch.object(entry,'group_usage',side_effect=[{'rss_bytes':12345,'members':[123,124]},
                      {'rss_bytes':0,'members':[]},{'rss_bytes':0,'members':[]}]),
                  patch.object(entry.time,'sleep')):
                result=entry.run_guarded(['fabricated'],root,root/'out',root/'err',100)
            self.assertTrue(popen.call_args.kwargs['start_new_session'])
            self.assertEqual(result['peak_process_group_rss_bytes'],12345)
            self.assertEqual(result['maximum_live_processes'],2)
    def test_timeout_calls_group_termination(self):
        with tempfile.TemporaryDirectory() as temporary:
            root=Path(temporary);process=Mock(pid=123,returncode=-15)
            process.poll.side_effect=[None,0]
            with (patch.object(entry.subprocess,'Popen',return_value=process),
                  patch.object(entry,'group_usage',side_effect=[{'rss_bytes':1,'members':[123,124]},
                      {'rss_bytes':0,'members':[]},{'rss_bytes':0,'members':[]}]),
                  patch.object(entry,'terminate_group') as terminate):
                result=entry.run_guarded(['fabricated'],root,root/'out',root/'err',-1)
            terminate.assert_called_once_with(process);self.assertEqual(result['status'],'timeout')

if __name__=='__main__':unittest.main()
