"""Reproduce the AC release, then link only the AA/item-training delta. Never install."""
import argparse
import base64
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
FILES = ['common/item_xp_aa.h', 'common/item_xp_inventory.h', 'common/nightcap_aa_policy.h',
         'zone/aa.cpp', 'zone/advanced_loot_inventory.cpp', 'zone/advanced_loot_inventory.h']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--local-baseline', action='store_true')
    args = parser.parse_args()
    target = 'local' if args.local_baseline else 'production'
    private = ROOT/'artifacts/item-attunement-20261203'/target
    private.mkdir(parents=True, exist_ok=True)
    patch = subprocess.check_output(['git', 'diff', '--binary', '--no-ext-diff',
        'ad375c13e', '32521ee89', '--', *['server-mods/code/'+n for n in FILES]], cwd=ROOT)
    (private/'approved.patch').write_bytes(patch)
    script = r'''
import base64,gzip,hashlib,json,shutil,subprocess,sys
from pathlib import Path
sys.path.insert(0,'/work');import build as b
sys.path.insert(0,'/work/ascended-seven');import native
base=Path('/tmp/heroic-shield-ac-20261203'+('-local' if LOCAL else ''))
out=Path('/tmp/item-attunement-after-ac-20261203-'+('local' if LOCAL else 'production'))
out.mkdir();baseline=out/'baseline';baseline.mkdir();candidate=out/'candidate';candidate.mkdir()
b.stage=Path('/tmp/bag-sort-native-20261130/stage')
expected='a2653757a57698e1bdbbd140d75afab879a6fa6a02c5ffad8347ad01547c0dc1' if LOCAL else '6652f9ed72fcff8998281cf69b447c00234ab6c54da4730d829ea6f6b57b9fd9'
extra={'loot':'/tmp/ascended-seven-20261127/final/loot.o','client_packet':str(b.out/'candidate/client_packet.o')}
extra.update({n:str(base/'candidate'/(n+'.o')) for n in ('attack','bonuses','tune')})
if LOCAL:extra['dungeon_service']=str(b.out/'contract/dungeon_service.o')
else:extra.update({n:'/tmp/raid-native-20261202/candidate/'+n+'.o' for n in ('dungeon_service','mob','spawn2')})
oldinputs=b.link(extra,baseline);assert b.pin(baseline/'zone')==expected,'AC predecessor did not reproduce'
print('Exactly reproduced AC predecessor '+expected,flush=True)
layer=json.loads((base/'candidate/vfs.json').read_bytes())
source=candidate/'source';source.mkdir();before={}
for name in FILES:
 p=source/name;p.parent.mkdir(parents=True,exist_ok=True)
 old=native.source_from(layer,b.source/name)
 if old.exists():p.write_bytes(old.read_bytes().replace(b'\r\n',b'\n'));before[name]=b.pin(p)
 else:before[name]=None
patch=out/'approved.patch';patch.write_bytes(base64.b64decode(PATCH,validate=True))
subprocess.run(['patch','--batch','--forward','--fuzz=0','-p3','-i',str(patch)],cwd=source,check=True)
roots={r['name']:r for r in layer['roots']}
for name in FILES:roots[str(b.source/name)]={'type':'file','name':str(b.source/name),'external-contents':str(source/name)}
layer['roots']=list(roots.values());vfs=candidate/'vfs.json';vfs.write_text(json.dumps(layer))
effective={str(p.relative_to(b.source)):b.pin(native.source_from(layer,p)) for p in b.source.rglob('*') if p.is_file() and '.git' not in p.parts}
pchflags=b.flags(b.obj_path/'cmake_pch.hxx.pch');pchflags=pchflags[:pchflags.index('-MD')]
b.pch=candidate/'zone.pch'
b.command([*pchflags,'-ivfsoverlay',str(vfs),'-o',str(b.pch),'-c',str(b.build/b.obj_path/'cmake_pch.hxx.cxx')],candidate/'pch.log')
for name in ('aa','advanced_loot_inventory'):
 obj=candidate/(name+'.o');b.compile(name,vfs,obj);extra[name]=str(obj);print('Compiled '+name,flush=True)
newinputs=b.link(extra,candidate);same=oldinputs.keys() & newinputs.keys()
assert len(oldinputs)==len(newinputs)==144 and len(same)==142
assert all(oldinputs[n]==newinputs[n] for n in same)
assert native.dependencies(candidate/'zone')==native.dependencies(baseline/'zone')
assert all(b.pin(native.source_from(layer,b.source/name))==pin for name,pin in effective.items())
symbols=subprocess.check_output(['nm','-C',candidate/'zone'],text=True)
for symbol in (' T Mob::GetShieldACBonus()', ' T Client::SortBags()', ' T NightcapLoot::AttuneItem(Client*)', ' T NightcapLoot::AwardItemExperience(Client*, unsigned long)'):
 assert symbol in symbols,symbol
report={'status':'PASS','target':('local' if LOCAL else 'production'),'base_zone':expected,
 'zone':b.pin(candidate/'zone'),'source_before':before,'source_after':{n:b.pin(source/n) for n in FILES},
 'approved_patch':b.pin(patch),'retained_link_inputs':len(same),'total_link_inputs':len(newinputs),
 'link_inputs':newinputs,'vfs_sha256':b.pin(vfs),'effective_source':effective,
 'smoke':native.smoke(candidate/'zone'),'scope':'Linked candidate only; no installation or runtime changes'}
raw=(json.dumps(report,indent=2)+'\n').encode();(out/'native-build.json.gz').write_bytes(gzip.compress(raw))
summary={k:v for k,v in report.items() if k not in ('effective_source','link_inputs')}
summary['full_receipt_sha256']=b.pin(out/'native-build.json.gz')
(out/'build.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary),flush=True)
'''
    preamble = f'LOCAL={args.local_baseline!r}\nFILES={FILES!r}\nPATCH={base64.b64encode(patch).decode()!r}\n'
    container = 'nightcap-qa-build-20261127'
    result = subprocess.run(['docker', 'exec', '-i', container, 'python3', '-'], input=preamble+script, text=True)
    remote = '/tmp/item-attunement-after-ac-20261203-'+target
    for name in ('build.json', 'native-build.json.gz'):
        subprocess.run(['docker', 'cp', container+':'+remote+'/'+name, str(private/name)], check=True)
    if result.returncode == 0:
        subprocess.run(['docker', 'cp', container+':'+remote+'/candidate/zone', str(private/'zone')], check=True)
    raise SystemExit(result.returncode)


if __name__ == '__main__':
    main()
