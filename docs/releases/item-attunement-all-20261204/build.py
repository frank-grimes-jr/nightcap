"""Link the full-wallet activation over the exact shipping visible-AA binary."""
import base64
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
PRIVATE = ROOT / 'artifacts/item-attunement-all-20261204'
FILES = ('common/item_xp_aa.h', 'common/item_xp_inventory.h', 'zone/advanced_loot_inventory.cpp')
BASE = '79fe4d565e32c1ab4fbc62012b8473c9285100d4e9ae71b5c4c482fb198f58b1'


def main():
    PRIVATE.mkdir(parents=True, exist_ok=True)
    patch = subprocess.check_output(['git', 'diff', '99ac7e552', '--',
        *['server-mods/code/' + name for name in FILES]], cwd=ROOT)
    assert patch
    (HERE / 'approved.patch').write_bytes(patch)
    files = {name: (ROOT / 'server-mods/code' / name).read_text(encoding='utf-8') for name in FILES}
    script = r'''
import gzip,hashlib,json,subprocess,sys
from pathlib import Path
sys.path.insert(0,'/work');import build as b
sys.path.insert(0,'/work/ascended-seven');import native
root=Path('/tmp/item-attunement-all-final-20261204');root.mkdir()
before=root/'before';before.mkdir();after=root/'after';after.mkdir()
prior=Path('/tmp/item-attunement-visible-20261204')
shipping=json.loads(gzip.decompress((prior/'native-build.json.gz').read_bytes()))
assert shipping['zone']==BASE
inputs=shipping['link_inputs']
for path,pin in inputs.items():assert b.pin(path)==pin,path
extra={Path(p).name.removesuffix('.cpp.o').removesuffix('.o'):p for p in inputs if p.endswith('.o')}
b.stage=Path('/tmp/bag-sort-native-20261130/stage')
b.pch=prior/'after/zone.pch'
layer=json.loads((prior/'after/vfs.json').read_bytes())
units=('aa','advanced_loot_inventory')
for name in units:b.compile(name,prior/'after/vfs.json',before/(name+'.o'))
old=b.link(extra|{name:str(before/(name+'.o')) for name in units},before)
assert b.pin(before/'zone')==BASE,'Unchanged AA did not reproduce shipping binary'
print('Reproduced exact shipping visible-AA baseline',flush=True)
roots={r['name']:r for r in layer['roots']};source=after/'source';source.mkdir();pre={}
for name,text in FILES.items():
 pre[name]=b.pin(native.source_from(layer,b.source/name))
 p=source/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text)
 roots[str(b.source/name)]={'type':'file','name':str(b.source/name),'external-contents':str(p)}
layer['roots']=list(roots.values());vfs=after/'vfs.json';vfs.write_text(json.dumps(layer))
pchflags=b.flags(b.obj_path/'cmake_pch.hxx.pch');pchflags=pchflags[:pchflags.index('-MD')]
b.pch=after/'zone.pch'
b.command([*pchflags,'-ivfsoverlay',str(vfs),'-o',str(b.pch),'-c',str(b.build/b.obj_path/'cmake_pch.hxx.cxx')],after/'pch.log')
for name in units:b.compile(name,vfs,after/(name+'.o'))
new=b.link(extra|{name:str(after/(name+'.o')) for name in units},after)
common=old.keys()&new.keys()
assert len(old)==len(new)==144 and len(common)==142
assert all(old[p]==new[p] for p in common)
assert native.dependencies(after/'zone')==native.dependencies(before/'zone')
contract=native.source_from(layer,b.source/'common/dungeon_contract.h')
report=dict(status='PASS',base_zone=BASE,zone=b.pin(after/'zone'),
 source_before=pre,source_after={n:b.pin(source/n) for n in FILES},
 retained_link_inputs=len(common),total_link_inputs=len(new),link_inputs=new,
 vfs_sha256=b.pin(vfs),runtime_contract_header=b.pin(contract),smoke=native.smoke(after/'zone'),
 scope='All-points item training only;142retained native inputs; linked candidate, not installed')
raw=(json.dumps(report,indent=2)+'\n').encode();(root/'native-build.json.gz').write_bytes(gzip.compress(raw))
summary={k:v for k,v in report.items() if k!='link_inputs'}
summary['full_receipt_sha256']=b.pin(root/'native-build.json.gz')
(root/'build.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary),flush=True)
'''
    preamble = f'BASE={BASE!r}\nFILES={files!r}\n'
    container = 'nightcap-qa-build-20261127'
    result = subprocess.run(['docker', 'exec', '-i', container, 'python3', '-'],
                            input=preamble + script, text=True)
    if result.returncode:
        raise SystemExit(result.returncode)
    for name in ('build.json', 'native-build.json.gz'):
        subprocess.run(['docker', 'cp', container + ':/tmp/item-attunement-all-final-20261204/' + name,
                        str(PRIVATE / name)], check=True)
    subprocess.run(['docker', 'cp', container + ':/tmp/item-attunement-all-final-20261204/after/zone',
                    str(PRIVATE / 'zone')], check=True)
    (HERE / 'build.json').write_bytes((PRIVATE / 'build.json').read_bytes())


if __name__ == '__main__':
    main()
