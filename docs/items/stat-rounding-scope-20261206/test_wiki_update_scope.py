import json
from pathlib import Path
import tempfile
import unittest
from copy import deepcopy

import wiki_update_scope as wiki


class ProjectionTests(unittest.TestCase):
    def test_restores_only_recognized_fields_without_membership_changes(self):
        original = dict(updated='old',sources=['keep'],items=[dict(id=7,name='Hunt',
            stats={'AC':15,'HP':115,'Heroic WIS':5,'Fire resist':9},effect='kept')],
            chapterhouse=dict(updated='old',sources=['keep'],items=[]))
        target = wiki.catalog(original,{7:dict(ac=13,hp=115,heroic_wis=1)})
        self.assertEqual(target['items'][0]['stats'],{'AC':13,'HP':115,'Heroic WIS':1,'Fire resist':9})
        self.assertEqual(target['items'][0]['effect'],'kept')
        self.assertEqual(target['items'][0]['name'],'Hunt')
        self.assertEqual(original['items'][0]['stats']['AC'],15)

    def test_normal_values_can_be_uneven(self):
        target=wiki.catalog(dict(items=[dict(id=7,hp=115,mana=150,ac=15,damage=9)],sources=[]),
                            {7:dict(hp=111,mana=148,ac=13)},native=True)
        self.assertEqual(target['items'][0],dict(id=7,hp=111,mana=148,ac=13,damage=9))

    def test_preserves_other_guide_sections_and_exact_anchor(self):
        raw=dict(body='<h2 id="twin-grip">Twin Grip</h2><p>Latest animation.</p>'
                 '<h2 id="rounded-existing-gear">Old</h2><p>Old rounding.</p>'
                 '<h2 id="later">Later</h2><p>Unchanged.</p>',sources=['keep'])
        target=wiki.articles('equipment',raw)
        self.assertTrue(target['body'].startswith('<h2 id="twin-grip">Twin Grip</h2><p>Latest animation.</p>'))
        self.assertTrue(target['body'].endswith('<h2 id="later">Later</h2><p>Unchanged.</p>'))
        self.assertEqual(target['body'].count('id="rounded-existing-gear"'),1)
        self.assertIn('Only HP, mana, Healing Amount and Spell Damage',target['body'])
        self.assertIn('Greater Healing',target['body'])

    def test_missing_or_duplicate_guide_anchor_refused(self):
        for body in ['', '<h2 id="rounded-existing-gear">A</h2><h2 id="rounded-existing-gear">B</h2>']:
            with self.assertRaises(AssertionError): wiki.articles('features',dict(body=body,sources=[]))


class ReceiptTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name); self.candidate=self.root/'candidate';self.stage=self.root/'stage'
        self.candidate.mkdir();self.stage.mkdir()
        def put(name,value):
            path=self.stage/name;path.write_bytes(wiki.encode(value));return wiki.sha(path.read_bytes())
        self.put=put
        planpin=put('correction.json.gz',{'example':'private bytes'}); cappin=put('capture.json',{})
        manifest=put('manifest.json',dict(kind='production-item-scope-correction',environment='production',
            files={'correction.json.gz':planpin,'capture.json':cappin}))
        prepared=put('prepared.json',dict(status='PASS',manifest=manifest,image='image'))
        envelope=put('install-envelope.json',dict(source='source',manifest_sha256=manifest,prepared_sha256=prepared))
        deployed=put('deployed.json',dict(status='PASS',image='image',source='source',envelope=envelope,definitions=2))
        put('verified-closed.json',dict(started='start'));put('opening.json',{})
        put('independent-verified.json',dict(status='PASS',manifest=manifest,prepared_sha256=prepared,
            deployed_sha256=deployed,image='image',workers=12,started='start'))
        self.draft=dict(status='PRIVATE_CANDIDATE_NOT_APPLIED', inputs=dict(plan_sha256=planpin,capture_sha256=cappin,definitions=2))
        (self.candidate/'candidate.json').write_bytes(wiki.encode(self.draft))
        self.pin=wiki.sha((self.candidate/'candidate.json').read_bytes())

    def test_accepts_complete_matching_chain(self):
        draft,proof=wiki.authorize(self.candidate,self.pin,self.stage)
        self.assertEqual(draft,self.draft)
        self.assertEqual(proof['image'],'image')

    def test_refuses_wrong_environment_or_unverified_prepared_state(self):
        self.put('manifest.json',dict(kind='local-item-scope-preparation',environment='local'))
        with self.assertRaises(AssertionError):wiki.authorize(self.candidate,self.pin,self.stage)

    def test_refuses_held_opened_or_wrong_candidate_plan(self):
        self.put('held.json',{})
        with self.assertRaises(AssertionError):wiki.authorize(self.candidate,self.pin,self.stage)
        (self.stage/'held.json').unlink()
        self.put('correction.json.gz',{'modified':True})
        with self.assertRaises(AssertionError):wiki.authorize(self.candidate,self.pin,self.stage)

    def test_refuses_verified_receipt_from_another_deployment(self):
        proof=wiki.read(self.stage/'independent-verified.json');proof['deployed_sha256']='different'
        self.put('independent-verified.json',proof)
        with self.assertRaises(AssertionError):wiki.authorize(self.candidate,self.pin,self.stage)


if __name__=='__main__':unittest.main()
