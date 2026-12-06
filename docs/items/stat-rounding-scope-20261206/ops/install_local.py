"""New LocalDev correction install; preparation and historical stages stay immutable.

Seal only copies authenticated inputs. Activate/recover are explicit operations.
No player backup restoration, no automatic recovery, no activation replay.
"""
import argparse
import copy
import hashlib
import types
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
NATIVE=ROOT/'docs/items/stat-rounding-20261205/native_world_probe.py'


def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def read(path):return json.loads(path.read_bytes())


def load(name,path):
    module=types.ModuleType(name)
    module.__file__=str(path)
    exec(compile(path.read_bytes(),str(path),'exec'),module.__dict__)
    return module


def save(stage,name,value):
    assert Path(name).name==name
    with (stage/name).open('x',encoding='utf8') as f:
        json.dump(value,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())


def game_pointer(original,oldref,newref):
    assert re.fullmatch(r'[a-zA-Z0-9_.:/@-]+',newref)
    lines=original.splitlines(keepends=True)
    headers=[i for i,line in enumerate(lines) if line.rstrip(b'\r\n')==b'  eqemu-server:']
    assert len(headers)==1,'Ambiguous game service'
    start=headers[0]+1
    end=next((i for i in range(start,len(lines)) if re.match(rb'^(?:[^ #\r\n]|  [^ #\r\n])',lines[i])),len(lines))
    candidates=[i for i in range(start,end) if lines[i].startswith(b'    image:')]
    assert len(candidates)==1
    index=candidates[0];expected=b'    image: '+oldref.encode()
    assert lines[index].rstrip(b'\r\n')==expected
    assert sum(line.rstrip(b'\r\n')==expected for line in lines)==1
    lines[index]=b'    image: '+newref.encode()+lines[index][len(expected):]
    return b''.join(lines)


def source_binding(source):
    assert re.fullmatch('[0-9a-f]{40}',source)
    result={}
    for path in (Path(__file__).resolve(),NATIVE):
        relative=path.relative_to(ROOT).as_posix()
        committed=subprocess.check_output(['git','show',source+':'+relative],cwd=ROOT)
        actual=path.read_bytes()
        assert committed.replace(b'\r\n',b'\n')==actual.replace(b'\r\n',b'\n'),'Uncommitted installer source'
        result[relative]=dict(raw_sha256=sha(path),git_blob_sha256=hashlib.sha256(committed).hexdigest())
    return result


def seal(prepared_stage,manifest_sha,prepared_sha,selector,baseline_ref,source,destination):
    assert not destination.exists() and os.name=='nt'
    assert re.fullmatch('[a-zA-Z0-9_.:/@-]+',baseline_ref)
    assert sha(prepared_stage/'manifest.json')==manifest_sha
    manifest=read(prepared_stage/'manifest.json')
    assert manifest['kind']=='local-item-scope-preparation' and manifest['environment']=='local'
    # Verify code before loading its pure authentication function.
    assert sha(prepared_stage/'prepare_local.py')==manifest['files']['prepare_local.py']
    load('scope_prepare_auth',prepared_stage/'prepare_local.py').authenticate(prepared_stage,manifest_sha)
    assert sha(prepared_stage/'prepared.json')==prepared_sha
    prepared=read(prepared_stage/'prepared.json')
    assert prepared['status']=='PASS' and prepared['manifest']==manifest_sha
    assert not any((prepared_stage/name).exists() for name in ('activation-started.json','held.json','opening.json','deployed.json','recovery-started.json'))
    assert selector.is_absolute() and selector.is_file() and not selector.is_symlink()
    original=selector.read_bytes();pin=hashlib.sha256(original).hexdigest()
    assert prepared['baseline']['publication'][str(selector)]==pin
    assert game_pointer(original,baseline_ref,baseline_ref)==original
    assert prepared['baseline']['image']==manifest['baseline']['image']
    assert prepared['baseline']['binaries']==manifest['baseline']['binaries']
    assert prepared['baseline']['cache']==manifest['baseline']['cache']
    assert prepared['aa_catalog']==manifest['aa_catalog']
    assert re.fullmatch('sha256:[0-9a-f]{64}',prepared['image'])
    binding=source_binding(source)
    destination.mkdir(parents=True)
    for name,pin in {**manifest['files'],'manifest.json':manifest_sha,'prepared.json':prepared_sha}.items():
        assert Path(name).name==name and sha(prepared_stage/name)==pin
        with (destination/name).open('xb') as f:f.write((prepared_stage/name).read_bytes())
        assert sha(destination/name)==pin
    extras={'install_local.py':Path(__file__).read_bytes(),'native_world_probe.py':NATIVE.read_bytes(),'selector-before.yml':original}
    assert hashlib.sha256(extras['install_local.py']).hexdigest()==binding[Path(__file__).resolve().relative_to(ROOT).as_posix()]['raw_sha256']
    assert hashlib.sha256(extras['native_world_probe.py']).hexdigest()==binding[NATIVE.relative_to(ROOT).as_posix()]['raw_sha256']
    for name,raw in extras.items():
        with (destination/name).open('xb') as f:f.write(raw)
    envelope=dict(kind='local-item-scope-install',environment='local',source=source,
        manifest_sha256=manifest_sha,prepared_sha256=prepared_sha,
        prepared_origin=str(prepared_stage.resolve()),selector=str(selector),baseline_image_ref=baseline_ref,
        files={name:sha(destination/name) for name in extras},sources=binding)
    save(destination,'install-envelope.json',envelope)
    print(json.dumps(dict(status='SEALED_NOT_INSTALLED',envelope_sha256=sha(destination/'install-envelope.json'))))


def authenticate(stage,pin):
    assert __debug__ and os.name=='nt','LocalDev only, assertions required'
    assert stage.is_dir() and not stage.is_symlink()
    assert sha(stage/'install-envelope.json')==pin
    envelope=read(stage/'install-envelope.json')
    assert envelope['kind']=='local-item-scope-install' and envelope['environment']=='local'
    assert re.fullmatch('[0-9a-f]{40}',envelope['source'])
    assert set(envelope['files'])=={'install_local.py','native_world_probe.py','selector-before.yml'}
    for name,digest in envelope['files'].items():
        path=stage/name
        assert path.is_file() and not path.is_symlink() and sha(path)==digest
    assert sha(Path(__file__))==envelope['files']['install_local.py']
    source_names={'docs/items/stat-rounding-scope-20261206/ops/install_local.py':'install_local.py','docs/items/stat-rounding-20261205/native_world_probe.py':'native_world_probe.py'}
    assert set(envelope['sources'])==set(source_names)
    for path,name in source_names.items():
        assert envelope['sources'][path]['raw_sha256']==envelope['files'][name]
        assert re.fullmatch('[0-9a-f]{64}',envelope['sources'][path]['git_blob_sha256'])
    assert sha(stage/'manifest.json')==envelope['manifest_sha256']
    manifest=read(stage/'manifest.json')
    assert sha(stage/'prepare_local.py')==manifest['files']['prepare_local.py']
    load('scope_install_prepare_auth',stage/'prepare_local.py').authenticate(stage,envelope['manifest_sha256'])
    assert sha(stage/'prepared.json')==envelope['prepared_sha256']
    prepared=read(stage/'prepared.json')
    assert prepared['status']=='PASS' and prepared['manifest']==envelope['manifest_sha256']
    assert prepared['aa_catalog']==manifest['aa_catalog']
    normalized=copy.deepcopy(prepared)
    selector=envelope['selector'];original=stage/'selector-before.yml'
    assert Path(selector).is_absolute()
    assert normalized['baseline']['publication'].pop(selector)==sha(original)
    assert game_pointer(original.read_bytes(),envelope['baseline_image_ref'],envelope['baseline_image_ref'])==original.read_bytes()
    for key in ('image','binaries','cache'):assert prepared['baseline'][key]==manifest['baseline'][key]
    runtime_manifest=dict(manifest,baseline=normalized['baseline'],baseline_image_ref=envelope['baseline_image_ref'],
        image_selector=dict(publication_key=selector,before_sha256=sha(original)))
    return envelope,runtime_manifest,normalized


def runtime_class(base,native,aa):
    class Runtime(base):
        def aa_check(self):
            assert aa.capture(lambda q:self.sql(q).strip())==self.m['aa_catalog'],'Public AA catalog drift'
        def snapshot(self):
            result=super().snapshot();self.aa_check();return result
        def world_start_evidence(self,container):return native.capture(self,container)
        def stopped_guard(self,prepared,recovery=False):
            self.assert_stopped()
            state=self.state()
            assert state['State']['ExitCode']==0 and state['State']['Pid']==0
            if not recovery:
                assert state['Image']==prepared['baseline']['image']
                assert state['State']['StartedAt']==prepared['baseline']['started']
                assert state['RestartCount']==prepared['baseline'].get('restarts',0)
            assert self.rt.services()==prepared['baseline']['services']
            publication=self.local_publication()
            selector=publication.pop(self.m['image_selector']['publication_key'])
            original=(self.stage/'selector-before.yml').read_bytes()
            allowed={hashlib.sha256(original).hexdigest()}
            if recovery:allowed.add(hashlib.sha256(game_pointer(original,self.m['baseline_image_ref'],self.candidate)).hexdigest())
            assert selector in allowed and publication==prepared['baseline']['publication']
            assert self.rules()==prepared['baseline']['rules']
            code="""import hashlib,json
from pathlib import Path
b=Path('/srv/nightcap');n=Path('/opt/nightcap/bin')
def h(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
print(json.dumps(dict(binaries={k:h(n/k) for k in ('world','zone','shared_memory','ucs','loginserver')},runtime={p.relative_to(b).as_posix():h(p) for d in ('quests','plugins','lua_modules') for p in (b/d).rglob('*') if p.is_file() and p.suffix in ('.lua','.pl','.json')},cache={k:h(b/'shared'/k) for k in ('items','spells')})))
"""
            files=json.loads(self.rt.volume_command(code))
            expected=dict(prepared['baseline']['binaries'])
            if state['Image']==self.candidate:expected.update(self.m['binaries'])
            assert files['binaries']==expected and files['runtime']==prepared['baseline']['runtime']
            assert files['cache']['spells']==prepared['baseline']['cache']['spells']
            caches={prepared['baseline']['cache']['items']}
            if recovery:caches.add(prepared['rehearsal']['items_sha256'])
            assert files['cache']['items'] in caches
            assert self.state()['State']==state['State']
            self.aa_check()

        def select(self,target):
            self.assert_stopped()
            assert target in {self.m['baseline']['image'],self.candidate}
            pointer=self.rt.ops.PTR
            assert pointer==Path(self.m['image_selector']['publication_key'])
            assert pointer.is_file() and not pointer.is_symlink()
            original=(self.stage/'selector-before.yml').read_bytes()
            candidate=game_pointer(original,self.m['baseline_image_ref'],self.candidate)
            current=pointer.read_bytes()
            assert current in (original,candidate),'Selector bytes drift'
            desired=original if target==self.m['baseline']['image'] else candidate
            oldref=self.m['baseline_image_ref'] if current==original else self.candidate
            newref=self.m['baseline_image_ref'] if target==self.m['baseline']['image'] else self.candidate
            if current!=desired:self.rt.ops.atomic_pointer(oldref,newref)
            assert pointer.read_bytes()==desired
            name='image-selected.json' if target==self.candidate else 'recovery-image-selected.json'
            self.save(name,dict(image=target,before_sha256=hashlib.sha256(current).hexdigest(),after_sha256=hashlib.sha256(desired).hexdigest()))
            self.selected_image=target
    return Runtime


def verify(rt,policy,state,prepared,closed=False):
    expected=copy.deepcopy(prepared['baseline'])
    if state=='after':
        expected['image']=prepared['image'];expected['binaries'].update(rt.m['binaries'])
        expected['cache']['items']=prepared['rehearsal']['items_sha256']
    if state=='after' or closed:expected['restarts']=0
    current=rt.snapshot();rt.compare(current,expected)
    assert policy.verify(rt.sql,state)==prepared['items']
    rt.contract(state)
    if closed:rt.assert_closed()
    current=rt.stable();rt.compare(current,expected);rt.check_config(expected,closed)
    return current


def backup(rt,name):
    value=rt.backup()
    assert value['gzip_integrity'] and sha(Path(value['path']))==value['sha256']
    rt.save(name,value);return value


def activate(rt,policy,prepared,envelope,check=verify):
    stage=rt.stage
    assert not any((stage/name).exists() for name in ('activation-started.json','recovery-started.json','opening.json','held.json','deployed.json')),'Never replay installation'
    rt.check_locks();rt.storage();rt.assert_open_zero()
    current=check(rt,policy,'before',prepared)
    assert current['started']==prepared['baseline']['started'] and current['workers']==prepared['baseline']['workers']
    rt.assert_open_zero()
    rt.save('activation-started.json',dict(envelope=sha(stage/'install-envelope.json'),image=prepared['image'],source=envelope['source']))
    stopping=opening=False
    try:
        rt.close_admission();rt.assert_closed();rt.assert_generation(prepared['baseline'])
        rt.save('admission-drained.json',{'zero_players':True})
        stopping=True;rt.stop();rt.save('stopped.json',{'clean':True})
        saved,market=rt.saved(),rt.market();rt.aa_check()
        copied=backup(rt,'backup.json');rt.storage()
        assert rt.saved()==saved and rt.market()==market
        lock=rt.lock_boot(prepared['baseline']);rt.save('locked-boot.json',lock)
        rt.ensure_locked_boot(lock);rt.stopped_guard(prepared)
        assert policy.verify(rt.sql,'before')==prepared['items'];rt.aa_check()
        rt.save('sql-started.json',{'sha256':rt.m['files']['forward.sql.gz']})
        elapsed=rt.apply('forward')
        assert policy.verify(rt.sql,'after')==prepared['items'] and rt.saved()==saved and rt.market()==market
        rt.aa_check();rt.save('sql-applied.json',dict(seconds=elapsed,definitions=len(policy.ids)))
        rt.ensure_locked_boot(lock);rt.stopped_guard(prepared)
        expected=rt.boot_state(saved);rt.select(prepared['image']);rt.start()
        current=check(rt,policy,'after',prepared,closed=True)
        assert rt.saved()==expected
        rotation=rt.verify_market(market,current['started'])
        rt.restore_boot(lock);rt.save('boot-config-restored.json',{'sha256':prepared['baseline']['config_sha256']})
        rt.assert_closed();rt.assert_config(prepared['baseline']);assert rt.saved()==expected
        rt.save('verified-closed.json',dict(started=current['started'],market=rotation))
        rt.save('opening.json',{'image':prepared['image']});opening=True
        rt.open_admission();final=check(rt,policy,'after',prepared)
        assert final['started']==current['started'];rt.assert_open()
        rt.save('deployed.json',dict(status='PASS',image=prepared['image'],source=envelope['source'],
            envelope=sha(stage/'install-envelope.json'),backup=copied['sha256'],definitions=len(policy.ids),player_qa='open'))
    except BaseException:
        try:rt.hold(stopping and not opening)
        finally:rt.save('held.json',dict(stop_attempted=stopping,opening_attempted=opening))
        raise


def recover(rt,policy,prepared,envelope,check=verify):
    stage=rt.stage
    assert (stage/'stopped.json').exists() and (stage/'held.json').exists()
    assert not any((stage/name).exists() for name in ('opening.json','deployed.json','recovery-started.json')),'Recovery only before any opening attempt'
    assert read(stage/'activation-started.json')['envelope']==sha(stage/'install-envelope.json')
    rt.assert_stopped();rt.check_locks();rt.storage()
    rt.save('recovery-started.json',{'mode':'before-opening-only','envelope':sha(stage/'install-envelope.json')})
    try:
        rt.stopped_guard(prepared,recovery=True)
        saved,market=rt.saved(),rt.market();rt.aa_check();backup(rt,'recovery-backup.json')
        assert rt.saved()==saved and rt.market()==market
        assert policy.verify(rt.sql,'either')==prepared['items']
        rt.apply('rollback')
        assert policy.verify(rt.sql,'before')==prepared['items'] and rt.saved()==saved and rt.market()==market
        rt.aa_check()
        old=read(stage/'locked-boot.json') if (stage/'locked-boot.json').exists() else None
        lock=rt.recovery_lock(old,prepared['baseline']);rt.save('recovery-locked-boot.json',lock)
        expected=rt.boot_state(saved,prefix='recovery-');rt.select(rt.m['baseline']['image']);rt.start()
        current=check(rt,policy,'before',prepared,closed=True);assert rt.saved()==expected
        rotation=rt.verify_market(market,current['started'])
        rt.save('recovery-verified-closed.json',dict(status='PASS',image=rt.m['baseline']['image'],market=rotation))
    except BaseException:
        rt.hold(True);raise


def verified_markers(stage,pin,prepared,envelope):
    assert not any((stage/name).exists() for name in ('held.json','recovery-started.json','recovery-verified-closed.json')),'Held or recovered state requires separate reviewed resolution'
    assert (stage/'opening.json').exists() and (stage/'verified-closed.json').exists()
    deployed=read(stage/'deployed.json')
    assert deployed['envelope']==pin and deployed['status']=='PASS'
    assert deployed['image']==prepared['image'] and deployed['source']==envelope['source']
    return deployed


def run(action,stage,pin):
    stage=stage.resolve()
    envelope,manifest,prepared=authenticate(stage,pin)
    assert not (stage/'__pycache__').exists() and not list(stage.glob('*.pyc'))
    assert not any(n in sys.modules for n in ('content','paired_runtime','data_runtime','local_runtime','aa_catalog'))
    sys.dont_write_bytecode=True;sys.path.insert(0,str(stage))
    from content import Policy,contracts,lantern_pair
    import paired_runtime,aa_catalog
    native=load('scope_native_world_probe',stage/'native_world_probe.py')
    Runtime=runtime_class(paired_runtime.Runtime,native,aa_catalog)
    rt=Runtime(stage,manifest,lambda name,value:save(stage,name,value));policy=Policy(stage/'correction.json.gz')
    contracts(read(stage/'runtime-contract-before.json'),read(stage/'runtime-contract-after.json'),policy)
    lantern_pair(read(stage/'lantern-before.json'),read(stage/'lantern-after.json'),policy)
    with rt.locks():
        assert authenticate(stage,pin)==(envelope,manifest,prepared)
        if action=='activate':activate(rt,policy,prepared,envelope)
        elif action=='recover':recover(rt,policy,prepared,envelope)
        else:
            deployed=verified_markers(stage,pin,prepared,envelope)
            current=verify(rt,policy,'after',prepared)
            assert current['started']==read(stage/'verified-closed.json')['started']
            rt.assert_config(prepared['baseline']);rt.assert_open()
            save(stage,'independent-verified.json',dict(status='PASS',envelope=pin,deployed_sha256=sha(stage/'deployed.json'),image=current['image'],started=current['started'],player_qa='open'))


if __name__=='__main__':
    p=argparse.ArgumentParser();sub=p.add_subparsers(dest='action',required=True)
    s=sub.add_parser('seal')
    for name in ('prepared-stage','selector','output'):s.add_argument('--'+name,type=Path,required=True)
    for name in ('manifest-sha256','prepared-sha256','baseline-ref','source'):s.add_argument('--'+name,required=True)
    for action in ('activate','recover','verify'):
        s=sub.add_parser(action);s.add_argument('--stage',type=Path,required=True);s.add_argument('--envelope-sha256',required=True)
    a=p.parse_args()
    if a.action=='seal':seal(a.prepared_stage,a.manifest_sha256,a.prepared_sha256,a.selector,a.baseline_ref,a.source,a.output)
    else:run(a.action,a.stage,a.envelope_sha256)
