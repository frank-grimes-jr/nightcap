"""Explicit authenticated successor preparation/install/verification.

Production requires independently verified local progression receipts. Never replay.
"""
import argparse
import json
import os
from pathlib import Path
import sys
import types

sys.dont_write_bytecode=True


def durable_save(stage,name,value):
    assert Path(name).name==name
    target=stage/name;pending=stage/(name+'.pending')
    assert not target.exists() and not pending.exists()
    with pending.open('x',encoding='utf8') as stream:
        json.dump(value,stream,indent=2);stream.write('\n');stream.flush();os.fsync(stream.fileno())
    if os.name=='nt':
        import ctypes
        from ctypes import wintypes
        move=ctypes.WinDLL('kernel32',use_last_error=True).MoveFileExW
        move.argtypes=[wintypes.LPCWSTR,wintypes.LPCWSTR,wintypes.DWORD];move.restype=wintypes.BOOL
        # No REPLACE_EXISTING: receipt fences are exclusive. WRITE_THROUGH
        # makes the atomic name publication durable on the Windows host.
        if not move(str(pending),str(target),0x8):raise ctypes.WinError(ctypes.get_last_error())
    else:
        os.link(pending,target);pending.unlink()
        fd=os.open(stage,os.O_RDONLY|os.O_DIRECTORY)
        try:os.fsync(fd)
        finally:os.close(fd)


def load(name,path):
    mod=types.ModuleType(name);mod.__file__=str(path)
    exec(compile(path.read_bytes(),str(path),'exec'),mod.__dict__);return mod


def authenticate(stage,pin):
    import hashlib
    def sha(p):
        with Path(p).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
    assert __debug__ and stage.is_dir() and not stage.is_symlink()
    assert sha(stage/'manifest.json')==pin
    m=json.loads((stage/'manifest.json').read_bytes())
    assert m['kind']=='personal-era-successor-v2' and m['environment'] in ('local','production'), 'Reviewed successor installer only'
    assert (m['environment']=='local')==(os.name=='nt'),'Wrong operator host'
    if m['environment']=='production':assert stage.is_relative_to('/mnt/archive')
    assert set(m['binaries'])=={'zone'} and m['binaries']['zone']==m['files']['zone']
    assert sha(Path(__file__))==m['files']['release_operator.py']
    for name,digest in m['files'].items():
        p=stage/name
        assert Path(name).name==name and p.is_file() and not p.is_symlink() and sha(p)==digest,name
    for p,digest in m['helpers'].items():assert sha(p)==digest
    assert {'tasks-before.json','tasks-after.json','tasks-forward.sql','tasks-rollback.sql','tasks-rehearsal.json',
            'progression_release.py','binary_release.py','projection.json','personal_era.pl','The_Ancient_Chronicler.pl','predecessor.py','appearance.py','plan.json','promotion.py'}<=m['files'].keys()
    return m


def prepared(stage,pin,prepared_pin,m,sha):
    assert prepared_pin and sha(stage/'prepared.json')==prepared_pin
    p=json.loads((stage/'prepared.json').read_bytes())
    assert p['status']=='PASS' and p['manifest']==pin and p['baseline']==m['baseline']
    assert p['aa_catalog']==m['aa_catalog'] and p['image_built_sha256']==sha(stage/'image-built.json')
    built=json.loads((stage/'image-built.json').read_bytes())
    assert built['quests']==m['quest_files'] and built['quests_after']==m['quests_after']
    assert p['image']==built['image'] and p['image']!=m['baseline']['image']
    assert built['binaries']==dict(m['baseline']['binaries'],**m['binaries'])
    assert p['task_rehearsal']==json.loads((stage/'tasks-rehearsal.json').read_bytes())
    assert p['task_rehearsal']['forward_sha256']==m['files']['tasks-forward.sql']
    assert p['task_rehearsal']['rollback_sha256']==m['files']['tasks-rollback.sql']
    return p


def run(action,stage,pin,prepared_pin=None,ancestry=None,ancestry_pin=None):
    stage=stage.resolve();m=authenticate(stage,pin)
    assert not any(n in sys.modules for n in ('paired_runtime','content','data_runtime'))
    sys.path.insert(0,str(stage))
    import progression_release as progression
    import predecessor
    projection=progression.TaskProjection(json.loads((stage/'tasks-before.json').read_bytes()),json.loads((stage/'tasks-after.json').read_bytes()))
    def save(name,value):durable_save(stage,name,value)
    rt,policy,binary=predecessor.runtime(stage,m,save,progression.runtime_class)
    if m['environment']=='production':
        import promotion
        promotion.validate_pair(json.loads((stage/'local-validation.json').read_bytes()),m)
    with rt.locks():
        assert authenticate(stage,pin)==m
        if action=='prepare':
            assert not any((stage/n).exists() for n in (*progression.TERMINAL,'prepared.json','image-built.json'))
            rt.check_locks();rt.task_rules();before=rt.snapshot();rt.compare(before,m['baseline']);rt.verify_quests(False)
            assert before['started']==m['baseline']['started'] and before['workers']==m['baseline']['workers']
            items=policy.verify(rt.sql,'after');rt.contract('after');rt.assert_open();rt.assert_config(m['baseline'])
            outside=projection.outside(rt.sql);projection.verify(rt.sql,'before',outside)
            rehearsal=json.loads((stage/'tasks-rehearsal.json').read_bytes())
            assert rehearsal['status']=='PASS' and rehearsal['forward_sha256']==m['files']['tasks-forward.sql']
            image=rt.image()
            after=rt.stable();assert before==after
            projection.verify(rt.sql,'before',outside)
            save('prepared.json',dict(status='PASS',manifest=pin,image=image,baseline=before,items=items,
                aa_catalog=m['aa_catalog'],storage=rt.storage(),image_built_sha256=binary.sha(stage/'image-built.json'),
                task_outside=outside,task_rehearsal=rehearsal))
        elif action=='activate':
            assert ancestry and binary.sha(ancestry)==ancestry_pin
            p=prepared(stage,pin,prepared_pin,m,binary.sha)
            progression.activate(rt,policy,p,json.loads(ancestry.read_bytes()),projection,binary)
        else:
            p=prepared(stage,pin,prepared_pin,m,binary.sha)
            assert not any((stage/n).exists() for n in ('held.json','recovery-started.json','independent-verified.json'))
            deployed=json.loads((stage/'deployed.json').read_bytes())
            assert deployed['status']=='PASS' and deployed['manifest']==pin and deployed['source']==m['source']
            assert deployed['image']==p['image'] and deployed['task_sql_sha256']==m['files']['tasks-forward.sql']
            assert json.loads((stage/'opening.json').read_bytes())['image']==p['image']
            assert json.loads((stage/'task-sql-verified.json').read_bytes())['state']=='after'
            current=progression.verify(rt,policy,p,projection,binary,candidate=True)
            assert current['started']==json.loads((stage/'verified-closed.json').read_bytes())['started']
            rt.assert_config(p['baseline']);rt.assert_open()
            save('independent-verified.json',dict(status='PASS',manifest=pin,source=m['source'],
                prepared_sha256=binary.sha(stage/'prepared.json'),native_binding=m['native_binding'],
                deployed_sha256=binary.sha(stage/'deployed.json'),image=current['image'],started=current['started'],
                workers=current['workers'],quests_after=m['quests_after'],task_sql_sha256=m['files']['tasks-forward.sql'],player_qa='open'))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=('prepare','activate','verify'))
    p.add_argument('--stage',type=Path,required=True);p.add_argument('--manifest-sha256',required=True)
    p.add_argument('--prepared-sha256');p.add_argument('--ancestry',type=Path);p.add_argument('--ancestry-sha256')
    a=p.parse_args();run(a.action,a.stage,a.manifest_sha256,a.prepared_sha256,a.ancestry,a.ancestry_sha256)
