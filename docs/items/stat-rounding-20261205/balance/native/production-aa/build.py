"""Preserve the deployed AA release; overlay only reviewed rounded contracts.

No ninja build, source materialization or runtime writes. All outputs are new.
"""
import hashlib,json,shlex,subprocess,sys
from pathlib import Path
S=Path('/tmp/thj-aa-completion-20261205');B=S/'build';SOURCE=S/'source'
N=Path('/tmp/nightcap-stat-rounding-aa-20261205')
PINS=dict(zone='1e116cbbc9bde7ac1ba580d737704d078cd6e89b130f9fbff479e1fcd026feef',
 world='7d064f3437c8198722c537a089a9df183bd877a25852c18bc3baf5ac99e51925',
 shared_memory='255d385170a6c13f6f646c680e4993e653cec3db12f348a505d153b60cca5e9c')
HEADERS={'dungeon_contract.h':('b7c3ba37592b16118a24a15fd70eb0039a6018a3a0457ea7cad603d8349e7b9d','c4ddbefc09a0a4d2d58d74e193a7fc26351f889c850abacb272577f14593f899'),
 'last_lantern_catalog.h':('27548a0322b3e43db32ae551e4c9a7382f46b45afaf90126daa49aea71cabd01','20c4c64403f9642b4c64a63c03739228a0c4b53dc994687ed4a4bc1c58fe3b76')}
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
def run(cmd,log):
    with (N/(log+'.log')).open('wb') as f:r=subprocess.run(list(map(str,cmd)),cwd=B,stdout=f,stderr=subprocess.STDOUT)
    if r.returncode:raise RuntimeError(log+' failed: '+(N/(log+'.log')).read_text(errors='replace')[-2500:])
def recipe(target):return shlex.split(subprocess.check_output(['ninja','-t','commands',target],cwd=B,text=True).splitlines()[-1])
def main():
    for name,pin in PINS.items():assert sha(B/'bin'/name)==pin,name
    shipping=json.loads((S/'native-build.json').read_bytes());assert shipping['targets']==PINS
    for name,r in shipping['input_manifest'].items():assert sha(SOURCE/name)==r['compiled_source_sha256'],name
    for name,(before,after) in HEADERS.items():
        assert sha(SOURCE/'common'/name)==before and sha(N/name)==after,name
    obj='zone/CMakeFiles/zone.dir/dungeon_service.cpp.o'
    compile_cmd=recipe(obj);compile_flags=compile_cmd[:compile_cmd.index('-MD')]
    link=recipe('bin/zone');assert link[:2]==[':','&&'] and link[-2:]==['&&',':'];link=link[2:-2]
    tokens=[p for p in link if p.endswith(('.o','.a')) or '.so' in Path(p).name]
    paths={p:str((B/p).resolve()) if not Path(p).is_absolute() else p for p in tokens}
    inputs={p:sha(p) for p in paths.values()}
    deps=subprocess.check_output(['ninja','-t','deps'],cwd=B,text=True)
    consumers=[];target=None
    for line in deps.splitlines():
        if line and not line.startswith(' '):target=line.split(': #deps',1)[0]
        elif any(line.strip()==str(SOURCE/'common'/h) for h in HEADERS):consumers.append(target)
    assert set(consumers)=={obj},sorted(set(consumers))
    before=N/'before';after=N/'after';before.mkdir(exist_ok=True);after.mkdir(exist_ok=True)
    pins=dict(shipping_receipt_sha256=sha(S/'native-build.json'),inputs=inputs,commands={'compile':compile_cmd,'link':link},
        source_sha256=sha(SOURCE/'zone/dungeon_service.cpp'),item_data_sha256=sha(SOURCE/'common/item_data.h'),
        pch_sha256=sha(Path(compile_flags[compile_flags.index('-include-pch')+2])),consumers=sorted(set(consumers)))
    prior=N/'baseline-inputs.json'
    if prior.exists():assert json.loads(prior.read_bytes())==pins,'Retained input drift'
    else:write(prior,pins)
    def relink(destination,replacement=None):
        cmd=[paths.get(p,p) for p in link];cmd[cmd.index('-o')+1]=str(destination)
        if replacement:cmd[cmd.index(paths[obj])]=str(replacement)
        run(cmd,destination.parent.name+'-'+destination.name+'-link')
    # Establish the actual current link before the expensive unchanged-TU build.
    relink(before/'zone-retained');assert sha(before/'zone-retained')==PINS['zone']
    print('PASS AA retained link reproduces '+PINS['zone'],flush=True)
    if '--resume' not in sys.argv:run(compile_flags+['-o',str(before/'dungeon_service.o'),'-c',str(SOURCE/'zone/dungeon_service.cpp')],'baseline-compile')
    relink(before/'zone',before/'dungeon_service.o');assert sha(before/'zone')==PINS['zone'],'Unchanged AA TU reproduction failed'
    print('PASS AA unchanged dungeon_service reproduction',flush=True)
    overlay={'version':0,'use-external-names':False,'roots':[{'type':'file','name':str(SOURCE/'common'/h),'external-contents':str(N/h)} for h in HEADERS]}
    vfs=after/'vfs.json';write(vfs,overlay)
    standalone=compile_flags.copy()
    for flag in ('-include-pch','-include'):
        i=standalone.index(flag);assert standalone[i-1]=='-Xclang';del standalone[i-1:i+3]
    standalone+=['-O0','-g0','-UNDEBUG','-I'+str(SOURCE)]
    for arm in ('before','after'):
        folder=N/arm;flags=standalone+(['-ivfsoverlay',str(vfs)] if arm=='after' else [])
        for src in ('contract_test','cache_validator','item_layout'):
            run(flags+['-DAFTER='+str(int(arm=='after')),str(N/(src+'.cpp')),'-o',str(folder/src)],arm+'-'+src+'-compile')
        run([folder/'contract_test'],arm+'-contract-test')
    layout=json.loads(subprocess.check_output([after/'item_layout']))
    assert layout['size']==1332 and layout['ID']==440 and len(layout['fields'])==24
    write(N/'item-layout.json',layout)
    print('PASS AA569item/15776mutation tests and typed layout',flush=True)
    run(compile_flags+['-ivfsoverlay',str(vfs),'-o',str(after/'dungeon_service.o'),'-c',str(SOURCE/'zone/dungeon_service.cpp')],'candidate-compile')
    relink(after/'zone',after/'dungeon_service.o')
    for p,pin in inputs.items():assert sha(p)==pin,'Retained AA object drift: '+p
    for name,pin in PINS.items():assert sha(B/'bin'/name)==pin
    dependencies=subprocess.check_output(['ldd','-r',str(after/'zone')],text=True,stderr=subprocess.STDOUT)
    assert 'not found' not in dependencies and 'undefined symbol' not in dependencies
    empty=N/'empty-game-directory';empty.mkdir(exist_ok=True)
    smoke=subprocess.run([after/'zone'],cwd=empty,capture_output=True,text=True,timeout=30)
    output=smoke.stdout+smoke.stderr;assert smoke.returncode==1 and 'Loading server configuration failed' in output and 'Connecting to MySQL' not in output
    candidate={p:h for p,h in inputs.items() if p!=paths[obj]};candidate[str(after/'dungeon_service.o')]=sha(after/'dungeon_service.o')
    report=dict(status='PASS',target='production-aa',baseline=PINS,binaries={'zone':sha(after/'zone')},
        preserved_binaries={k:v for k,v in PINS.items() if k!='zone'},
        runtime_contract_sha256=sha(N/'runtime-contract.json'),before_runtime_contract_sha256=sha(N/'before-runtime-contract.json'),
        last_lantern_catalog_sha256=sha(N/'lantern-after.json'),before_last_lantern_catalog_sha256=sha(N/'lantern-before.json'),
        headers={h:sha(N/h) for h in HEADERS},retained_inputs=len(inputs)-1,link_inputs=candidate,
        cache_validator_sha256=sha(after/'cache_validator'),baseline_cache_validator_sha256=sha(before/'cache_validator'),
        shared_memory_sha256=PINS['shared_memory'],item_data_header_sha256=pins['item_data_sha256'],
        item_layout_sha256=sha(N/'item-layout.json'),layout_probe_sha256=sha(after/'item_layout'),
        baseline_inputs_sha256=sha(prior),source_sha256=sha(N/'build.py'),vfs_sha256=sha(vfs),
        regression_source_sha256=sha(N/'contract_test.cpp'),validator_source_sha256=sha(N/'cache_validator.cpp'),
        tests=json.loads((N/'test-scope.json').read_bytes()),smoke={'missing_config_rejected':True,'database_connection_attempted':False},
        scope='New AA shipping baseline; only exact rounded contract consumer rebuilt. No installation.')
    write(N/'build.json',report);print(json.dumps({k:v for k,v in report.items() if k!='link_inputs'}),flush=True)
if __name__=='__main__':main()
