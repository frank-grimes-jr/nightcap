"""Stage and monitor the immutable, owner-authorized OVH heroic STR and shield AC release."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import shlex
import subprocess
import tarfile

HERE = Path(__file__).resolve().parent
PRIVATE = Path('E:/EQ_Local_Dev/artifacts/heroic-shield-ac-20261203/production')
NAME = 'heroic-shield-ac-20261204-v1'
REMOTE = '/opt/nightcap/releases/'+NAME
SOURCE = '19e256a88a05da59bd772b6cc42430c583265ef0'
WORKERS = '''import hashlib,json
from pathlib import Path
out=[]
for proc in Path('/proc').glob('[0-9]*'):
 try:
  target=(proc/'exe').readlink()
  if str(target)=='/opt/nightcap/bin/zone':
   with (proc/'exe').open('rb') as stream:pin=hashlib.file_digest(stream,'sha256').hexdigest()
   out.append(dict(pid=int(proc.name),sha256=pin,start_ticks=(proc/'stat').read_text().split()[21]))
 except (FileNotFoundError,ProcessLookupError):pass
assert len(out)==12
print(json.dumps(sorted(out,key=lambda row:row['pid'])))
'''
SSH = ['C:/Windows/System32/OpenSSH/ssh.exe', '-i', 'C:/Users/verre/.ssh/nightcap_ovh',
       '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=15', '-o', 'StrictHostKeyChecking=yes',
       'ubuntu@135.148.47.202']


def sha(data):
    return hashlib.sha256(data).hexdigest()


def remote(code):
    result = subprocess.run([*SSH, 'sudo -n python3 -'], input=code, text=True,
                            encoding='utf-8', capture_output=True, timeout=900)
    if result.returncode:
        raise RuntimeError(result.stderr[-3500:])
    return result.stdout


def capture():
    code = '''import datetime,hashlib,importlib.util,json,shutil,types
from pathlib import Path
path=Path('/opt/nightcap/releases/stock-worn-atk-20261113-v1/release.py')
spec=importlib.util.spec_from_file_location('stock',path)
op=importlib.util.module_from_spec(spec);spec.loader.exec_module(op);op.initialize()
game=op.r.compact('game')
pending=[op];seen=set();helpers={}
while pending:
 module=pending.pop()
 if id(module) in seen:continue
 seen.add(id(module))
 file=getattr(module,'__file__','') or ''
 if not file.startswith('/opt/nightcap/releases/'):continue
 helpers[file]=op.sha(Path(file))
 pending.extend(v for v in vars(module).values() if isinstance(v,types.ModuleType))
out=dict(captured_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),image=game['image_id'],
 services={k:op.r.compact(k) for k in ('game','gateway','db','web','tunnel')},
 base_hashes=op.r.image_hashes(game['image_id']),caches=op.h.caches(),
 channel=op.sha(op.ROOT/'data/public/channel.json'),stock_operator=op.sha(path),helpers=helpers,
 players=op.a.prior.players(),free=shutil.disk_usage(op.ROOT).free,
 archive_free=shutil.disk_usage('/mnt/archive').free)
print(json.dumps(out))
'''
    data = json.loads(remote(code))
    assert data['base_hashes']['bin/zone'] == '656b744914f1c19837476667685de3678d0952e98ee16ba131a744039c1f8189'
    assert data['image'] == 'sha256:e8c5b08759e365fa75fc9d49f69293ebd9f64ab52919246b5a24dd4571ca4896'
    (HERE/'production-before.json').write_text(json.dumps(data, indent=2)+'\n')
    print(json.dumps({k: data[k] for k in ('captured_utc','image','players','free','archive_free')}))


def stage():
    before = json.loads((HERE/'production-before.json').read_bytes())
    build = json.loads((PRIVATE/'native-build.json').read_bytes())
    assert build['source'] == 'ad375c13e8a060253d2ea3661c07a5f3c076f59d' and build['previous'] == before['base_hashes']['bin/zone']
    binary = (PRIVATE/'zone').read_bytes()
    assert sha(binary) == build['zone']
    summary = dict(source=SOURCE, binaries={'zone': build['zone']}, baseline={'zone': build['previous']},
                   full_build_receipt_sha256=sha((PRIVATE/'native-build.json').read_bytes()),
                   approved_patch=build['approved_patch'], units=build['units'], smoke=build['smoke'])
    header=(PRIVATE/'compiled-dungeon-contract.h').read_bytes()
    assert sha(header)==build['effective_source']['common/dungeon_contract.h']
    import re
    compiled={}
    for family,section in (('schema','SchemaChecks'),('content','ContentChecks')):
        block=header.decode().split('inline constexpr ContractCheck '+section+'[] = {',1)[1].split('\n};',1)[0]
        compiled[family]=[dict(label=m[0],sql=m[1],expected=m[2])
                          for m in re.findall(r'\{"([^"]+)",R"NC\((.*?)\)NC","([^"]+)"\}',block)]
        assert compiled[family]
    expected=json.loads((HERE/'runtime-contract.json').read_bytes())
    assert compiled==expected, 'Release contract differs from actual compiled source'
    files = {'release.py': (HERE/'release.py').read_bytes(), 'bin/zone': binary,
             'runtime-contract.json': (json.dumps(compiled,indent=2)+'\n').encode(),
             'build.json': (json.dumps(summary, indent=2)+'\n').encode()}
    m = {key: before[key] for key in ('image','services','base_hashes','caches','channel','stock_operator','helpers')}
    m.update(source=SOURCE, binaries=summary['binaries'], files={k:sha(v) for k,v in files.items()})
    files['manifest.json'] = (json.dumps(m, indent=2)+'\n').encode()
    archive = io.BytesIO()
    with tarfile.open(fileobj=archive, mode='w:gz', compresslevel=2) as tar:
        for name, data in files.items():
            member = tarfile.TarInfo(name); member.size = len(data); member.mode = 0o700 if name=='bin/zone' else 0o600
            tar.addfile(member, io.BytesIO(data))
    payload = archive.getvalue()
    installer = '''import hashlib,io,json,os,sys,tarfile
from pathlib import Path
os.umask(0o077)
raw=sys.stdin.buffer.read()
assert hashlib.sha256(raw).hexdigest()==expected
folder=Path(destination)
assert not folder.exists()
with tarfile.open(fileobj=io.BytesIO(raw),mode='r:gz') as tar:
 members=tar.getmembers()
 assert len(members)==len(pins) and {m.name for m in members}==set(pins)
 assert all(m.isfile() and hashlib.sha256(tar.extractfile(m).read()).hexdigest()==pins[m.name] for m in members)
 folder.mkdir(mode=0o700)
 for member in members:
  path=folder/member.name;path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
  with path.open('xb') as out:out.write(tar.extractfile(member).read())
  path.chmod(0o700 if member.name=='bin/zone' else 0o600)
print(destination)
'''
    code = 'expected='+repr(sha(payload))+'\ndestination='+repr(REMOTE)+'\npins='+repr({k:sha(v) for k,v in files.items()})+'\n'+installer
    subprocess.run([*SSH, shlex.join(['sudo','-n','python3','-c',code])], input=payload, check=True, timeout=300)
    (HERE/'staged.json').write_bytes(files['manifest.json'])
    (HERE/'build.json').write_bytes(files['build.json'])


def action(name, start):
    code = '''import json,subprocess
from pathlib import Path
folder=Path(destination)
if action=='status':
 import sys
 sys.path.insert(0,'/opt/nightcap/releases/bag-auto-sort-20261130-f9f2aaf84f51')
 import common
 approved=json.loads((folder/'preflight.json').read_bytes()) if (folder/'preflight.json').exists() else {}
 print(json.dumps(dict(players=common.world('GetPlayerCount'),
  healthy=common.state('game')['State']['Health']['Status'],
  preflight={k:v for k,v in approved.items() if k!='runtime_files'},
  receipts=sorted(str(p.relative_to(folder)) for p in (folder/'evidence').rglob('*.json')))))
 raise SystemExit(0)
command=['/usr/bin/python3','-B',str(folder/'release.py'),action]
# Normal activation requires zero players before maintenance.
if action=='verify':
 import time,datetime,gzip
 result=json.loads(subprocess.check_output(command,text=True))
 first=json.loads(subprocess.check_output(['docker','exec','-i','nightcap-production-game-1','python3','-'],input=worker_code.encode()))
 time.sleep(15)
 second=json.loads(subprocess.check_output(['docker','exec','-i','nightcap-production-game-1','python3','-'],input=worker_code.encode()))
 assert first==second and all(row['sha256']==result['binaries']['zone'] for row in second)
 game=json.loads(subprocess.check_output(['docker','inspect','nightcap-production-game-1']))[0]
 assert game['Image']==result['image'] and game['RestartCount']==0 and game['State']['Health']['Status']=='healthy'
 result.update(zone_workers=second,worker_identity_stable_seconds=15,health='healthy',restarts=0,
  started_at=game['State']['StartedAt'],verified_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
 result['backup']=json.loads((folder/'evidence/activation/backup.json').read_bytes())
 result['closed_verification']=json.loads((folder/'evidence/activation/verified-closed.json').read_bytes())
 print(json.dumps(result))
else:
 unit='nightcap-'+folder.name+'-'+action
 log=folder/(action+'.log')
 if start:
  assert action in ('preflight','activate','rollback')
  assert not log.exists(), 'Existing action; inspect receipts, do not replay'
  with log.open('x'):pass
  subprocess.run(['systemd-run','--unit='+unit,'--property=WorkingDirectory='+str(folder),
    '--property=StandardOutput=append:'+str(log),'--property=StandardError=append:'+str(log),*command],check=True)
 state=subprocess.check_output(['systemctl','show',unit,'--property=LoadState,ActiveState,Result,ExecMainStatus'],text=True)
 approved=json.loads((folder/'preflight.json').read_bytes()) if action=='preflight' and (folder/'preflight.json').exists() else None
 detail={k:v for k,v in approved.items() if k!='runtime_files'} if approved else (log.read_text()[-4000:] if log.exists() else '')
 print(json.dumps(dict(state=state.splitlines(),detail=detail,
   receipts=sorted(str(p.relative_to(folder)) for p in (folder/'evidence').rglob('*.json')))))
'''
    output = remote('destination='+repr(REMOTE)+'\naction='+repr(name)+'\nstart='+repr(start)+'\nworker_code='+repr(WORKERS)+'\n'+code)
    if name == 'verify':
        result = json.loads(output)
        assert result['gateway_open'] and result['workers']==12 and result['source']==SOURCE
        (HERE/'production-verified.json').write_text(json.dumps(result,indent=2)+'\n')
    print(output)


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('action', choices=('capture','stage','preflight','activate','rollback','verify','status'))
    parser.add_argument('--start',action='store_true')
    args=parser.parse_args()
    if args.action == 'capture':capture()
    elif args.action == 'stage':stage()
    else:action(args.action,args.start)
