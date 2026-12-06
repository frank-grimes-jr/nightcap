"""Production-only correction: immutable prepare, explicit activate, independent verify.

No old snapshots are restored. Failed activation stays held; no automatic inverse.
"""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import types

sys.dont_write_bytecode=True

def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def read(path):return json.loads(path.read_bytes())

def load(name,path):
    module=types.ModuleType(name);module.__file__=str(path)
    exec(compile(path.read_bytes(),str(path),'exec'),module.__dict__);return module

def save(stage,name,value):
    assert Path(name).name==name
    with (stage/name).open('x',encoding='utf8') as f:
        json.dump(value,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
    fd=os.open(stage,os.O_RDONLY)
    try:os.fsync(fd)
    finally:os.close(fd)

def authenticate(stage,pin):
    assert __debug__ and os.name=='posix','Production Linux only; assertions required'
    assert stage.is_dir() and not stage.is_symlink() and stage.resolve().is_relative_to('/mnt/archive')
    assert sha(stage/'manifest.json')==pin
    m=read(stage/'manifest.json')
    assert m['kind']=='production-item-scope-correction' and m['environment']=='production'
    assert re.fullmatch('[0-9a-f]{40}',m['source'])
    for name,digest in m['files'].items():
        p=stage/name;assert Path(name).name==name and p.is_file() and not p.is_symlink() and sha(p)==digest,name
    assert sha(Path(__file__))==m['files']['production_release.py']
    assert not (stage/'__pycache__').exists() and not list(stage.glob('*.pyc'))
    for path,digest in m['helpers'].items():assert sha(Path(path))==digest,path
    for name,entry in m['reviewed_sources'].items():assert m['files'][name]==entry['raw_sha256']
    assert m['binaries']=={'zone':m['files']['zone']}
    return m

def expected_originals(originals,correction,apply,state):
    assert state in ('before','after')
    def project(row):
        broad=apply(row)
        delta=correction.rows.get(row['id'])
        if delta:
            for field in delta['before']:
                assert broad[field]==delta['before'][field]
            if state=='after':return dict(broad,**delta['after'])
        return broad
    return project

def runtime_class(base,native,aa):
    class Runtime(base):
        def aa_check(self):assert aa.capture(lambda q:self.sql(q).strip())==self.m['aa_catalog'],'Public AA catalog drift'
        def snapshot(self):
            result=super().snapshot();self.aa_check();return result
        def world_start_evidence(self,container):return native.capture(self,container)
        def stopped_guard(self,prepared,recovery=False):
            assert not recovery,'Separate reviewed recovery required'
            self.assert_stopped();state=self.state()
            assert state['State']['ExitCode']==0 and state['State']['Pid']==0
            assert state['Image']==prepared['baseline']['image']
            assert state['State']['StartedAt']==prepared['baseline']['started']
            assert state['RestartCount']==prepared['baseline'].get('restarts',0)
            assert {n:self.r.compact(n) for n in ('db','web','tunnel')}==prepared['baseline']['services']
            assert self.op.h.publication()==prepared['baseline']['publication']
            assert self.rules()==prepared['baseline']['rules']
            assert sha(self.root/'private/eqemu_config.json')==prepared['baseline']['config_sha256']
            code="""import hashlib,json
from pathlib import Path
b=Path('/srv/nightcap');n=Path('/opt/nightcap/bin')
def h(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
print(json.dumps(dict(binaries={k:h(n/k) for k in ('world','zone','shared_memory','ucs','loginserver')},runtime={p.relative_to(b).as_posix():h(p) for d in ('quests','plugins','lua_modules') for p in (b/d).rglob('*') if p.is_file() and p.suffix in ('.lua','.pl','.json')},cache={k:h(b/'shared'/k) for k in ('items','spells')})))
"""
            output=subprocess.check_output(['docker','run','--rm','--network','none','--user','1000:1000',
                '--volumes-from',state['Id']+':ro','--entrypoint','python3',state['Image'],'-c',code],cwd=self.root,stderr=subprocess.PIPE,timeout=120)
            files=json.loads(output)
            for name in ('binaries','runtime','cache'):assert files[name]==prepared['baseline'][name],name
            assert self.state()['State']==state['State'];self.aa_check()
    return Runtime

def captured_baseline(rt,m):
    value=rt.snapshot();cap=m['capture_identity'];game=cap['services']['game']
    for key in ('image','binaries','cache'):assert value[key]==m['baseline'][key],key
    workers=sorted([[row[1],row[2],m['baseline']['binaries']['zone']] for row in cap['workers'] if row[0]=='zone'])
    assert len(workers)==12 and value['started']==game['started'] and value['workers']==workers
    assert rt.state()['Id']==game['container'] and rt.state()['Config']['Image']==game['configured_image']
    # Canonical production snapshot supplies complete runtime/config/publication/rules;
    # capture identity separately fixes all unrelated services and signed assets.
    for name in ('db','web','tunnel'):
        state=rt.r.state(name);entry=cap['services'][name]
        assert state['Id']==entry['container'] and state['Image']==entry['image']
        assert state['State']['StartedAt']==entry['started'] and state['RestartCount']==entry['restarts']
    channel=rt.root/'data/public/channel.json'
    assert sha(channel)==cap['channel_sha256']
    assert json.loads(base64.b64decode(read(channel)['manifest'],validate=True))['release']==cap['release']
    return value

def prepare(rt,policy,m,pin):
    stage=rt.stage
    assert not any((stage/n).exists() for n in ('prepared.json','preparation-started.json','activation-started.json','held.json'))
    rt.check_locks();rt.storage();baseline=captured_baseline(rt,m)
    items=policy.verify(rt.sql,'before');rt.contract('before');rt.aa_check()
    rt.m=dict(m,baseline=baseline)
    rt.save('preparation-started.json',dict(manifest=pin,baseline=baseline))
    image=rt.image();rehearsal=rt.rehearsal(policy)
    assert policy.verify(rt.sql,'before')==items
    final=rt.snapshot();rt.compare(final,baseline)
    for key in ('config_sha256','started','workers'):assert final[key]==baseline[key]
    rt.aa_check()
    rt.save('prepared.json',dict(status='PASS',manifest=pin,image=image,baseline=baseline,
        rehearsal=rehearsal,items=items,storage=rt.storage(),aa_catalog=m['aa_catalog']))
    rt.save('install-envelope.json',dict(source=m['source'],manifest_sha256=pin,prepared_sha256=sha(stage/'prepared.json')))

def run(action,stage,pin,prepared_pin=None):
    stage=stage.resolve();m=authenticate(stage,pin)
    sys.path.insert(0,str(stage))
    from content import Policy,contracts,lantern_pair
    import paired_runtime,aa_catalog,item_stat_rounding
    historical=load('scope_historical_guard',stage/'historical_guard.py')
    for name,digest in historical.LEGACY_FILES.items():assert sha(historical.LEGACY.parent/name)==digest
    native=load('scope_native_probe',stage/'native_world_probe.py')
    core=load('scope_install_core',stage/'install_core.py')
    policy=Policy(stage/'correction.json.gz')
    contracts(read(stage/'runtime-contract-before.json'),read(stage/'runtime-contract-after.json'),policy)
    lantern_pair(read(stage/'lantern-before.json'),read(stage/'lantern-after.json'),policy)
    import gzip
    original=types.SimpleNamespace(rows={r['id']:r for r in json.loads(gzip.decompress((stage/'original-preimages.json.gz').read_bytes()))['items']})
    assert len(original.rows)==216965
    state='after' if action=='verify' else 'before'
    project=expected_originals(original,policy,item_stat_rounding.apply,state)
    receipts=[]
    Runtime=runtime_class(paired_runtime.Runtime,native,aa_catalog)
    if action=='prepare':
        class PreparationRuntime(Runtime):
            def apply(self,*args):raise AssertionError('No live SQL in preparation')
            def select(self,*args):raise AssertionError('No live image selection in preparation')
            def stop(self,*args):raise AssertionError('No lifecycle in preparation')
            def start(self,*args):raise AssertionError('No lifecycle in preparation')
            def close_admission(self,*args):raise AssertionError('No admission change in preparation')
            def open_admission(self,*args):raise AssertionError('No admission change in preparation')
        Runtime=PreparationRuntime
    with historical.rounded_guard(original,item_stat_rounding.FIELDS,project,receipts):
        rt=Runtime(stage,m,lambda n,v:save(stage,n,v))
    rt.aa_check()
    with rt.locks():
        assert authenticate(stage,pin)==m
        if action=='prepare':prepare(rt,policy,m,pin);return
        assert prepared_pin and sha(stage/'prepared.json')==prepared_pin
        prepared=read(stage/'prepared.json')
        assert prepared['status']=='PASS' and prepared['manifest']==pin and prepared['aa_catalog']==m['aa_catalog']
        rt.m=dict(m,baseline=prepared['baseline']);rt.candidate=prepared['image']
        envelope=read(stage/'install-envelope.json')
        assert envelope==dict(source=m['source'],manifest_sha256=pin,prepared_sha256=prepared_pin)
        if action=='activate':
            core.activate(rt,policy,prepared,envelope)
        else:
            deployed=core.verified_markers(stage,sha(stage/'install-envelope.json'),prepared,envelope)
            current=core.verify(rt,policy,'after',prepared)
            assert current['started']==read(stage/'verified-closed.json')['started']
            rt.assert_config(prepared['baseline']);rt.assert_open()
            save(stage,'independent-verified.json',dict(status='PASS',manifest=pin,prepared_sha256=prepared_pin,
                deployed_sha256=sha(stage/'deployed.json'),image=current['image'],started=current['started'],
                workers=len(current['workers']),historical_guard=receipts[0],player_qa='open'))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=('prepare','activate','verify'))
    p.add_argument('--stage',type=Path,required=True);p.add_argument('--manifest-sha256',required=True)
    p.add_argument('--prepared-sha256');a=p.parse_args();run(a.action,a.stage,a.manifest_sha256,a.prepared_sha256)
