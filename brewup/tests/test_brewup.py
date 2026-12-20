import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'workflow/brewup.alfredui/scripts/brewup.py'
spec = importlib.util.spec_from_file_location('brewup', SCRIPT)
brewup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(brewup)


class WorkerTests(unittest.TestCase):
    def run_job(self, failure=''):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        fake = root / 'brew'
        fake.write_text('#!/bin/sh\necho "$1"\n' + f'[ "$1" != "{failure}" ]\n')
        fake.chmod(0o755)
        lock = brewup.acquire(root)
        brewup.worker(root, os.dup(lock.fileno()), str(fake))
        lock.close()
        return root, json.loads((root / 'state.json').read_text())

    def test_success_and_command_order(self):
        root, state = self.run_job()
        self.assertEqual(state['step'], 3)
        self.assertFalse(state['running'])
        self.assertFalse(state['error'])
        text = (root / 'output.log').read_text()
        self.assertLess(text.index('$ brew update'), text.index('$ brew upgrade'))
        self.assertLess(text.index('$ brew upgrade'), text.index('$ brew cleanup'))
        self.assertEqual(brewup.poll(root)['update']['ids']['progress']['progress'], 1)

    def test_failure_stops_chain_and_preserves_output(self):
        root, state = self.run_job('upgrade')
        self.assertTrue(state['error'])
        self.assertIn('exit 1', state['title'])
        self.assertNotIn('$ brew cleanup', (root / 'output.log').read_text())

    def test_duplicate_lock_and_abandoned_run(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            lock = brewup.acquire(root)
            self.assertIsNone(brewup.acquire(root))
            brewup.save(root, {'running': True, 'step': 1})
            self.assertFalse(brewup.poll(root)['update']['ids']['run']['enabled'])
            lock.close()
            self.assertIn('stopped unexpectedly', brewup.poll(root)['update']['ids']['status']['text'])


if __name__ == '__main__':
    unittest.main()
