"""Explicit Windows LocalDev adapter; no implicit production routing."""
import contextlib,datetime,gzip,hashlib,importlib.util,json,os,re,secrets,shutil,subprocess,time,uuid
from pathlib import Path
from content import Policy,cache_check
import preservation as keep
ROOT=Path('E:/EQ_Local_Dev/akk-stack');SERVICE='eqemu-server';DB='mariadb';OPTIONS='/run/local-secrets/client.cnf'
PUBLIC_TABLES=('items','rule_sets','rule_values','variables','logsys_categories','content_flags','zone')
SCHEMA_ONLY=('instance_list','discord_webhooks')
LOADER_ERRORS=rb'MySQL Error\s*\(|Database Error:|Failed to connect to database|Segmentation fault|core dumped|a native process exited|terminate called after throwing|SQL syntax|command denied to user|Table .+ doesn.t exist'

def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run(*args,data=None,stderr=None):return subprocess.check_output(list(map(str,args)),input=data,cwd=ROOT,timeout=900,stderr=stderr)
def compose(*args,data=None):return run('docker','compose',*args,data=data)
def state():
    cid=compose('ps','-aq',SERVICE).decode().strip();assert cid and '\n' not in cid
    return json.loads(run('docker','inspect',cid))[0]
def sql(query,db='peq'):
    assert db=='peq' or re.fullmatch('nightcap_balance_[0-9a-f]{12}',db)
    return compose('exec','-T',DB,'mariadb','--defaults-extra-file='+OPTIONS,'--batch','--raw','-N',db,data=query.encode()).decode().strip()
def initialize(stage,save):
    global STAGE,SAVE,ops
    STAGE=stage;SAVE=save
    spec=importlib.util.spec_from_file_location('local_common',STAGE/'common.py');ops=importlib.util.module_from_spec(spec);spec.loader.exec_module(ops)
    assert ops.LOCAL and ops.ROOT==ROOT and ops.SERVICE==SERVICE
    keep.sql=sql;keep.save=save

def policy():return Policy(STAGE/'item-policy.json')
def world(method):return ops.world(method)
def select(old,new):ops.atomic_pointer(old,new)
def select_current(allowed,new):
    text=ops.PTR.read_text();matches=re.findall(r'^    image: (.+)$',text,re.M);assert len(matches)==1 and matches[0] in allowed
    if matches[0]!=new:select(matches[0],new)
def rules():return digest('rule_values')
def digest(table,where='1=1'):
    assert re.fullmatch('[A-Za-z_][A-Za-z0-9_]*',table)
    columns=[l.split('\t')[0] for l in sql('SHOW COLUMNS FROM `'+table+'`').splitlines()]
    assert columns and all(re.fullmatch('[A-Za-z_][A-Za-z0-9_]*',c) for c in columns)
    rows=sorted(sql('SELECT SHA2(JSON_ARRAY('+','.join('`'+c+'`' for c in columns)+'),256) FROM `'+table+'` WHERE '+where).splitlines())
    return dict(rows=len(rows),sha256=hashlib.sha256('\n'.join(rows).encode()).hexdigest())
def outside():return digest('items','id NOT IN ('+','.join(map(str,policy().ids))+')')
def saved():return keep.saved_state()
def boot_state(before,prefix=''):
    previous=keep.save
    keep.save=lambda name,data:SAVE(prefix+name,data)
    try:return keep.boot_state(before)
    finally:keep.save=previous
def market():return keep.market()
def verify_market(before,started):return keep.verify_market(before,started)
def services():
    names=compose('config','--services').decode().splitlines();result={}
    for name in names:
        if name==SERVICE:continue
        cid=compose('ps','-aq',name).decode().strip()
        if cid:
            d=json.loads(run('docker','inspect',cid))[0]
            result[name]={'id':d['Id'],'image':d['Image'],'started':d['State']['StartedAt'],'running':d['State']['Running'],'restarts':d['RestartCount']}
    return result

def snapshot():
    patterns=json.loads((STAGE/'runtime-patterns.json').read_bytes())['patterns']
    assert set(patterns)=={'native','quest','database'} and all(isinstance(v,str) for v in patterns.values())
    result=json.loads(compose('exec','-T',SERVICE,'python3','-',data=(STAGE/'snapshot.py').read_bytes()))
    current=state();log=run('docker','logs','--since',current['State']['StartedAt'],current['Id'],stderr=subprocess.STDOUT)
    errors={key:len(re.findall(pattern.encode(),log,re.I)) for key,pattern in patterns.items()}
    assert not any(errors.values()),errors
    return result
def stable(expected):
    a=snapshot();time.sleep(15);b=snapshot()
    assert a['workers']==b['workers'] and len(a['workers'])==12 and all(x[2]==expected for x in a['workers'])
    return b

def contract():
    checks=json.loads((STAGE/'runtime-contract.json').read_bytes())
    for entries in checks.values():
        values=sql('SET SESSION group_concat_max_len=1048576; START TRANSACTION READ ONLY;\n'+';\n'.join(r['sql'] for r in entries)+';\nROLLBACK;').splitlines()
        assert values==[r['expected'] for r in entries]

def stop():
    began=time.monotonic();compose('stop','-t','90',SERVICE);s=state()['State']
    assert not s['Running'] and not s['OOMKilled'] and s['ExitCode']==0 and time.monotonic()-began<70

def start():compose('up','-d','--no-deps','--wait','--wait-timeout','300',SERVICE)
def hold_pre_native_failure():
    if (STAGE/'opening.json').exists():return False
    required=('stopped.json','admission-drained.json','locked-boot.json','prepared.json')
    if not all((STAGE/name).exists() for name in required):return False
    current=state();s=current['State']
    prepared=json.loads((STAGE/'prepared.json').read_bytes())
    if current['Image']!=prepared['image']:return False
    if not (s.get('Restarting') and s.get('Pid')==0 and s.get('ExitCode')==1 and not s.get('OOMKilled')):return False
    log=run('docker','logs','--since',s['StartedAt'],current['Id'],stderr=subprocess.STDOUT)
    if not (b'PermissionError' in log and b'eqemu_config.json' in log and b'validate' in log and b'start.py' in log):return False
    # No live process in the failed generation, after a recorded clean stop.
    again=state()
    if again['Id']!=current['Id'] or again['State']!=s:return False
    compose('stop','-t','15',SERVICE)
    stopped=state()['State']
    assert not stopped['Running'] and not stopped['Restarting'] and stopped['Pid']==0
    SAVE('held-pre-native.json',dict(container=current['Id'],image=current['Image'],log_sha256=hashlib.sha256(log).hexdigest(),state=stopped))
    return True

def hold(stop_if_empty):
    if stop_if_empty and hold_pre_native_failure():return
    if state()['State']['Running']:
        assert world('Lock')['status']=='complete' and world('IsLocked')
        if stop_if_empty and world('GetPlayerCount')==0:stop()

def check_locks():
    assert sql("SELECT IS_FREE_LOCK('nightcap_gm_writes')")=='1'
    assert not (ROOT/'private/gm-maintenance.json').exists()
@contextlib.contextmanager
def locks():
    assert os.name=='nt','This adapter only controls Windows LocalDev'
    import msvcrt
    with contextlib.ExitStack() as stack:
        for name in ('.classic-qa-release.lock','.deployment.lock','.nightcap-gm.lock'):
            f=stack.enter_context((ROOT/name).open('a+b'));f.seek(0);msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
        check_locks();yield

def backup():
    assert not state()['State']['Running']
    result=ops.backup()
    with gzip.open(result['path'],'rb') as f:
        assert any(b'CREATE TABLE `character_data`' in line for line in f)
    return dict(result,gzip_integrity=True)

def volume_command(code,args=()):
    game=state();assert not game['State']['Running']
    mount=next(x for x in game['Mounts'] if x['Destination']=='/srv/nightcap')
    spec=('type=volume,src='+mount['Name'] if mount['Type']=='volume' else 'type=bind,src='+mount['Source'])+',dst=/srv/nightcap'
    return run('docker','run','--rm','--network','none','--user','0','--mount',spec,'--entrypoint','python3',game['Image'],'-c',code,*args)

def lock_boot(expected):
    return json.loads(volume_command((STAGE/'boot_config.py').read_text(),('lock',expected)))

def ensure_locked_boot(receipt):
    volume_command((STAGE/'boot_config.py').read_text(),('verify',json.dumps(receipt)))

def restore_boot(receipt):
    assert world('IsLocked') and world('GetPlayerCount')==0
    compose('exec','-T','--user','0',SERVICE,'python3','-c',
            (STAGE/'boot_config.py').read_text(),'restore',json.dumps(receipt))


def image(m):
    context=STAGE/'image';context.mkdir();shutil.copyfile(STAGE/'zone',context/'zone')
    tag='nightcap-local:classic-balance-20261204';base=tag+'-base'
    run('docker','tag',m['base_image'],base);(context/'Dockerfile').write_text('FROM '+base+'\nCOPY --chmod=0755 zone /opt/nightcap/bin/zone\n')
    run('docker','build','--network','none','--pull=false','-t',tag,context)
    candidate=run('docker','image','inspect','--format','{{.Id}}',tag).decode().strip()
    for name,pin in dict(m['binaries'],zone=m['zone']).items():
        assert run('docker','run','--rm','--network','none','--entrypoint','sha256sum',candidate,'/opt/nightcap/bin/'+name).split()[0].decode()==pin
    assert b'not found' not in run('docker','run','--rm','--network','none','--entrypoint','ldd',candidate,'/opt/nightcap/bin/zone')
    return candidate

def clone_tables(db):
    assert re.fullmatch('nightcap_balance_[0-9a-f]{12}',db)
    for table in PUBLIC_TABLES+SCHEMA_ONLY:sql(f'CREATE TABLE {db}.{table} LIKE peq.{table}')
    sql('START TRANSACTION WITH CONSISTENT SNAPSHOT;\n'+'\n'.join(f'INSERT INTO {db}.{table} SELECT * FROM peq.{table};' for table in PUBLIC_TABLES)+'\nCOMMIT;')
    assert sql(';'.join(f'SELECT COUNT(*) FROM {db}.{table}' for table in SCHEMA_ONLY)+';').splitlines()==['0']*len(SCHEMA_ONLY)

def load_items(command,log):
    with log.open('xb') as stream:
        subprocess.run(command,cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT,timeout=900,check=True)
    assert not re.search(LOADER_ERRORS,log.read_bytes(),re.I),'Native item loader emitted errors; inspect retained loader.log'

def rehearsal(m):
    db='nightcap_balance_'+uuid.uuid4().hex[:12];user='balance_'+uuid.uuid4().hex[:12]
    work=STAGE/('rehearsal-'+db[-12:]);work.mkdir();(work/'shared').mkdir();(work/'logs').mkdir();cfg=work/'eqemu_config.json'
    sql('CREATE DATABASE '+db)
    try:
        clone_tables(db)
        p=policy();p.verify(sql,'before',db)
        for action,side in [('forward','after'),('forward','after'),('rollback','before'),('forward','after')]:
            sql((STAGE/(action+'.sql')).read_text(),db);p.verify(sql,side,db)
        password=secrets.token_hex(28);sql(f"CREATE USER '{user}'@'%' IDENTIFIED BY '{password}'; GRANT SELECT ON {db}.* TO '{user}'@'%';")
        conf=json.loads(compose('exec','-T',SERVICE,'cat','/srv/nightcap/eqemu_config.json'))
        conn=conf['server']['database'];conn.update(db=db,username=user,password=password);conf['server']['content_database']=dict(conn)
        conf['server'].setdefault('directories',{}).update(shared_memory='/runtime/shared/',logs='/runtime/logs/');cfg.write_text(json.dumps(conf))
        network,=state()['NetworkSettings']['Networks']
        load_items(['docker','run','--rm','--network',network,'--user','0','-v',str(work)+':/runtime','--workdir','/runtime','--entrypoint','/opt/nightcap/bin/shared_memory',m['base_image'],'items'],work/'loader.log')
        old=work/'old-items';run('docker','cp',state()['Id']+':/srv/nightcap/shared/items',old)
        assert sha(old)==m['cache']['items']
        return cache_check(old,work/'shared/items',m['layout'],p)
    finally:
        cfg.unlink(missing_ok=True);sql(f"DROP USER IF EXISTS '{user}'@'%'; DROP DATABASE {db};")
