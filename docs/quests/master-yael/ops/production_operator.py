"""Explicit authenticated production preparation/install/verification.

Requires the actual LocalDev receipt chain and current main/test ancestry. Never replay.
"""
import argparse
import gzip
import json
import os
from pathlib import Path
import sys
import types

sys.dont_write_bytecode=True


def load(name,path):
    mod=types.ModuleType(name);mod.__file__=str(path)
    exec(compile(path.read_bytes(),str(path),'exec'),mod.__dict__);return mod


def save_receipt(stage,name,value):
    assert Path(name).name==name
    with (stage/name).open('x',encoding='utf8') as stream:
        json.dump(value,stream,indent=2);stream.write('\n');stream.flush();os.fsync(stream.fileno())
    # A durable file alone does not guarantee its new directory entry survives
    # a host crash. Persist terminal/SQL fences before advancing the lifecycle.
    fd=os.open(stage,os.O_RDONLY)
    try:os.fsync(fd)
    finally:os.close(fd)


def authenticate(stage,pin):
    import hashlib
    def sha(p):
        with Path(p).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
    assert __debug__ and stage.is_dir() and not stage.is_symlink()
    assert sha(stage/'manifest.json')==pin
    m=json.loads((stage/'manifest.json').read_bytes())
    assert m['kind']=='master-yael-spawn-v1' and m['environment']=='production', 'Production installer only'
    assert set(m['binaries'])=={'zone'} and m['binaries']['zone']==m['files']['zone']
    assert sha(Path(__file__))==m['files']['production_operator.py']
    for name,digest in m['files'].items():
        p=stage/name
        assert Path(name).name==name and p.is_file() and not p.is_symlink() and sha(p)==digest,name
    for p,digest in m['helpers'].items():assert sha(p)==digest
    assert {'yael-before.json','yael-after.json','yael-forward.sql','yael-rollback.sql','yael-rehearsal.json',
            'yael_release.py','binary_release.py','projection.json','production_gate.py',
            'production_release.py','historical_guard.py','original-preimages.json.gz','local-validation.json'}<=m['files'].keys()
    return m


def prepared(stage,pin,prepared_pin,m,sha):
    assert prepared_pin and sha(stage/'prepared.json')==prepared_pin
    p=json.loads((stage/'prepared.json').read_bytes())
    assert p['status']=='PASS' and p['manifest']==pin and p['baseline']==m['baseline']
    assert p['aa_catalog']==m['aa_catalog'] and p['image_built_sha256']==sha(stage/'image-built.json')
    built=json.loads((stage/'image-built.json').read_bytes())
    assert p['image']==built['image'] and p['image']!=m['baseline']['image']
    assert built['binaries']==dict(m['baseline']['binaries'],**m['binaries'])
    assert p['spawn_rehearsal']==json.loads((stage/'yael-rehearsal.json').read_bytes())
    assert p['spawn_rehearsal']['forward_sha256']==m['files']['yael-forward.sql']
    assert p['spawn_rehearsal']['rollback_sha256']==m['files']['yael-rollback.sql']
    return p


def run(action,stage,pin,prepared_pin=None,ancestry=None,ancestry_pin=None):
    stage=stage.resolve();m=authenticate(stage,pin)
    assert not any(n in sys.modules for n in ('paired_runtime','content','data_runtime'))
    sys.path.insert(0,str(stage))
    import binary_release as binary
    import yael_release as yael
    import production_gate as gate
    import content,paired_runtime,aa_catalog
    core=load('install_core',stage/'install_core.py');native=load('native_probe',stage/'native_world_probe.py')
    policy=content.Policy(stage/'correction.json.gz')
    projection=yael.SpawnProjection(json.loads((stage/'yael-before.json').read_bytes()),json.loads((stage/'yael-after.json').read_bytes()))
    def save(name,value):
        save_receipt(stage,name,value)
    pairing=gate.validate_pair(json.loads((stage/'local-validation.json').read_bytes()),m,
        json.loads((stage/'native-candidate.json').read_bytes()))
    release=load('predecessor_release',stage/'production_release.py')
    historical=load('historical_guard',stage/'historical_guard.py')
    for name,digest in historical.LEGACY_FILES.items():
        assert binary.sha(historical.LEGACY.parent/name)==digest
    import item_stat_rounding
    originals=types.SimpleNamespace(rows={r['id']:r for r in json.loads(gzip.decompress((stage/'original-preimages.json.gz').read_bytes()))['items']})
    projected=release.expected_originals(originals,policy,item_stat_rounding.apply,'after')
    Base=release.runtime_class(paired_runtime.Runtime,native,aa_catalog)
    Runtime=binary.runtime_class(Base)
    with historical.rounded_guard(originals,item_stat_rounding.FIELDS,projected,[]):
        rt=Runtime(stage,m,save)
    with rt.locks():
        assert authenticate(stage,pin)==m
        if action=='prepare':
            assert not any((stage/n).exists() for n in (*yael.TERMINAL,'prepared.json','image-built.json'))
            rt.check_locks();before=rt.snapshot();rt.compare(before,m['baseline'])
            assert before['started']==m['baseline']['started'] and before['workers']==m['baseline']['workers']
            items=policy.verify(rt.sql,'after');rt.contract('after');rt.assert_open();rt.assert_config(m['baseline'])
            outside=projection.outside(rt.sql);projection.verify(rt.sql,'before',outside)
            rehearsal=json.loads((stage/'yael-rehearsal.json').read_bytes())
            assert rehearsal['status']=='PASS' and rehearsal['forward_sha256']==m['files']['yael-forward.sql']
            image=rt.image()
            after=rt.stable();assert before==after
            projection.verify(rt.sql,'before',outside)
            save('prepared.json',dict(status='PASS',manifest=pin,image=image,baseline=before,items=items,
                aa_catalog=m['aa_catalog'],storage=rt.storage(),image_built_sha256=binary.sha(stage/'image-built.json'),
                spawn_outside=outside,spawn_rehearsal=rehearsal,local_pairing=pairing))
        elif action=='activate':
            assert ancestry and binary.sha(ancestry)==ancestry_pin
            p=prepared(stage,pin,prepared_pin,m,binary.sha)
            assert p['local_pairing']==pairing
            gate.activate_production(rt,policy,p,json.loads(ancestry.read_bytes()),projection,binary)
        else:
            p=prepared(stage,pin,prepared_pin,m,binary.sha)
            assert not any((stage/n).exists() for n in ('held.json','recovery-started.json','independent-verified.json'))
            assert p['local_pairing']==pairing
            deployed=json.loads((stage/'deployed.json').read_bytes())
            assert deployed['status']=='PASS' and deployed['manifest']==pin and deployed['source']==m['source']
            assert deployed['image']==p['image'] and deployed['spawn_sql_sha256']==m['files']['yael-forward.sql']
            assert json.loads((stage/'opening.json').read_bytes())['image']==p['image']
            assert json.loads((stage/'spawn-sql-verified.json').read_bytes())['state']=='after'
            current=yael.verify(rt,policy,p,projection,binary,candidate=True)
            assert current['started']==json.loads((stage/'verified-closed.json').read_bytes())['started']
            rt.assert_config(p['baseline']);rt.assert_open()
            save('independent-verified.json',dict(status='PASS',manifest=pin,source=m['source'],
                prepared_sha256=binary.sha(stage/'prepared.json'),native_binding=m['native_binding'],
                deployed_sha256=binary.sha(stage/'deployed.json'),image=current['image'],started=current['started'],
                workers=current['workers'],spawn_sql_sha256=m['files']['yael-forward.sql'],local_pairing=pairing,player_qa='open'))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=('prepare','activate','verify'))
    p.add_argument('--stage',type=Path,required=True);p.add_argument('--manifest-sha256',required=True)
    p.add_argument('--prepared-sha256');p.add_argument('--ancestry',type=Path);p.add_argument('--ancestry-sha256')
    a=p.parse_args();run(a.action,a.stage,a.manifest_sha256,a.prepared_sha256,a.ancestry,a.ancestry_sha256)
