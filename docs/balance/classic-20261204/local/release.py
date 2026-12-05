"""LocalDev release lifecycle. Admission remains locked on any uncertain failure."""
import argparse,hashlib,importlib.util,json,os,re,shutil,time
from pathlib import Path
import runtime as rt
STAGE=Path(__file__).resolve().parent
BASE_IMAGE='sha256:0d0cec8f788b7415f47efe2cd48faa08fef0b29b6c42de6ba292f306b6ff3202'
TARGET='9010d5d28ea8a40fa41cba130c3b12efc49225c947d22907a47d869ddead447e'

def read(name):return json.loads((STAGE/name).read_bytes())
def save(name,data):
    with (STAGE/name).open('x',encoding='utf8') as f:json.dump(data,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
def manifest():
    m=read('manifest.json');assert m['environment']=='local' and m['base_image']==BASE_IMAGE and m['zone']==TARGET
    assert re.fullmatch('[0-9a-f]{40}',m['source'])
    for name,pin in m['files'].items():
        assert not Path(name).is_absolute() and '..' not in Path(name).parts
        assert rt.sha(STAGE/name)==pin,name
    assert rt.policy().data['environment_binding']==m['environment_binding']
    assert read('build.json')['baseline']['zone']==m['binaries']['zone']
    assert read('build.json')['binaries']=={'zone':TARGET}
    assert read('build.json')['runtime_contract_sha256']==m['files']['runtime-contract.json']
    return m

def verify(m,candidate,pre,closed=True):
    target=read('prepared.json')['image'] if candidate else BASE_IMAGE
    state=rt.state();assert state['Image']==target and state['State']['Health']['Status']=='healthy'
    assert not state['State']['OOMKilled'] and state['RestartCount']==0
    now=rt.snapshot();expected=dict(m['binaries'],zone=TARGET) if candidate else m['binaries']
    assert now['binaries']==expected and now['runtime']==pre['snapshot']['runtime']
    assert now['cache']==dict(pre['snapshot']['cache'],items=pre['rehearsal']['items_sha256']) if candidate else now['cache']==pre['snapshot']['cache']
    assert rt.rules()==pre['rules'] and rt.outside()==pre['outside']
    assert rt.services()==pre['services']
    rt.policy().verify(rt.sql,'after' if candidate else 'before');rt.contract()
    if closed:assert rt.world('IsLocked') and rt.world('GetPlayerCount')==0
    rt.stable(expected['zone'])
    return dict(image=target,started=state['State']['StartedAt'],**now)

def prepare(m):
    assert not (STAGE/'prepared.json').exists() and not (STAGE/'activation-started.json').exists()
    assert rt.state()['Image']==BASE_IMAGE
    rt.policy().verify(rt.sql,'before');rt.contract()
    snapshot=rt.snapshot();assert snapshot['binaries']==m['binaries']
    assert snapshot['cache']==m['cache'] and snapshot['runtime']==m['runtime']
    result=rt.rehearsal(m)
    rt.policy().verify(rt.sql,'before')
    image=rt.image(m)
    pre=dict(manifest=rt.sha(STAGE/'manifest.json'),image=image,snapshot=snapshot,rehearsal=result,rules=rt.rules(),outside=rt.outside(),services=rt.services())
    save('prepared.json',pre)
    return pre

def activate(m):
    pre=read('prepared.json');assert pre['manifest']==rt.sha(STAGE/'manifest.json')
    assert not (STAGE/'activation-started.json').exists(),'Never replay activation'
    assert not rt.world('IsLocked') and rt.world('GetPlayerCount')==0
    verify(m,False,pre,closed=False);rt.check_locks()
    save('activation-started.json',dict(source=m['source']))
    stop_attempted=opening=False
    try:
        assert rt.world('Lock')['status']=='complete' and rt.world('IsLocked')
        assert rt.world('GetPlayerCount')==0
        save('admission-drained.json',{'zero_players':True})
        stop_attempted=True;rt.stop()
        save('stopped.json',{'clean':True})
        saved=rt.saved();market=rt.market();backup=rt.backup()
        assert backup['sha256']==rt.sha(Path(backup['path'])) and backup['gzip_integrity']
        save('backup.json',backup)
        expected=rt.boot_state(saved)
        assert rt.saved()==saved
        cfg=rt.lock_boot(pre['snapshot']['config_sha256']);save('locked-boot.json',cfg)
        rt.policy().verify(rt.sql,'before');rt.sql((STAGE/'forward.sql').read_text());rt.policy().verify(rt.sql,'after')
        assert rt.outside()==pre['outside'] and rt.saved()==saved
        rt.select(m['base_tag'],pre['image']);rt.start()
        result=verify(m,True,pre)
        assert rt.saved()==expected
        rotation=rt.verify_market(market,result['started'])
        save('verified-closed.json',dict(result=result,market=rotation))
        # Restore original config bytes while the live world is still locked.
        rt.restore_boot(cfg);assert rt.world('IsLocked') and rt.world('GetPlayerCount')==0
        save('opening.json',{'image':pre['image']});opening=True
        assert rt.world('Unlock')['status']=='complete' and not rt.world('IsLocked')
        final=verify(m,True,pre,closed=False);assert final['started']==result['started']
        save('deployed.json',dict(image=pre['image'],source=m['source'],backup=backup['sha256'],player_qa='open'))
    except BaseException:
        # Never reopen or replay. After any possible admission, lock only; don't
        # stop potentially occupied runtime. Before opening, stop only at zero.
        rt.hold(stop_attempted and not opening)
        save('held.json',dict(stop_attempted=stop_attempted,opening_attempted=opening))
        raise

def recover(m):
    assert (STAGE/'stopped.json').exists() and not (STAGE/'opening.json').exists()
    assert not rt.state()['State']['Running'] and not (STAGE/'recovery-started.json').exists()
    pre=read('prepared.json');assert pre['manifest']==rt.sha(STAGE/'manifest.json')
    save('recovery-started.json',{'mode':'before-opening-only'})
    try:
        saved=rt.saved();market=rt.market();backup=rt.backup();save('recovery-backup.json',backup)
        expected=rt.boot_state(saved,prefix='recovery-')
        rt.policy().verify(rt.sql,'either');rt.sql((STAGE/'rollback.sql').read_text());rt.policy().verify(rt.sql,'before')
        assert rt.saved()==saved and rt.outside()==pre['outside']
        if (STAGE/'locked-boot.json').exists():
            rt.ensure_locked_boot(read('locked-boot.json'))
        else:
            cfg=rt.lock_boot(pre['snapshot']['config_sha256']);save('recovery-locked-boot.json',cfg)
        rt.select_current({m['base_tag'],pre['image']},m['base_tag']);rt.start()
        result=verify(m,False,pre);assert rt.saved()==expected
        rotation=rt.verify_market(market,result['started'])
        save('recovery-verified-closed.json',dict(image=BASE_IMAGE,market=rotation))
    except BaseException:rt.hold(True);raise

if __name__=='__main__':
    assert __debug__
    p=argparse.ArgumentParser();p.add_argument('action',choices=['prepare','activate','recover','verify']);a=p.parse_args()
    rt.initialize(STAGE,save)
    with rt.locks():
        m=manifest()
        if a.action=='prepare':
            prepared=prepare(m)
            print(json.dumps({key:prepared[key] for key in ('manifest','image','rehearsal')}))
        elif a.action=='activate':activate(m)
        elif a.action=='recover':recover(m)
        else:print(json.dumps(verify(m,True,read('prepared.json'),closed=False)))
