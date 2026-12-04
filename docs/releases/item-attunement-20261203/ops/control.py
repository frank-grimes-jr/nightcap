"""Stage and monitor the paired AA release after the verified AC/STR deployment."""
import argparse
import base64
import gzip
import hashlib
import io
import json
from pathlib import Path
import re
import shlex
import subprocess
import tarfile

HERE=Path(__file__).resolve().parent
ROOT=Path(__file__).resolve().parents[4]
PRIVATE=ROOT/'artifacts/item-attunement-20261203/production'
CLIENT=ROOT/'artifacts/item-attunement-20261203/client/signed'
NAME='item-attunement-20261203-v1'
REMOTE='/opt/nightcap/releases/'+NAME
BASE_ZONE='6652f9ed72fcff8998281cf69b447c00234ab6c54da4730d829ea6f6b57b9fd9'
SSH=['C:/Windows/System32/OpenSSH/ssh.exe','-i','C:/Users/verre/.ssh/nightcap_ovh',
     '-o','BatchMode=yes','-o','ConnectTimeout=15','-o','StrictHostKeyChecking=yes','ubuntu@135.148.47.202']
WORKERS='''import hashlib,json
from pathlib import Path
rows=[]
for proc in Path('/proc').glob('[0-9]*'):
 try:
  if str((proc/'exe').readlink())=='/opt/nightcap/bin/zone':
   with (proc/'exe').open('rb') as f:pin=hashlib.file_digest(f,'sha256').hexdigest()
   rows.append(dict(pid=int(proc.name),sha256=pin,start_ticks=(proc/'stat').read_text().split()[21]))
 except (FileNotFoundError,ProcessLookupError):pass
assert len(rows)==12
print(json.dumps(sorted(rows,key=lambda r:r['pid'])))
'''


def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path):return json.loads(path.read_bytes())
def remote(code):
    result=subprocess.run([*SSH,'sudo -n python3 -'],input=code,text=True,encoding='utf-8',capture_output=True,timeout=900)
    if result.returncode:raise RuntimeError(result.stderr[-3000:])
    return result.stdout


def capture():
    dependency=read(HERE/'dependency.json')
    assert dependency['ac_str_deployment_complete'] and dependency['expected_zone']==BASE_ZONE
    code='''import datetime,hashlib,importlib.util,json,shutil,types
from pathlib import Path
path=Path('/opt/nightcap/releases/stock-worn-atk-20261113-v1/release.py')
spec=importlib.util.spec_from_file_location('stock',path);op=importlib.util.module_from_spec(spec);spec.loader.exec_module(op);op.initialize()
game=op.r.compact('game');pending=[op];seen=set();helpers={}
while pending:
 module=pending.pop()
 if id(module) in seen:continue
 seen.add(id(module));file=getattr(module,'__file__','') or ''
 if not file.startswith('/opt/nightcap/releases/'):continue
 helpers[file]=op.sha(Path(file));pending.extend(v for v in vars(module).values() if isinstance(v,types.ModuleType))
result=dict(captured_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),image=game['image_id'],
 services={k:op.r.compact(k) for k in ('game','gateway','db','web','tunnel')},base_hashes=op.r.image_hashes(game['image_id']),
 caches=op.h.caches(),channel=op.sha(op.ROOT/'data/public/channel.json'),stock_operator=op.sha(path),helpers=helpers,
 players=op.a.prior.players(),free=shutil.disk_usage(op.ROOT).free,archive_free=shutil.disk_usage('/mnt/archive').free)
assert game['running'] and game['health']=='healthy'
op.r.running(game['image_id'],{k[4:]:v for k,v in result['base_hashes'].items() if k.startswith('bin/')})
print(json.dumps(result))
'''
    result=json.loads(remote(code))
    assert result['base_hashes']['bin/zone']==BASE_ZONE
    assert result['channel']==read(HERE.parent/'client/candidate.json')['previous_channel_sha256']
    (HERE/'production-before.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('captured_utc','image','players','free','archive_free')}))


def stage():
    before=read(HERE/'production-before.json');proof=read(PRIVATE/'build.json')
    assert proof==read(HERE.parent/'linked-builds.json')['production'], 'Build differs from reviewed release record'
    assert proof['retained_link_inputs']==142 and proof['total_link_inputs']==144
    names=['common/item_xp_aa.h','common/item_xp_inventory.h','common/nightcap_aa_policy.h',
           'zone/aa.cpp','zone/advanced_loot_inventory.cpp','zone/advanced_loot_inventory.h']
    for name in names:
        path='server-mods/code/'+name
        reviewed=subprocess.check_output(['git','show','32521ee89:'+path],cwd=ROOT).replace(b'\r\n',b'\n')
        assert (ROOT/path).read_bytes().replace(b'\r\n',b'\n')==reviewed, 'Unreviewed gameplay source: '+path
        assert subprocess.check_output(['git','show','HEAD:'+path],cwd=ROOT).replace(b'\r\n',b'\n')==reviewed
    full=(PRIVATE/'native-build.json.gz').read_bytes();assert sha(full)==proof['full_receipt_sha256']
    full=json.loads(gzip.decompress(full));assert proof['status']=='PASS' and proof['base_zone']==BASE_ZONE
    binary=(PRIVATE/'zone').read_bytes();assert sha(binary)==proof['zone']
    # Export the exact contract header resolved by the compiled VFS.
    code='''import base64,json,sys
from pathlib import Path
sys.path.insert(0,'/work/ascended-seven');import native
layer=json.loads(Path('/tmp/item-attunement-after-ac-20261203-production/candidate/vfs.json').read_bytes())
p=native.source_from(layer,Path('/tmp/nightcap-raid-augments-shipping-20261112-v3/source/common/dungeon_contract.h'))
print(base64.b64encode(p.read_bytes()).decode())
'''
    header=base64.b64decode(subprocess.check_output(['docker','exec','-i','nightcap-qa-build-20261127','python3','-'],input=code.encode()).strip(),validate=True)
    assert sha(header)==full['effective_source']['common/dungeon_contract.h']
    compiled={}
    for family,section in (('schema','SchemaChecks'),('content','ContentChecks')):
        block=header.decode().split('inline constexpr ContractCheck '+section+'[] = {',1)[1].split('\n};',1)[0]
        compiled[family]=[dict(label=m[0],sql=m[1],expected=m[2]) for m in re.findall(r'\{"([^"]+)",R"NC\((.*?)\)NC","([^"]+)"\}',block)]
        assert compiled[family]
    summary=dict(binaries={'zone':proof['zone']},baseline={'zone':BASE_ZONE},full_build_receipt_sha256=proof['full_receipt_sha256'],
                 approved_patch=proof['approved_patch'],retained_link_inputs=proof['retained_link_inputs'],smoke=proof['smoke'])
    files={'release.py':(HERE/'release.py').read_bytes(),'bin/zone':binary,
           'runtime-contract.json':(json.dumps(compiled,indent=2)+'\n').encode(),'build.json':(json.dumps(summary,indent=2)+'\n').encode()}
    for name in ('publish.py','test_publish.py'):
        files['client/'+name]=(HERE.parent/'client'/name).read_bytes()
    for name in ('channel.json','previous-channel.json','dbstr_us.txt'):
        files['client/'+name]=(CLIENT/name).read_bytes()
    client=read(HERE.parent/'client/candidate.json')
    assert sha(files['client/channel.json'])==client['channel_sha256']
    assert sha(files['client/previous-channel.json'])==client['previous_channel_sha256']
    assert sha(files['client/dbstr_us.txt'])==client['archive_sha256']['dbstr_us.txt']
    assert client['release']==2026120301 and client['assets_preserved']==149
    assert sha(files['client/previous-channel.json'])==before['channel']
    manifest={k:before[k] for k in ('image','services','base_hashes','caches','channel','stock_operator','helpers')}
    manifest.update(source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
                    binaries=summary['binaries'],files={k:sha(v) for k,v in files.items()})
    files['manifest.json']=(json.dumps(manifest,indent=2)+'\n').encode()
    archive=io.BytesIO()
    with tarfile.open(fileobj=archive,mode='w:gz',compresslevel=2) as tar:
        for name,data in files.items():
            entry=tarfile.TarInfo(name);entry.size=len(data);entry.mode=0o700 if name=='bin/zone' else 0o600
            tar.addfile(entry,io.BytesIO(data))
    payload=archive.getvalue()
    installer='''import hashlib,io,os,sys,tarfile
from pathlib import Path
os.umask(0o077);raw=sys.stdin.buffer.read();assert hashlib.sha256(raw).hexdigest()==pin
folder=Path(destination);assert not folder.exists();folder.mkdir(mode=0o700)
with tarfile.open(fileobj=io.BytesIO(raw),mode='r:gz') as archive:
 members=archive.getmembers();assert len(members)==len(files) and {m.name for m in members}==set(files)
 for member in members:
  target=folder/member.name;assert member.isfile() and not member.issym() and target.resolve().is_relative_to(folder)
  data=archive.extractfile(member).read();assert hashlib.sha256(data).hexdigest()==files[member.name]
  target.parent.mkdir(parents=True,mode=0o700,exist_ok=True)
  with target.open('xb') as out:out.write(data);out.flush();os.fsync(out.fileno())
  target.chmod(0o700 if member.name=='bin/zone' else 0o600)
print(destination)
'''
    code=f'pin={sha(payload)!r}\ndestination={REMOTE!r}\nfiles={ {k:sha(v) for k,v in files.items()}!r}\n'+installer
    subprocess.run([*SSH,shlex.join(['sudo','-n','python3','-c',code])],input=payload,check=True,timeout=300)
    (HERE/'staged.json').write_bytes(files['manifest.json']);(HERE/'build.json').write_bytes(files['build.json'])


def action(name,start):
    code='''import datetime,json,subprocess,time
from pathlib import Path
folder=Path(destination)
if action=='status':
 import sys
 sys.path.insert(0,'/opt/nightcap/releases/bag-auto-sort-20261130-f9f2aaf84f51');import common
 state=common.state('game')['State'];approved=json.loads((folder/'preflight.json').read_bytes()) if (folder/'preflight.json').exists() else {}
 print(json.dumps(dict(players=common.world('GetPlayerCount') if state['Running'] else None,game_running=state['Running'],
  healthy=state.get('Health',{}).get('Status'),preflight={k:v for k,v in approved.items() if k!='runtime_files'},
  receipts=sorted(str(p.relative_to(folder)) for p in (folder/'evidence').rglob('*.json')))))
 raise SystemExit(0)
command=['/usr/bin/python3','-B',str(folder/'release.py'),'activate-authorized-drain' if action=='activate' else action]
if action=='verify':
 result=json.loads(subprocess.check_output(command,text=True));snapshots=[]
 for _ in range(2):
  snapshots.append(json.loads(subprocess.check_output(['docker','exec','-i','nightcap-production-game-1','python3','-'],input=worker_code.encode())))
  if len(snapshots)==1:time.sleep(15)
 assert snapshots[0]==snapshots[1] and all(row['sha256']==result['binaries']['zone'] for row in snapshots[1])
 result.update(zone_workers=snapshots[1],worker_identity_stable_seconds=15,verified_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
  backup=json.loads((folder/'evidence/activation/backup.json').read_bytes()),client=json.loads((folder/'evidence/activation/client-published.json').read_bytes()))
 print(json.dumps(result))
else:
 unit='nightcap-'+folder.name+'-'+action;log=folder/(action+'.log')
 if start:
  assert action in ('preflight','activate','rollback') and not log.exists(),'Existing action: inspect receipts, do not replay'
  with log.open('x'):pass
  subprocess.run(['systemd-run','--unit='+unit,'--property=WorkingDirectory='+str(folder),'--property=StandardOutput=append:'+str(log),'--property=StandardError=append:'+str(log),*command],check=True)
 state=subprocess.check_output(['systemctl','show',unit,'--property=LoadState,ActiveState,Result,ExecMainStatus'],text=True)
 print(json.dumps(dict(state=state.splitlines(),detail=log.read_text()[-3000:] if log.exists() else '',
  receipts=sorted(str(p.relative_to(folder)) for p in (folder/'evidence').rglob('*.json')))))
'''
    output=remote(f'destination={REMOTE!r}\naction={name!r}\nstart={start!r}\nworker_code={WORKERS!r}\n'+code)
    if name=='verify':(HERE/'production-verified.json').write_text(json.dumps(json.loads(output),indent=2)+'\n')
    print(output)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=('capture','stage','preflight','activate','rollback','verify','status'))
    parser.add_argument('--start',action='store_true');args=parser.parse_args()
    if args.action=='capture':capture()
    elif args.action=='stage':stage()
    else:action(args.action,args.start)
