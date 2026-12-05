"""Isolated exact baseline reproduction and single-unit strict contract rebuild."""
import gzip,json,subprocess,sys
from pathlib import Path
sys.path.insert(0,'/work');import build as b
R=Path('/tmp/nightcap-balance-classic-20261204');N=R/'rounding-20261205/native'
def main():
    local='--local' in sys.argv;target='local' if local else 'production'
    base=R/'combined-local/after' if local else Path('/tmp/item-attunement-all-final-20261204/after')
    if local:
        parent=json.loads((R/'combined-build-local-results.json').read_bytes());inputs=parent['candidate_link_inputs'];expected=parent['candidate']
    else:
        parent=json.loads(gzip.decompress((base.parent/'native-build.json.gz').read_bytes()));inputs=parent['link_inputs'];expected=parent['zone']
    for path,pin in inputs.items():assert b.pin(path)==pin,path
    assert b.pin(base/'zone')==expected
    b.stage=Path('/tmp/bag-sort-native-20261130/stage')
    # These retained overlays inherited unchanged PCHs from their own parent.
    b.pch=Path('/tmp/heroic-shield-ac-20261203-local/candidate/zone.pch') if local else Path('/tmp/item-attunement-all-20261204/after/zone.pch')
    root=N/target;root.mkdir(exist_ok=True);before=root/'before';before.mkdir(exist_ok=True);after=root/'after';after.mkdir(exist_ok=True)
    layer=json.loads((base/'vfs.json').read_bytes());roots={r['name']:r for r in layer['roots']}
    headers=('dungeon_contract.h','last_lantern_catalog.h')
    for name in headers:
        key=str(b.source/'common'/name);original=Path(roots.get(key,{}).get('external-contents',key))
        assert original.read_bytes().replace(b'\r\n',b'\n')==(N/('before-'+name)).read_bytes().replace(b'\r\n',b'\n'),name
    extra={Path(p).name.removesuffix('.cpp.o').removesuffix('.o'):p for p in inputs if p.endswith('.o')}
    if '--resume' not in sys.argv:
        b.compile('dungeon_service',base/'vfs.json',before/'dungeon_service.o')
    baseline=b.link(extra|{'dungeon_service':str(before/'dungeon_service.o')},before)
    assert b.pin(before/'zone')==expected,'Exact unchanged-unit baseline reproduction failed'
    print(target+' baseline reproduced '+expected,flush=True)
    for name in headers:
        key=str(b.source/'common'/name);roots[key]={'type':'file','name':key,'external-contents':str(N/name)}
    layer['roots']=list(roots.values());vfs=after/'vfs.json';vfs.write_text(json.dumps(layer))
    # Standalone tests use the same target macros/header roots without zone PCH globals.
    flags=b.flags(b.obj_path/'main.cpp.o');flags=flags[:flags.index('-MD')]
    for option in ('-include-pch','-include'):
        i=flags.index(option);assert flags[i-1]=='-Xclang';del flags[i-1:i+3]
    for arm,overlay in [('before',base/'vfs.json'),('after',vfs)]:
        folder=root/arm
        for source in ('contract_test','cache_validator'):
            cmd=flags+['-ivfsoverlay',str(overlay),'-I'+str(b.source),'-O0','-UNDEBUG','-DAFTER='+str(int(arm=='after')),str(N/(source+'.cpp')),'-o',str(folder/source)]
            b.command(cmd,folder/(source+'-compile.log'))
        b.command([str(folder/'contract_test')],folder/'contract-test.log')
    b.compile('dungeon_service',vfs,after/'dungeon_service.o')
    candidate=b.link(extra|{'dungeon_service':str(after/'dungeon_service.o')},after)
    common=inputs.keys()&candidate.keys();assert len(common)==143 and all(inputs[p]==candidate[p] for p in common)
    deps=subprocess.check_output(['ldd',str(after/'zone')],text=True);assert 'not found' not in deps
    report=dict(status='PASS',target=target,baseline={'zone':expected},binaries={'zone':b.pin(after/'zone')},
        runtime_contract_sha256=b.pin(N/'runtime-contract.json'),last_lantern_catalog_sha256=b.pin(N/'lantern-after.json'),
        headers={name:b.pin(N/name) for name in headers},retained_inputs=len(common),link_inputs=candidate,
        vfs_sha256=b.pin(vfs),cache_validator_sha256=b.pin(after/'cache_validator'),
        baseline_cache_validator_sha256=b.pin(before/'cache_validator'),tests=json.loads((N/'test-scope.json').read_bytes()),
        source_sha256=b.pin(N/'build.py'),scope='Isolated candidate build only; no installation or player acceptance')
    (root/'build.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='link_inputs'}),flush=True)
if __name__=='__main__':main()
