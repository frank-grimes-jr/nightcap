"""Closed-admission main/OVH AA release. Keep personal data and backups on the host."""
import datetime
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
import native_image as native
import world_start

S=Path(__file__).resolve().parent
INPUTS=S/'inputs-v2.json'
ROOT=native.ROOT
DATA=ROOT/'data/server'
PUBLIC=ROOT/'data/public/channel.json'
PREVIOUS=S.parent/'item-attunement-all-20261204-v1'
OLD_CHANNEL='0102cc8e0a8d9eee2e9e7881d50676b0d3f0c9a9480611429f81a0a3adb4da2c'
NEW_CHANNEL='d0ee777df25d13b3226b17e385473739d11e5dd401076f1cffae763f2ad756ac'
SERVICES=('db','web','tunnel')
QUESTS={'global_player.lua':'quests/global/global_player.lua','multiclass.pl':'plugins/multiclass.pl'}
sha=native.sha

def read(p):return json.loads(p.read_bytes())

def save(name,data):
    with (S/(name+'.json')).open('x') as f:
        json.dump(data,f,indent=2);f.flush();os.fsync(f.fileno())
    print(name,flush=True)

def load(path,name):
    s=importlib.util.spec_from_file_location(name,path)
    mod=importlib.util.module_from_spec(s);s.loader.exec_module(mod)
    return mod

def check_bundle():
    for name,v in read(INPUTS).items():
        file=S/name
        assert file.resolve().is_relative_to(S) and sha(file)==v,name
    assert sha(PREVIOUS/'release.py')=='9b416e960a5eea9638de982c4a8da39ae0f53cf8865a6521d6cc2148a659d763'
    for name,pin in read(PREVIOUS/'manifest.json')['helpers'].items():assert sha(Path(name))==pin
    assert sha(stock_path)=='58fb42402042c1e516d31f7d85704473259b21eb2ef2bbec3d40045c13c5bd94'

def services():return {k:r.compact(k) for k in SERVICES}

def digest(data):return hashlib.sha256(json.dumps(data,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def install(src,target,before,after):
    assert target.is_file() and not target.is_symlink()
    assert sha(target)==before and sha(src)==after
    st=target.stat()
    temp=None
    try:
        with tempfile.NamedTemporaryFile(dir=target.parent,delete=False) as f:
            temp=Path(f.name)
            with src.open('rb') as stream:shutil.copyfileobj(stream,f,1024*1024)
            os.fchown(f.fileno(),st.st_uid,st.st_gid);os.fchmod(f.fileno(),st.st_mode & 0o777)
            f.flush();os.fsync(f.fileno())
        assert sha(temp)==after
        os.replace(temp,target)
    finally:
        if temp:temp.unlink(missing_ok=True)

def cache(directory,target):
    (directory/'shared').mkdir(parents=True,mode=0o700)
    (directory/'logs').mkdir(mode=0o700)
    config=read(ROOT/'private/eqemu_config.json')
    config['server'].setdefault('directories',{}).update(shared_memory='/runtime/shared/',logs='/runtime/logs/')
    path=directory/'eqemu_config.json'
    network,=r.state('db')['NetworkSettings']['Networks']
    try:
        with path.open('x') as f:json.dump(config,f)
        cmd=['docker','run','--rm','--network',network,'--user','0','-v',str(directory)+':/runtime',
             '--workdir','/runtime','--entrypoint','/opt/nightcap/bin/shared_memory',target,'items','spells']
        with (directory/'loader.log').open('x') as f:subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=420)
    finally:path.unlink(missing_ok=True)
    return {k:sha(directory/'shared'/k) for k in ('items','spells')}

def quests(side):
    records=read(S/'quest-manifest.json')['files']
    return {rel:records[name][side] for name,rel in QUESTS.items()}

def assert_scripts(side):
    for rel,pin in quests(side).items():assert sha(DATA/rel)==pin,rel

def recall():
    query="""SELECT a.id,a.first_rank_id,r.spell,s.name,s.teleport_zone,s.effectid1
FROM aa_ability a JOIN aa_ranks r ON a.first_rank_id=r.id JOIN spells_new s ON s.id=r.spell
WHERE a.id IN (331,2220) ORDER BY a.id"""
    values=old.sql(query).strip().splitlines()
    assert values==['331\t1000\t5824\tOrigin\t\t322','2220\t22200\t42604\tAncient Attunement\tecommons\t83']
    return {'family':2220,'rank':22200,'spell':42604,'destination':'ecommons','origin_family':331}

def assert_images(target):
    base=r.image_hashes(native.BASE)
    assert base=={**read(PREVIOUS/'manifest.json')['base_hashes'],'bin/zone':read(PREVIOUS/'manifest.json')['binaries']['zone']}
    expected={**base,**{'bin/'+k:v for k,v in native.BINS.items()}}
    assert r.image_hashes(target)==expected
    return {k[4:]:v for k,v in expected.items() if k.startswith('bin/')}

def prepare():
    target=read(S/'image.json')['target']
    bins=assert_images(target)
    assert r.compact('game')['image_id']==native.BASE and r.compact('gateway')['running']
    assert sha(PUBLIC)==OLD_CHANNEL
    assert_scripts('before')
    for name,rel in QUESTS.items():assert sha(S/'quests'/name)==quests('candidate')[rel]
    op.p.startup.startup_guards()
    old.contract()
    recall()
    r.closed_ports()
    m=read(S/'quest-manifest.json')
    original=op.h.caches()
    assert original==m['caches']
    # Verify candidate loader ABI and current PEQ before stopping player access.
    fresh=cache(S/'before-cache',target)
    assert fresh==original,('Baseline cache reproduction differs',fresh,original)
    assert shutil.disk_usage(ROOT).free>700*1024**2
    assert shutil.disk_usage(S).free>3*1024**3
    current=r.runtime()
    assert all(current[k]==v for k,v in quests('before').items())
    save('prepared',dict(input_hash=sha(INPUTS),services=services(),game=r.compact('game'),gateway=r.compact('gateway'),
         target=target,bins=bins,rules=old.rules_digest(),scripts_before=digest(current),
         scripts_after=digest({**current,**quests('candidate')}),caches=original,players=op.a.prior.players()))

def closed():assert not r.compact('gateway')['running']

def startup(target):
    closed()
    r.select(target)
    r.compose('up','-d','--no-deps','game')
    deadline=time.monotonic()+600
    ident=None
    while time.monotonic()<deadline:
        closed();st=r.state('game');state=st['State']
        assert st['Image']==target and st['RestartCount']==0
        assert state['Running'] and not state['OOMKilled'] and not state['Restarting']
        identity=(st['Id'],state['StartedAt'])
        if ident is None:ident=identity
        assert ident==identity
        if state.get('Health',{}).get('Status')=='healthy':
            probe=subprocess.run(['docker','exec',st['Id'],'python3','-c',
               "import sys;sys.path.insert(0,'/opt/nightcap');import start;start.health()"],capture_output=True,timeout=25)
            if probe.returncode==0 and op.a.prior.players()==0:return state['StartedAt']
        time.sleep(3)
    raise RuntimeError('World readiness deadline reached')

def world(pid,target,started):
    raw=subprocess.check_output(['docker','exec','-i',pid,'python3','-'],input=(S/'world_start.py').read_bytes())
    return world_start.anchor(started,json.loads(raw),target)

def identities():
    code="""from pathlib import Path
import json
rows=[]
for p in Path('/proc').glob('[0-9]*'):
 try:
  exe=(p/'exe').readlink()
  if exe.parent==Path('/opt/nightcap/bin'):rows.append([exe.name,int(p.name),(p/'stat').read_text().rsplit(')',1)[1].split()[19]])
 except (ProcessLookupError,FileNotFoundError):pass
print(json.dumps(sorted(rows)))"""
    return json.loads(r.out('docker','exec',r.state('game')['Id'],'python3','-c',code))

def live(p,generated):
    result=r.running(p['target'],p['bins'])
    assert old.rules_digest()==p['rules'] and services()==p['services']
    assert digest(r.runtime())==p['scripts_after']
    assert op.h.caches()==generated
    old.contract()
    op.base.health();r.closed_ports()
    return result

def activate():
    from content_operator import apply_closed, protected, production_sql
    import cache_verify
    p=read(S/'prepared.json')
    assert p['input_hash']==sha(INPUTS) and p['bins']==assert_images(p['target'])
    assert p['services']==services() and r.compact('game')==p['game'] and r.compact('gateway')==p['gateway']
    assert old.rules_digest()==p['rules'] and sha(PUBLIC)==OLD_CHANNEL
    assert digest(r.runtime())==p['scripts_before'] and op.h.caches()==p['caches']
    op.p.startup.startup_guards()
    assert shutil.disk_usage(ROOT).free>700*1024**2 and shutil.disk_usage(S).free>3*1024**3
    assert sha(S/'client/channel.json')==NEW_CHANNEL
    assert sha(S/'client/publish.py')=='291811c70ff9935eb79ca371f92b93e18d6c35ae3d5c92133b63be1467289b8e'
    save('started',dict(utc=now(),players=op.a.prior.players()))
    r.compose('stop','gateway');closed()
    time.sleep(125)
    deadline=time.monotonic()+180
    while op.a.prior.players():
        assert time.monotonic()<deadline,'Waiting for player drain'
        time.sleep(3)
    op.p.startup.startup_guards()
    start=time.monotonic();r.compose('stop','-t','90','game')
    elapsed=time.monotonic()-start;state=r.state('game')['State']
    assert not state['Running'] and not state['OOMKilled'] and state['ExitCode']==0 and elapsed<70
    closed();save('stopped',dict(seconds=elapsed))
    old.BACKUP_ROOT=Path('/mnt/archive/thj-aa-stopped-20261205')
    backup=old.backup_database()
    assert backup['gzip_integrity'] and sha(Path(backup['path']))==backup['sha256'];save('backup',backup)
    saved=op.a.prior.saved();expected=op.base.boot_state(saved)
    market=op.p.market.market()
    owned=protected(production_sql);aa=old.aa_state()
    save('protected',dict(expected=expected,market=market,owned=owned,aa=aa))
    rollback=S/'previous-files';rollback.mkdir(mode=0o700)
    for name,rel in QUESTS.items():shutil.copy2(DATA/rel,rollback/name)
    save('content',apply_closed(S))
    generated=cache(S/'after-cache',p['target'])
    assert all(generated[k]!=v for k,v in p['caches'].items())
    changes=cache_verify.compare(S/'before-cache/shared',S/'after-cache/shared')
    save('cache-result',dict(hashes=generated,changes=changes))
    for k,pin in generated.items():install(S/'after-cache/shared'/k,DATA/'shared'/k,p['caches'][k],pin)
    for name,rel in QUESTS.items():install(S/'quests'/name,DATA/rel,quests('before')[rel],quests('candidate')[rel])
    assert op.a.prior.saved()==saved and old.aa_state()==aa and old.rules_digest()==p['rules']
    assert digest(r.runtime())==p['scripts_after'] and op.h.caches()==generated
    started=startup(p['target'])
    runtime=live(p,generated);assert started==runtime['started_at']
    assert op.a.prior.saved()==expected and protected(production_sql)==owned and old.aa_state()==aa
    pid=r.state('game')['Id']
    anchor=world(pid,p['bins']['world'],started)
    rotation=op.p.market.verify_market(market,anchor['world_started'])
    assert world(pid,p['bins']['world'],started)==anchor
    rows=identities();time.sleep(18);assert rows==identities()
    closed();save('verified-closed',dict(anchor=anchor,rotation=rotation,processes=rows,errors=runtime['errors']))
    subprocess.run(['python3',str(S/'client/publish.py'),'--activate-closed'],check=True,timeout=240)
    assert sha(PUBLIC)==NEW_CHANNEL and closed() is None
    assert old.aa_state()==aa and r.compact('game')['started_at']==started
    save('opening',dict(utc=now(),image=p['target']))
    try:
        r.compose('up','-d','--no-deps','--wait','--wait-timeout','90','gateway')
        assert r.compact('gateway')['running'] and live(p,generated)['started_at']==started
        assert rows==identities()
        save('deployed',dict(utc=now(),source='32313f239e7a385b71d6095b8b42b5d07689904a',image=p['target'],
            binaries=native.BINS,channel_sha256=sha(PUBLIC),signed_release=2026120501,workers=12,errors=runtime['errors'],
            caches=generated,backup_sha256=backup['sha256'],unchanged_closed_player_state=True,gateway_open=True,
            market_epoch_before=rotation['before'][2],market_epoch_after=rotation['after'][2],quests=quests('candidate'),recall=recall()))
    except BaseException:
        r.compose('stop','gateway')
        closed()
        save('held-after-opening',dict(utc=now(),player_progress_may_have_resumed=True))
        raise

def verify():
    p=read(S/'prepared.json');dep=read(S/'deployed.json')
    assert r.compact('gateway')['running'] and sha(PUBLIC)==NEW_CHANNEL
    current=live(p,dep['caches'])
    assert current['started_at']==read(S/'verified-closed.json')['anchor']['container_started']
    assert identities()==read(S/'verified-closed.json')['processes']
    print(json.dumps(dep),flush=True)

def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()

if __name__=='__main__':
    import fcntl
    assert __debug__
    os.umask(0o077)
    stock_path=Path('/opt/nightcap/releases/stock-worn-atk-20261113-v1/release.py')
    check_bundle()
    op=load(stock_path,'stock');op.initialize();r=op.r
    old=load(PREVIOUS/'release.py','previous');old.op=op;old.r=r;old.sql=op.op.sql
    old.save=op.p.save
    op.base.EVIDENCE=S/'boot-state';op.base.EVIDENCE.mkdir(exist_ok=True)
    with (ROOT/'.deployment.lock').open('a') as lock,open('/var/lock/nightcap-gm.lock','a') as gm:
        # The independent item release shares these locks. Wait for its preflight
        # before reading a baseline; activation always revalidates without waiting.
        deadline=time.monotonic()+(900 if sys.argv[1]=='prepare' else 0)
        while True:
            try:
                for f in (lock,gm):fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
                break
            except BlockingIOError:
                for f in (gm,lock):fcntl.flock(f,fcntl.LOCK_UN)
                if time.monotonic()>=deadline:raise
                time.sleep(5)
        assert not (ROOT/'private/gm-maintenance.json').exists() and old.sql("SELECT IS_FREE_LOCK('nightcap_gm_writes')").strip()=='1'
        {'prepare':prepare,'activate':activate,'verify':verify}[sys.argv[1]]()

