"""Combined zone/item operator. Package and review before any production action."""
import gzip
import subprocess
import hashlib
import importlib.util
import json
import os
import re
import shutil
import sys
import time
from pathlib import Path

STAGE = Path(__file__).resolve().parent
ROOT = Path('/opt/nightcap/deploy/production')
ACTIVE = STAGE/'evidence'/'activation'
OLD = Path('/opt/nightcap/releases/stock-worn-atk-20261113-v1/release.py')
APPROVAL = STAGE/'preflight.json'
BACKUP_ROOT = Path('/mnt/archive/classic-balance-20261204')
from content import Policy, cache_check
from isolated import Fixture, TABLES, SCHEMA_ONLY, bounds
RECOVERY = False

def read(path):
    return json.loads(path.read_bytes())

def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()

def rules_digest():
    values=sql('SELECT ruleset_id,rule_name,rule_value FROM rule_values ORDER BY ruleset_id,rule_name')
    return hashlib.sha256(values.encode()).hexdigest()

def image():
    tag='nightcap-game:'+STAGE.name
    r.call('docker','tag',m['image'],tag+'-base')
    context=archive_work()/'image';context.mkdir(mode=0o700)
    (context/'bin').mkdir(mode=0o700);shutil.copy2(STAGE/'bin/zone',context/'bin/zone')
    (context/'Dockerfile').write_text('FROM '+tag+'-base\nCOPY --chmod=0755 bin/ /opt/nightcap/bin/\n')
    (context/'.dockerignore').write_text('*\n!Dockerfile\n!bin\n!bin/world\n!bin/zone\n')
    r.call('docker','build','--network','none','--pull=false','-t',tag,str(context))
    value=r.out('docker','image','inspect','--format','{{.Id}}',tag).strip()
    assert r.image_hashes(value)=={**m['base_hashes'],**{'bin/'+k:v for k,v in m['binaries'].items()}}
    for name in m['binaries']:
        assert 'not found' not in r.out('docker','run','--rm','--network','none','--entrypoint','ldd',value,'/opt/nightcap/bin/'+name)
    r.call('docker','run','--rm','--network','none','--entrypoint','python3',value,'-c','import sys;sys.path.insert(0,"/opt/nightcap");import start;start.validate_native()')
    r.call('docker','run','--rm','--network','none','--entrypoint','/opt/nightcap/bin/loginserver',value,'--nightcap-crypto-self-test')
    return value

def verify(candidate,pre):
    bins={k[4:]:v for k,v in m['base_hashes'].items() if k.startswith('bin/')}
    if candidate!=m['image']:bins.update(m['binaries'])
    runtime=r.running(candidate,bins)
    assert not any(runtime['errors'].values()) and runtime['restart_count']==0
    assert sum(x[0]=='zone' for x in runtime['processes'])==12
    assert rules_digest()==pre['rules_digest']
    expected_caches=dict(pre['caches'])
    if candidate!=m['image']:expected_caches['items']=pre['rehearsal']['items_sha256']
    assert op.h.caches()==expected_caches and op.h.publication()==pre['publication']
    assert outside()==pre['outside']
    policy.verify(sql, 'before' if candidate==m['image'] else 'after')
    assert r.runtime()==pre['runtime_files']
    assert all(r.compact(n)==m['services'][n] for n in ('db','web','tunnel'))
    op.base.health()
    contract()
    r.closed_ports()
    return runtime


def contract():
    checks=read(STAGE/'runtime-contract.json')
    result={}
    for family,entries in checks.items():
        assert family in ('schema','content') and entries
        query='SET SESSION group_concat_max_len=1048576; SET SESSION max_session_mem_used=134217728; START TRANSACTION READ ONLY;\n'
        query+=';\n'.join(row['sql'] for row in entries)+';\nROLLBACK;'
        values=sql(query).strip().splitlines()
        assert len(values)==len(entries), 'Unexpected compiled contract result count'
        for row,value in zip(entries,values,strict=True):
            assert value==row['expected'], 'Compiled contract: '+family+'/'+row['label']
        result[family]=len(entries)
    # Preserve the inherited Lantern check while using the current compiled
    # dungeon contract, which includes the November 27 Cazic tuning.
    return dict(dungeon=result,lantern=op.p.a.prior.check_content(enabled=1))

def deploy(allow_admission_drain=False):
    assert not ACTIVE.exists() and r.image_hashes(m['image'])==m['base_hashes']
    assert all(r.compact(k)==v for k,v in m['services'].items())
    assert sha(ROOT/'data/public/channel.json')==m['channel']
    op.p.startup.startup_guards()
    approved=read(APPROVAL)
    assert approved['result']=='PASS' and approved['manifest']==sha(STAGE/'manifest.json')
    assert approved['baseline']==m['image'] and approved['binaries']==m['binaries']
    target=approved['candidate']
    assert r.image_hashes(target)=={**m['base_hashes'],**{'bin/'+k:v for k,v in m['binaries'].items()}}
    assert shutil.disk_usage(ROOT).free>=1536*1024**2, 'Insufficient release/backup headroom'
    pre=dict(caches=op.h.caches(),publication=op.h.publication(),rules_digest=rules_digest(),runtime_files=r.runtime(),outside=outside(),rehearsal=approved['rehearsal'])
    assert pre['caches']==m['caches']
    assert pre['runtime_files']==approved['runtime_files']
    verify(m['image'],pre)
    assert op.a.prior.players()==0, 'Wait for players to log out before maintenance'
    ACTIVE.mkdir(parents=True,mode=0o700)
    save(ACTIVE/'started.json',dict(source=m['source'],image=target,players=op.a.prior.players(),**pre))
    game_transition=False
    try:
        r.compose('stop','gateway')
        assert not r.compact('gateway')['running']
        time.sleep(125)
        deadline=time.monotonic()+180
        while op.a.prior.players():
            assert time.monotonic()<deadline,'World did not drain'
            time.sleep(3)
        assert not r.compact('gateway')['running'] and rules_digest()==pre['rules_digest']
        op.p.startup.startup_guards()
        stopping=time.monotonic()
        game_transition=True
        r.compose('stop','-t','90','game')
        stop_seconds=time.monotonic()-stopping
        state=r.state('game')['State']
        assert not state['Running'] and not state['OOMKilled'] and state['ExitCode']==0 and stop_seconds<70, 'Game did not stop before supervisor forced-exit boundary'
        save(ACTIVE/'stopped.json',dict(seconds=stop_seconds,state=state))
        saved=op.a.prior.saved()
        market=op.p.market.market()
        r.STAGE=op.base.EVIDENCE=ACTIVE
        backup=backup_database()
        assert backup['gzip_integrity'] and sha(Path(backup['path']))==backup['sha256']
        save(ACTIVE/'backup.json',backup)
        assert shutil.disk_usage(ROOT).free>=1024**3, 'Insufficient post-backup headroom'
        expected=op.base.boot_state(saved)
        assert saved==op.a.prior.saved() and rules_digest()==pre['rules_digest']
        assert not r.state('game')['State']['Running'] and not r.compact('gateway')['running']
        aa=aa_ownership()
        policy.verify(sql,'before')
        sql((STAGE/'forward.sql').read_text())
        policy.verify(sql,'after')
        assert outside()==pre['outside'] and aa_ownership()==aa
        assert saved==op.a.prior.saved()
        save(ACTIVE/'content-applied.json',dict(policy=sha(STAGE/'item-policy.json'),aa_ownership=aa))
        r.select(target)
        r.compose('up','-d','--no-deps','--wait','--wait-timeout','240','game')
        runtime=verify(target,pre)
        assert op.a.prior.saved()==expected
        rotation=op.p.market.verify_market(market,runtime['started_at'])
        save(ACTIVE/'verified-closed.json',dict(started_at=runtime['started_at'],market=rotation))
        assert not r.compact('gateway')['running']
        assert aa_ownership()==aa
        stable_workers(target)
        verify(target,pre)
        save(ACTIVE/'opening.json',dict(source=m['source'],image=target))
        r.compose('up','-d','--no-deps','--wait','--wait-timeout','60','gateway')
        assert r.compact('gateway')['running']
        assert verify(target,pre)['started_at']==runtime['started_at']
        stable_workers(target)
        save(ACTIVE/'deployed.json',dict(source=m['source'],image=target,workers=12,rules_digest=pre['rules_digest'],backup=backup['sha256'],gateway_open=True,binaries=m['binaries'],errors=runtime['errors'],item_cache=pre['rehearsal'],aa_ownership=aa))
    except BaseException:
        # A stop/select/open command can succeed before its acknowledgement
        # fails. Keep admissions closed until the receipts and actual runtime
        # are inspected; never infer safety from an unchanged container alone.
        if game_transition and not (ACTIVE/'opening.json').exists():
            # Admission drain completed, game shutdown began, and access was
            # never opened: stop a failed boot without touching player data.
            op.h.hold(ACTIVE)
        else:
            # A drain may still contain clients, or opening may have admitted
            # them. Close access only; never force a runtime stop here.
            try:
                r.compose('stop','gateway')
                assert not r.compact('gateway')['running']
            finally:
                save(ACTIVE/'held-access.json',dict(game_transition=game_transition,
                    opening_attempted=(ACTIVE/'opening.json').exists()))
        raise


def backup_database():
    # Called only after the authenticated whole-game stop, never through world RPC.
    assert not r.state('game')['State']['Running'] and not r.compact('gateway')['running']
    folder=BACKUP_ROOT
    folder.mkdir(mode=0o700,exist_ok=True)
    size=int(sql("SELECT COALESCE(SUM(data_length),0) FROM information_schema.tables WHERE table_schema='peq'").strip())
    assert shutil.disk_usage(folder).free>size+512*1024**2
    path=folder/(time.strftime('%Y%m%dT%H%M%SZ',time.gmtime())+'-peq.sql.gz')
    with path.open('xb') as raw, gzip.GzipFile(fileobj=raw,mode='wb',compresslevel=2) as gz:
        command=['docker','compose','exec','-T','db','mariadb-dump',
                 '--defaults-extra-file=/run/secrets/db_backup_config','--single-transaction',
                 '--quick','--routines','--events','--triggers','--hex-blob','peq']
        with subprocess.Popen(command,cwd=ROOT,stdout=subprocess.PIPE) as proc:
            shutil.copyfileobj(proc.stdout,gz,1024*1024)
            assert proc.wait()==0, 'Stopped backup failed'
    with gzip.open(path,'rb') as gz:
        found=False
        for line in gz:found |= b'CREATE TABLE `character_data`' in line
    assert found
    return dict(path=str(path),sha256=sha(path),gzip_integrity=True)


def outside():
    return op.a.prior.digest('items','id NOT IN ('+','.join(map(str,policy.ids))+')')

def aa_ownership():
    # Ownership is preserved, never required to be empty.
    return op.a.prior.digest('character_alternate_abilities')

def worker_identity():
    code="""import hashlib,json
from pathlib import Path
rows=[]
for proc in Path('/proc').glob('[0-9]*'):
 try:
  if str((proc/'exe').readlink())=='/opt/nightcap/bin/zone':
   with (proc/'exe').open('rb') as f:pin=hashlib.file_digest(f,'sha256').hexdigest()
   rows.append([int(proc.name),(proc/'stat').read_text().split()[21],pin])
 except (FileNotFoundError,ProcessLookupError):pass
print(json.dumps(sorted(rows)))
"""
    return json.loads(r.out('docker','exec',r.state('game')['Id'],'python3','-c',code))

def stable_workers(candidate):
    bins={k[4:]:v for k,v in m['base_hashes'].items() if k.startswith('bin/')}
    if candidate!=m['image']:bins.update(m['binaries'])
    first=r.running(candidate,bins);workers=worker_identity();time.sleep(15);second=r.running(candidate,bins)
    assert len(workers)==12 and workers==worker_identity() and all(row[2]==bins['zone'] for row in workers)
    for row in (first,second):
        assert not any(row['errors'].values()) and row['restart_count']==0
        assert sum(p[0]=='zone' for p in row['processes'])==12
    assert first['processes']==second['processes'] and first['started_at']==second['started_at']
    return second

def archive_work():
    path=BACKUP_ROOT/STAGE.name
    assert not BACKUP_ROOT.is_symlink() and not path.is_symlink()
    assert path.resolve().parent==BACKUP_ROOT.resolve()
    return path

def headroom():
    tables=','.join("'"+t+"'" for t in (*TABLES,*SCHEMA_ONLY))
    clone=int(sql("SELECT COALESCE(SUM(data_length+index_length),0) FROM information_schema.tables WHERE table_schema='peq' AND table_name IN ("+tables+");").strip())
    needed=bounds((STAGE/'bin/zone').stat().st_size,clone,(ROOT/'data/server/shared/items').stat().st_size)
    assert shutil.disk_usage(ROOT).free>=needed['root'],'Insufficient measured root headroom'
    assert shutil.disk_usage('/mnt/archive').free>=needed['archive'],'Insufficient measured archive headroom'
    return dict(required=needed,root_free=shutil.disk_usage(ROOT).free,archive_free=shutil.disk_usage('/mnt/archive').free,clone_estimate=clone)

def rehearsal():
    db_image=r.state('db')['Image']
    assert db_image==m['services']['db']['image_id']
    work=archive_work();work.parent.mkdir(mode=0o700,exist_ok=True)
    assert not work.exists();work.mkdir(mode=0o700)
    fixture=Fixture(work/'fixture',db_image,sha(STAGE/'manifest.json'),ROOT)
    try:
        fixture.start();fixture.copy_public();policy.verify(fixture.query,'before')
        for action,state in [('forward','after'),('forward','after'),('rollback','before'),('forward','after')]:
            fixture.query((STAGE/(action+'.sql')).read_text());policy.verify(fixture.query,state)
        fixture.loader(read(ROOT/'private/eqemu_config.json'),m['image'])
        result=cache_check(ROOT/'data/server/shared/items',work/'fixture/shared/items',m['layout'],policy)
        save(STAGE/'rehearsal.json',dict(**result,db_image=db_image,work=str(work),public_tables=list(TABLES),schema_only=list(SCHEMA_ONLY)))
        return result
    finally:fixture.close()


def preflight():
    assert not APPROVAL.exists() and not ACTIVE.exists(), 'Inspect existing evidence; no replay'
    assert all(r.compact(k)==v for k,v in m['services'].items())
    assert r.image_hashes(m['image'])==m['base_hashes']
    assert op.h.caches()==m['caches'] and sha(ROOT/'data/public/channel.json')==m['channel']
    reserve=headroom()
    op.p.startup.startup_guards();contract();op.base.health()
    policy.verify(sql,'before');prior=outside()
    preserved=dict(caches=op.h.caches(),publication=op.h.publication(),runtime=r.runtime(),rules=rules_digest())
    result=rehearsal();assert outside()==prior;policy.verify(sql,'before')
    target=image()
    assert all(r.compact(k)==v for k,v in m['services'].items())
    assert preserved==dict(caches=op.h.caches(),publication=op.h.publication(),runtime=r.runtime(),rules=rules_digest())
    assert outside()==prior;policy.verify(sql,'before')
    approval=dict(result='PASS',manifest=sha(STAGE/'manifest.json'),baseline=m['image'],candidate=target,
                  binaries=m['binaries'],runtime_files=r.runtime(),rehearsal=result,headroom=reserve)
    save(APPROVAL,approval)
    return approval

def recover_rollback():
    """Fresh stopped-state recovery; never replay activation or restore player data."""
    global ACTIVE
    original=ACTIVE
    previous_runtime_stage=getattr(r,'STAGE',None)
    previous_evidence=getattr(op.base,'EVIDENCE',None)
    assert (original/'started.json').exists() and not (original/'deployed.json').exists()
    assert not r.compact('gateway')['running'] and not r.state('game')['State']['Running']
    # No world RPC against a stopped runtime. A confirmed drain+clean stop receipt
    # proves the pre-opening state; an attempted opening requires separate review.
    assert (original/'stopped.json').exists() and not (original/'opening.json').exists()
    prior=read(original/'started.json');approved=read(APPROVAL)
    assert approved['manifest']==sha(STAGE/'manifest.json')
    ACTIVE=STAGE/'evidence/recovery';ACTIVE.mkdir(mode=0o700)
    r.STAGE=op.base.EVIDENCE=ACTIVE
    save(ACTIVE/'started.json',dict(reason='pre-opening stopped-state rollback',source=m['source']))
    try:
        assert rules_digest()==prior['rules_digest'] and outside()==prior['outside']
        assert op.h.publication()==prior['publication'] and r.runtime()==prior['runtime_files']
        saved=op.a.prior.saved();market=op.p.market.market();aa=aa_ownership()
        backup=backup_database();save(ACTIVE/'backup.json',backup)
        policy.verify(sql,'either');sql((STAGE/'rollback.sql').read_text());policy.verify(sql,'before')
        assert outside()==prior['outside'] and aa_ownership()==aa and op.a.prior.saved()==saved
        expected=op.base.boot_state(saved)
        r.select(m['image']);r.compose('up','-d','--no-deps','--wait','--wait-timeout','240','game')
        runtime=verify(m['image'],prior);stable_workers(m['image'])
        assert op.a.prior.saved()==expected and aa_ownership()==aa
        rotation=op.p.market.verify_market(market,runtime['started_at'])
        # Recovery stays closed for independent review; no automatic admission.
        save(ACTIVE/'verified-closed.json',dict(image=m['image'],market=rotation,backup=backup['sha256']))
    except BaseException:
        op.h.hold(ACTIVE)
        raise
    finally:
        ACTIVE=original
        r.STAGE=previous_runtime_stage
        op.base.EVIDENCE=previous_evidence

def initialize():
    global m,op,r,sql,save,policy
    assert __debug__, 'Assertions must remain enabled'
    m=read(STAGE/'manifest.json')
    assert re.fullmatch('[0-9a-f]{40}',m['source'])
    required={'release.py','content.py','isolated.py','build.json','bin/zone','runtime-contract.json','item-policy.json','migration.json','forward.sql','rollback.sql'}
    assert set(m['files'])==required and set(m['binaries'])=={'zone'}
    for name,pin in m['files'].items():assert sha(STAGE/name)==pin,name
    assert m['base_hashes']['bin/zone']=='cc1dfc09331f9fc91e18d9c73579c5a9bbf915bf7fb32bef77e36889d5d8920c'
    assert m['image']=='sha256:675eb952dd9e46ac3ab8562ab64009d5300ba45e21bae2e6144e236f9a296dbf'
    assert sha(OLD)==m['stock_operator']
    for path,pin in m['helpers'].items():assert sha(Path(path))==pin,path
    proof=read(STAGE/'build.json');assert proof['binaries']==m['binaries']
    assert proof['runtime_contract_sha256']==m['files']['runtime-contract.json']
    assert proof['baseline']['zone']==m['base_hashes']['bin/zone'] and m['binaries']['zone']==m['files']['bin/zone']
    migration=read(STAGE/'migration.json')
    assert migration['policy_sha256']==m['files']['item-policy.json']
    assert migration['files']=={name:m['files'][name] for name in ('forward.sql','rollback.sql')}
    policy=Policy(STAGE/'item-policy.json');assert migration['definitions']==len(policy.ids)
    spec=importlib.util.spec_from_file_location('stock',OLD);op=importlib.util.module_from_spec(spec);spec.loader.exec_module(op);op.initialize()
    r,sql,save=op.r,op.op.sql,op.p.save

if __name__=='__main__':
    import fcntl
    os.umask(0o077);initialize()
    with (ROOT/'.deployment.lock').open('a') as lock,open('/var/lock/nightcap-gm.lock','a') as gm:
        for handle in (lock,gm):fcntl.flock(handle,fcntl.LOCK_EX|fcntl.LOCK_NB)
        assert not (ROOT/'private/gm-maintenance.json').exists() and sql("SELECT IS_FREE_LOCK('nightcap_gm_writes')").strip()=='1'
        action=sys.argv[1]
        if action=='preflight':print(json.dumps(preflight()))
        elif action=='activate':deploy()
        elif action=='recover-rollback':recover_rollback()
        elif action=='verify':
            deployed=read(ACTIVE/'deployed.json');prior=read(ACTIVE/'started.json')
            assert r.compact('gateway')['running']
            assert verify(deployed['image'],prior)['started_at']==read(ACTIVE/'verified-closed.json')['started_at']
            stable_workers(deployed['image']);print(json.dumps(deployed))
        else:raise ValueError('Unknown action')
