"""Prepare the signed all-points description; never publish or edit a client."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
from prepare_item_attunement_client import download
from item_xp_aa_client import strings

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / 'artifacts/item-attunement-all-20261204/client'
DEST = ROOT / 'docs/releases/item-attunement-all-20261204/client'
OLD = '341dd9960d15f5bd17205fcb544448111f39e5eb6b0170343c4217da9710a7e6'
PIN = '1fd3fb777006213f94ac59037068d1f2ec7ae4d51f8c0f99aec45dfd9425e93b'


def main():
    ART.mkdir(parents=True, exist_ok=True)
    raw = download('https://play.nightcapgame.org/channel.json', 2 * 1024 * 1024)
    assert hashlib.sha256(raw).hexdigest() == OLD
    (ART / 'previous-channel.json').write_bytes(raw)
    import base64
    manifest = json.loads(base64.b64decode(json.loads(raw)['manifest'], validate=True))
    assert manifest['release'] == 2026120301 and len(manifest['files']) == 150
    baseline = ART / 'baseline-assets'
    baseline.mkdir()
    assets = ART / 'assets'
    assets.mkdir()
    selected = {'dinput8.dll', 'nightcap-patch-sites.json', 'nightcap-patches.cfg', 'dbstr_us.txt'}
    for entry in manifest['files']:
        if entry['path'] not in selected:
            continue
        content = download(entry['url'], 32 * 1024 * 1024)
        assert len(content) == entry['size'] and hashlib.sha256(content).hexdigest() == entry['sha256']
        (baseline / entry['path']).write_bytes(content)
    original = (baseline / 'dbstr_us.txt').read_bytes()
    updated = strings(original)
    assert hashlib.sha256(updated).hexdigest() == PIN
    assert len(original.splitlines()) == len(updated.splitlines())
    assert sum(a != b for a, b in zip(original.splitlines(), updated.splitlines(), strict=True)) == 1
    (assets / 'dbstr_us.txt').write_bytes(updated)
    subprocess.run(['go', 'run', './cmd/item-attunement-all-release-prepare',
        '-previous', str(ART / 'previous-channel.json'),
        '-client', 'E:/EQ_Local_Dev/Client_RoF2_Dev/everquest_rof2',
        '-baseline-assets', str(baseline), '-assets', str(assets),
        '-key', 'E:/EQ_Local_Dev/artifacts/ovh-private-20260920/production.seed',
        '-output', str(ART / 'signed')], cwd=ROOT / 'eq-launcher', check=True)
    proof = json.loads((ART / 'signed/verification.json').read_bytes())
    publisher = DEST / 'publish.py'
    text = publisher.read_text(encoding='utf-8')
    text = re.sub(r'^NEW = .*$', 'NEW = ' + repr(proof['channel_sha256']), text, flags=re.M)
    publisher.write_text(text, encoding='utf-8', newline='\n')
    (DEST / 'candidate.json').write_text(json.dumps(proof, indent=2) + '\n', encoding='utf-8')
    subprocess.run(['python', '-B', '-m', 'unittest', 'test_publish'], cwd=DEST, check=True)
    print('Signed description prepared; one string changed, 149 assets retained; not published.')


if __name__ == '__main__':
    main()
