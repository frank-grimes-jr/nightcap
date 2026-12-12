"""Bounded, pre-main production preimage probes; no configuration or DB access."""
import base64
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

ROOT=Path(__file__).resolve().parents[4]
STAGE=Path('/tmp/nightcap-personal-progression-successor-20261209/production-v2')
CONTAINER='nightcap-qa-build-20261127'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def native(data):
    evidence=STAGE/'evidence-v2';evidence.mkdir(exist_ok=False)
    root=Path('/tmp/thj-aa-completion-20261205/source')
    types=data['map_types'];headers=evidence/'type-headers';headers.mkdir()
    for row in types.values():
        relative=row['path'].split('/source/',1)[1];path=root/relative;raw=path.read_bytes()
        assert row['declaration'] in raw.decode()
        row.update(path=str(path),header_sha256=sha(path));(headers/path.name).write_bytes(raw)
    (evidence/'static-map-types.json').write_text(json.dumps(types,indent=2)+'\n')
    layout_source=evidence/'rule_layout.cpp';layout_source.write_bytes(base64.b64decode(data['layout']))
    command=['clang++','-std=c++20','-I'+str(root),str(layout_source),'-o',str(evidence/'rule-layout')]
    subprocess.run(command,check=True)
    layout=subprocess.check_output([evidence/'rule-layout']);(evidence/'rule-layout.json').write_bytes(layout)
    layout_headers={}
    for name in ['rulesys.h','ruletypes.h','types.h']:
        path=root/'common'/name;layout_headers[str(path)]=sha(path);shutil.copyfile(path,headers/name)
    (evidence/'rule-layout-proof.json').write_text(json.dumps(dict(command=command,header_inputs=layout_headers,source_sha256=sha(layout_source),layout=json.loads(layout)),indent=2)+'\n')
    script=base64.b64decode(data['snapshot']).decode().replace('/tmp/nightcap-personal-progression-rule-layout.json',str(evidence/'rule-layout.json')).replace('/tmp/nightcap-personal-progression-static-map-types.json',str(evidence/'static-map-types.json'))
    script=script.replace("output=Path('/tmp')/(binary.parent.name+'-'+binary.name+'-static-snapshot-v3.json')", "output=Path('"+str(evidence)+"')/(binary.parent.name+'-'+binary.name+'-static-snapshot.json')")
    (evidence/'static_snapshot.py').write_text(script)
    binaries={'shipping':Path('/tmp/nightcap-raid-appearance-20261208-v1/production/zone.full'),'preimage':STAGE/'preimages/zone'}
    logs=[];snapshots={}
    for name,binary in binaries.items():
        command=['gdb','-q','-batch','-ex','set auto-load safe-path /','-ex','break *main','-ex','run','-ex','source '+str(evidence/'static_snapshot.py'),str(binary)]
        result=subprocess.run(command,capture_output=True,text=True,timeout=60)
        logs.append(dict(command=command,returncode=result.returncode,stdout=result.stdout,stderr=result.stderr))
        (evidence/(name+'-invocation.json')).write_text(json.dumps(logs[-1],indent=2)+'\n')
        assert result.returncode==0
        capture=evidence/(binary.parent.name+'-'+binary.name+'-static-snapshot.json');snapshots[name]=json.loads(capture.read_bytes());assert snapshots[name]['status']=='PASS_CAPTURE' and not snapshots[name]['errors']
        for unit in ['client_packet','effects']:
            raw=subprocess.check_output(['objdump','-d','--disassemble=_GLOBAL__sub_I_'+unit+'.cpp',str(binary)])
            (evidence/(unit+'-'+name+'-linked-ctor.txt')).write_bytes(raw)
    (evidence/'static-invocations.json').write_text(json.dumps(logs,indent=2)+'\n')
    assert snapshots['shipping']['hashes']==snapshots['preimage']['hashes']
    assert snapshots['shipping']['kinds']==snapshots['preimage']['kinds']
    (evidence/'static-comparison.json').write_text(json.dumps(dict(status='PASS',identities=len(snapshots['shipping']['hashes']),errors=0,binaries={k:sha(v) for k,v in binaries.items()}),indent=2)+'\n')
    cfg=evidence/'review_constructor_cfg.py';cfg.write_bytes(base64.b64decode(data['cfg']));subprocess.run(['python3',cfg],check=True)
    for unit,version in [('aa','v2'),('client_packet','v3')]:
        shutil.copyfile(Path('/tmp/twin-grip-native-20261206')/version/'sources.json',evidence/('twin-grip-'+version+'-sources.json'))
    for path in (STAGE/'preimages').glob('*-comparison.json'):shutil.copyfile(path,evidence/path.name)
    print('Production static state PASS '+str(len(snapshots['shipping']['hashes'])),flush=True)

def main():
    old=ROOT/'artifacts/personal-progression/native/local-v1/evidence'
    data={'script':base64.b64encode(Path(__file__).read_bytes()).decode(),'map_types':json.loads((old/'static-map-types.json').read_bytes()),
          'snapshot':base64.b64encode((ROOT/'docs/quests/personal-era/native/static_snapshot.py').read_bytes()).decode(),
          'layout':base64.b64encode((ROOT/'docs/quests/personal-era/native/rule_layout.cpp').read_bytes()).decode(),
          'cfg':base64.b64encode((old/'review_constructor_cfg.py').read_bytes()).decode()}
    loader="import json,sys,base64;d=json.load(sys.stdin);n={'__name__':'native','__file__':'/tmp/nightcap/docs/quests/personal-era/native/evidence.py'};exec(base64.b64decode(d['script']),n);n['native'](d)"
    subprocess.run(['docker','exec','-i',CONTAINER,'python3','-c',loader],input=json.dumps(data).encode(),check=True)
    out=ROOT/'artifacts/personal-progression/native/successor-20261209/production-final/evidence'
    subprocess.run(['docker','cp',CONTAINER+':'+str(STAGE/'evidence-v2'),str(out)],check=True)

if __name__=='__main__':main()
