"""Reproduce current two-TU baseline and build final scoped gameplay candidate."""
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys

R=Path('/tmp/nightcap-balance-classic-20261204')
S=Path('/tmp/item-attunement-after-ac-20261203-production/candidate')
UNITS=('effects','special_attacks')


def main():
    global S
    local='--local-baseline' in sys.argv
    if local:S=Path('/tmp/heroic-shield-ac-20261203-local/candidate')
    spec=importlib.util.spec_from_file_location('shipping_builder','/work/build.py')
    b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
    b.stage=Path('/tmp/bag-sort-native-20261130/stage');b.pch=S/'zone.pch'
    manifest=json.loads((R/('shipping-build-local.json' if local else 'shipping-build.json')).read_bytes())
    expected='a2653757a57698e1bdbbd140d75afab879a6fa6a02c5ffad8347ad01547c0dc1' if local else 'cc1dfc09331f9fc91e18d9c73579c5a9bbf915bf7fb32bef77e36889d5d8920c'
    assert manifest['zone']==expected
    for path,digest in manifest['link_inputs'].items():assert b.pin(path)==digest
    extra={Path(p).name.removesuffix('.cpp.o').removesuffix('.o'):p for p in manifest['link_inputs'] if p.endswith('.o')}
    root=R/('combined-local' if local else 'combined');root.mkdir(exist_ok=True)
    before=root/'before';before.mkdir(exist_ok=True)
    for name in UNITS:
        b.compile(name,S/'vfs.json',before/(name+'.o'))
        print('Compiled unchanged current '+name,flush=True)
    baseline_inputs=b.link(extra|{name:str(before/(name+'.o')) for name in UNITS},before)
    assert b.pin(before/'zone')==expected,'Two-unit baseline failed exact shipping reproduction'
    print('PASS unchanged effects+special_attacks reproduce '+expected,flush=True)
    layer=json.loads((S/'vfs.json').read_bytes());roots={r['name']:r for r in layer['roots']}
    after=root/'after';(after/'source/zone').mkdir(parents=True,exist_ok=True)
    original={}
    for name in UNITS:
        key=str(b.source/'zone'/(name+'.cpp'));src=Path(roots.get(key,{}).get('external-contents',key))
        original[name]=b.pin(src);(after/'source/zone'/(name+'.cpp')).write_bytes(src.read_bytes().replace(b'\r\n',b'\n'))
    patch=R/'combined.patch'
    paths=set(re.findall(r'^diff --git a/(\S+) b/',patch.read_text(),re.M))
    assert paths=={'server-mods/code/zone/'+name+'.cpp' for name in UNITS},paths
    subprocess.run(['patch','--batch','--forward','--fuzz=0','-p3','-i',str(patch)],cwd=after/'source',check=True)
    for name in UNITS:
        key=str(b.source/'zone'/(name+'.cpp'));roots[key]={'type':'file','name':key,'external-contents':str(after/'source/zone'/(name+'.cpp'))}
    layer['roots']=list(roots.values());vfs=after/'vfs.json';vfs.write_text(json.dumps(layer))
    for name in UNITS:
        b.compile(name,vfs,after/(name+'.o'))
        print('Compiled combined candidate '+name,flush=True)
    candidate_inputs=b.link(extra|{name:str(after/(name+'.o')) for name in UNITS},after)
    common=baseline_inputs.keys()&candidate_inputs.keys()
    assert len(common)==142 and all(baseline_inputs[p]==candidate_inputs[p] for p in common)
    result={'target':'local' if local else 'production','baseline':expected,'candidate':b.pin(after/'zone'),'units':list(UNITS),'retained_inputs':len(common),
            'baseline_link_inputs':baseline_inputs,'candidate_link_inputs':candidate_inputs,'source_before':original,
            'source_after':{name:b.pin(after/'source/zone'/(name+'.cpp')) for name in UNITS},'patch':b.pin(patch),
            'diagnostics':{},'measurements':'pending','scope':'Production-shaped candidate only; no deployment'}
    (R/('combined-build-local-results.json' if local else 'combined-build-results.json')).write_text(json.dumps(result,indent=2)+'\n')
    print('PASS combined production-shaped candidate '+result['candidate'],flush=True)


if __name__=='__main__':main()
