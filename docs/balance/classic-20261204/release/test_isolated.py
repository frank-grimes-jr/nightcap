"""Disposable fixture boundaries without Docker or database access."""
import io,subprocess,tempfile,unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import isolated
class FixtureTests(unittest.TestCase):
    def setUp(self):
        self.folder=Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.fixture=isolated.Fixture(self.folder/'fixture','sha256:pinned-db','manifest-pin',Path('/live/root'))
        self.calls=[]
    def command(self,args,**kwargs):
        self.calls.append((args,kwargs))
        result=b'network-id' if args[:3]==['docker','network','create'] else b'container-id' if args[:2]==['docker','run'] else b'1'
        return SimpleNamespace(stdout=result)
    def inspect(self,kind,ident):
        if kind=='container':return {'Id':'container-id','Name':'/'+self.fixture.name,'Image':'sha256:pinned-db','Config':{'Labels':{isolated.LABEL:'manifest-pin'}},'HostConfig':{'PortBindings':{}},'NetworkSettings':{'Networks':{self.fixture.network:{}}}}
        return {'Id':'network-id','Name':self.fixture.network,'Labels':{isolated.LABEL:'manifest-pin'},'Internal':True,'Containers':{}}
    def test_fixture_is_private_pinned_archive_bound_and_exact_cleanup(self):
        with patch.object(self.fixture,'command',self.command),patch.object(self.fixture,'inspect',self.inspect):
            self.fixture.start();self.fixture.close()
        run=next(a for a,k in self.calls if a[:2]==['docker','run'])
        self.assertIn('--read-only',run);self.assertIn('--pull',run);self.assertIn('never',run)
        self.assertIn('sha256:pinned-db',run);self.assertNotIn('-p',run);self.assertNotIn('--publish',run)
        self.assertIn('type=bind,src='+str(self.fixture.work/'database')+',dst=/var/lib/mysql',run)
        self.assertIn((['docker','rm','-f','container-id'],{}),self.calls)
        self.assertIn((['docker','network','rm','network-id'],{}),self.calls)
    def test_sql_writes_only_exact_disposable_id(self):
        self.fixture.container_id='fixture-id'
        with patch.object(self.fixture,'command',self.command):self.fixture.query('UPDATE items SET hp=10;')
        args,kw=self.calls[0]
        self.assertEqual(args[:4],['docker','exec','-i','fixture-id'])
        self.assertNotIn('compose',args);self.assertEqual(kw['input'],b'UPDATE items SET hp=10;')
    def test_cleanup_identity_or_label_mismatch_refuses_removal(self):
        self.fixture.container_id='container-id';self.fixture.network_id='network-id'
        for field,value in [('Id','live-id'),('Name','/nightcap-production-db-1'),('Config',{'Labels':{isolated.LABEL:'other-task'}})]:
            row=self.inspect('container','container-id');row[field]=value
            with patch.object(self.fixture,'inspect',return_value=row),patch.object(self.fixture,'command',self.command):
                with self.assertRaises(AssertionError):self.fixture.close()
        self.assertFalse(self.calls)
    def test_public_dump_has_no_private_data_or_active_sql(self):
        self.fixture.work.mkdir();self.fixture.container_id='fixture-id';commands=[]
        class Pipe:
            def __init__(self,args,**kw):
                commands.append((args,kw));self.stdout=io.BytesIO(b'-- public dump\n');self.stdin=io.BytesIO();self.stderr=io.BytesIO()
            def __enter__(self):return self
            def __exit__(self,*args):pass
            def wait(self):return 0
        def query(q):return '\n'.join([*isolated.TABLES,*isolated.SCHEMA_ONLY]) if q=='SHOW TABLES;' else '0'
        with patch.object(isolated.subprocess,'Popen',Pipe),patch.object(self.fixture,'query',query):self.fixture.copy_public()
        self.assertEqual(len(commands),3)
        for args,kwargs in commands[:2]:
            self.assertEqual(args[:5],['docker','compose','exec','-T','db'])
            self.assertIn('mariadb-dump',args);self.assertIn('--skip-lock-tables',args);self.assertIn('--skip-triggers',args)
            names=args[args.index('peq')+1:]
            self.assertTrue(set(names)<=set(isolated.TABLES)|set(isolated.SCHEMA_ONLY))
            self.assertNotIn('character_data',names)
        self.assertIn('--no-data',commands[1][0]);self.assertEqual(commands[2][0][3],'fixture-id')
    def test_headroom_keeps_measured_reserves(self):
        b=isolated.bounds(53498456,507314176,436690028)
        self.assertEqual(b['root'],3*53498456+128*1024**2+1024**3)
        self.assertGreater(b['archive'],3*507314176+2*436690028)
    def test_schema_only_tables_and_loader_errors_are_rejected(self):
        self.assertEqual(isolated.SCHEMA_ONLY,('instance_list','discord_webhooks'))
        p=self.folder/'loader.log';p.write_bytes(b'Loading items complete')
        isolated.check_loader_log(p)
        for message in (b'MySQL Error (1142) [CREATE command denied to user]',b'Table peq.discord_webhooks doesn\'t exist',b'Segmentation fault'):
            p.write_bytes(message)
            with self.assertRaises(AssertionError):isolated.check_loader_log(p)
    def test_insufficient_root_or_archive_refuses_before_fixture(self):
        import release as operator
        (self.folder/'bin').mkdir();(self.folder/'bin/zone').write_bytes(b'zone')
        (self.folder/'data/server/shared').mkdir(parents=True);(self.folder/'data/server/shared/items').write_bytes(b'cache')
        for missing in ('root','archive'):
            def disk(path):
                kind='archive' if str(path)=='/mnt/archive' else 'root'
                return SimpleNamespace(free=0 if kind==missing else 10*1024**3)
            with patch.multiple(operator,STAGE=self.folder,ROOT=self.folder,sql=lambda q:'1000',create=True),patch.object(operator.shutil,'disk_usage',disk):
                with self.assertRaisesRegex(AssertionError,'Insufficient measured'):operator.headroom()
    def test_database_errors_do_not_render_sql_credentials(self):
        self.fixture.container_id='fixture-id'
        with patch.object(self.fixture,'command',side_effect=subprocess.CalledProcessError(1,['mariadb'])):
            with self.assertRaisesRegex(RuntimeError,'Disposable content SQL failed') as caught:self.fixture.query("CREATE USER example IDENTIFIED BY 'secret-value';")
        self.assertNotIn('secret-value',str(caught.exception))
if __name__=='__main__':unittest.main()
