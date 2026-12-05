"""Independent original verifier, gated by both hold resolutions and probe source."""
import json
from pathlib import Path
import subprocess
import sys

import continue_local_v3_v2 as continuation

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]


def resolution_gate(stage, authenticate=continuation.authenticated):
    m,prepared=authenticate(stage)
    read,sha=continuation.read,continuation.sha
    assert not (stage/'recovery-started.json').exists()
    for name in ('continuation-v2-manifest.json','continuation-v2-terminal.json','continuation-v2-startup-ready.json',
                 'continuation-v2-market-world-start.json','continuation-v2-backup.json','continuation-v2-stopped.json',
                 'continuation-v2-native-expiry.json','continuation-v2-expected-boot-state.json','deployed.json',
                 'opening.json','verified-closed.json','boot-config-restored.json'):
        path=stage/name
        assert path.is_file() and not path.is_symlink(),'Incomplete second continuation: '+name
    assert read(stage/'continuation-v2-manifest.json')==continuation.manifest_value(stage,prepared)
    assert read(stage/'continuation-v2-terminal.json')==dict(status='PASS',
        manifest_sha256=sha(stage/'continuation-v2-manifest.json'),deployed_sha256=sha(stage/'deployed.json'),
        resolves_held_sha256=continuation.first.PINS['held.json'],
        resolves_failed_continuation_sha256=continuation.PINS['continuation-terminal.json'])
    assert read(stage/'opening.json')=={'image':prepared['image']}
    deployed=read(stage/'deployed.json')
    assert deployed['image']==prepared['image'] and deployed['source']==m['source']
    native=read(stage/'continuation-v2-manifest.json')
    return dict(native_user_probe_sha256=native['native_user_probe_sha256'],
        native_user_probe_source='docs/items/stat-rounding-20261205/native_world_probe.py',
        continuation_v2_manifest_sha256=sha(stage/'continuation-v2-manifest.json'),
        continuation_v2_terminal_sha256=sha(stage/'continuation-v2-terminal.json'),
        continuation_v2_helper_sha256=native['helper_sha256'])


def main():
    stage=continuation.STAGE
    resolved=resolution_gate(stage)
    target=HERE/'local-verified.json'
    assert not target.exists()
    log=ROOT/'artifacts/stat-rounding-20261205/local-final-verify-v3-continuation-v2.log'
    with log.open('xb') as stream:
        checked=subprocess.run([sys.executable,str(stage/'release.py'),'verify'],cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT)
    assert checked.returncode==0,'Read retained verification log; never replay continuation'
    assert resolution_gate(stage)==resolved
    read=continuation.read
    d,m,pre=(read(stage/name) for name in ('deployed.json','manifest.json','prepared.json'))
    build=read(stage/'candidate-build.json')
    d.update(result='PASS',workers=12,admission_open=True,errors={'native':0,'quest':0,'database':0},
        cache=pre['rehearsal'],manifest_sha256=continuation.sha(stage/'manifest.json'),
        policy_sha256=m['files']['item_stat_rounding.py'],player_qa='open',
        contract_sha256=m['files']['runtime-contract-after.json'],headers=build['headers'],
        zone_sha256=m['files']['zone'],binaries={**m['baseline']['binaries'],**m['binaries']},**resolved)
    with target.open('x',encoding='utf8') as stream:json.dump(d,stream,indent=2);stream.write('\n')
    print(json.dumps({k:v for k,v in d.items() if k!='cache'}))


if __name__=='__main__':main()
