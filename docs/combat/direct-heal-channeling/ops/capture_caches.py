"""Read current shared caches into isolated evidence/builder paths; never rebuild."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
from binary_release import sha

ROOT = Path(__file__).resolve().parents[4]
BUILDER = 'nightcap-qa-build-20261127'


def production_sizes():
    sys.path.insert(0, str(ROOT/'docs/releases/thj-aa-completion/ops'))
    from transport import SSH
    code = "import subprocess; subprocess.run(['docker','compose','exec','-T','game','stat','-c','%s','/srv/nightcap/shared/items','/srv/nightcap/shared/spells'],cwd='/opt/nightcap/deploy/production',check=True)"
    subprocess.run([*SSH, 'sudo -n python3 -B -'], input=code.encode(), check=True)


def capture(environment, baseline, output):
    current = json.loads(baseline.read_bytes())
    assert current['environment'] == environment and current['status'] == 'PASS'
    assert not output.exists()
    output.mkdir(parents=True)
    target = '/tmp/nightcap-direct-heal-current-caches-20261206-v1/'+environment
    for name in ('items', 'spells'):
        path = '/srv/nightcap/shared/'+name
        if environment == 'local':
            command = ['docker', 'compose', 'exec', '-T', 'eqemu-server', 'cat', path]
            cwd = 'E:/EQ_Local_Dev/akk-stack'
            data = None
        else:
            sys.path.insert(0, str(ROOT/'docs/releases/thj-aa-completion/ops'))
            from transport import SSH
            command = [*SSH, 'sudo -n python3 -B -']
            cwd = None
            data = ("import subprocess\nsubprocess.run(['docker','compose','exec','-T','game','cat',"+repr(path)+"],cwd='/opt/nightcap/deploy/production',check=True)\n").encode()
        with (output/name).open('xb') as stream:
            subprocess.run(command, cwd=cwd, input=data, stdout=stream, check=True, timeout=900)
        assert sha(output/name) == current['current']['cache'][name], 'Current source cache differs from verified capture'
    subprocess.run(['docker','exec',BUILDER,'python3','-c',"from pathlib import Path;p=Path("+repr(target)+");p.mkdir(parents=True,exist_ok=False)"],check=True)
    for name in ('items', 'spells'):
        subprocess.run(['docker','cp',str(output/name),BUILDER+':'+target+'/'+name],check=True)
        actual = subprocess.check_output(['docker','exec',BUILDER,'sha256sum',target+'/'+name]).decode().split()[0]
        assert actual == current['current']['cache'][name]
    receipt = dict(status='PASS', environment=environment, captured_baseline_sha256=sha(baseline),
        image=current['current']['image'], caches=current['current']['cache'], builder=BUILDER, target=target)
    (output/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt))


if __name__ == '__main__':
    if sys.argv[1:] == ['--production-sizes']:
        production_sizes();sys.exit(0)
    p=argparse.ArgumentParser()
    p.add_argument('--environment',choices=('local','production'),required=True)
    p.add_argument('--baseline',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();capture(a.environment,a.baseline,a.output)
