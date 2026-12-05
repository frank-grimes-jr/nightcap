import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import prepare_public_wiki as subject


class PublicBaseTests(unittest.TestCase):
    def test_exact_retained_public_aa_base(self):
        rows,manifest=subject.audit()
        self.assertEqual(len(rows),114);self.assertEqual(len(manifest),631)

    def test_only_new_label_removed(self):
        tail='<h2 id="aa">AA guide</h2><p>'+subject.LABEL+'Inherited text.</p>'
        article={'body':'<h2 id="rounded-existing-gear">Stats</h2><p>'+subject.LABEL+'Positive stats.</p>'+tail,
                 'sources':['private QA remains open'],'other':'untouched'}
        before=copy.deepcopy(article);after=subject.public_article(article)
        self.assertEqual(article,before)
        self.assertTrue(after['body'].endswith(tail))
        self.assertEqual(after['sources'],article['sources'])
        self.assertEqual(after['body'].count(subject.LABEL),1)

    def test_changed_new_section_or_label_rejected(self):
        for body in ('<p>'+subject.LABEL+'</p>','<h2 id="rounded-existing-gear">Stats</h2><p>No label</p>'):
            with self.assertRaises(AssertionError):subject.public_article({'body':body})

    def test_missing_receipt_prevents_any_stage_write(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);destination=root/'candidate'
            with patch.object(subject,'HERE',root):
                with self.assertRaises(FileNotFoundError):subject.prepare(destination)
            self.assertFalse(destination.exists())

    def test_failed_receipt_rejected(self):
        good=dict(result='PASS',workers=12,gateway_open=True,errors={'native':0,'quest':0,'database':0},
                  aa_catalog_preservation={'status':'PASS'},source=subject.DELTA_SOURCE)
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp)/'receipt.json';p.write_text(json.dumps(good));subject.receipt_gate(p)
            for key,value in [('result','FAILED'),('workers',11),('gateway_open',False),('source','bad'),
                              ('aa_catalog_preservation',{'status':'FAILED'})]:
                p.write_text(json.dumps(dict(good,**{key:value})))
                with self.subTest(key=key),self.assertRaises(AssertionError):subject.receipt_gate(p)


if __name__=='__main__':unittest.main()
