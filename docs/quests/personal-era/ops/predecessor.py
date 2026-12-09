"""Authenticated appearance predecessor and shared read-only runtime construction."""
import copy
import base64
import gzip
import hashlib
import json
from pathlib import Path
import sys
import types

def sha(path):
    with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(path):return json.loads(path.read_bytes())
def load(name,path):
    module=types.ModuleType(name);module.__file__=str(path)
    exec(compile(path.read_bytes(),str(path),'exec'),module.__dict__);return module

def capsule(stage):
    m=read(stage/"manifest.json")
    names=["manifest.json","prepared.json","deployed.json","independent-verified.json","verified-closed.json"]
    if m["environment"]=="local":names.extend(["image-selected.json","reboot-verified-closed.json"])
    return {"receipts":{n:base64.b64encode((stage/n).read_bytes()).decode() for n in names if (stage/n).exists()},"helpers":{n:base64.b64encode(Path(n).read_bytes()).decode() for n in m["helpers"]}}

def authenticate(stage,pin,capsule=None):
    assert sha(stage/'manifest.json')==pin
    def receipt(name):
        if capsule is None:return (stage/name).read_bytes()
        return base64.b64decode(capsule['receipts'][name],validate=True)
    def item(name):return json.loads(receipt(name))
    assert hashlib.sha256(receipt('manifest.json')).hexdigest()==pin
    m=item('manifest.json')
    assert m['kind']=='raid-art-20261208' and m['environment'] in ('local','production')
    for name,digest in m['files'].items():
        path=stage/name
        assert Path(name).name==name and path.is_file() and not path.is_symlink() and sha(path)==digest,name
    if capsule is None:
        for name,digest in m['helpers'].items():assert sha(name)==digest
    else:
        assert set(capsule['helpers'])==set(m['helpers'])
        for name,digest in m['helpers'].items():assert hashlib.sha256(base64.b64decode(capsule['helpers'][name],validate=True)).hexdigest()==digest,name
    p,d,i=(item(name) for name in ('prepared.json','deployed.json','independent-verified.json'))
    assert p['status']==d['status']==i['status']=='PASS'
    assert p['manifest']==i['manifest']==pin and i['source']==d['source']==m['source']
    assert i['prepared_sha256']==hashlib.sha256(receipt('prepared.json')).hexdigest() and i['deployed_sha256']==hashlib.sha256(receipt('deployed.json')).hexdigest()
    assert i['image']==p['image']==d['image']
    if m['environment']=='local':assert i['image']==item('image-selected.json')['image']
    assert i['admission']=='open' and i['header']==m['header'] and i['plan']==m['plan']
    assert len(i['workers'])==12 and all(w[2]==m['binaries']['zone'] for w in i['workers'])
    assert i['cache']['items']==p['rehearsal']['items_sha256']
    assert i['cache']['spells']==p['baseline']['cache']['spells']
    assert not any((stage/name).exists() for name in ('held.json','recovery-started.json'))
    expected=copy.deepcopy(p['baseline'])
    expected.update(image=i['image'],cache=i['cache'],restarts=i.get('restarts',0))
    expected['binaries'].update(m['binaries'])
    if i.get('recovery'):
        assert m['environment']=='local' and d.get('reboot') is True
        reboot=item('reboot-verified-closed.json')
        assert reboot['started']==i['started'] and reboot['restarts']==i['restarts']==1
        expected['services']=reboot['services']
    assert item('verified-closed.json')['started']==i['started']
    return m,p,i,expected

def runtime(stage,m,save,extension=lambda cls:cls):
    """Caller authenticates all stage/helper bytes before imports."""
    sys.path.insert(0,str(stage))
    import paired_runtime,aa_catalog,binary_release,appearance
    core=load('progression_core',stage/'install_core.py')
    native=load('progression_probe',stage/'native_world_probe.py')
    if m['environment']=='local':
        Base=core.runtime_class(paired_runtime.Runtime,native,aa_catalog)
        return extension(binary_release.runtime_class(Base))(stage,m,save),appearance.Policy(stage/'plan.json'),binary_release
    import content,item_stat_rounding
    release=load('progression_retained_production',stage/'production_release.py')
    historical=load('progression_retained_historical',stage/'historical_guard.py')
    for name,pin in historical.LEGACY_FILES.items():assert sha(historical.LEGACY.parent/name)==pin
    originals=types.SimpleNamespace(rows={r['id']:r for r in json.loads(gzip.decompress((stage/'original-preimages.json.gz').read_bytes()))['items']})
    projection=release.expected_originals(originals,content.Policy(stage/'correction.json.gz'),item_stat_rounding.apply,'after')
    Base=release.runtime_class(paired_runtime.Runtime,native,aa_catalog)
    with historical.rounded_guard(originals,item_stat_rounding.FIELDS,projection,[]):
        rt=extension(binary_release.runtime_class(Base))(stage,m,save)
    return rt,appearance.Policy(stage/'plan.json'),binary_release
