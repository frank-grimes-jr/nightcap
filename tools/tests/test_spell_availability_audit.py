import copy
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from verify_fast_heal_availability import ROOT, verify, ungated

class AvailabilityAudit(unittest.TestCase):
    def setUp(self):
        self.catalog=(ROOT/'server-mods/code/common/spell_class_catalog.h').read_text()
        spell=dict(id=200,name='Minor Healing',cast_time=1500,buffduration=0,buffdurationformula=0,targettype=5,IsDiscipline=0,goodEffect=1)
        for n in range(1,13):spell[f'effectid{n}']=0 if n==1 else 254;spell[f'effect_base_value{n}']=10 if n==1 else 0
        self.data=dict(spells=[spell],scrolls=[dict(id=150200,scrolleffect=200,itemtype=20,classes=65535)],merchants=[],npcs=[],spawnentry=[],spawn2=[])
        for c in (2,3,4,6,10,15):
            mid=99299+c;gate=dict(min_expansion=-1,max_expansion=-1,content_flags='',content_flags_disabled='')
            self.data['merchants'].append(dict(gate,merchantid=mid,item=150200,min_status=0,max_status=255,probability=100,bucket_name='',level_required=0,faction_required=-100,classes_required=65535))
            self.data['npcs'].append(dict(id=c,merchant_id=mid))
            self.data['spawnentry'].append(dict(gate,npcID=c,spawngroupID=c,chance=100,min_time=0,max_time=0))
            self.data['spawn2'].append(dict(gate,id=c,spawngroupID=c,version=0,_condition=0,zone='ecommons'))

    def test_high_id_scrolls_and_all_six_classes(self):
        rows=verify(self.data,self.catalog)
        self.assertEqual({r['class_name'] for r in rows},{'CLR','PAL','RNG','DRU','SHM','BST'})
        self.assertEqual({r['level'] for r in rows if r['class_name']=='PAL'},{6})

    def test_later_expansion_is_not_current_availability(self):
        self.data['merchants'][0]['min_expansion']=1
        with self.assertRaises(AssertionError):verify(self.data,self.catalog)

    def test_bucket_and_class_restrictions_are_not_ignored(self):
        for field,value in [('bucket_name','quest_gate'),('classes_required',1),('min_status',80),('level_required',51),('probability',0)]:
            data=copy.deepcopy(self.data);data['merchants'][0][field]=value
            with self.subTest(field=field),self.assertRaises(AssertionError):verify(data,self.catalog)

    def test_missing_or_disabled_spawn_is_not_available(self):
        for field,value in [('zone','poknowledge'),('_condition',1),('min_expansion',1),('content_flags','locked')]:
            data=copy.deepcopy(self.data);data['spawn2'][0][field]=value
            with self.subTest(field=field),self.assertRaises(AssertionError):verify(data,self.catalog)

    def test_duration_and_pet_heals_are_not_direct_player_heals(self):
        for field,value in [('buffduration',4),('targettype',14),('cast_time',3500)]:
            data=copy.deepcopy(self.data);data['spells'][0][field]=value
            with self.subTest(field=field),self.assertRaises(AssertionError):verify(data,self.catalog)

    def test_expansion_boundaries(self):
        self.assertTrue(ungated(dict(min_expansion=0,max_expansion=0)))
        self.assertFalse(ungated(dict(min_expansion=1,max_expansion=-1)))
        self.assertFalse(ungated(dict(min_expansion=0,max_expansion=1),2))

    def test_non_scroll_restricted_item_and_random_spawn(self):
        for table,field,value in [('scrolls','itemtype',0),('scrolls','classes',1),('spawnentry','chance',50),('spells','IsDiscipline',1),('spells','goodEffect',0)]:
            data=copy.deepcopy(self.data);data[table][0][field]=value
            with self.subTest(table=table,field=field),self.assertRaises(AssertionError):verify(data,self.catalog)

if __name__=='__main__':unittest.main()
