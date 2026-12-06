"""Transfer pinned Twin Grip artifacts, observe captures, and submit one-shot release operations."""
import argparse
import base64
import hashlib
import importlib.util
import json
from pathlib import Path
import shlex
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
RELEASES = HERE.parents[1]
STAGE = '/mnt/archive/nightcap-releases/twin-grip-dual-wield-20261206'
SOURCE = 'feb85432354ba3c51efd7f6cd5632259a0ba8cf4'
PROOF = '838ebb10cb005e358d98c1a2c871e2c3c5e13e49bbc22206a12d99ef8e6617f3'
ZONE = 'cc73fdeaf6a4b0ddc67883ab13e9fef7817a3f8cb62d05207dbed59bfce4333b'
spec = importlib.util.spec_from_file_location('transfer', RELEASES/'thj-aa-completion/ops/transport.py')
transfer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(transfer)
transfer.STAGE = STAGE


def sha(file):
    with file.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def stage(native):
    files = {
        'rollout.py': HERE/'rollout.py', 'probe.py': HERE.parent/'ops/probe.py',
        'preservation.py': RELEASES.parent/'balance/classic-20261204/local/preservation.py',
        'world_start.py': RELEASES/'thj-aa-completion/ops/world_start.py',
        'aa-forward.sql': HERE.parent/'aa-forward.sql', 'bin/zone': native/'zone',
        'native-proof.json': HERE/'native-binding.json',
    }
    pins = {name:sha(path) for name,path in files.items()}
    assert pins['bin/zone']==ZONE and pins['native-proof.json']==PROOF
    assert json.loads(files['native-proof.json'].read_bytes())['main_gameplay_source']==SOURCE
    with tempfile.TemporaryDirectory() as temporary:
        bundle = Path(temporary)/'bundle.json'
        bundle.write_bytes((json.dumps(dict(source=SOURCE,files=pins),sort_keys=True,indent=2)+'\n').encode())
        for name,path in files.items():
            if name=='bin/zone':
                # A separate verified upload lets image preparation overlap the client rehearsal.
                command=shlex.join(['sudo','-n','sha256sum',STAGE+'/bin/zone'])
                assert subprocess.check_output([*transfer.SSH,command],text=True).split()[0]==pins[name]
            else:
                transfer.send(path,name,pins[name])
        transfer.send(bundle,'bundle.json')


REMOTE = """import json,subprocess,sys
from pathlib import Path
s=Path(sys.argv[1]);verb=sys.argv[2]
actions=('prepare','activate','recover-closed')
if verb=='status':
 for action in actions:
  unit='nightcap-twin-grip-dw-20261206-'+action
  log=s/(action+'.log')
  if log.exists():
   print(unit,subprocess.run(['systemctl','show',unit,'-p','ActiveState,Result,ExecMainStatus'],capture_output=True,text=True).stdout,log.read_text()[-2000:])
 print(sorted(p.name for p in s.glob('*.json')))
elif verb=='receipt':
 print((s/'deployed.json').read_text())
elif verb=='prepared':
 print((s/'prepared.json').read_text())
else:
 assert verb in actions
 log=s/(verb+'.log')
 with log.open('x'): pass
 subprocess.run(['systemd-run','--unit=nightcap-twin-grip-dw-20261206-'+verb,'--property=WorkingDirectory='+str(s),'--property=StandardOutput=append:'+str(log),'--property=StandardError=append:'+str(log),'python3','-E','-B',str(s/'rollout.py'),verb],check=True)
"""


def action(verb):
    subprocess.run([*transfer.SSH,shlex.join(['sudo','-n','python3','-B','-c',REMOTE,STAGE,verb])],check=True)


def check_online():
    files={n:base64.b64encode((HERE/n if n=='rollout.py' else HERE.parent/'ops'/n).read_bytes()).decode() for n in ('probe.py','rollout.py')}
    code="""import sys,types,base64
for name in ('probe','rollout'):
 m=types.ModuleType(name);m.__file__=stage+'/'+name+'.py';sys.modules[name]=m
 exec(base64.b64decode(files[name+'.py']),m.__dict__)
import rollout as op
op.r=op.module('runtime',op.RUNTIME)
op.S=op.S.parent/'twin-grip-direct-20261206'
p=op.probe.capture();p['stable']=op.stable();print('players',p['players'],flush=True)
print('Candidates and workers',list(p['twin_grip_counts'].values()),len(p['workers']),flush=True)
print('Current compiled contracts',op.contract(),flush=True)
op.aliases_clear()
assert op.command_access('0') and op.readiness(p,op.BASE,op.OLD_CHANNEL,command='0')['workers']==p['workers']
op.S=op.probe.ROUNDING;op.world=op.module('world',op.S/'world_start.py')
assert op.world_anchor(p['services']['game'],p['binaries']['world'])['world_started']
print('Read-only checks passed',flush=True)
"""
    payload='stage='+repr(STAGE)+'\nfiles='+repr(files)+'\n'+code
    subprocess.run([*transfer.SSH,'sudo -n python3 -B -'],input=payload.encode(),check=True)


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('check','stage','prepare','activate','recover-closed','status','prepared','receipt'))
    parser.add_argument('--native',type=Path)
    args=parser.parse_args()
    if args.action=='stage':
        if args.native is None:parser.error('stage needs --native pointing at the verified zone directory')
        stage(args.native)
    elif args.action=='check':
        check_online()
    else:
        action(args.action)
