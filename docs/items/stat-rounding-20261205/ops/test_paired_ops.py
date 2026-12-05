"""Offline checks for paired consumers, image/data ordering and no player clones."""
import copy
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
sys.path.insert(0,str(ROOT/'tools'))
import test_ops as old
import paired_release as release
import contract_pair
import lantern_contract
import item_stat_rounding
import package as base


class ContractTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.p=old.policy(Path(self.temp.name)/'p.gz',old.item(ac=1,hp=11,astr=126))
        self.before={'schema':[{'label':'schema','sql':'unchanged','expected':'1'}],
            'content':[{'label':'items/0','sql':'SELECT COUNT(*) FROM `items` WHERE (`id` <=> 1 AND `ac` <=> 1 AND `hp` <=> 11 AND `astr` <=> 126 AND `damage` <=> 3)','expected':'1'},
                       {'label':'NPC','sql':'unchanged NPC','expected':'4'}]}
        self.after=copy.deepcopy(self.before)
        self.after['content'][0]['sql']=self.after['content'][0]['sql'].replace('`ac` <=> 1 AND','`ac` <=> 5 AND').replace('`hp` <=> 11 AND','`hp` <=> 15 AND')

    def test_exact_rounded_literals_and_unchanged_count(self):
        self.assertEqual(contract_pair.validate(self.before,self.after,self.p)['changed_item_checks'],1)

    def test_missing_after_update_fails(self):
        with self.assertRaises(AssertionError):contract_pair.validate(self.before,self.before,self.p)

    def test_protected_item_field_change_fails(self):
        self.after['content'][0]['sql']=self.after['content'][0]['sql'].replace('`damage` <=> 3','`damage` <=> 4')
        with self.assertRaises(AssertionError):contract_pair.validate(self.before,self.after,self.p)

    def test_schema_and_non_item_checks_preserved(self):
        for family in ('schema','content'):
            altered=copy.deepcopy(self.after)
            altered[family][-1]['expected']='altered'
            with self.assertRaises(AssertionError):contract_pair.validate(self.before,altered,self.p)

    def test_original_compiled_preimage_must_match_capture(self):
        self.before['content'][0]['sql']=self.before['content'][0]['sql'].replace('`ac` <=> 1 AND','`ac` <=> 2 AND')
        with self.assertRaises(AssertionError):contract_pair.validate(self.before,self.after,self.p)

    def test_lantern_only_authored_stat_change(self):
        before={'items':[old.item(ident,ac=1) for ident in range(964000,964128)],'tasks':[{'unchanged':True}]}
        after=dict(before,items=[item_stat_rounding.apply(row) for row in before['items']])
        lantern_contract.validate_pair(before,after)
        after=dict(after,tasks=[{'unchanged':False}])
        with self.assertRaises(AssertionError):lantern_contract.validate_pair(before,after)

    def test_real_current_authored_contracts(self):
        before=ROOT/'docs/balance/classic-20261204/native/production/runtime-contract.json'
        after=ROOT/'docs/dungeons/runtime-contract.json'
        preimages=ROOT/'docs/items/stat-rounding-20261205/preimages.json.gz'
        proof=contract_pair.validate(old.content.read(before),old.content.read(after),old.content.Policy(preimages))
        self.assertEqual((proof['schema'],proof['content'],proof['changed_item_checks'],proof['preserved_content_checks']),(51,671,58,613))
        folder=ROOT/'docs/items/stat-rounding-20261205/balance/native'
        lantern_contract.validate_pair(old.content.read(folder/'lantern-before.json'),old.content.read(folder/'lantern-after.json'))


class FakeRuntime(old.FakeRuntime):
    def __init__(self,stage):
        super().__init__(stage)
        self.current_image='unchanged'
        self.candidate=None
    def image(self):self.event('image');self.candidate='candidate';return self.candidate
    def snapshot(self):
        value=super().snapshot()
        value['image']=self.current_image
        value['binaries']={'zone':'new' if self.current_image=='candidate' else 'same'}
        return value
    def contract(self,state='before',sql=None):self.event('contract_'+state);assert self.side==state
    def select(self,image):self.assert_stopped();self.event('select_'+image);self.current_image=image


class PairLifecycleTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.stage=Path(self.temp.name)
        original=release.STAGE;release.STAGE=self.stage;self.addCleanup(setattr,release,'STAGE',original)
        (self.stage/'manifest.json').write_text('{}')
        self.rt=FakeRuntime(self.stage);self.p=old.FakePolicy(self.rt)
        self.m=dict(source='a'*40,baseline=self.rt.snapshot(),binaries={'zone':'new'},files={'forward.sql.gz':'pin'})
        self.rt.m=self.m

    def test_prepare_candidate_consumers_before_activation(self):
        prepared=release.prepare(self.rt,self.p,self.m)
        self.assertEqual(prepared['image'],'candidate')
        self.assertEqual(self.rt.current_image,'unchanged')
        self.assertLess(self.rt.events.index('image'),self.rt.events.index('rehearsal'))

    def test_afterimage_pairs_selected_only_after_sql_and_before_boot(self):
        release.prepare(self.rt,self.p,self.m);release.activate(self.rt,self.p,self.m)
        self.assertLess(self.rt.events.index('apply_forward'),self.rt.events.index('select_candidate'))
        self.assertLess(self.rt.events.index('select_candidate'),self.rt.events.index('start'))
        self.assertEqual(old.content.read(self.stage/'deployed.json')['image'],'candidate')
        self.assertIn('contract_after',self.rt.events)

    def test_candidate_contract_failure_before_prepare_receipt(self):
        self.rt.fail='rehearsal'
        with self.assertRaises(RuntimeError):release.prepare(self.rt,self.p,self.m)
        self.assertFalse((self.stage/'prepared.json').exists())
        self.assertNotIn('close',self.rt.events)

    def test_failed_after_contract_holds_and_inverse_pairs_original_image(self):
        release.prepare(self.rt,self.p,self.m);self.rt.fail='contract_after'
        with self.assertRaises(RuntimeError):release.activate(self.rt,self.p,self.m)
        self.assertFalse(self.rt.admitted)
        self.rt.fail=None;release.recover(self.rt,self.p,self.m)
        self.assertEqual((self.rt.current_image,self.rt.side),('unchanged','before'))
        self.assertFalse(self.rt.admitted)
        self.assertLess(self.rt.events.index('apply_rollback'),self.rt.events.index('select_unchanged'))


class FixtureTests(unittest.TestCase):
    def test_expanded_fixture_has_schema_only_ownership_tables(self):
        with tempfile.TemporaryDirectory() as temp:
            stage=Path(temp)/'stage';files=base.payloads();files['data_runtime.py']=files['runtime.py']
            for name in ('paired_runtime.py','lantern_contract.py'):files[name]=(HERE/name).read_bytes()
            base.write_files(stage,files)
            code="""import sys,subprocess
sys.dont_write_bytecode=True;sys.path.insert(0,sys.argv[1])
def forbidden(*a,**k):raise AssertionError('Unexpected external process')
subprocess.run=subprocess.Popen=subprocess.check_output=forbidden
import paired_runtime as p
assert not set(p.PUBLIC_TABLES)&set(p.SCHEMA_ONLY)
assert {'inventory','sharedbank','character_corpses','character_advloot_claims','instance_list_player','nightcap_lantern_members','nightcap_dungeon_runs'}<=set(p.SCHEMA_ONLY)
assert {'items','npc_types','spells_new','tasks','task_activities','nightcap_dungeon_spawns','nightcap_lantern_control','nightcap_epic05_control'}<=set(p.PUBLIC_TABLES)
assert not any(x.startswith('character_') for x in p.PUBLIC_TABLES)
def sql(query):
 if 'information_schema.tables' in query:return '15'
 if 'information_schema.triggers' in query:return '0'
 return '1048576'
assert p.dungeon_storage(sql)['innodb_tables']==15
try:p.dungeon_storage(lambda query:'1' if 'triggers' in query else sql(query))
except AssertionError:pass
else:raise AssertionError('Native StorageReady trigger drift accepted')
print('PASS public content fixture and empty ownership schemas')
"""
            subprocess.run([sys.executable,'-I','-c',code,str(stage)],cwd=stage,check=True)


if __name__=='__main__':unittest.main(verbosity=2)
