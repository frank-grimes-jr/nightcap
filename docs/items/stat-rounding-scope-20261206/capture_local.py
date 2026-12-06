"""Read-only LocalDev public item/AA capture, pinned to verified rounding release."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STACK = Path('E:/EQ_Local_Dev/akk-stack')


def run(args, data=None, timeout=900):
    result = subprocess.run(args, cwd=STACK, input=data, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, timeout=timeout)
    if result.returncode:
        raise RuntimeError('Read-only LocalDev command failed; connection details suppressed')
    return result.stdout


def sql(query):
    return run(['docker','compose','exec','-T','mariadb','mariadb',
                '--defaults-extra-file=/run/local-secrets/client.cnf','--quick',
                '--batch','--raw','-N','peq'], query.encode()).decode()


def snapshot(expected):
    ident = run(['docker','compose','ps','-q','eqemu-server']).decode().strip()
    assert ident and '\n' not in ident
    state, = json.loads(run(['docker','inspect',ident]))
    assert state['Image'] == expected['image']
    assert state['State']['Running'] and not state['State']['OOMKilled']
    assert state['State']['Health']['Status'] == 'healthy'
    probe = '''import hashlib,json
from pathlib import Path
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
print(json.dumps(dict(binaries={n:sha('/opt/nightcap/bin/'+n) for n in ('world','zone','shared_memory','ucs','loginserver')},caches={n:sha('/srv/nightcap/shared/'+n) for n in ('items','spells')})))
'''
    values = json.loads(run(['docker','compose','exec','-T','eqemu-server','python3','-'], probe.encode()))
    assert values['binaries'] == expected['binaries'], 'Local binary baseline drift'
    assert values['caches']['items'] == expected['cache']['items_sha256'], 'Local item cache baseline drift'
    values['services'] = {'game':dict(image=state['Image'],id=state['Id'],
                                     started_at=state['State']['StartedAt'],
                                     restarts=state['RestartCount'],health='healthy')}
    return values


def capture(destination):
    assert not destination.exists(), 'Fresh capture directory required'
    baseline_path = ROOT/'docs/items/stat-rounding-20261205/local-verified.json'
    baseline_raw = baseline_path.read_bytes()
    expected = json.loads(baseline_raw)
    assert expected['result'] == 'PASS'
    sys.path.insert(0, str(ROOT/'tools'))
    import item_stat_rounding as historical
    aa_path = ROOT/'docs/items/stat-rounding-20261205/aa_catalog.py'
    aa = {}; exec(compile(aa_path.read_bytes(), str(aa_path), 'exec'), aa)
    before = snapshot(expected)
    aa_before = aa['capture'](lambda q: sql(q).strip())
    fields = ['id','Name','itemclass','slots','augtype'] + sorted(historical.FIELDS)
    columns = sorted(line.split('\t')[0] for line in sql('SHOW COLUMNS FROM items;').splitlines())
    assert all(re.fullmatch('[A-Za-z_][A-Za-z0-9_]*', name) for name in columns)
    assert set(fields) <= set(columns)
    fingerprint = "SHA2(CONCAT_WS('|'," + ','.join(
        "IFNULL(HEX(CAST(`"+name+"` AS CHAR CHARACTER SET utf8mb4)),'NULL')"
        for name in columns) + '),256)'
    pairs = ','.join(repr(name)+',`'+name+'`' for name in fields) + ", 'full_hash',CONVERT("+fingerprint+' USING utf8mb4)'
    query = ('SET NAMES utf8mb4; SET SESSION max_session_mem_used=134217728; '
             'SET TRANSACTION ISOLATION LEVEL REPEATABLE READ; '
             'START TRANSACTION WITH CONSISTENT SNAPSHOT, READ ONLY; '
             'SELECT JSON_OBJECT('+pairs+') FROM items ORDER BY id; ROLLBACK;')
    raw = sql(query).encode()
    assert sorted(line.split('\t')[0] for line in sql('SHOW COLUMNS FROM items;').splitlines()) == columns
    aa_after = aa['capture'](lambda q: sql(q).strip())
    assert aa_before == aa_after, 'Public AA catalog changed during capture'
    after = snapshot(expected)
    assert before == after, 'Runtime changed during capture'
    rows = [json.loads(line) for line in raw.splitlines()]
    ids = [row['id'] for row in rows]
    assert ids == sorted(set(ids)) and len(ids) == 324798
    compressed = gzip.compress(raw, mtime=0)
    receipt = dict(before=before,after=after,columns=columns,aa_catalog=aa_after,
                   records=len(rows),rows_sha256=hashlib.sha256(compressed).hexdigest(),
                   baseline_receipt_sha256=hashlib.sha256(baseline_raw).hexdigest(),
                   aa_capture_source_sha256=hashlib.sha256(aa_path.read_bytes()).hexdigest(),
                   source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                   scope='Read-only LocalDev public items and AA catalog; no player or ownership tables')
    destination.mkdir(parents=True)
    (destination/'items.jsonl.gz').write_bytes(compressed)
    (destination/'capture.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf8')
    print(json.dumps(dict(status='CAPTURED',records=len(rows),items_sha256=receipt['rows_sha256'],image=before['services']['game']['image'])))


if __name__ == '__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True)
    capture(parser.parse_args().output)
