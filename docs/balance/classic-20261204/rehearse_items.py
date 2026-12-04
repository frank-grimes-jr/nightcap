"""Fault-test generated SQL in a task-owned items-only isolated database.

Never connects to the active LocalDev or production database. The native combat
fixture is only a read source; its items/cache remain unchanged.
"""
import hashlib,json,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
CONTAINER='nightcap-classic-balance-db-20261204'
SOURCE='nightcap_classic_balance_20261204'
DB='nightcap_classic_items_20261204'

def sql(body,db=DB,ok=True):
    p=subprocess.run(['docker','exec','-i',CONTAINER,'mariadb','-uroot','-N','-B',db],
                     input=body.encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    if ok and p.returncode:raise RuntimeError(p.stderr.decode(errors='replace')[-800:])
    if not ok:assert p.returncode and any(message in p.stderr for message in (b'Item full preimage drift',b'Missing item identity')),p.stderr.decode(errors='replace')[-800:]
    return p.stdout.decode().strip()

def checksum():return sql('CHECKSUM TABLE items EXTENDED;').split('\t')[-1]

def main():
    # Refuse a same-name container on another network or with published ports.
    inspect=json.loads(subprocess.check_output(['docker','inspect',CONTAINER]))[0]
    assert set(inspect['NetworkSettings']['Networks'])=={'nightcap-classic-balance-net-20261204'}
    assert not any(inspect['NetworkSettings']['Ports'].values())
    plan=json.loads((HERE/'item-policy.json').read_bytes());ids=sorted(map(int,plan['policy']))
    assert ids and all(0<i<1048576 for i in ids)
    existing=sql("SELECT SCHEMA_NAME FROM information_schema.SCHEMATA WHERE SCHEMA_NAME='"+DB+"';",SOURCE)
    if existing:
        assert sql('SHOW TABLES;')=='items','Unexpected rehearsal tables'
    else:sql('CREATE DATABASE '+DB+';',SOURCE)
    sql('CREATE TABLE IF NOT EXISTS items LIKE '+SOURCE+'.items;')
    # This truncate is confined to the verified task-owned items-only schema.
    sql('TRUNCATE TABLE items; INSERT INTO items SELECT * FROM '+SOURCE+'.items WHERE id IN ('+','.join(map(str,ids))+') OR id IN (963200,609603,1001);')
    initial=checksum();count=int(sql('SELECT COUNT(*) FROM items;'))
    forward=(HERE/'forward.sql').read_text();rollback=(HERE/'rollback.sql').read_text()
    sql(forward);candidate=checksum();assert candidate!=initial
    sql(forward);assert checksum()==candidate
    sql(rollback);assert checksum()==initial
    sql(rollback);assert checksum()==initial
    # Drift late in the target list must abort the transaction before any row changes.
    target=ids[-1]
    sql(f"UPDATE items SET Name=CONCAT(Name,' TEST DRIFT') WHERE id={target};")
    drift=checksum();sql(forward,ok=False);assert checksum()==drift
    sql(f'DELETE FROM items WHERE id={target}; INSERT INTO items SELECT * FROM {SOURCE}.items WHERE id={target};')
    assert checksum()==initial
    sql(f'DELETE FROM items WHERE id={target};')
    missing=checksum();sql(forward,ok=False);assert checksum()==missing
    sql(f'INSERT INTO items SELECT * FROM {SOURCE}.items WHERE id={target};')
    assert checksum()==initial
    sql(forward)
    sql(f"UPDATE items SET Name=CONCAT(Name,' TEST DRIFT') WHERE id={target};")
    drift=checksum();sql(rollback,ok=False);assert checksum()==drift
    # Reconstruct the private rehearsal only, never restore a gameplay snapshot.
    sql('TRUNCATE TABLE items; INSERT INTO items SELECT * FROM '+SOURCE+'.items WHERE id IN ('+','.join(map(str,ids))+') OR id IN (963200,609603,1001);')
    assert checksum()==initial
    result=dict(status='PASS',database=DB,rows=count,targets=len(ids),
        checks=['forward','forward idempotence','rollback','rollback idempotence','forward drift atomicity','missing row atomicity','rollback drift atomicity'],
        policy_sha256=hashlib.sha256((HERE/'item-policy.json').read_bytes()).hexdigest(),
        before_checksum=initial,after_checksum=candidate,restored_checksum=checksum())
    (HERE/'item-rehearsal.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result))

if __name__=='__main__':main()
