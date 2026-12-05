import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import prepare_public_wiki as subject


class PublicBaseTests(unittest.TestCase):
    def test_shortens_only_new_rounding_sentence(self):
        tail='<h2 id="prior">Prior guide</h2><p>'+subject.LONG_SENTENCE+'</p>'
        original={'body':'<h2 id="rounded-existing-gear">Stats</h2><p>'+subject.LABEL+subject.LONG_SENTENCE+'</p>'+tail}
        result=subject.public_article(original)
        self.assertTrue(result['body'].endswith(tail))
        self.assertIn(subject.SHORT_SENTENCES,result['body'])
        self.assertTrue(all(len(sentence.split())<=25 for sentence in subject.SHORT_SENTENCES.split('. ')))

    def test_all_24_numeric_fields_and_protected_data(self):
        row=dict.fromkeys(subject.wiki_update.policy.FIELDS,1)
        row.update(id=1,name='Reward',effect=123,recipe={'ingredient':456},slots=4,itemclass=0,augtype=0)
        row['astr']=126;row['hp']=-2;row['mana']=0
        approved={1:subject.wiki_update.policy.apply(row)}
        before={'items':[row],'updated':'old','sources':['base'],'drops':{'chance':7}}
        after=subject.wiki_update.refresh_catalog(before,approved,True)
        subject.verify_numeric_projection(before,after,approved,True)
        for field,value in [('effect',124),('name','Other'),('recipe',{'ingredient':999})]:
            changed=copy.deepcopy(after);changed['items'][0][field]=value
            with self.subTest(field=field),self.assertRaises(AssertionError):
                subject.verify_numeric_projection(before,changed,approved,True)
        changed=copy.deepcopy(after);changed['items'].append(copy.deepcopy(changed['items'][0]))
        with self.assertRaises(AssertionError):subject.verify_numeric_projection(before,changed,approved,True)

    def test_numeric_fixture_updates_only_two_pins_and_keeps_anchors(self):
        with tempfile.TemporaryDirectory() as temp:
            base=Path(temp)/'base';target=Path(temp)/'target'
            relative=Path('docs/releases/wiki-simple-ste-20261113/public-contract.json')
            contract={'inputs':{},'anchors':{'equipment.html':['existing-anchor']},'other':'preserved'}
            approved={1:dict.fromkeys(subject.wiki_update.policy.FIELDS,5)}
            for folder in (base,target):(folder/'wiki').mkdir(parents=True);(folder/relative).parent.mkdir(parents=True)
            for name,native in [('catalog.json',False),('last-lantern-catalog.json',True)]:
                item={'id':1,'hp':1} if native else {'id':1,'stats':{'HP':1,'ATK':7}}
                before={'items':[item],'updated':'old','sources':['base']}
                (base/'wiki'/name).write_text(json.dumps(before));contract['inputs'][name]=subject.sha(base/'wiki'/name)
                (target/'wiki'/name).write_text(json.dumps(subject.wiki_update.refresh_catalog(before,approved,native)))
            for folder in (base,target):(folder/'wiki/build-lab-data.json').write_text('{}')
            contract['inputs']['build-lab-data.json']=subject.sha(base/'wiki/build-lab-data.json')
            for folder in (base,target):(folder/relative).write_text(json.dumps(contract))
            with patch.object(subject,'BASE',base):subject.update_numeric_fixture(target,approved)
            after=json.loads((target/relative).read_bytes())
            self.assertEqual(after['anchors'],contract['anchors']);self.assertEqual(after['other'],'preserved')
            self.assertEqual(after['inputs']['build-lab-data.json'],contract['inputs']['build-lab-data.json'])
            self.assertEqual({k for k in after['inputs'] if after['inputs'][k]!=contract['inputs'][k]},
                             {'catalog.json','last-lantern-catalog.json'})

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
