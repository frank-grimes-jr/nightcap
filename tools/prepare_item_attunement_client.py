"""Prepare and locally verify a text-only signed release; never publish or edit a client."""
import base64
import hashlib
import json
from pathlib import Path
import subprocess
import urllib.parse
import re
from item_xp_aa_client import strings

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT/'artifacts/item-attunement-20261203/client'
RELEASE = 2026120301
EXPECTED = '349e63febda737b2bafff06a22cd0eae4821c34cb7e1e8c389fe7afea55c6a19'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def download(url, size_limit):
    assert url.startswith('https://play.nightcapgame.org/')
    # Use the authorized administrative origin transport; the public host may
    # deny generic HTTP clients. Never change an access policy to fetch assets.
    relative = urllib.parse.urlparse(url).path.lstrip('/')
    assert relative and '..' not in relative.split('/')
    code = ('from pathlib import Path\nimport base64\n'
            'root=Path("/opt/nightcap/deploy/production/data/public")\n'
            f'p=root/{relative!r}\n'
            'assert p.resolve().is_relative_to(root.resolve()) and p.is_file()\n'
            f'assert p.stat().st_size<={size_limit}\n'
            'print(base64.b64encode(p.read_bytes()).decode())\n')
    command = ['C:/Windows/System32/OpenSSH/ssh.exe', '-i', 'C:/Users/verre/.ssh/nightcap_ovh',
               '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=15', '-o', 'StrictHostKeyChecking=yes',
               'ubuntu@135.148.47.202', 'sudo -n python3 -']
    result = subprocess.run(command, input=code, text=True, capture_output=True, timeout=120)
    if result.returncode:
        raise RuntimeError('Origin asset capture failed: '+result.stderr[-1200:])
    raw = base64.b64decode(result.stdout.strip(), validate=True)
    assert len(raw) <= size_limit
    return raw


def main():
    ART.mkdir(parents=True, exist_ok=True)
    destination = ROOT/'docs/releases/item-attunement-20261203/client'
    if (ART/'signed').exists():
        proof=json.loads((destination/'candidate.json').read_bytes())
        assert sha((ART/'signed/channel.json').read_bytes())==proof['channel_sha256']
        assert sha((ART/'signed/previous-channel.json').read_bytes())==proof['previous_channel_sha256']
        for name,pin in proof['archive_sha256'].items():
            assert sha((ART/'signed'/name).read_bytes())==pin
        print('Existing signed candidate verified without regeneration or publication')
        return
    raw = download('https://play.nightcapgame.org/channel.json', 2*1024*1024)
    assert sha(raw) == EXPECTED, 'Current client changed; review a fresh baseline'
    (ART/'previous-channel.json').write_bytes(raw)
    manifest = json.loads(base64.b64decode(json.loads(raw)['manifest'], validate=True))
    assert manifest['release'] == 2026112701 and len(manifest['files']) == 150
    old = ART/'baseline-assets';old.mkdir(exist_ok=True);assets = ART/'assets';assets.mkdir(exist_ok=True)
    selected = {'dinput8.dll', 'nightcap-patch-sites.json', 'nightcap-patches.cfg', 'dbstr_us.txt'}
    for descriptor in manifest['files']:
        if descriptor['path'] not in selected:
            continue
        content = download(descriptor['url'], 32*1024*1024)
        assert len(content) == descriptor['size'] and sha(content) == descriptor['sha256']
        (old/descriptor['path']).write_bytes(content)
    updated = strings((old/'dbstr_us.txt').read_bytes())
    (assets/'dbstr_us.txt').write_bytes(updated)
    pin = sha(updated)
    assert pin=='942cf5c5d4a6b0de494b0d1c556c5821f3754dd13d2c7366b0084a6a95e483f5'
    assert (ROOT/'eq-launcher/cmd/item-attunement-release-prepare/main.go').is_file()
    subprocess.run(['go', 'run', './cmd/item-attunement-release-prepare',
        '-previous', str(ART/'previous-channel.json'),
        '-client', 'E:/EQ_Local_Dev/Client_RoF2_Dev/everquest_rof2',
        '-baseline-assets', str(old), '-assets', str(assets),
        '-key', 'E:/EQ_Local_Dev/artifacts/ovh-private-20260920/production.seed',
        '-output', str(ART/'signed')], cwd=ROOT/'eq-launcher', check=True)
    proof = json.loads((ART/'signed/verification.json').read_bytes())
    publisher = (destination/'publish.py').read_text(encoding='utf-8')
    publisher = re.sub(r'^NEW = .*$', 'NEW = '+repr(proof['channel_sha256']), publisher, flags=re.M)
    (destination/'publish.py').write_text(publisher, encoding='utf-8')
    for name in ('publish.py', 'test_publish.py'):
        (ART/'signed'/name).write_bytes((destination/name).read_bytes())
    subprocess.run(['python', '-B', '-m', 'unittest', '-v', 'test_publish'], cwd=destination, check=True)
    (destination/'candidate.json').write_text(json.dumps(proof, indent=2)+'\n')
    print('Signed text-only candidate verified; not published')


if __name__ == '__main__':
    main()
