import copy
import gzip
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import check_loot_snapshot as subject
import prepare_public_wiki


class SnapshotTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory();self.addCleanup(temp.cleanup);self.root=Path(temp.name)
        self.row=dict.fromkeys(subject.policy.FIELDS,1)
        self.row.update(id=1001,Name='Public fixture',itemclass=0,slots=4,augtype=0)
        self.preimages=self.root/'preimages.gz'
        raw=gzip.compress(json.dumps({'items':[self.row]}).encode());self.preimages.write_bytes(raw)
        self.manifest=self.root/'manifest.json';self.manifest.write_text(json.dumps({'index.html':'a'*64}))
        self.first=dict(ids=[1001],snapshot='a'*16,captured_at='2026-12-05T19:18:57+00:00',
                        wiki_manifest={'index.html':'a'*64})
        self.pin=hashlib.sha256(raw).hexdigest()

    def run_capture(self,rounded=False,first=None,current=None):
        row=subject.policy.apply(self.row) if rounded else self.row
        second=dict(items={'1001':{f:row[f] for f in subject.FIELDS}},current_selector=current or 'a'*16)
        with patch.object(subject,'PREIMAGES_SHA256',self.pin),patch.object(subject,'PUBLIC_MANIFEST',self.manifest),\
             patch.object(subject,'PUBLIC_MANIFEST_SHA256',hashlib.sha256(self.manifest.read_bytes()).hexdigest()),\
             patch.object(subject,'remote',side_effect=[copy.deepcopy(first or self.first),second]) as remote:
            result=subject.observe(self.preimages)
            for call in remote.call_args_list:compile(call.args[0],'remote-readonly','exec')
            return result

    def test_all_nineteen_fields_before_and_after(self):
        before=self.run_capture();after=self.run_capture(True)
        self.assertTrue(before['matches_before']);self.assertFalse(before['matches_after'])
        self.assertTrue(after['matches_after']);self.assertFalse(after['matches_before'])
        self.assertEqual(after['changed_fields_covered'],subject.FIELDS)
        self.assertEqual(len(after['fields']),19)
        self.assertTrue(after['static_wiki_matches_reviewed_base'])

    def test_changed_current_pointer_is_reported(self):
        result=self.run_capture(True,current='b'*16)
        self.assertTrue(result['matches_after']);self.assertFalse(result['snapshot_still_current'])

    def test_untrusted_ids_and_revision_rejected(self):
        for change in ({'ids':[1001,1001]},{'ids':['../private']},{'snapshot':'../../private'}):
            with self.subTest(change=change),self.assertRaises(AssertionError):
                self.run_capture(first=dict(self.first,**change))

    def test_after_receipt_failure_before_any_network(self):
        with patch.object(prepare_public_wiki,'receipt_gate',side_effect=AssertionError('not verified')),\
             patch.object(subject,'remote') as remote:
            with self.assertRaisesRegex(AssertionError,'not verified'):subject.observe(self.preimages,True)
            remote.assert_not_called()

    def test_preimage_drift_before_any_network(self):
        self.preimages.write_bytes(b'drift')
        with patch.object(subject,'remote') as remote:
            with self.assertRaisesRegex(AssertionError,'preimages'):subject.observe(self.preimages)
            remote.assert_not_called()

    def test_bounded_gzip_reader_rejects_expansion(self):
        namespace={'gzip':gzip,'json':json};exec(subject.READ_GZIP,namespace)
        path=self.root/'public.json.gz';path.write_bytes(gzip.compress(b'"'+b'a'*200+b'"'))
        with self.assertRaisesRegex(AssertionError,'Oversized'):namespace['read_gzip'](path,100)
        self.assertEqual(namespace['read_gzip'](path,300),'a'*200)


if __name__=='__main__':unittest.main()
