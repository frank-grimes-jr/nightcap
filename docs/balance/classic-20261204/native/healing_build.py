"""Recompile current effects baseline, then narrow approved healing patch.

Produces isolated production-shaped candidate and paired diagnostics. Never deploys.
"""
import importlib.util
import json
from pathlib import Path
import subprocess

R=Path('/tmp/nightcap-balance-classic-20261204')
S=Path('/tmp/item-attunement-after-ac-20261203-production/candidate')


def main():
    spec=importlib.util.spec_from_file_location('shipping_builder','/work/build.py')
    b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
    b.stage=Path('/tmp/bag-sort-native-20261130/stage');b.pch=S/'zone.pch'
    manifest=json.loads((R/'shipping-build.json').read_bytes())
    extra={Path(p).name.removesuffix('.cpp.o').removesuffix('.o'):p for p in manifest['link_inputs'] if p.endswith('.o')}
    root=R/'healing';root.mkdir(exist_ok=True)
    before=root/'before';before.mkdir(exist_ok=True)
    b.compile('effects',S/'vfs.json',before/'effects.o')
    baseline_inputs=b.link(extra|{'effects':str(before/'effects.o')},before)
    assert b.pin(before/'zone')==manifest['zone'],'Unmodified effects recompilation did not reproduce shipping'
    print('PASS unmodified effects compile/relink reproduces shipping',flush=True)
    layer=json.loads((S/'vfs.json').read_bytes());roots={r['name']:r for r in layer['roots']}
    original_name=str(b.source/'zone/effects.cpp')
    original=Path(roots.get(original_name,{}).get('external-contents',original_name))
    after=root/'after';(after/'source/zone').mkdir(parents=True,exist_ok=True)
    src=after/'source/zone/effects.cpp';src.write_bytes(original.read_bytes().replace(b'\r\n',b'\n'))
    subprocess.run(['patch','--batch','--forward','--fuzz=0','-p3','-i',str(R/'healing.patch')],cwd=after/'source',check=True)
    roots[original_name]={'type':'file','name':original_name,'external-contents':str(src)}
    layer['roots']=list(roots.values());vfs=after/'vfs.json';vfs.write_text(json.dumps(layer))
    b.compile('effects',vfs,after/'effects.o')
    candidate_inputs=b.link(extra|{'effects':str(after/'effects.o')},after)
    # Pair both effects objects with exactly the current diagnostic adapters/probe.
    original_flags=b.flags
    def flags(target):
        opts=original_flags(target)
        if target=='bin/zone':opts[3:3]=[str(R/'probe.o'),'-Wl,--wrap=_ZNSt13random_device9_M_getvalEv','-Wl,--wrap=gettimeofday','-Wl,--wrap=time']
        return opts
    b.flags=flags
    diag={}
    for label,effects in [('before',before/'effects.o'),('after',after/'effects.o')]:
        out=root/('diagnostic-'+label);out.mkdir(exist_ok=True)
        b.link(extra|{'effects':str(effects),'main':str(R/'main.o'),'client':str(R/'client.o')},out)
        diag[label]=b.pin(out/'zone')
    result={'baseline':b.pin(before/'zone'),'candidate':b.pin(after/'zone'),
            'baseline_link_inputs':baseline_inputs,'candidate_link_inputs':candidate_inputs,
            'diagnostics':diag,'baseline_effects':b.pin(original),'candidate_effects':b.pin(src),
            'patch':b.pin(R/'healing.patch'),'measurements':'pending'}
    (R/'healing-build-results.json').write_text(json.dumps(result,indent=2)+'\n')
    print('PASS production-shaped candidate and paired diagnostics linked',flush=True)


if __name__=='__main__':main()
