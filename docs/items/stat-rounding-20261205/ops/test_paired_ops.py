"""Offline checks for paired consumers, image/data ordering and no player clones."""
import ast
import copy
import datetime
import hashlib
import types
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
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
import world_start
import public_float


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


class StartupTests(unittest.TestCase):
    def setUp(self):
        # Execute the actual startup function bodies with transport/clock fakes;
        # no Docker imports, commands, sleeps or runtime constructor are allowed.
        tree=ast.parse((HERE/'paired_runtime.py').read_text())
        wait=next(node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name=='wait_startup')
        runtime=next(node for node in tree.body if isinstance(node,ast.ClassDef) and node.name=='Runtime')
        methods=[node for node in runtime.body if isinstance(node,ast.FunctionDef) and node.name in ('start','startup_output','startup_state','startup_compose')]
        cls=ast.ClassDef(name='Runtime',bases=[],keywords=[],body=methods,decorator_list=[])
        self.now=0
        def pause(seconds):self.now+=seconds
        self.clock=types.SimpleNamespace(monotonic=lambda:self.now,sleep=pause)
        namespace={'time':self.clock,'subprocess':subprocess,'json':json,'read':lambda path:json.loads(path.read_text())}
        exec(compile(ast.fix_missing_locations(ast.Module(body=[wait,cls],type_ignores=[])),'actual-startup','exec'),namespace)
        self.wait=namespace['wait_startup'];self.Runtime=namespace['Runtime']

    def state(self,health='healthy',**updates):
        value={'Id':'same-container','Image':'candidate','Config':{'Image':'candidate'},'RestartCount':0,
            'State':{'Running':True,'Restarting':False,'OOMKilled':False,'ExitCode':0,'StartedAt':'fresh','Health':{'Status':health}}}
        for key,item in updates.items():
            if key in value['State']:value['State'][key]=item
            else:value[key]=item
        return value

    def run_wait(self,states,ready=lambda state,remaining:True,guard=lambda state,remaining:None,deadline=20):
        values=iter(states);last=states[-1]
        return self.wait(lambda:next(values,last),guard,ready,'candidate','candidate','old',deadline)

    def test_delayed_health_after_compose_failure_starts_once(self):
        with tempfile.TemporaryDirectory() as temp:
            stage=Path(temp);(stage/'locked-boot.json').write_text('{"locked":"pin"}')
            rt=self.Runtime();rt.stage=stage;rt.selected_image='candidate';rt.candidate='candidate';rt.service='game'
            rt.m={'baseline':{'image':'old'},'baseline_image_ref':'old-ref'}
            events=[];rt.assert_stopped=lambda:events.append('stopped')
            rt.ensure_locked_boot=lambda receipt:events.append('boot-lock')
            states=iter([self.state(StartedAt='old'),self.state('unhealthy'),self.state(),self.state(),self.state()])
            rt.state=lambda:next(states)
            def compose(*args):events.append('compose');raise subprocess.CalledProcessError(1,['docker','compose'])
            rt.startup_compose=compose;rt.startup_state=lambda deadline:rt.state()
            rt.startup_guard=lambda state,remaining:events.append('guard')
            readiness=iter([False,True]);rt.startup_ready=lambda state,remaining:next(readiness)
            rt.save=lambda name,data:events.append((name,data))
            rt.start()
            self.assertEqual(events.count('compose'),1)
            name,receipt=events[-1]
            self.assertEqual(name,'startup-ready.json')
            self.assertEqual((receipt['compose_returncode'],receipt['polls'],receipt['image']),(1,3,'candidate'))
            self.assertEqual(self.now,10)

    def test_healthy_boot_without_wait(self):
        receipt=self.run_wait([self.state(),self.state()])
        self.assertEqual(receipt['polls'],1);self.assertEqual(self.now,0)

    def test_exit_oom_and_restart_fail_immediately(self):
        for change in ({'Running':False},{'OOMKilled':True},{'Restarting':True},{'ExitCode':1},{'RestartCount':1}):
            with self.subTest(change=change),self.assertRaises(AssertionError):self.run_wait([self.state(**change)])
        self.assertEqual(self.now,0)

    def test_image_reference_and_generation_drift_fail(self):
        for change in ({'Image':'wrong'},{'Config':{'Image':'wrong'}},{'StartedAt':'old'}):
            with self.subTest(change=change),self.assertRaises(AssertionError):self.run_wait([self.state(**change)])
        with self.assertRaises(AssertionError):
            self.run_wait([self.state('unhealthy'),self.state(Id='replacement')])

    def test_lost_boot_lock_is_not_readiness_delay(self):
        def guard(*args):raise AssertionError('lock changed')
        with self.assertRaisesRegex(AssertionError,'lock changed'):self.run_wait([self.state('unhealthy')],guard=guard)
        self.assertEqual(self.now,0)

    def test_native_readiness_timeout_is_bounded(self):
        with self.assertRaises(TimeoutError):self.run_wait([self.state()],ready=lambda *args:False,deadline=12)
        self.assertEqual(self.now,12)

    def test_startup_transports_share_remaining_deadline(self):
        rt=self.Runtime();rt.root=Path('unused');rt.service='game'
        responses=iter([b'same-container',json.dumps([self.state()]).encode()])
        budgets=[]
        def output(*args,**kwargs):
            budgets.append(kwargs['timeout']);self.now+=2;return next(responses)
        with mock.patch.object(subprocess,'check_output',side_effect=output):
            self.assertEqual(rt.startup_state(5)['Id'],'same-container')
        self.assertEqual(budgets,[5,3])
        with mock.patch.object(subprocess,'run') as run:
            rt.startup_compose(8)
            self.assertEqual(run.call_args.kwargs['timeout'],4)
            self.now=8
            with self.assertRaises(TimeoutError):rt.startup_compose(8)
            self.assertEqual(run.call_count,1)

    def test_restart_after_readiness_is_rejected(self):
        with self.assertRaises(AssertionError):self.run_wait([self.state(),self.state(RestartCount=1)])


class WorldStartTests(unittest.TestCase):
    def setUp(self):
        self.pin=hashlib.sha256(b'world-bytes').hexdigest()
        self.container='2026-12-05T14:30:00Z'
        boot=int(datetime.datetime(2026,12,5,14,0,tzinfo=datetime.timezone.utc).timestamp())
        self.evidence=dict(pid=432,executable=world_start.WORLD,sha256=self.pin,start_ticks=198000,
                           boot_epoch=boot,clock_ticks_per_second=100)

    def stat(self,pid=432,ticks=198000):
        return str(pid)+' (world (named) process) '+' '.join(['S']+['0']*18+[str(ticks)])

    def test_proc_stat_parser_handles_parentheses_and_spaces(self):
        self.assertEqual(world_start.stat_identity(self.stat()),(432,198000))

    def fixture(self,root,pid=432):
        proc=root/str(pid);proc.mkdir();(proc/'comm').write_text('world\n')
        (proc/'stat').write_text(self.stat(pid));(proc/'exe').write_bytes(b'world-bytes')

    def test_capture_unique_exact_world_executable(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);(root/'stat').write_text('btime '+str(self.evidence['boot_epoch'])+'\n');self.fixture(root)
            with mock.patch.object(Path,'readlink',return_value=Path(world_start.WORLD)):
                actual=world_start.capture(root,hz=100)
            self.assertEqual(actual,self.evidence)

    def test_capture_duplicate_or_wrong_world_path_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);(root/'stat').write_text('btime 100000\n');self.fixture(root)
            with mock.patch.object(Path,'readlink',return_value=Path('/tmp/world')):
                with self.assertRaises(AssertionError):world_start.capture(root,hz=100)
            self.fixture(root,433)
            with mock.patch.object(Path,'readlink',return_value=Path(world_start.WORLD)):
                with self.assertRaises(AssertionError):world_start.capture(root,hz=100)

    def test_anchor_requires_current_binary_and_container_window(self):
        result=world_start.anchor(self.container,self.evidence,self.pin)
        self.assertEqual((result['world_started'],result['startup_delay_seconds']),('2026-12-05T14:33:00Z',180))
        for change in ({'sha256':'bad'},{'start_ticks':179999},{'start_ticks':240001},{'executable':'/tmp/world'}):
            with self.subTest(change=change),self.assertRaises(AssertionError):
                world_start.anchor(self.container,dict(self.evidence,**change),self.pin)

    def test_original_market_window_epoch_and_offer_guards_unchanged(self):
        path=ROOT/'docs/balance/classic-20261204/local/preservation.py'
        spec=importlib.util.spec_from_file_location('market_proof',path);keep=importlib.util.module_from_spec(spec);spec.loader.exec_module(keep)
        before=['1','1','58','0','2.500000','1.000000','2026-12-04 00:00:00']
        after=['1','1','59',*before[3:6],'2026-12-05 14:34:00']
        keep.market=lambda:after
        def sql(query):
            if 'COALESCE(SUM' in query:return '0'
            if 'SELECT COUNT(*) FROM nightcap_market_offers;'==query:return '0'
            if 'SELECT epoch,COUNT(*)' in query:return ''
            return '0\n0\n0'
        keep.sql=sql
        start=world_start.anchor(self.container,self.evidence,self.pin)['world_started']
        self.assertEqual(keep.verify_market(before,start)['after'][2],'59')
        for index,value in ((6,'2026-12-05 14:34:01'),(2,'60'),(4,'2.5')):
            original=after[index];after[index]=value
            with self.subTest(index=index),self.assertRaises(AssertionError):keep.verify_market(before,start)
            after[index]=original
        keep.sql=lambda query:'1\n0\n0' if 'LEFT JOIN' in query else sql(query)
        with self.assertRaises(AssertionError):keep.verify_market(before,start)

    def market_runtime(self,stage):
        tree=ast.parse((HERE/'paired_runtime.py').read_text())
        cls=next(node for node in tree.body if isinstance(node,ast.ClassDef) and node.name=='Runtime')
        fn=next(node for node in cls.body if isinstance(node,ast.FunctionDef) and node.name=='verify_market')
        fake=ast.ClassDef(name='Runtime',bases=[],keywords=[],body=[fn],decorator_list=[])
        calls=[];keep=types.SimpleNamespace(verify_market=lambda before,started:calls.append(started) or {'checked':True})
        namespace={'world_start':world_start,'previous':types.SimpleNamespace(keep=keep),'read':lambda path:json.loads(path.read_text())}
        exec(compile(ast.fix_missing_locations(ast.Module(body=[fake],type_ignores=[])),'actual-market-method','exec'),namespace)
        rt=namespace['Runtime']();rt.stage=stage;rt.selected_image='candidate'
        rt.m={'baseline':{'image':'old','binaries':{'world':self.pin}},'baseline_image_ref':'old-ref'}
        state={'Id':'container','Image':'candidate','Config':{'Image':'candidate'},'RestartCount':0,
            'State':{'Running':True,'Restarting':False,'OOMKilled':False,'ExitCode':0,'StartedAt':self.container,'Health':{'Status':'healthy'}}}
        rt.state=lambda:copy.deepcopy(state);rt.world_start_evidence=lambda container:dict(self.evidence)
        receipts={};rt.save=lambda name,value:receipts.setdefault(name,value)
        (stage/'startup-ready.json').write_text(json.dumps({'container':'container','image':'candidate','started':self.container}))
        return rt,state,calls,receipts

    def test_runtime_keeps_container_and_world_receipts(self):
        with tempfile.TemporaryDirectory() as temp:
            rt,state,calls,receipts=self.market_runtime(Path(temp))
            result=rt.verify_market(['original'],self.container)
            self.assertEqual(calls,['2026-12-05T14:33:00Z'])
            proof=receipts['market-world-start.json']
            self.assertEqual((proof['container_started'],proof['world_started'],proof['pid']),(self.container,calls[0],432))
            self.assertTrue(result['checked'])

    def test_runtime_rejects_container_or_world_generation_change(self):
        for changed in ('container','world'):
            with self.subTest(changed=changed),tempfile.TemporaryDirectory() as temp:
                rt,state,calls,receipts=self.market_runtime(Path(temp))
                if changed=='container':
                    states=iter([copy.deepcopy(state),dict(state,RestartCount=1)]);rt.state=lambda:next(states)
                else:
                    worlds=iter([self.evidence,dict(self.evidence,start_ticks=198001)])
                    rt.world_start_evidence=lambda container:next(worlds)
                with self.assertRaises(AssertionError):rt.verify_market(['original'],self.container)


class PublicFloatTests(unittest.TestCase):
    def metadata(self,rows=None,nullable='NO',prefix=None):
        def query(sql):
            if 'information_schema.COLUMNS' in sql:
                return '\n'.join(json.dumps(row) for row in [('id','int',nullable),('value','float','YES')])
            if 'information_schema.STATISTICS' in sql:return json.dumps(['id','id',prefix])
            return '\n'.join(json.dumps(row) for row in (rows if rows is not None else [['31','0.10000000149011612']]))
        return query

    def test_identifier_and_unsafe_unique_keys_rejected(self):
        with self.assertRaises(AssertionError):public_float.quoted('items;DELETE')
        for query in (self.metadata(nullable='YES'),self.metadata(prefix=2)):
            with self.assertRaises(AssertionError):public_float.schema(query,'items')
        self.assertEqual(public_float.schema(self.metadata(),'items')['keys'],['id'])

    def test_schema_only_overlap_never_captured(self):
        with tempfile.TemporaryDirectory() as temp:
            target=Path(temp)/'capture'
            with self.assertRaises(AssertionError):public_float.capture(self.metadata(),('inventory',),('inventory',),target)
            self.assertFalse(target.exists())

    def test_duplicate_keys_and_malformed_numeric_values_rejected(self):
        meta=public_float.schema(self.metadata(),'items')
        for rows in ([['31','1'],['31','2']],[['31','1;DROP TABLE items']],[['not-hex','1']]):
            with self.subTest(rows=rows),self.assertRaises(AssertionError):public_float.values(self.metadata(rows),meta)
        self.assertEqual(public_float.values(self.metadata([['31',None]]),meta),[['31',None]])

    def test_source_drift_aborts_before_clone_writes(self):
        with tempfile.TemporaryDirectory() as temp:
            directory=Path(temp)/'capture'
            manifest=public_float.capture(self.metadata(),('items',),(),directory)
            called=[]
            with self.assertRaisesRegex(AssertionError,'source drift'):
                public_float.restore_verified(self.metadata([['31','0.2']]),lambda sql:called.append(sql),manifest,directory)
            self.assertEqual(called,[])


class FixtureTests(unittest.TestCase):
    def test_expanded_fixture_has_schema_only_ownership_tables(self):
        with tempfile.TemporaryDirectory() as temp:
            stage=Path(temp)/'stage';files=base.payloads();files['data_runtime.py']=files['runtime.py']
            for name in ('paired_runtime.py','lantern_contract.py','world_start.py','public_float.py'):files[name]=(HERE/name).read_bytes()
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
