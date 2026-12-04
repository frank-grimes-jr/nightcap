"""Archive-backed public-content rehearsal; active MariaDB is dump/read-only."""
import gzip,hashlib,json,re,secrets,subprocess,time,uuid
from pathlib import Path
TABLES=('items','rule_sets','rule_values','variables','logsys_categories','content_flags','zone')
SCHEMA_ONLY=('instance_list','discord_webhooks')
LABEL='nightcap.classic-balance-fixture'
LOADER_ERRORS=rb'MySQL Error\s*\(|Database Error:|Failed to connect to database|Segmentation fault|core dumped|a native process exited|terminate called after throwing|SQL syntax|command denied to user|Table .+ doesn.t exist'
def check_loader_log(path):assert not re.search(LOADER_ERRORS,path.read_bytes(),re.I),'Native loader reported database/runtime errors'

def bounds(zone,clone,cache):
    # Three zone layers/context copies plus a bounded disposable-container layer;
    # keep 1 GiB untouched on root. Archive holds DB/index/undo, two caches,
    # uncompressed-equivalent dump budget, context and 512 MiB reserve.
    return dict(root=3*zone+128*1024**2+1024**3,archive=3*clone+2*cache+2*zone+512*1024**2)

class Fixture:
    def __init__(self,work,image,pin,live_root):
        self.work=work;self.image=image;self.pin=pin;self.live_root=live_root
        suffix=uuid.uuid4().hex[:12];self.name='nightcap-balance-db-'+suffix;self.network='nightcap-balance-net-'+suffix
        self.container_id=None;self.network_id=None
    def command(self,args,**kwargs):return subprocess.run(args,check=True,capture_output=True,**kwargs)
    def inspect(self,kind,ident):return json.loads(self.command(['docker',kind,'inspect',ident]).stdout)[0]
    def start(self):
        self.work.mkdir(mode=0o700)
        for name in ('database','shared','logs'):(self.work/name).mkdir(mode=0o700)
        self.network_id=self.command(['docker','network','create','--internal','--label',LABEL+'='+self.pin,self.network]).stdout.decode().strip()
        self.container_id=self.command(['docker','run','-d','--pull','never','--name',self.name,'--label',LABEL+'='+self.pin,
            '--network',self.network,'--read-only','--tmpfs','/run/mysqld:rw,size=16m','--tmpfs','/tmp:rw,size=32m',
            '--mount','type=bind,src='+str(self.work/'database')+',dst=/var/lib/mysql',
            '-e','MARIADB_ALLOW_EMPTY_ROOT_PASSWORD=1','-e','MARIADB_ROOT_HOST=localhost','-e','MARIADB_DATABASE=peq',
            self.image,'--innodb-buffer-pool-size=64M','--innodb-log-file-size=64M','--max-connections=20','--skip-log-bin']).stdout.decode().strip()
        deadline=time.monotonic()+120
        while True:
            try:self.command(['docker','exec',self.container_id,'mariadb-admin','-uroot','ping','--silent']);break
            except subprocess.CalledProcessError:
                assert time.monotonic()<deadline,'Disposable MariaDB readiness timeout';time.sleep(2)
        state=self.inspect('container',self.container_id)
        assert state['Image']==self.image and not state['HostConfig']['PortBindings']
        assert set(state['NetworkSettings']['Networks'])=={self.network}
        assert self.inspect('network',self.network_id)['Internal']
    def query(self,statement,db='peq'):
        assert db=='peq'
        try:
            out=self.command(['docker','exec','-i',self.container_id,'mariadb','-uroot','--batch','--raw','-N',db],input=statement.encode()).stdout
        except subprocess.CalledProcessError as error:
            # SQL may contain temporary credentials; never render its input.
            raise RuntimeError('Disposable content SQL failed') from None
        return out.decode().strip()
    def copy_public(self):
        dump=self.work/'public-content.sql.gz'
        with dump.open('xb') as raw,gzip.GzipFile(fileobj=raw,mode='wb',compresslevel=2) as gz:
            for schema_only,tables in ((False,TABLES),(True,SCHEMA_ONLY)):
                args=['docker','compose','exec','-T','db','mariadb-dump','--defaults-extra-file=/run/secrets/db_backup_config',
                      '--single-transaction','--quick','--skip-lock-tables','--skip-add-locks','--skip-triggers','--no-tablespaces']
                if schema_only:args.append('--no-data')
                args+=['peq',*tables]
                with subprocess.Popen(args,cwd=self.live_root,stdout=subprocess.PIPE,stderr=subprocess.PIPE) as p:
                    import shutil
                    shutil.copyfileobj(p.stdout,gz,1024*1024)
                    assert p.wait()==0,'Public allowlist dump failed'
        with gzip.open(dump,'rb') as f:
            with subprocess.Popen(['docker','exec','-i',self.container_id,'mariadb','-uroot','peq'],stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE) as p:
                import shutil
                shutil.copyfileobj(f,p.stdin,1024*1024);p.stdin.close()
                assert p.wait()==0,'Disposable public import failed'
        assert set(self.query('SHOW TABLES;').splitlines())==set(TABLES)|set(SCHEMA_ONLY)
        assert all(self.query('SELECT COUNT(*) FROM '+table+';')=='0' for table in SCHEMA_ONLY)
    def loader(self,conf,game_image):
        password=secrets.token_hex(28)
        self.query(f"CREATE USER 'cache_reader'@'%' IDENTIFIED BY '{password}'; GRANT SELECT ON peq.* TO 'cache_reader'@'%';")
        conn=conf['server']['database'];conn.update(host=self.name,port=3306,db='peq',username='cache_reader',password=password)
        conf['server']['content_database']=dict(conn)
        conf['server'].setdefault('directories',{}).update(shared_memory='/runtime/shared/',logs='/runtime/logs/')
        cfg=self.work/'eqemu_config.json';cfg.write_text(json.dumps(conf));cfg.chmod(0o600)
        try:
            with (self.work/'loader.log').open('xb') as log:
                subprocess.run(['docker','run','--rm','--pull','never','--network',self.network,'--user','0','--mount','type=bind,src='+str(self.work)+',dst=/runtime',
                    '--workdir','/runtime','--entrypoint','/opt/nightcap/bin/shared_memory',game_image,'items'],stdout=log,stderr=subprocess.STDOUT,check=True,timeout=300)
            check_loader_log(self.work/'loader.log')
        finally:cfg.unlink(missing_ok=True)
    def close(self):
        # Labels AND immutable IDs must match; never use a wildcard or active service.
        if self.container_id:
            state=self.inspect('container',self.container_id)
            assert state['Id']==self.container_id and state['Name']=='/'+self.name and state['Config']['Labels'].get(LABEL)==self.pin
            self.command(['docker','rm','-f',self.container_id])
        if self.network_id:
            network=self.inspect('network',self.network_id)
            assert network['Id']==self.network_id and network['Name']==self.network and network['Labels'].get(LABEL)==self.pin and not network['Containers']
            self.command(['docker','network','rm',self.network_id])
        # Keep public dump/cache/datadir/logs as evidence on archive; no recursive deletion.
