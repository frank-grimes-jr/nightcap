"""Read public/synthetic fixture content through its isolated root socket only."""
import argparse
from pathlib import Path
import re
import subprocess


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--sql',type=Path,required=True)
    p.add_argument('--output',type=Path)
    a=p.parse_args()
    sql=a.sql.read_text(encoding='utf-8')
    assert not re.search(r'\b(INTO|OUTFILE|DUMPFILE|LOAD_FILE|mysql\s*\.)\b',sql,re.I)
    statements=[s.strip() for s in sql.split(';') if s.strip()]
    assert statements and all(re.match(r'^(SELECT|SHOW|DESCRIBE|EXPLAIN)\b',s,re.I) for s in statements)
    result=subprocess.run(['docker','exec','-i','nightcap-classic-balance-db-20261204','mariadb','-uroot','-N','-B',
        'nightcap_classic_balance_20261204'],input=sql.encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
    if a.output:a.output.write_bytes(result.stdout)
    else:print(result.stdout.decode())


if __name__=='__main__':main()
