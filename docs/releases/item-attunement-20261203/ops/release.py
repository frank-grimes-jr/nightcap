"""Deploy the approved Raid native-stat zone with preserved data and closed-admission checks."""
import fcntl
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
BACKUP_ROOT = Path('/mnt/archive/item-attunement-20261203')
ROLLBACK_MODE = False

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
    (STAGE/'Dockerfile').write_text('FROM '+tag+'-base\nCOPY --chmod=0755 bin/ /opt/nightcap/bin/\n')
    (STAGE/'.dockerignore').write_text('*\n!Dockerfile\n!bin\n!bin/world\n!bin/zone\n')
    r.call('docker','build','--network','none','--pull=false','-t',tag,str(STAGE))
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
    if ROLLBACK_MODE:
        assert sql("SELECT COUNT(*) FROM character_alternate_abilities WHERE aa_id=50001").strip()=="0", "Rollback discovered earned Item Attunement ownership"
    assert not any(runtime['errors'].values()) and runtime['restart_count']==0
    assert sum(x[0]=='zone' for x in runtime['processes'])==12
    assert rules_digest()==pre['rules_digest']
    assert op.h.caches()==pre['caches'] and op.h.publication()==expected_publication(pre)
    assert r.runtime()==pre['runtime_files']
    assert all(r.compact(n)==m['services'][n] for n in ('db','web','tunnel'))
    op.base.health()
    contract()
    r.closed_ports()
    return runtime


def contract():
    check_aa_content()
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
    assert sql("SELECT COUNT(*) FROM character_alternate_abilities WHERE aa_id=50001").strip()=="0", "Existing native AA ownership requires reviewed forward recovery"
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
    pre=dict(caches=op.h.caches(),publication=op.h.publication(),rules_digest=rules_digest(),runtime_files=r.runtime())
    assert pre['caches']==m['caches']
    assert pre['runtime_files']==approved['runtime_files']
    verify(m['image'],pre)
    assert allow_admission_drain or op.a.prior.players()==0, 'Wait for players to log out before maintenance'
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
        if ROLLBACK_MODE:
            assert not r.state('game')['State']['Running'] and not r.compact('gateway')['running']
            assert sql("SELECT COUNT(*) FROM character_alternate_abilities WHERE aa_id=50001").strip()=="0", "Rollback requires catalog-compatible recovery after an Item Attunement unlock"
        else:
            assert sql("SELECT COUNT(*) FROM character_alternate_abilities WHERE aa_id=50001").strip()=="0", "Existing native AA ownership appeared before code switch"
        r.select(target)
        r.compose('up','-d','--no-deps','--wait','--wait-timeout','240','game')
        runtime=verify(target,pre)
        assert op.a.prior.saved()==expected
        rotation=op.p.market.verify_market(market,runtime['started_at'])
        save(ACTIVE/'verified-closed.json',dict(started_at=runtime['started_at'],market=rotation))
        assert not r.compact('gateway')['running']
        publish_client()
        verify(target,pre)
        save(ACTIVE/'opening.json',dict(source=m['source'],image=target))
        r.compose('up','-d','--no-deps','--wait','--wait-timeout','60','gateway')
        assert r.compact('gateway')['running']
        assert verify(target,pre)['started_at']==runtime['started_at']
        save(ACTIVE/'deployed.json',dict(source=m['source'],image=target,workers=12,rules_digest=pre['rules_digest'],backup=backup['sha256'],gateway_open=True,binaries=m['binaries'],errors=runtime['errors']))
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


def rollback():
    global m,ACTIVE,APPROVAL,ROLLBACK_MODE
    assert sha(ROOT/'data/public/channel.json')==m['files']['client/channel.json'], "A later client release requires a reviewed preservation path"
    assert sql("SELECT COUNT(*) FROM character_alternate_abilities WHERE aa_id=50001").strip()=="0", "Earned Item Attunement requires a catalog-compatible forward recovery"
    deployed=read(ACTIVE/'deployed.json')
    assert r.compact('game')['image_id']==deployed['image']
    original=m
    current_hashes={**original['base_hashes'],**{'bin/'+k:v for k,v in original['binaries'].items()}}
    m={**original,'image':deployed['image'],'base_hashes':current_hashes,
       'binaries':{'zone':original['base_hashes']['bin/zone']},
       'channel':sha(ROOT/'data/public/channel.json'),
       'services':{k:r.compact(k) for k in original['services']}}
    ACTIVE=STAGE/'evidence/rollback'
    APPROVAL=STAGE/'rollback-preflight.json'
    assert not ACTIVE.exists() and not APPROVAL.exists()
    save(APPROVAL,dict(result='PASS',manifest=sha(STAGE/'manifest.json'),baseline=m['image'],
         candidate=original['image'],binaries=m['binaries'],runtime_files=r.runtime()))
    ROLLBACK_MODE=True
    try:
        deploy()
    finally:
        ROLLBACK_MODE=False



def expected_publication(pre):
    result=json.loads(json.dumps(pre['publication']))
    receipt=ACTIVE/'client-published.json'
    if receipt.exists():
        assert read(receipt)['channel_sha256']==m['files']['client/channel.json']
        result['channels']['channel.json']=m['files']['client/channel.json']
    return result

def check_aa_content():
    values=sql("SELECT COUNT(*) FROM aa_ability WHERE id=30202 OR first_rank_id=50001;"
               "SELECT COUNT(*) FROM aa_ranks WHERE id=50001 OR next_id=50001;"
               "SELECT COUNT(*) FROM aa_ranks WHERE title_sid=50001 OR desc_sid=50001 OR upper_hotkey_sid=50001 OR lower_hotkey_sid=50001;"
               "SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME IN ('inventory','character_data') AND ENGINE='InnoDB';"
               "SELECT COUNT(*) FROM information_schema.TRIGGERS WHERE TRIGGER_SCHEMA=DATABASE() AND EVENT_OBJECT_TABLE IN ('inventory','character_data');")
    assert values.strip().splitlines()==['0','0','0','2','0'], 'AA allocation or paid-training table contract drift'

def publish_client():
    assert not r.compact('gateway')['running']
    path=STAGE/'client/publish.py'
    spec=importlib.util.spec_from_file_location('item_attunement_client',path)
    publisher=importlib.util.module_from_spec(spec);spec.loader.exec_module(publisher)
    assert publisher.NEW==m['files']['client/channel.json'] and m['channel'] in (publisher.OLD,publisher.NEW)
    def snapshot():
        states={n:r.compact(n) for n in ('game','gateway','db','web','tunnel')}
        assert not states['gateway']['running'] and states['game']['running']
        assert all(states[n]==m['services'][n] for n in ('db','web','tunnel'))
        return states
    result=publisher.publish(STAGE/'client',ROOT/'data/public',snapshot)
    assert result['channel_sha256']==m['files']['client/channel.json'] and result['release']==2026120301
    save(ACTIVE/'client-published.json',result)


if __name__=='__main__':
    os.umask(0o077)
    m=read(STAGE/'manifest.json')
    assert __debug__ and re.fullmatch('[0-9a-f]{40}',m['source'])
    assert set(m['files'])=={'release.py','build.json','bin/zone','runtime-contract.json','client/publish.py','client/test_publish.py','client/channel.json','client/previous-channel.json','client/dbstr_us.txt'}
    for n,v in m['files'].items():assert sha(STAGE/n)==v
    assert sha(OLD)==m['stock_operator']
    for path,pin in m['helpers'].items():assert sha(Path(path))==pin,path
    build=read(STAGE/'build.json')
    assert build['binaries']==m['binaries'] and all(m['files']['bin/'+k]==v and build['baseline'][k]==m['base_hashes']['bin/'+k] for k,v in m['binaries'].items())
    spec=importlib.util.spec_from_file_location('stock',OLD)
    op=importlib.util.module_from_spec(spec);spec.loader.exec_module(op);op.initialize()
    r,sql,save=op.r,op.op.sql,op.p.save
    with (ROOT/'.deployment.lock').open('a') as lock,open('/var/lock/nightcap-gm.lock','a') as gm:
        for handle in (lock,gm):fcntl.flock(handle,fcntl.LOCK_EX|fcntl.LOCK_NB)
        assert not (ROOT/'private/gm-maintenance.json').exists() and sql("SELECT IS_FREE_LOCK('nightcap_gm_writes')").strip()=='1'
        if sys.argv[1]=='preflight':
            assert sql("SELECT COUNT(*) FROM character_alternate_abilities WHERE aa_id=50001").strip()=="0", "Preexisting native AA ownership is not a free unlock"
            assert all(r.compact(k)==v for k,v in m['services'].items())
            assert op.h.caches()==m['caches'] and sha(ROOT/'data/public/channel.json')==m['channel']
            assert shutil.disk_usage(ROOT).free>=1536*1024**2, 'Insufficient release/backup headroom'
            contract()
            target=image()
            result=dict(result='PASS',manifest=sha(STAGE/'manifest.json'),candidate=target,players=op.a.prior.players(),baseline=m['image'],binaries=m['binaries'],runtime_files=r.runtime())
            save(STAGE/'preflight.json',result);print(json.dumps(result))
        elif sys.argv[1]=='rollback':
            rollback()
        elif sys.argv[1] in ('activate','activate-authorized-drain'):
            deploy(allow_admission_drain=sys.argv[1]=='activate-authorized-drain')
        elif sys.argv[1]=='verify':
            dep=read(ACTIVE/'deployed.json');pre=read(ACTIVE/'started.json');assert r.compact('gateway')['running']
            assert verify(dep['image'],pre)['started_at']==read(ACTIVE/'verified-closed.json')['started_at']
            print(json.dumps(dep))
