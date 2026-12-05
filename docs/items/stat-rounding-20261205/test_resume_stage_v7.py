"""Offline transport guard regression tests; no remote actions."""
import hashlib
import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch

spec=importlib.util.spec_from_file_location('resume',Path(__file__).with_name('resume_stage_v7.py'))
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)


class TransportTests(unittest.TestCase):
    def test_exact_prefix_and_completed_file(self):
        data=b'approved source bytes'
        for n in [0, 5, len(data)]:
            self.assertEqual(m.verify_prefix(data,dict(size=n,sha256=m.digest(data[:n]))),n)

    def test_prefix_drift_oversize_and_negative_refused(self):
        for row in [dict(size=2,sha256=m.digest(b'xx')),dict(size=4,sha256=m.digest(b'abcx')),dict(size=-1,sha256=m.digest(b'ab'))]:
            with self.assertRaises(AssertionError):m.verify_prefix(b'abc',row)

    def test_generated_receiver_rechecks_offset_and_prefix_under_lock(self):
        code=m.append_code('rollback.sql.gz',5,m.digest(b'first'),b'next')
        compile(code,'receiver','exec')
        self.assertIn('fcntl.LOCK_EX|fcntl.LOCK_NB',code)
        self.assertIn('os.fstat(f.fileno()).st_size==5',code)
        self.assertLess(code.index('os.fstat'),code.index('f.write(data)'))
        self.assertIn('os.O_CREAT|os.O_EXCL',code)
        self.assertIn('os.O_NOFOLLOW',code)
        # A replay uses the old offset and therefore refuses rather than appending twice.
        self.assertIn('assert f.tell()==5',code)

    def test_prepare_and_runtime_mutation_are_not_started(self):
        for code in [m.guard(),m.append_code('zone',0,m.digest(b''),b'x')]:
            self.assertIn("=='not-found'",code)
            self.assertIn("'prepare-request.json'",code)
            self.assertNotIn('systemd-run',code)
            self.assertNotIn("'prepare']",code)
            self.assertNotIn('/opt/nightcap/bin',code)

    def test_name_traversal_refused(self):
        with self.assertRaises(AssertionError):m.append_code('../zone',0,m.digest(b''),b'x')

    def test_zone_excluded_before_transport(self):
        source=Path(m.__file__).read_text()
        self.assertIn("if name=='zone': continue",source)
        self.assertEqual(source.count('before_inventory=inventory()'),1)
        self.assertEqual(source.count('final_inventory=inventory()'),1)


if __name__=='__main__':unittest.main()
