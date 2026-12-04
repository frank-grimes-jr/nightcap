"""Finish the reviewed unsigned-wallet correction over the verified bulk build."""
import gzip
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PRIVATE = ROOT / 'artifacts/item-attunement-all-20261204'


def main():
    files = {name: (ROOT / 'server-mods/code' / name).read_text(encoding='utf-8') for name in (
        'common/item_xp_aa.h', 'common/item_xp_inventory.h', 'zone/advanced_loot_inventory.cpp')}
    patch = subprocess.check_output(['git', 'diff', '99ac7e552', '--',
        *['server-mods/code/' + name for name in files]], cwd=ROOT)
    (HERE / 'approved.patch').write_bytes(patch)
    script = r'''
import gzip,hashlib,json,subprocess,sys
from pathlib import Path
sys.path.insert(0,'/work');import build as b
sys.path.insert(0,'/work/ascended-seven');import native
prior=Path('/tmp/item-attunement-all-20261204');parent_raw=(prior/'native-build.json.gz').read_bytes()
parent=json.loads(gzip.decompress(parent_raw))
shipping=json.loads(gzip.decompress(Path('/tmp/item-attunement-visible-20261204/native-build.json.gz').read_bytes()))
assert parent['status']=='PASS' and parent['base_zone']==shipping['zone']
assert b.pin(prior/'after/vfs.json')==parent['vfs_sha256']
for path,pin in parent['link_inputs'].items():assert b.pin(path)==pin,path
for name in ('common/item_xp_aa.h','common/item_xp_inventory.h'):
 assert b.pin(prior/'after/source'/name)==parent['source_after'][name]
 assert hashlib.sha256(FILES[name].encode()).hexdigest()==parent['source_after'][name]
root=Path('/tmp/item-attunement-all-final-20261204');root.mkdir();after=root/'after';after.mkdir()
source=after/'source/zone';source.mkdir(parents=True)
cpp=source/'advanced_loot_inventory.cpp';cpp.write_text(FILES['zone/advanced_loot_inventory.cpp'])
layer=json.loads((prior/'after/vfs.json').read_bytes());key=str(b.source/'zone/advanced_loot_inventory.cpp')
layer['roots']=[r for r in layer['roots'] if r['name']!=key]
layer['roots'].append({'type':'file','name':key,'external-contents':str(cpp)})
vfs=after/'vfs.json';vfs.write_text(json.dumps(layer))
b.stage=Path('/tmp/bag-sort-native-20261130/stage');b.pch=prior/'after/zone.pch'
b.compile('advanced_loot_inventory',vfs,after/'advanced_loot_inventory.o')
extra={Path(p).name.removesuffix('.cpp.o').removesuffix('.o'):p for p in parent['link_inputs'] if p.endswith('.o')}
inputs=b.link(extra|{'advanced_loot_inventory':str(after/'advanced_loot_inventory.o')},after)
common=shipping['link_inputs'].keys()&inputs.keys()
assert len(inputs)==144 and len(common)==142
assert all(shipping['link_inputs'][p]==inputs[p] for p in common)
assert native.dependencies(after/'zone')==native.dependencies(prior/'before/zone')
report=dict(parent,zone=b.pin(after/'zone'),link_inputs=inputs,vfs_sha256=b.pin(vfs),
 source_after={n:hashlib.sha256(s.encode()).hexdigest() for n,s in FILES.items()},
 incremental_parent_receipt_sha256=hashlib.sha256(parent_raw).hexdigest(),
 smoke=native.smoke(after/'zone'),scope='Final unsigned full-wallet snapshot and spent-only feedback; two native units changed from shipping')
raw=(json.dumps(report,indent=2)+'\n').encode();(root/'native-build.json.gz').write_bytes(gzip.compress(raw))
summary={k:v for k,v in report.items() if k!='link_inputs'}
summary['full_receipt_sha256']=b.pin(root/'native-build.json.gz')
(root/'build.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary),flush=True)
'''
    container = 'nightcap-qa-build-20261127'
    subprocess.run(['docker', 'exec', '-i', container, 'python3', '-'],
                   input=f'FILES={files!r}\n' + script, text=True, check=True)
    for name in ('build.json', 'native-build.json.gz'):
        subprocess.run(['docker', 'cp', container + ':/tmp/item-attunement-all-final-20261204/' + name,
                        str(PRIVATE / name)], check=True)
    subprocess.run(['docker', 'cp', container + ':/tmp/item-attunement-all-final-20261204/after/zone',
                    str(PRIVATE / 'zone')], check=True)
    (HERE / 'build.json').write_bytes((PRIVATE / 'build.json').read_bytes())


if __name__ == '__main__':
    main()
