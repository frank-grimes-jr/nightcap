"""Read-only production public-content dump for a separate, empty-player fixture."""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT/'tools/balance'))
from prepare_native import content_tables
sys.path.insert(0, str(ROOT/'tools'))
from capture_lantern_content import SSH

def main():
    tables = content_tables(Path('E:/EQ_Local_Dev/akk-stack/code/common/database_schema.h').read_text())
    assert all(re.fullmatch('[a-z_]+', name) for name in tables)
    assert not any(name.startswith(('character_', 'account', 'inventory', 'data_bucket')) for name in tables)
    remote = '''import subprocess,gzip,sys,json
tables = __CONTENT_TABLE_NAMES__
base=['docker','compose','exec','-T','db']
cwd='/opt/nightcap/deploy/production'
def run(args,body=None):
 p=subprocess.run(base+args,cwd=cwd,input=body,capture_output=True)
 if p.returncode: raise RuntimeError(p.stderr.decode(errors='replace')[-1000:])
 return p.stdout
names=run(['mariadb','--defaults-extra-file=/run/secrets/db_backup_config','--batch','--skip-column-names','peq'],b"SELECT TABLE_NAME FROM information_schema.TABLES WHERE TABLE_SCHEMA='peq' AND TABLE_TYPE='BASE TABLE';").decode().splitlines()
assert set(tables)<=set(names), sorted(set(tables)-set(names))
dump=['mariadb-dump','--defaults-extra-file=/run/secrets/db_backup_config','--skip-triggers','--skip-add-locks','--skip-disable-keys','--skip-lock-tables','--hex-blob']
schema=run(dump+['--no-data','peq',*names])
data=run(dump+['--single-transaction','--quick','--no-create-info','peq',*tables])
variables=run(dump+['--single-transaction','--no-create-info',"--where=varname IN ('RuleSet','ServerType')",'peq','variables'])
sys.stdout.buffer.write(gzip.compress(schema+b'\u005cn'+data+b'\u005cn'+variables,mtime=0))
'''.replace('__CONTENT_TABLE_NAMES__', repr(tables))
    result = subprocess.run(SSH, input=remote.encode(), capture_output=True, timeout=600)
    if result.returncode:
        raise RuntimeError(result.stderr.decode(errors='replace')[-2000:])
    assert result.stdout[:2] == b'\x1f\x8b'
    out = Path('E:/EQ_Local_Dev/artifacts/classic-balance-20261204')
    out.mkdir(parents=True, exist_ok=True)
    (out/'public-content.sql.gz').write_bytes(result.stdout)
    report = dict(tables=tables, bytes=len(result.stdout), sha256=hashlib.sha256(result.stdout).hexdigest(),
                  player_rows=False, variables=['RuleSet','ServerType'])
    (HERE/'fixture-capture.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report))

if __name__ == '__main__':
    main()
