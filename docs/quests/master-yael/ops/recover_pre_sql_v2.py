"""One-shot baseline-only recovery of the exact held LocalDev v2 stage.

No migration, inverse, backup restore or candidate boot. Authenticate this new
operator by its separately reviewed SHA before invoking it. Old stage stays
immutable except new exclusive recovery receipts.
"""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import sys
import types

PINS = {
    'manifest.json': '6fe7e476247e83cb78f1547faf804b6d6b53ea9c73886a6c6336b3f0d4699ab5',
    'prepared.json': 'dc2b829861f14ec7223da62da031a8e9a7f65c295466730258995fb1823dbed6',
    'held.json': '1978c68301373455e0e3665944b155b89ee35450d04a849fc7a4612325d6457a',
    'backup.json': '5a78d52ac36e33b49c7814ec2dddc8ae5494178bbeb0b885a5a7eb43b8a29649',
    'locked-boot.json': 'ad4547f6d42bf96f47a1f2b38f81ff5ad01d7a1a05c86487a00843db4b95a24b',
}
FORBIDDEN = ('spawn-sql-started.json','spawn-sql-verified.json','image-selected.json',
    'opening.json','deployed.json','recovery-started.json','recovery-held.json',
    'recovery-complete.json')

def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def read(p):return json.loads(Path(p).read_bytes())

def load(name,p):
    m=types.ModuleType(name);m.__file__=str(p)
    exec(compile(p.read_bytes(),str(p),'exec'),m.__dict__);return m

def recover(rt, policy, prepared, projection, binary, operator_pin):
    """Caller holds lifecycle locks and has authenticated exact stage and helpers."""
    assert __debug__ and rt.m['environment']=='local'
    assert not any((rt.stage/n).exists() for n in FORBIDDEN), 'Never replay recovery or uncertain SQL'
    assert read(rt.stage/'held.json')==dict(stop_attempted=True,opening_attempted=False)
    lock=read(rt.stage/'locked-boot.json');backup=read(rt.stage/'backup.json')
    assert backup['gzip_integrity'] and sha(backup['path'])==backup['sha256']
    rt.check_locks();rt.assert_stopped();rt.stopped_guard(prepared,recovery=False)
    rt.ensure_locked_boot(lock)
    projection.verify(rt.sql,'before',prepared['spawn_outside'])
    assert policy.verify(rt.sql,'after')==prepared['items']
    rt.contract('after');rt.aa_check()
    saved,market=rt.saved(),rt.market()
    rt.save('recovery-started.json',dict(kind='baseline-only-pre-sql-v2',operator_sha256=operator_pin,
        pins=PINS,backup_sha256=backup['sha256'],source=rt.m['source']))
    opening=False
    try:
        rt.save('recovery-locked-boot.json',lock)
        rt.save('recovery-state-before.json',dict(saved=saved,market=market))
        expected=rt.boot_state(saved,prefix='recovery-')
        assert rt.saved()==saved and rt.market()==market
        rt.select(prepared['baseline']['image'])
        rt.start()
        current=binary.verify(rt,policy,prepared,candidate=False,closed=True)
        assert current['image']==prepared['baseline']['image']
        assert current['started']!=prepared['baseline']['started']
        assert len(current['workers'])==12
        projection.verify(rt.sql,'before',prepared['spawn_outside'])
        assert rt.saved()==expected
        rotation=rt.verify_market(market,current['started'])
        rt.restore_boot(lock)
        rt.assert_config(prepared['baseline']);rt.assert_closed()
        assert rt.saved()==expected
        rt.save('recovery-verified-closed.json',dict(started=current['started'],market=rotation))
        rt.save('recovery-opening.json',dict(image=prepared['baseline']['image']))
        opening=True;rt.open_admission()
        final=binary.verify(rt,policy,prepared,candidate=False)
        assert final['started']==current['started']
        projection.verify(rt.sql,'before',prepared['spawn_outside'])
        rt.assert_open();assert rt.players()==0
        prior=read(rt.stage/'capture.json')
        final['image_ref']=rt.state()['Config']['Image']
        final['publication'][str(rt.rt.ops.PTR)]=sha(rt.rt.ops.PTR)
        rt.save('recovery-capture.json',dict(status='PASS',environment='local',current=final,
            players=0,aa_catalog=rt.m['aa_catalog'],predecessor_manifest=prior['predecessor_manifest'],
            predecessor_verified_sha256=prior['predecessor_verified_sha256'],
            recovery_operator_sha256=operator_pin,recovery_pins=PINS,
            recovery_source=rt.m['source'],recovery_started_sha256=sha(rt.stage/'recovery-started.json')))
        rt.save('recovery-complete.json',dict(status='PASS',image=final['image'],started=final['started'],
            capture_sha256=sha(rt.stage/'recovery-capture.json'),gameplay_sql_applied=False,
            database_restored=False,yael_installed=False))
    except BaseException:
        try:rt.hold(not opening)
        finally:rt.save('recovery-held.json',dict(opening_attempted=opening))
        raise

def run(stage,operator_pin):
    assert __debug__ and sha(__file__)==operator_pin
    stage=stage.resolve();assert stage.is_dir() and not stage.is_symlink()
    for name,pin in PINS.items():assert sha(stage/name)==pin,name
    m=read(stage/'manifest.json')
    assert sha(stage/'release_operator.py')==m['files']['release_operator.py']
    operator=load('authenticated_yael_operator',stage/'release_operator.py')
    assert operator.authenticate(stage,PINS['manifest.json'])==m
    assert not any(n in sys.modules for n in ('paired_runtime','data_runtime','content','binary_release','yael_release'))
    sys.path.insert(0,str(stage));sys.dont_write_bytecode=True
    import paired_runtime,content,binary_release,yael_release,aa_catalog
    core=load('recovery_core',stage/'install_core.py');native=load('recovery_native',stage/'native_world_probe.py')
    def save(name,value):
        assert Path(name).name==name
        with (stage/name).open('x',encoding='utf8',newline='\n') as f:
            json.dump(value,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
    prepared=operator.prepared(stage,PINS['manifest.json'],PINS['prepared.json'],m,sha)
    rt=binary_release.runtime_class(core.runtime_class(paired_runtime.Runtime,native,aa_catalog))(stage,m,save)
    projection=yael_release.SpawnProjection(read(stage/'yael-before.json'),read(stage/'yael-after.json'))
    policy=content.Policy(stage/'correction.json.gz')
    with rt.locks():
        assert operator.authenticate(stage,PINS['manifest.json'])==m
        for name,pin in PINS.items():assert sha(stage/name)==pin,name
        recover(rt,policy,prepared,projection,binary_release,operator_pin)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--stage',type=Path,required=True)
    p.add_argument('--operator-sha256',required=True);a=p.parse_args();run(a.stage,a.operator_sha256)
