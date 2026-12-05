"""Capture public game content read-only on OVH, then replay on an isolated local MariaDB."""
import argparse
import base64
from copy import deepcopy
import gzip
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys
import tempfile
import time
from unittest.mock import patch

import content_operator as op

OPS=Path(__file__).resolve().parent
RELEASE=OPS.parent
ROOT=RELEASE.parents[2]
sys.path.insert(0,str(ROOT/'tools'))
import thj_aa_completion_pool as pool
sys.path.insert(0,str(RELEASE))
from rehearse_pool import IMAGE, docker
sys.path.insert(0,str(ROOT/'docs/releases/thj-all-class-aa-20261019/deployment'))
from remote import run as remote_run


def stage_files(stage):
    stage.mkdir(exist_ok=True,parents=True)
    location = {**{n:RELEASE/n for n in (*op.FORWARD[:2],op.ROLLBACK)},
                op.FORWARD[2]:ROOT/'server-mods/sql'/op.FORWARD[2]}
    manifest={}
    for n,path in location.items():
        data=path.read_text(encoding='utf8').encode()
        (stage/n).write_bytes(data)
        manifest[n]=hashlib.sha256(data).hexdigest()
    (stage/'content-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf8')
    (stage/'content_operator.py').write_bytes((OPS/'content_operator.py').read_bytes())
    return manifest


def download(stage, assets):
    packed=base64.b64encode(gzip.compress(json.dumps(assets).encode(),mtime=0)).decode()
    source=(OPS/'content_operator.py').read_text() + f"""
assets=json.loads(gzip.decompress(base64.b64decode('{packed}')))
snapshot=capture(production_sql,assets)
import sys
sys.stdout.buffer.write(gzip.compress(json.dumps(snapshot,separators=(',',':')).encode(),mtime=0))
"""
    raw=remote_run(source,timeout=450)
    # No character row, account row, password or host config is exported.
    snapshot=json.loads(gzip.decompress(raw))
    op.verify(set(snapshot['rows'])==set(op.KEYS),'Unexpected capture tables')
    (stage/'production-content-preimages.json.gz').write_bytes(raw)
    return snapshot


def seed(t,columns,rows):
    def literal(cell):
        if cell is None:
            return 'NULL'
        op.verify(re.fullmatch('[0-9A-Fa-f]*',cell),'Invalid captured hex')
        return "X'"+cell+"'"
    for i in range(0,len(rows),200):
        values=','.join('('+','.join(literal(cell) for cell in r)+')' for r in rows[i:i+200])
        yield 'INSERT INTO `'+t+'` ('+','.join('`'+c+'`' for c in columns)+') VALUES '+values+';'


def exact_inverse(before,after,columns):
    # Every change is scoped by primary/composite key. The complete tuple,
    # including every untouched column, must match the captured before/after
    # images. No character table appears in this script.
    statements=['DELIMITER //','BEGIN NOT ATOMIC',
                ' DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;',
                ' SET TRANSACTION ISOLATION LEVEL SERIALIZABLE;', ' START TRANSACTION;']
    def condition(cols,row):
        return ' AND '.join((f'`{c}` IS NULL' if v is None else f"HEX(CAST(`{c}` AS BINARY))='{v}'")
                            for c,v in zip(cols,row))
    def literal(v):
        return 'NULL' if v is None else "X'"+v+"'"
    for table in reversed(op.KEYS):
        cols=columns[table]
        pos=[cols.index(c) for c in op.KEYS[table]]
        old={tuple(row[n] for n in pos):row for row in before[table]}
        new={tuple(row[n] for n in pos):row for row in after[table]}
        for key in sorted(set(old)|set(new)):
            a,b=old.get(key),new.get(key)
            if a==b: continue
            where=' AND '.join(f'`{c}`={int(bytes.fromhex(v))}' for c,v in zip(op.KEYS[table],key))
            old_ok=(f'EXISTS(SELECT 1 FROM {table} WHERE {where} AND {condition(cols,a)})' if a is not None
                    else f'NOT EXISTS(SELECT 1 FROM {table} WHERE {where})')
            new_ok=(f'EXISTS(SELECT 1 FROM {table} WHERE {where} AND {condition(cols,b)})' if b is not None
                    else f'NOT EXISTS(SELECT 1 FROM {table} WHERE {where})')
            statements.extend([f' IF NOT ({old_ok}) THEN',
                               f"  IF NOT ({new_ok}) THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Content rollback drift: {table}'; END IF;"])
            if a is None: statements.append(f'  DELETE FROM {table} WHERE {where};')
            elif b is None:
                names=','.join('`'+c+'`' for c in cols)
                statements.append(f'  INSERT INTO {table} ({names}) VALUES ('+','.join(map(literal,a))+');')
            else:
                assign=','.join(f'`{c}`={literal(val)}' for c,val,newval in zip(cols,a,b) if val!=newval)
                statements.append(f'  UPDATE {table} SET {assign} WHERE {where};')
            statements.append(' END IF;')
    return ('\n'.join([*statements,' COMMIT;','END//','DELIMITER ;',''])).encode()


def run_clone(container,snapshot,assets,manifest,stage):
    for _ in range(65):
        if (docker('exec',container,'mariadb','-uroot','-NBe','SELECT 1',check=False).stdout.strip()=='1' and
                docker('exec',container,'cat','/proc/1/comm').stdout.strip() in ('mysqld','mariadbd')):
            break
        time.sleep(1)
    else:
        raise RuntimeError('Disposable server initialization timed out')
    docker('exec',container,'mariadb','-uroot','-e','CREATE DATABASE probe CHARACTER SET utf8mb4')
    def sql(statement):
        return docker('exec','-i',container,'mariadb','--batch','--raw','--skip-column-names',
                      '--default-character-set=utf8mb4','-uroot','probe',data=statement).stdout
    for t in op.KEYS:
        ddl=snapshot['schema'][t]
        op.verify(ddl.startswith('CREATE TABLE `'+t+'`'),'Unexpected DDL for '+t)
        sql(ddl+';')
        if snapshot['rows'][t]:
            sql("SET SESSION sql_mode='NO_AUTO_VALUE_ON_ZERO';\n"+'\n'.join(seed(t,snapshot['columns'][t],snapshot['rows'][t])))
    sql('CREATE TABLE character_alternate_abilities(id INT,aa_id INT,aa_value INT,charges INT,PRIMARY KEY(id,aa_id)) ENGINE=InnoDB;'
        'CREATE TABLE character_data(id INT PRIMARY KEY,aa_points INT,aa_points_spent INT,e_expended_aa_spent INT) ENGINE=InnoDB;'
        'CREATE TABLE inventory(character_id INT,slot_id INT,item_id INT,PRIMARY KEY(character_id,slot_id)) ENGINE=InnoDB;'
        'INSERT INTO character_data VALUES(7,32,123,5);INSERT INTO character_alternate_abilities VALUES(7,6546,3,0);')
    schema,cols=op.metadata(sql)
    initial=op.content_rows(sql,cols)
    op.verify(cols==snapshot['columns'] and initial==snapshot['rows'],'Clone differs from captured row or schema')
    untouched=op.scope_state(initial,cols,assets)
    owners=op.protected(sql)
    before=op.inspect_content(sql,assets)
    # A conflicting occupied ring cannot overwrite an existing item.
    if not initial['items']:
        sql("INSERT INTO items(id,Name) VALUES(990055,'collision fixture');")
        try: sql(assets[op.FORWARD[-1]])
        except RuntimeError as exc:
            op.verify('Ring item ID collision' in str(exc),'Unexpected occupied ring test failure')
        else: raise RuntimeError('Ring collision was accepted')
        sql("DELETE FROM items WHERE id=990055 AND Name='collision fixture';")
    # Late drift must unwind all earlier pool writes, preserving the external change.
    sql(assets[op.FORWARD[0]])
    staged=op.content_rows(sql,cols)
    previous_formula=int(bytes.fromhex(staged['spells_new'][1][cols['spells_new'].index('buffdurationformula')]))
    sql('UPDATE spells_new SET buffdurationformula=77 WHERE id=11070;')
    try: sql(assets[op.FORWARD[1]])
    except RuntimeError as exc:
        op.verify('preimage drift' in str(exc),'Unexpected spell-drift failure')
    else: raise RuntimeError('Late drift was accepted')
    sql(f'UPDATE spells_new SET buffdurationformula={previous_formula} WHERE id=11070;')
    op.verify(op.content_rows(sql,cols)==staged,'Partial AA changes survived late drift')
    for n in op.FORWARD: sql(assets[n])
    final=op.content_rows(sql,cols)
    op.verify(final['items'] and len(final['items'])==1,'Ring missing')
    # The installer compares every item column against a newly constructed
    # temporary items row on every replay, including name, lore and click name bytes.
    for n in op.FORWARD: sql(assets[n])
    checks,rows,_=op.verify_after(sql,assets,op.digest(final['items']))
    op.verify(rows==final and op.scope_state(final,cols,assets)==untouched,'Unrelated row changed or replay drift')
    sql(assets[op.ROLLBACK]); sql(assets[op.ROLLBACK])
    reverted=op.conditions(sql,assets[op.ROLLBACK])
    op.verify(reverted['before_only']==0,'Rollback incomplete')
    for n in op.FORWARD: sql(assets[n])
    op.verify(op.content_rows(sql,cols)==final and op.protected(sql)==owners,'Rollback failed to reproduce final content')
    inverse=exact_inverse(initial,final,cols)
    sql(inverse.decode()); sql(inverse.decode())
    op.verify(op.content_rows(sql,cols)==initial and op.protected(sql)==owners,'Pre-open rollback did not restore entire snapshot')
    for n in op.FORWARD: sql(assets[n])
    op.verify(op.content_rows(sql,cols)==final and op.protected(sql)==owners,'Forward after exact rollback mismatch')
    (stage/'content-rollback-before-open.sql').write_bytes(inverse)
    receipt=dict(passed=True,production_server=snapshot['server'],clone_server=sql('SELECT VERSION()').strip(),
                production_read_only=True,assets=manifest,ring_digest=op.digest(final['items']),
                before=before,after=checks,after_play_rollback=reverted,
                before_rows={k:len(v) for k,v in initial.items()},after_rows={k:len(v) for k,v in final.items()},
                captured_content_digests={k:op.digest(v) for k,v in initial.items()},
                before_scoped_digests=op.scope_state(initial,cols,assets,True),
                after_scoped_digests=op.scope_state(final,cols,assets,True),
                preopen_rollback_sha256=hashlib.sha256(inverse).hexdigest(),exact_preopen_rollback=True,
                after_content_digests={k:op.digest(v) for k,v in final.items()},preserved_unrelated=True,
                ring_collision_verified=not bool(initial['items']),late_drift_rollback=True,
                rerun_idempotent=True,synthetic_ownership_unchanged=True)
    # Run the same stopped-window primitives using only this disposable SQL
    # transport. Its fixture gate stands in for the two actual Docker states.
    sql(inverse.decode())
    with tempfile.TemporaryDirectory(prefix='aa-content-window-') as directory:
        fixture=Path(directory)
        for name in (*manifest,'content-manifest.json','content-rollback-before-open.sql'):
            shutil.copyfile(stage/name,fixture/name)
        (fixture/'content-rehearsal.json').write_text(json.dumps(receipt),encoding='utf8')
        with patch.object(op,'production_sql',sql), patch.object(op,'verify_closed') as gate:
            gate.side_effect=RuntimeError('simulated open game')
            try: op.apply_closed(fixture)
            except RuntimeError as exc: op.verify('simulated open' in str(exc),'Unexpected gate failure')
            else: raise RuntimeError('Open game accepted')
            op.verify(not (fixture/'content-before-closed.json').exists(),'Open game created checkpoint')
            gate.side_effect=None
            op.apply_closed(fixture)
            op.apply_closed(fixture)
            sql('UPDATE character_data SET aa_points=31 WHERE id=7;')
            try: op.rollback_preopen(fixture)
            except RuntimeError as exc: op.verify('Player progress' in str(exc),'Wrong rollback refusal')
            else: raise RuntimeError('Changed wallet accepted for exact rollback')
            sql('UPDATE character_data SET aa_points=32 WHERE id=7;')
            if not initial['items']:
                sql('INSERT INTO inventory VALUES(7,23,990055);')
                try: op.rollback_preopen(fixture)
                except RuntimeError as exc: op.verify('Saved Dimensional Armory Ring' in str(exc),'Wrong owned-ring refusal')
                else: raise RuntimeError('Owned ring accepted for exact rollback')
                sql('DELETE FROM inventory WHERE character_id=7 AND slot_id=23 AND item_id=990055;')
            op.rollback_preopen(fixture)
            op.verify(op.content_rows(sql,cols)==initial,'Closed primitive did not reproduce the original production rows')
    receipt['operator_open_gate_rejected']=True
    receipt['operator_player_progress_gate_rejected']=True
    receipt['operator_owned_ring_gate_rejected']=not bool(initial['items'])
    receipt['operator_apply_resume_preopen_rollback_verified']=True
    return receipt


def main():
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('command',choices=['capture','rehearse'])
    args.add_argument('--stage',required=True,type=Path)
    a=args.parse_args(); stage=a.stage
    manifest=stage_files(stage); assets=op.asset_sql(stage)
    if a.command=='capture':
        snapshot=download(stage,assets)
        print(json.dumps({'checks':snapshot['checks'],'server':snapshot['server'],
                          'captured_rows':{t:len(v) for t,v in snapshot['rows'].items()}}))
        return
    snapshot=json.loads(gzip.decompress((stage/'production-content-preimages.json.gz').read_bytes()))
    container=docker('run','-d','--rm','--pull=never','--network=none',
                     '--tmpfs','/var/lib/mysql:rw,size=768m','-e','MYSQL_ALLOW_EMPTY_PASSWORD=yes',IMAGE).stdout.strip()
    op.verify(re.fullmatch('[a-f0-9]{64}',container),'Invalid new disposable ID')
    try: receipt=run_clone(container,snapshot,assets,manifest,stage)
    finally: docker('stop','--time=15',container)
    receipt['isolated_container_removed']=True
    (stage/'content-rehearsal.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf8')
    print(json.dumps(receipt))


if __name__=='__main__':
    main()
