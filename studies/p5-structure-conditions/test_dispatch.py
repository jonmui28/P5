"""Fabricated tests of one-job dispatch guards; no SSH or archive science."""
import contextlib
from io import BytesIO, StringIO
import json
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import dispatch


class DispatchGuards(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.patches = [patch.object(dispatch, 'HERE', self.root),
                        patch.object(dispatch, 'STATE', self.root / 'build_state.json'),
                        patch.object(dispatch, 'FROZEN', self.root / 'frozen')]
        for item in self.patches:
            item.start()

    def tearDown(self):
        for item in reversed(self.patches):
            item.stop()
        self.temp.cleanup()

    def state(self, **kw):
        value = {'status': 'prepared', 'submitted_jobs': 0, 'job_id': None,
                 'remote_directory': 'research-factory-workers/datasets/fixture'}
        value.update(kw)
        dispatch.write(dispatch.STATE, value)
        return value

    def test_no_second_submit_for_submitted_or_uncertain_state(self):
        for status in ['submitted', 'submission_uncertain', 'submitting', 'complete', 'failed']:
            self.state(status=status, submitted_jobs=1)
            with patch.object(dispatch, 'network') as network:
                with self.assertRaises(ValueError):
                    dispatch.submit()
                network.assert_not_called()

    def test_network_failure_after_submission_attempt_cannot_retry(self):
        dispatch.FROZEN.mkdir()
        (dispatch.FROZEN / 'freeze.json').write_text('{}')
        (dispatch.FROZEN / 'remote_inputs.json').write_text('{}')
        (self.root / 'input.zip').write_bytes(b'fabricated payload')
        self.state(freeze_sha256=dispatch.digest(dispatch.FROZEN / 'freeze.json'),
                   input_zip_sha256=dispatch.digest(self.root / 'input.zip'))
        fake_quota = types.ModuleType('storage_profile')
        fake_quota.require_headroom = lambda *args, **kw: {'headroom_passes': True}
        target = {'python': 'worker/python', 'account': 'test', 'partition': 'test', 'qos': 'test'}
        calls = []

        def fail(*args):
            calls.append(args)
            raise RuntimeError('fabricated connection loss')

        with patch.dict(sys.modules, {'storage_profile': fake_quota}), patch.object(dispatch, 'network', return_value=(fail, target)):
            with self.assertRaises(RuntimeError):
                dispatch.submit()
            after = json.loads(dispatch.STATE.read_text())
            self.assertEqual(after['status'], 'submission_uncertain')
            self.assertEqual(after['submitted_jobs'], 1)
            with self.assertRaises(ValueError):
                dispatch.submit()
        self.assertEqual(len(calls), 1)

    def test_quota_failure_does_not_reserve_a_submission(self):
        dispatch.FROZEN.mkdir()
        (dispatch.FROZEN / 'freeze.json').write_text('{}')
        (dispatch.FROZEN / 'remote_inputs.json').write_text('{}')
        (self.root / 'input.zip').write_bytes(b'fabricated payload')
        self.state(freeze_sha256=dispatch.digest(dispatch.FROZEN / 'freeze.json'),
                   input_zip_sha256=dispatch.digest(self.root / 'input.zip'))
        fake_quota = types.ModuleType('storage_profile')

        def no_quota(*args, **kw):
            raise RuntimeError('fabricated quota failure')

        fake_quota.require_headroom = no_quota
        with patch.dict(sys.modules, {'storage_profile': fake_quota}), patch.object(dispatch, 'network', return_value=(None, {})):
            with self.assertRaises(RuntimeError):
                dispatch.submit()
        self.assertEqual(json.loads(dispatch.STATE.read_text())['submitted_jobs'], 0)

    def test_remote_input_mismatch_does_not_reserve_a_job(self):
        dispatch.FROZEN.mkdir()
        (dispatch.FROZEN / 'freeze.json').write_text('{}')
        dispatch.write(dispatch.FROZEN / 'remote_inputs.json', {'data/fixture.npz': {'remote_path': '/home/fixture/input.npz', 'sha256': 'expected'}})
        (self.root / 'input.zip').write_bytes(b'fabricated payload')
        self.state(freeze_sha256=dispatch.digest(dispatch.FROZEN / 'freeze.json'),
                   input_zip_sha256=dispatch.digest(self.root / 'input.zip'))
        fake_quota = types.ModuleType('storage_profile')
        fake_quota.require_headroom = lambda *args, **kw: {'headroom_passes': True}
        commands = []
        def ssh(target, command, *args):
            commands.append(command)
            return b'different  /home/fixture/input.npz\n'
        with patch.dict(sys.modules, {'storage_profile': fake_quota}), patch.object(dispatch, 'network', return_value=(ssh, {})):
            with self.assertRaises(ValueError):
                dispatch.submit()
        self.assertEqual(json.loads(dispatch.STATE.read_text())['submitted_jobs'], 0)
        self.assertEqual(len(commands), 1)
        self.assertTrue(commands[0].startswith('sha256sum '))

    def test_collect_rejects_wrong_job_before_extracting(self):
        self.state(status='submitted', submitted_jobs=1, job_id='123', freeze_sha256='abc')
        buffer = BytesIO()
        with ZipFile(buffer, 'w') as archive:
            archive.writestr('remote_result.json', json.dumps({'freeze_sha256': 'abc', 'slurm_job_id': '999'}))
        with patch.object(dispatch, 'network', return_value=(lambda *args: buffer.getvalue(), {})):
            with self.assertRaises(ValueError):
                dispatch.collect()
        self.assertFalse((self.root / 'result').exists())

    def test_prepare_preserves_existing_frozen_state(self):
        self.state(status='complete', submitted_jobs=1)
        original = dispatch.STATE.read_bytes()
        with self.assertRaises(ValueError):
            dispatch.prepare()
        self.assertEqual(dispatch.STATE.read_bytes(), original)

    def finalize_fixture(self):
        dispatch.FROZEN.mkdir()
        output = self.root / 'result/output'
        output.mkdir(parents=True)
        config = {'implementation_sha256': {'controller.py': 'fixture'}, 'inputs_sha256': {'data/fixture': 'fixture'}, 'expected_episodes': 5}
        dispatch.write(dispatch.FROZEN / 'config.json', config)
        dispatch.write(dispatch.FROZEN / 'remote_inputs.json', {'data/fixture': {'sha256': 'fixture'}})
        dispatch.write(output / 'diagnostics.json', {'all_structural_checks_pass': True})
        (output / 'fixture.bin').write_bytes(b'opaque fabricated artifact')
        artifacts = {p.name: {'sha256': dispatch.digest(p), 'bytes': p.stat().st_size} for p in output.iterdir()}
        manifest = {'implementation_sha256': config['implementation_sha256'],
                    'config_sha256': dispatch.digest(dispatch.FROZEN / 'config.json'),
                    'input_sha256': {'data/fixture': 'fixture'},
                    'seeds': [1], 'conditions': {'clean': {}}, 'archive_measured_targets_used': False,
                    'new_physical_measurements': 0, 'completed_episodes': 5, 'artifacts': artifacts}
        dispatch.write(output / 'artifact_manifest.json', manifest)
        dispatch.write(output / 'execution_environment.json', {'artifact_manifest_sha256': dispatch.digest(output / 'artifact_manifest.json'),
                       'elapsed_seconds': 12., 'peak_rss_native': 100000})
        self.state(status='collected', worker_status='complete', submitted_jobs=1, job_id='123',
                   freeze_sha256='fixture', result_zip_sha256='fixture')
        return output

    def test_finalize_requires_terminal_success_receipt(self):
        self.finalize_fixture()
        for status, exitcode in [('RUNNING', '0:0'), ('FAILED', '1:0'), ('COMPLETED', '1:0')]:
            def ssh(target, command):
                return (f'123|{status}|{exitcode}|15||2G|1|45|\n' if command.startswith('sacct') else '').encode()
            with patch.object(dispatch, 'network', return_value=(ssh, {'user': 'fixture'})):
                with self.assertRaises(ValueError):
                    dispatch.finalize()
            self.assertEqual(json.loads(dispatch.STATE.read_text())['status'], 'collected')
        def success(target, command):
            return b'123|COMPLETED|0:0|15||2G|1|45|\n' if command.startswith('sacct') else b'999\n'
        with patch.object(dispatch, 'network', return_value=(success, {'user': 'fixture'})), contextlib.redirect_stdout(StringIO()):
            dispatch.finalize()
        self.assertEqual(json.loads(dispatch.STATE.read_text())['status'], 'complete')

    def test_finalize_rejects_tampered_artifact(self):
        output = self.finalize_fixture()
        (output / 'fixture.bin').write_bytes(b'altered artifact')
        def ssh(target, command):
            return b'123|COMPLETED|0:0|15||2048M|1|45|\n' if command.startswith('sacct') else b''
        with patch.object(dispatch, 'network', return_value=(ssh, {'user': 'fixture'})):
            with self.assertRaises(ValueError):
                dispatch.finalize()
        self.assertEqual(json.loads(dispatch.STATE.read_text())['status'], 'collected')


if __name__ == '__main__':
    unittest.main()

