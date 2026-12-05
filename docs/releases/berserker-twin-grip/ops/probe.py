"""Production preflight. Run via python -B on the OVH host; only reads active state."""
import base64
import datetime
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

ROOT = Path('/opt/nightcap/deploy/production')
ARCHIVE = Path('/mnt/archive')
GAME = 'nightcap-production-game-1'
ROUNDING = ARCHIVE / 'item-stat-rounding-20261205/release-production-v7'


def out(*args):
    return subprocess.check_output(args, cwd=ROOT, text=True, timeout=90).strip()


def service(name):
    value = json.loads(out('docker','inspect','nightcap-production-' + name + '-1'))[0]
    state = value['State']
    return dict(image=value['Image'], configured_image=value['Config']['Image'], user=value['Config']['User'], container=value['Id'], running=state['Running'],
                started=state['StartedAt'], health=state.get('Health',{}).get('Status'), restarts=value['RestartCount'])


def sha(path):
    with path.open('rb') as handle:
        return hashlib.file_digest(handle,'sha256').hexdigest()


def players():
    text = (ROUNDING / 'world_count.py').read_bytes()
    manifest = json.loads((ROUNDING / 'manifest.json').read_bytes())
    assert hashlib.sha256(text).hexdigest() == manifest['files']['world_count.py']
    value = json.loads(subprocess.check_output(['docker','exec','-i', GAME,'python3','-'],input=text,timeout=30))
    assert type(value) is int and value >= 0
    return value


def workers():
    script = """from pathlib import Path
import json
result=[]
for p in Path('/proc').glob('[0-9]*'):
 try:
  exe=(p/'exe').readlink()
  if exe.parent==Path('/opt/nightcap/bin'):
   result.append([exe.name,int(p.name),(p/'stat').read_text().rsplit(')',1)[1].split()[19]])
 except (ProcessLookupError,FileNotFoundError):pass
print(json.dumps(sorted(result)))"""
    assert service('game')['user']=='1000:1000'
    result=json.loads(out('docker','exec','--user','1000:1000',GAME,'python3','-c',script))
    assert sorted(row[0] for row in result)==sorted(['world','loginserver','ucs']+['zone']*12)
    return result


def capture():
    services = {key: service(key) for key in ('game', 'gateway', 'db', 'web', 'tunnel')}
    bins = ('zone', 'world', 'shared_memory', 'loginserver', 'ucs')
    lines = out('docker', 'exec', GAME, 'sha256sum', *('/opt/nightcap/bin/' + n for n in bins))
    binaries = {Path(row.split()[1]).name: row.split()[0] for row in lines.splitlines()}
    catalog = out('docker', 'compose', 'exec', '-T', 'db', 'mariadb',
                  '--defaults-extra-file=/run/secrets/db_backup_config', '-BN', 'peq', '-e',
                  'START TRANSACTION READ ONLY; SELECT '
                  "(SELECT COUNT(*) FROM aa_ability WHERE id=30205 OR first_rank_id=49984 OR name='Twin Grip'),"
                  '(SELECT COUNT(*) FROM aa_ranks WHERE id=49984 OR prev_id=49984 OR next_id=49984 '
                  'OR 50016 IN (title_sid,desc_sid,upper_hotkey_sid,lower_hotkey_sid)),'
                  '(SELECT COUNT(*) FROM aa_rank_effects WHERE rank_id=49984),'
                  '(SELECT COUNT(*) FROM aa_rank_prereqs WHERE rank_id=49984 OR aa_id=30205),'
                  '(SELECT COUNT(*) FROM character_alternate_abilities WHERE aa_id=49984); ROLLBACK;')
    pointer = (ROOT / 'data/public/channel.json').read_bytes()
    package = json.loads(base64.b64decode(json.loads(pointer)['manifest']))
    stage = ROUNDING
    return dict(
        observed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        services=services, workers=workers(), binaries=binaries, caches={key: sha(ROOT / 'data/server/shared' / key)
                                                      for key in ('items','spells')}, players=players(),
        channel_sha256=hashlib.sha256(pointer).hexdigest(), release=package['release'],
        twin_grip_counts=dict(zip(('abilities','ranks','effects','prereqs','owners'), map(int,catalog.split()), strict=True)),
        root_free=shutil.disk_usage(ROOT).free, archive_free=shutil.disk_usage(ARCHIVE).free,
        separate_archive=ARCHIVE.is_mount() and ARCHIVE.stat().st_dev != ROOT.stat().st_dev,
        rounding_stage=stage.is_dir(),
        rounding_markers=sorted(p.name for p in stage.glob('*.json') if any(
            k in p.name for k in ('activated','deployed','starting','started','prepared','opening','terminal'))),
    )


if __name__ == '__main__':
    print(json.dumps(capture(), sort_keys=True))
