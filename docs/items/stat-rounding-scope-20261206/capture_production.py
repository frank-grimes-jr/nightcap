"""Read-only current item-definition capture; no player data or runtime writes."""
import argparse
import base64
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT/'docs/releases/thj-aa-completion/ops'))
from transport import SSH


def capture(destination):
    assert not destination.exists(), 'Fresh capture directory required'
    release = ROOT/'docs/releases/berserker-twin-grip/ops'
    # A newer native/client-only release landed during this correction audit.
    # Read its immutable receipt directly until the feature branch integrates it.
    baseline_ref = '4dbf546a5d0031cacde88ee98c6358a69e7b3dcb'
    receipt = subprocess.check_output(['git','show',baseline_ref+
        ':docs/releases/berserker-twin-grip/dual-wield/deployed.json'],cwd=ROOT)
    deployed = json.loads(receipt)
    probe = (release/'probe.py').read_bytes()
    aa_source = (ROOT/'docs/items/stat-rounding-20261205/aa_catalog.py').read_bytes()
    sys.path.insert(0, str(ROOT/'tools'))
    import item_stat_rounding as historical
    fields = ['id','Name','itemclass','slots','augtype'] + sorted(historical.FIELDS)
    code = f'''import base64,gzip,hashlib,json,re,subprocess
from pathlib import Path
probe_source=base64.b64decode({base64.b64encode(probe).decode()!r},validate=True)
assert hashlib.sha256(probe_source).hexdigest()=={hashlib.sha256(probe).hexdigest()!r}
probe={{'__name__':'read_only_probe'}};exec(compile(probe_source,'probe.py','exec'),probe)
aa_source=base64.b64decode({base64.b64encode(aa_source).decode()!r},validate=True)
assert hashlib.sha256(aa_source).hexdigest()=={hashlib.sha256(aa_source).hexdigest()!r}
aa={{}};exec(compile(aa_source,'aa_catalog.py','exec'),aa)
before=probe['capture']()
assert before['services']['game']['image']=={deployed['image']!r}
assert before['binaries']=={deployed['binaries']!r}
assert before['caches']=={deployed['caches']!r}
assert before['channel_sha256']=={deployed['channel']!r} and before['release']=={deployed['signed_release']!r}
def sql(query):
 p=subprocess.run(['docker','compose','exec','-T','db','mariadb','--defaults-extra-file=/run/secrets/db_backup_config','--quick','--batch','--raw','-N','peq'],cwd='/opt/nightcap/deploy/production',input=query.encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=900)
 if p.returncode:raise RuntimeError('Read-only item capture query failed; connection details suppressed')
 return p.stdout.decode()
columns=sorted(line.split('\t')[0] for line in sql('SHOW COLUMNS FROM items;').splitlines())
assert all(re.fullmatch('[A-Za-z_][A-Za-z0-9_]*',name) for name in columns)
assert set({fields!r})<=set(columns)
fingerprint="SHA2(CONCAT_WS('|',"+','.join("IFNULL(HEX(CAST(`"+name+"` AS CHAR CHARACTER SET utf8mb4)),'NULL')" for name in columns)+'),256)'
pairs=','.join(repr(name)+',`'+name+'`' for name in {fields!r})+",'full_hash',CONVERT("+fingerprint+' USING utf8mb4)'
query='SET NAMES utf8mb4; SET SESSION max_session_mem_used=134217728; SET TRANSACTION ISOLATION LEVEL REPEATABLE READ; START TRANSACTION WITH CONSISTENT SNAPSHOT, READ ONLY; SELECT JSON_OBJECT('+pairs+') FROM items ORDER BY id; ROLLBACK;'
raw=sql(query).encode()
assert sorted(line.split('\t')[0] for line in sql('SHOW COLUMNS FROM items;').splitlines())==columns
catalog=aa['capture'](lambda q:sql(q).strip())
after=probe['capture']()
for key in ('services','workers','binaries','caches','channel_sha256','release'):
 assert before[key]==after[key], 'Runtime changed during read-only capture: '+key
compressed=gzip.compress(raw,mtime=0)
print(json.dumps(dict(before=before,after=after,columns=columns,aa_catalog=catalog,rows_sha256=hashlib.sha256(compressed).hexdigest(),rows_gzip=base64.b64encode(compressed).decode())))
'''
    result = subprocess.run([*SSH,'sudo -n python3 -'], input=code.encode(),
                            stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=1200)
    if result.returncode:
        raise RuntimeError(result.stderr.decode(errors='replace')[-2200:])
    captured = json.loads(result.stdout)
    raw = base64.b64decode(captured.pop('rows_gzip'),validate=True)
    assert hashlib.sha256(raw).hexdigest() == captured['rows_sha256']
    rows = [json.loads(line) for line in gzip.decompress(raw).splitlines()]
    ids = [row['id'] for row in rows]
    assert ids == sorted(set(ids)) and len(ids) >= 324799
    captured.update(records=len(rows),baseline_ref=baseline_ref,
                    baseline_receipt_sha256=hashlib.sha256(receipt).hexdigest(),
                    source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                    scope='Read-only public item definitions and public AA catalog; no inventory or character snapshots')
    destination.mkdir(parents=True)
    (destination/'items.jsonl.gz').write_bytes(raw)
    (destination/'capture.json').write_text(json.dumps(captured,indent=2)+'\n',encoding='utf8')
    print(json.dumps(dict(status='CAPTURED',records=len(rows),items_sha256=captured['rows_sha256'],
                         image=captured['before']['services']['game']['image'])))


if __name__ == '__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True)
    capture(parser.parse_args().output)
