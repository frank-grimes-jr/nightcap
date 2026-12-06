"""Offline full-row guarded correction SQL and read-only target-hash projection.

No database connection or lifecycle operation. Projection SQL uses one read-only
snapshot; the caller must execute it without client --force and retain failures.
The migration adopts the December 5 cursor-lock/rollback/postflight pattern,
but consumes explicit reviewed vectors instead of rerunning historical policy.
"""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import re
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'tools'))
from item_stat_rounding import FIELDS as HISTORICAL_FIELDS

FIELDS=tuple(sorted(HISTORICAL_FIELDS))
HASH=re.compile(r'[0-9a-f]{64}')
TABLE='nightcap_item_scope_20261206'
PROC='nightcap_item_scope_correction_20261206'


def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def validate_plan(plan):
    columns=plan['columns'];rows=plan['items']
    if (columns!=sorted(set(columns)) or not {'id',*FIELDS}<=set(columns)
            or any(not isinstance(c,str) or not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*',c) for c in columns)):
        raise ValueError('Invalid full item column list')
    if not rows or len({r['id'] for r in rows})!=len(rows):raise ValueError('Empty or duplicate correction identities')
    for row in rows:
        if type(row['id']) is not int or not 0<row['id']<=1048575:raise ValueError('Invalid correction ID')
        if not isinstance(row['before_hash'],str) or not HASH.fullmatch(row['before_hash']):raise ValueError('Invalid before fingerprint')
        for side in ('before','after'):
            if set(row[side])!=set(FIELDS):raise ValueError('Incomplete correction vector')
            if any(type(v) is not int or not -2147483648<=v<=2147483647 for v in row[side].values()):
                raise ValueError('Noninteger or out-of-range correction value')
        if row['before']==row['after']:raise ValueError('Unchanged correction target')
    return columns,sorted(rows,key=lambda row:row['id'])


def fingerprint(columns, substitutions=None, alias='i'):
    substitutions=substitutions or {}
    terms=["IFNULL(HEX(CAST("+substitutions.get(c,'`'+alias+'`.`'+c+'`')
           +" AS CHAR CHARACTER SET utf8mb4)),'NULL')" for c in columns]
    return "SHA2(CONCAT_WS('|',"+','.join(terms)+'),256)'


def schema_expression():
    columns=('column_name','column_type','is_nullable','column_default','extra','collation_name')
    terms=["IFNULL(HEX(CAST("+c+" AS CHAR CHARACTER SET utf8mb4)),'NULL')" for c in columns]
    return "(SELECT SHA2(GROUP_CONCAT(SHA2(CONCAT_WS('|',"+','.join(terms)+"),256) ORDER BY ordinal_position SEPARATOR '|'),256) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='items')"


def names_expression():
    return "(SELECT SHA2(GROUP_CONCAT(column_name ORDER BY BINARY column_name SEPARATOR '|'),256) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='items')"


def names_hash(columns):return hashlib.sha256('|'.join(columns).encode()).hexdigest()


def storage_expression():
    return "IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='items' AND ENGINE='InnoDB')=1 AND NOT EXISTS(SELECT 1 FROM information_schema.TRIGGERS WHERE TRIGGER_SCHEMA=DATABASE() AND EVENT_OBJECT_TABLE='items'),'schema','unsafe-storage')"


def projection_sql(plan, batch_size=200):
    columns,rows=validate_plan(plan)
    if type(batch_size) is not int or not 1<=batch_size<=500:raise ValueError('Invalid projection batch size')
    sql=['SET NAMES utf8mb4;', 'SET SESSION group_concat_max_len=1048576;',
         'SET TRANSACTION ISOLATION LEVEL REPEATABLE READ;',
         'START TRANSACTION WITH CONSISTENT SNAPSHOT, READ ONLY;']
    metadata="SELECT "+storage_expression()+','+names_expression()+','+schema_expression()+';'
    sql.append(metadata)
    substitutions={f:'`desired`.`'+f+'`' for f in FIELDS}
    for start in range(0,len(rows),batch_size):
        batch=rows[start:start+batch_size]
        desired=[]
        for index,row in enumerate(batch):
            values=[('id',row['id'])]+[(f,row['after'][f]) for f in FIELDS]
            desired.append('SELECT '+','.join(str(v)+(' AS `'+f+'`' if index==0 else '') for f,v in values))
        sql.append("SELECT i.id,"+fingerprint(columns)+','+fingerprint(columns,substitutions)
                   +' FROM items i JOIN ('+' UNION ALL '.join(desired)+') desired ON desired.id=i.id ORDER BY i.id;')
    sql.extend([metadata,'ROLLBACK;',''])
    return '\n'.join(sql)


def bind_projection(plan, output, *, projection_sha256):
    """Reject missing/duplicate/drifted rows before trusting target fingerprints."""
    columns,rows=validate_plan(plan)
    expected_sql=projection_sql(plan)
    if hashlib.sha256(expected_sql.encode()).hexdigest()!=projection_sha256:
        raise ValueError('Projection query not bound to exact plan')
    lines=[line.split('\t') for line in output.splitlines()]
    if len(lines)!=len(rows)+2 or any(len(line)!=3 for line in lines):raise ValueError('Incomplete projection output')
    if lines[0]!=lines[-1] or lines[0][0]!='schema' or lines[0][1]!=names_hash(columns) or not HASH.fullmatch(lines[0][2]):
        raise ValueError('Projection schema drift')
    found={}
    for ident,before,after in lines[1:-1]:
        if not re.fullmatch('[1-9][0-9]*',ident) or int(ident) in found:raise ValueError('Invalid or duplicate projected ID')
        if not HASH.fullmatch(before) or not HASH.fullmatch(after) or before==after:raise ValueError('Invalid projected full-row hashes')
        found[int(ident)]=(before,after)
    if set(found)!={row['id'] for row in rows}:raise ValueError('Projected identity drift')
    for row in rows:
        if found[row['id']][0]!=row['before_hash']:raise ValueError('Current full row differs from reviewed plan')
    return dict(kind='scope-correction-fullrow-projection',plan_sha256=digest(plan),
        projection_sql_sha256=projection_sha256,projection_output_sha256=hashlib.sha256(output.encode()).hexdigest(),
        schema_sha256=lines[0][2],columns_sha256=names_hash(columns),
        items=[dict(id=row['id'],before_hash=found[row['id']][0],after_hash=found[row['id']][1]) for row in rows])


def generate(plan, proof, reverse=False):
    columns,rows=validate_plan(plan)
    if proof['kind']!='scope-correction-fullrow-projection' or proof['plan_sha256']!=digest(plan):raise ValueError('Wrong projection plan')
    if proof['projection_sql_sha256']!=hashlib.sha256(projection_sql(plan).encode()).hexdigest():raise ValueError('Wrong projection SQL')
    if not HASH.fullmatch(proof['projection_output_sha256']):raise ValueError('Invalid projection output fingerprint')
    if proof['columns_sha256']!=names_hash(columns) or not HASH.fullmatch(proof['schema_sha256']):raise ValueError('Wrong projection schema')
    projected={row['id']:row for row in proof['items']}
    if len(projected)!=len(proof['items']) or set(projected)!={row['id'] for row in rows}:raise ValueError('Wrong projection identities')
    values=[]
    for row in rows:
        p=projected[row['id']]
        if p['before_hash']!=row['before_hash'] or any(not HASH.fullmatch(p[k]) for k in ('before_hash','after_hash')) or p['before_hash']==p['after_hash']:
            raise ValueError('Wrong projection fingerprints')
        left,right=(p['after_hash'],p['before_hash']) if reverse else (p['before_hash'],p['after_hash'])
        target=row['before' if reverse else 'after']
        values.append('('+','.join([str(row['id']),"'"+left+"'","'"+right+"'"]+[str(target[f]) for f in FIELDS])+')')
    proc=PROC+('_inverse' if reverse else '')
    sql=['SET NAMES utf8mb4;','SET SESSION group_concat_max_len=1048576;',f'DROP PROCEDURE IF EXISTS {proc};',
         f'DROP TEMPORARY TABLE IF EXISTS {TABLE};',
         f'CREATE TEMPORARY TABLE {TABLE} (id INT UNSIGNED PRIMARY KEY, before_hash CHAR(64) CHARACTER SET ascii, after_hash CHAR(64) CHARACTER SET ascii,'
         +','.join('`'+f+'` BIGINT NOT NULL' for f in FIELDS)+') ENGINE=InnoDB;']
    for start in range(0,len(values),500):sql.append(f'INSERT INTO {TABLE} VALUES '+','.join(values[start:start+500])+';')
    sql+=['DELIMITER //',f'CREATE PROCEDURE {proc}() BEGIN',
        ' DECLARE finished BOOL DEFAULT FALSE; DECLARE ident INT UNSIGNED; DECLARE old_hash CHAR(64); DECLARE new_hash CHAR(64); DECLARE actual CHAR(64);',
        f' DECLARE targets CURSOR FOR SELECT id,before_hash,after_hash FROM {TABLE} ORDER BY id;',
        ' DECLARE CONTINUE HANDLER FOR NOT FOUND SET finished=TRUE;',
        ' DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;',
        ' SET TRANSACTION ISOLATION LEVEL SERIALIZABLE; START TRANSACTION;',
        " IF (SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='items' AND ENGINE='InnoDB')<>1 OR EXISTS(SELECT 1 FROM information_schema.TRIGGERS WHERE TRIGGER_SCHEMA=DATABASE() AND EVENT_OBJECT_TABLE='items') THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Unexpected correction storage'; END IF;",
        f" IF {names_expression()}<>'{names_hash(columns)}' OR {schema_expression()}<>'{proof['schema_sha256']}' OR (SELECT COUNT(*) FROM {TABLE})<>{len(rows)} THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Correction schema or staging drift'; END IF;",
        ' OPEN targets; preflight: LOOP',
        ' FETCH targets INTO ident,old_hash,new_hash; IF finished THEN LEAVE preflight; END IF;',
        " IF (SELECT COUNT(*) FROM items WHERE id=ident)<>1 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Missing correction item'; END IF;",
        f' SELECT {fingerprint(columns)} INTO actual FROM items i WHERE id=ident FOR UPDATE;',
        " IF actual<>old_hash AND actual<>new_hash THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Correction full-row drift'; END IF;",
        ' END LOOP; CLOSE targets;',
        f' UPDATE items i JOIN {TABLE} v ON i.id=v.id SET '+','.join('i.`'+f+'`=v.`'+f+'`' for f in FIELDS)+';',
        ' SET finished=FALSE; OPEN targets; postflight: LOOP',
        ' FETCH targets INTO ident,old_hash,new_hash; IF finished THEN LEAVE postflight; END IF;',
        f' SELECT {fingerprint(columns)} INTO actual FROM items i WHERE id=ident;',
        " IF actual<>new_hash THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Correction afterimage mismatch'; END IF;",
        ' END LOOP; CLOSE targets; COMMIT; END//','DELIMITER ;',f'CALL {proc}();',
        f'DROP PROCEDURE {proc};',f'DROP TEMPORARY TABLE {TABLE};','']
    return '\n'.join(sql)


def read_plan(path):
    raw=path.read_bytes()
    return json.loads(gzip.decompress(raw) if path.suffix=='.gz' else raw)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=('projection','bind','forward','inverse'))
    parser.add_argument('--plan',type=Path,required=True);parser.add_argument('--proof',type=Path)
    parser.add_argument('--projection-output',type=Path);parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();assert not args.output.exists();plan=read_plan(args.plan)
    if args.action=='projection':result=projection_sql(plan)
    elif args.action=='bind':
        result=json.dumps(bind_projection(plan,args.projection_output.read_text(encoding='utf8'),
            projection_sha256=hashlib.sha256(projection_sql(plan).encode()).hexdigest()),indent=2)+'\n'
    else:result=generate(plan,json.loads(args.proof.read_bytes()),args.action=='inverse')
    with args.output.open('x',encoding='utf8',newline='\n') as stream:stream.write(result)
