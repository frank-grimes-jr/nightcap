"""Run on Linux in a networkless disposable container; never touches real fixtures."""
import copy
import io
import json
import os
from pathlib import Path
import tarfile
import tempfile
import unittest
from unittest.mock import patch

import archive_fixture as helper

class ArchiveTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.base=Path(self.tmp.name)
        self.roots={v:self.base/('db'+v) for v in ('1','4')}
        for root in self.roots.values():
            root.mkdir();(root/'peq').mkdir();(root/'peq/items.ibd').write_bytes(b'fixture-public-bytes\0'*2048)
            (root/'ibdata1').write_bytes(b'\0'*8192)
            item=root/'peq/items.ibd';item.chmod(0o640)
            os.setxattr(item,'user.nightcap-test',b'exact-metadata')
            os.utime(item,ns=(1700000000000000000,1700000000123456789))
        self.archive=self.base/'retained'
        self.patches=[patch.object(helper,'ROOTS',self.roots),patch.object(helper,'ARCHIVE',self.archive),
            patch.object(helper,'guard',lambda:None),patch.object(helper,'provenance',lambda v,r:{'public':'fixture'}),
            patch.object(helper,'references',lambda:{'current-helper':'fixture-pin'})]
        for p in self.patches:p.start()
    def tearDown(self):
        for p in reversed(self.patches):p.stop()
        self.tmp.cleanup()
    def test_complete_compress_retire_restore_roundtrip(self):
        value=helper.plan();pin=helper.digest(value)
        helper.compress(pin)
        self.assertEqual(helper.plan(),value)
        helper.retire(pin)
        self.assertTrue(all(not p.exists() for p in self.roots.values()))
        helper.restore(pin)
        self.assertEqual(helper.plan(),value)
        self.assertEqual(json.loads((self.archive/'restored.json').read_text())['status'],'PASS')
    def test_drift_after_plan_prevents_compression(self):
        pin=helper.digest(helper.plan());(self.roots['1']/'ibdata1').write_bytes(b'drift')
        with self.assertRaises(AssertionError):helper.compress(pin)
        self.assertFalse(self.archive.exists())
    def test_corrupt_archive_prevents_retirement(self):
        pin=helper.digest(helper.plan());helper.compress(pin)
        with (self.archive/'databases.tar.gz').open('ab') as f:f.write(b'changed')
        with self.assertRaises(AssertionError):helper.retire(pin)
        self.assertTrue(all(p.exists() for p in self.roots.values()))
    def test_new_file_prevents_retirement(self):
        pin=helper.digest(helper.plan());helper.compress(pin)
        (self.roots['1']/'extra').write_bytes(b'new')
        with self.assertRaises(AssertionError):helper.retire(pin)
        self.assertTrue((self.roots['1']/'peq/items.ibd').exists())
    def test_symlink_source_refused(self):
        (self.roots['1']/'link').symlink_to(self.roots['4']/'ibdata1')
        with self.assertRaises(AssertionError):helper.plan()
    def test_restore_never_overwrites_existing_fixture(self):
        pin=helper.digest(helper.plan());helper.compress(pin)
        with self.assertRaises(AssertionError):helper.restore(pin)
    def test_unknown_archive_member_refused(self):
        value=helper.plan();bad=self.base/'bad.tar.gz'
        with tarfile.open(bad,'w:gz') as archive:
            member=tarfile.TarInfo('../outside');member.size=4;archive.addfile(member,io.BytesIO(b'test'))
        with tarfile.open(bad,'r:gz') as archive:
            with self.assertRaises(AssertionError):list(helper.archive_members(archive,value))

if __name__=='__main__':unittest.main()
