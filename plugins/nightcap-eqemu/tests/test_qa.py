import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


class Snapshot(unittest.TestCase):
    def test_status_only_and_drift(self):
        from qa_snapshot import lookup_status
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            file = root/'artifacts/nightcap-qa/summary.json'
            file.parent.mkdir(parents=True)
            self.assertFalse(lookup_status(root, 'DS-01')['available'])
            source = root/'tools/demo.py'
            source.parent.mkdir()
            source.write_bytes(b'test')
            item = dict(automation='pass', review='unverified', player='open', integrity='matched',
                        note='private note', paths=['tools/demo.py'])
            data = dict(schema=1, checkout='.', captured='2026-12-21T00:00:00+00:00',
                        files={'tools/demo.py':hashlib.sha256(b'test').hexdigest()}, items={'DS-01':item})
            file.write_text(json.dumps(data))
            result = lookup_status(root, 'DS-01')
            self.assertTrue(result['available'])
            self.assertNotIn('private', str(result))
            self.assertNotIn('tools/demo.py', str(result))
            self.assertFalse(result['runtime_verified'])
            self.assertFalse(lookup_status(root, '../foo')['available'])
            self.assertEqual(lookup_status(root, 'DS-99')['status'], 'unknown')
            source.write_bytes(b'drift')
            self.assertEqual(lookup_status(root, 'DS-01')['status'], 'stale')
            data['checkout'] = '..'
            file.write_text(json.dumps(data))
            self.assertFalse(lookup_status(root, 'DS-01')['available'])
            file.write_text('bad')
            self.assertFalse(lookup_status(root, 'DS-01')['available'])
