"""Require authenticated hold resolution before the original read-only verify."""
import runpy
from pathlib import Path

import continue_local_v3 as continuation


def resolution_gate(stage, authenticate=continuation.authenticated_package):
    m, prepared = authenticate(stage)
    read, sha = continuation.read, continuation.sha
    pins = continuation.PINS
    assert not (stage/'recovery-started.json').exists(), 'Recovery conflicts with forward completion'
    for name in ('continuation-started.json','continuation-terminal.json','deployed.json',
                 'opening.json','verified-closed.json','boot-config-restored.json','image-selected.json',
                 'startup-ready.json','market-world-start.json','continuation-backup.json',
                 'continuation-stopped.json','continuation-native-expiry.json','continuation-expected-boot-state.json'):
        path=stage/name
        assert path.is_file() and not path.is_symlink(), 'Incomplete continuation: '+name
    intent=read(stage/'continuation-started.json')
    assert intent == dict(manifest=pins['manifest.json'],prepared=pins['prepared.json'],
        held=pins['held.json'],image=prepared['image'],helper_sha256=sha(Path(continuation.__file__)),mode='post-sql-only')
    assert read(stage/'continuation-terminal.json') == dict(status='PASS',
        resolves_held_sha256=pins['held.json'], deployed_sha256=sha(stage/'deployed.json'),
        opening_attempted=True,intent_sha256=sha(stage/'continuation-started.json'))
    assert read(stage/'opening.json') == {'image':prepared['image']}
    assert read(stage/'deployed.json')['image'] == prepared['image']
    assert read(stage/'deployed.json')['source'] == m['source']
    return {'status':'RESOLVED','original_held_sha256':pins['held.json'],
            'terminal_sha256':sha(stage/'continuation-terminal.json')}


def main():
    resolution_gate(continuation.STAGE)
    # The original verifier keeps its full native/cache/SQL/config/open-admission
    # checks and output paths. No weaker replacement success path is introduced.
    runpy.run_path(str(Path(__file__).with_name('verify_local_v3.py')),run_name='__main__')


if __name__=='__main__':main()
