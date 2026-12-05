"""Read the unchanged pinned world probe as the authenticated native runtime UID."""
import hashlib
import json
import subprocess

NATIVE_USER = '1000:1000'


def identity(current, container):
    state=current['State']
    assert current['Id']==container and current['Config']['User']==NATIVE_USER, 'World probe container/user drift'
    assert state['Running'] and not state['Restarting'] and not state['OOMKilled']
    assert state['ExitCode']==0 and current['RestartCount']==0 and state['Health']['Status']=='healthy'
    return (current['Id'],current['Image'],current['Config']['Image'],current['Config']['User'],state['StartedAt'])


def capture(runtime, container):
    before=identity(runtime.state(),container)
    path=runtime.stage/'world_start.py'
    assert path.is_file() and not path.is_symlink()
    assert hashlib.sha256(path.read_bytes()).hexdigest()==runtime.m['files']['world_start.py']
    result=subprocess.run(['docker','exec','--user',NATIVE_USER,container,'python3','-c',path.read_text()],
        cwd=runtime.root,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60)
    assert identity(runtime.state(),container)==before, 'World probe generation/image changed'
    if result.returncode:
        raise RuntimeError('Native world probe failed: '+result.stderr.decode(errors='replace')[-3000:])
    value=json.loads(result.stdout)
    assert value['executable']=='/opt/nightcap/bin/world'
    assert value['sha256']==runtime.m['baseline']['binaries']['world']
    return value
