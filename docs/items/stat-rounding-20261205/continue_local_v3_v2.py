"""One fresh candidate boot after the authenticated UID-probe hold; never SQL replay."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import sys

import continue_local_v3 as first
import native_world_probe

HERE=Path(__file__).resolve().parent
STAGE=first.STAGE
sha,read=first.sha,first.read
FIRST_HELPER='fa27f8b6532dbb61ee718d250fa325abfb87d2eb83918164c6c654fd4619089e'
PINS={
    'continuation-started.json':'c990fab5df177dda21aa4efaef91f334400fb8eb438eb831695158bf6b46ed56',
    'continuation-terminal.json':'02b255428b693880e09cb8118fce6ccfeeaeb476b2ca7d634a8d3512f3803274',
    'continuation-backup.json':'43d8e56a6541cd3ac4a07d2f48cdb8b86e737aca14c2d6779b37c28ab9f9f7bf',
    'continuation-stopped.json':'a8f90db1ebaa36f91f17556d2b7238b87526096ed221a2386f0d0b3b18f2d0fe',
    'continuation-native-expiry.json':'8bbb07c5b4c7e2001a8d0cf23baefb9cc1dd0f38c9877ffec8ef3fbfe907ec73',
    'continuation-expected-boot-state.json':'a27947ba99c4513cc3ccd35f94dab00c0b24488c31e6a281a5d3cc6c52339be6',
    'startup-ready.json':'558047aa0e1afadff1a56cb1443540a630f3be79bbc7d52952931be07f1939da',
    'image-selected.json':'79a73f007bb7e7ec5a4e6ff716e5ee05414e8e4e8209c1a4418a596c510765e9',
}
MARKET=['1','1','60','0','4','2.500000','2026-12-05 17:26:09']
ABSENT=('market-world-start.json','boot-config-restored.json','verified-closed.json','opening.json','deployed.json',
        'recovery-started.json','continuation-v2-manifest.json','continuation-v2-terminal.json',
        'continuation-v2-startup-ready.json','continuation-v2-market-world-start.json',
        'continuation-v2-backup.json','continuation-v2-stopped.json','continuation-v2-native-expiry.json',
        'continuation-v2-expected-boot-state.json')


def authenticated(stage):
    assert sha(Path(first.__file__))==FIRST_HELPER
    m,prepared=first.authenticated_package(stage)
    for name,pin in PINS.items():
        path=stage/name
        assert path.is_file() and not path.is_symlink() and sha(path)==pin,name
    assert read(stage/'continuation-terminal.json')==dict(status='FAILED',hold_completed=True,opening_attempted=False,
        original_held_sha256=first.PINS['held.json'],replay_permitted=False,intent_sha256=PINS['continuation-started.json'])
    assert read(stage/'startup-ready.json')['image']==prepared['image']==first.CANDIDATE
    return m,prepared


def package_gate(stage):
    result=authenticated(stage)
    assert not any((stage/name).exists() for name in ABSENT),'Prior completion or second continuation attempt'
    return result


def manifest_value(stage,prepared):
    return dict(kind='local-forward-after-uid-probe-hold',immutable_manifest_sha256=first.PINS['manifest.json'],
        original_held_sha256=first.PINS['held.json'],failed_continuation_sha256=PINS['continuation-terminal.json'],
        helper_sha256=sha(Path(__file__)),native_user_probe_sha256=sha(Path(native_world_probe.__file__)),
        image=prepared['image'],sql_replay=False)


def stopped_gate(rt,prepared,lock):
    rt.assert_stopped()
    current=rt.state();state=current['State'];boot=read(rt.stage/'startup-ready.json')
    assert current['Id']==boot['container'] and state['StartedAt']==boot['started']
    assert current['Image']==current['Config']['Image']==prepared['image']
    assert current['Config']['User']==native_world_probe.NATIVE_USER
    assert state['ExitCode']==0 and state['Pid']==0 and current['RestartCount']==0
    assert not state['Running'] and not state['Restarting'] and not state['OOMKilled']
    rt.ensure_locked_boot(lock)
    assert rt.rt.services()==prepared['baseline']['services']
    publication=rt.local_publication()
    assert publication.pop(rt.m['image_selector']['publication_key'])==read(rt.stage/'image-selected.json')['after_sha256']
    assert publication==prepared['baseline']['publication']
    assert rt.rules()==prepared['baseline']['rules']
    code="""import hashlib,json
from pathlib import Path
b=Path('/srv/nightcap');n=Path('/opt/nightcap/bin')
def h(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
print(json.dumps(dict(binaries={k:h(n/k) for k in ('world','zone','shared_memory','ucs','loginserver')},runtime={p.relative_to(b).as_posix():h(p) for d in ('quests','plugins','lua_modules') for p in (b/d).rglob('*') if p.is_file() and p.suffix in ('.lua','.pl','.json')},cache={k:h(b/'shared'/k) for k in ('items','spells')},config_sha256=h(b/'eqemu_config.json'))))
"""
    files=json.loads(rt.rt.volume_command(code))
    assert files['binaries']==dict(prepared['baseline']['binaries'],**rt.m['binaries'])
    assert files['runtime']==prepared['baseline']['runtime']
    assert files['cache']==dict(prepared['baseline']['cache'],items=prepared['rehearsal']['items_sha256'])
    assert files['config_sha256']==lock['locked']
    assert rt.state()['State']==state
    return dict(container=current['Id'],started=state['StartedAt'],finished=state['FinishedAt'],files=files)


def runtime_class(original, world_start, market_verify):
    class Runtime(original):
        def world_start_evidence(self,container):
            return native_world_probe.capture(self,container)

        def verify_market(self,before,started):
            boot=read(self.stage/'continuation-v2-startup-ready.json')
            def identity():
                current=self.state();native=current['State']
                assert current['Id']==boot['container'] and current['Image']==boot['image']==self.selected_image
                assert current['Config']['Image']==self.selected_image and native['StartedAt']==boot['started']==started
                assert current['RestartCount']==0 and native['Running'] and native['ExitCode']==0
                assert not native['Restarting'] and not native['OOMKilled'] and native['Health']['Status']=='healthy'
                return current['Id']
            container=identity()
            evidence=self.world_start_evidence(container)
            anchored=world_start.anchor(started,evidence,self.m['baseline']['binaries']['world'])
            self.save('continuation-v2-market-world-start.json',dict(container=container,image=self.selected_image,**anchored))
            result=market_verify(before,anchored['world_started'])
            assert identity()==container and self.world_start_evidence(container)==evidence,'World changed during market verification'
            result['world_start']=anchored
            return result
    return Runtime


def continue_release(rt,policy,release,prepared,m,stopped=stopped_gate):
    stage,save=rt.stage,rt.save
    rt.check_locks();rt.storage()
    lock=read(stage/'locked-boot.json')
    stopped(rt,prepared,lock)
    assert policy.verify(rt.sql,'after')==prepared['items'],'Full after/outside item drift'
    rt.contract('after')
    saved,market=rt.saved(),rt.market()
    assert market==MARKET,'Held market changed; explicit new audit required'
    save('continuation-v2-manifest.json',manifest_value(stage,prepared))
    opening=False
    try:
        backup=rt.backup()
        assert backup['gzip_integrity'] and sha(Path(backup['path']))==backup['sha256']
        save('continuation-v2-backup.json',backup)
        assert rt.saved()==saved and rt.market()==market
        evidence=stopped(rt,prepared,lock)
        save('continuation-v2-stopped.json',dict(**evidence,saved=saved,market=market,
            prior_attempt='Held before opening; original world-start proof unavailable after clean stop'))
        expected=rt.boot_state(saved,prefix='continuation-v2-')
        rt.selected_image=prepared['image']  # Existing exact selector; no image mutation.
        rt.start()
        current=release.verify(rt,policy,'after',prepared,closed=True)
        assert rt.saved()==expected
        rotation=rt.verify_market(market,current['started'])
        rt.restore_boot(lock)
        save('boot-config-restored.json',{'sha256':prepared['baseline']['config_sha256']})
        rt.assert_closed();rt.assert_config(prepared['baseline'])
        assert rt.saved()==expected
        save('verified-closed.json',dict(started=current['started'],market=rotation))
        save('opening.json',{'image':prepared['image']})
        opening=True
        rt.open_admission()
        final=release.verify(rt,policy,'after',prepared)
        assert final['started']==current['started']
        rt.assert_open()
        save('deployed.json',dict(image=prepared['image'],source=m['source'],backup=backup['sha256'],
            definitions=len(policy.ids),player_qa='open'))
        save('continuation-v2-terminal.json',dict(status='PASS',
            manifest_sha256=sha(stage/'continuation-v2-manifest.json'),deployed_sha256=sha(stage/'deployed.json'),
            resolves_held_sha256=first.PINS['held.json'],resolves_failed_continuation_sha256=PINS['continuation-terminal.json']))
    except BaseException:
        held=False
        try:rt.hold(not opening);held=True
        finally:
            save('continuation-v2-terminal.json',dict(status='FAILED',hold_completed=held,opening_attempted=opening,
                replay_permitted=False,manifest_sha256=sha(stage/'continuation-v2-manifest.json')))
        raise


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--execute',action='store_true');args=p.parse_args()
    m,prepared=package_gate(STAGE)
    if not args.execute:
        print(json.dumps(dict(status='OFFLINE_PACKAGE_PASS',**manifest_value(STAGE,prepared))));return
    assert os.name=='nt'
    assert not any(n in sys.modules for n in ('content','paired_runtime','data_runtime','preservation','local_runtime'))
    sys.path.insert(0,str(STAGE))
    spec=importlib.util.spec_from_file_location('continued_v2_release',STAGE/'release.py')
    release=importlib.util.module_from_spec(spec);spec.loader.exec_module(release)
    assert release.manifest()==m
    import paired_runtime,world_start
    from content import Policy,cache_check
    policy=Policy(STAGE/'preimages.json.gz')
    work=Path(prepared['rehearsal']['work'])
    assert work.resolve()==(Path(m['archive'])/('rehearsal-'+STAGE.name)).resolve()
    assert sha(work/'old-items')==prepared['baseline']['cache']['items']
    assert cache_check(work/'old-items',work/'shared/items',m['layout'],policy)=={
        key:prepared['rehearsal'][key] for key in ('records','changed','unchanged','items_sha256')}
    def save(name,data):
        release.save('continuation-v2-startup-ready.json' if name=='startup-ready.json' else name,data)
    Runtime=runtime_class(paired_runtime.Runtime,world_start,paired_runtime.previous.keep.verify_market)
    rt=Runtime(STAGE,m,save)
    with rt.locks():
        package_gate(STAGE)
        continue_release(rt,policy,release,prepared,m)


if __name__=='__main__':main()
