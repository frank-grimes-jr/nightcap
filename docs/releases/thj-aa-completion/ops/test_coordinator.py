"""Local release guard tests with no Docker, SSH or PEQ access."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import coordinator as c

class CoordinatorTests(unittest.TestCase):
    def test_wrong_preimage_preserves_live_file(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);live=root/'live';candidate=root/'new'
            live.write_bytes(b'current');candidate.write_bytes(b'after')
            with self.assertRaises(AssertionError):
                c.install(candidate,live,c.sha(candidate),c.sha(candidate))
            self.assertEqual(live.read_bytes(),b'current')

    def test_recall_destination_is_required(self):
        class Database:
            def sql(self,q):
                return '331\t1000\t5824\tOrigin\t\t322\n2220\t22200\t42604\tAncient Attunement\tbazaar\t83'
        with patch.object(c,'old',Database(),create=True), self.assertRaises(AssertionError):c.recall()

    def test_partial_or_open_release_cannot_report_verified(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(c,'S',Path(directory)):
            with self.assertRaises(FileNotFoundError):c.verify()

if __name__=='__main__':unittest.main()
