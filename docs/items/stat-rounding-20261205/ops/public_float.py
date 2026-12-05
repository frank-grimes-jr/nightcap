"""Exact FLOAT companions for a disposable public-content clone only."""
import gzip
import hashlib
import json
import re
from pathlib import Path

IDENT = re.compile(r'[A-Za-z_][A-Za-z0-9_]*')
NUMBER = re.compile(r'-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?')
KEY_TYPES = {'tinyint','smallint','mediumint','int','bigint','char','varchar'}
TEMP = '_nightcap_public_float_companion'


def quoted(name):
    assert IDENT.fullmatch(name)
    return '`'+name+'`'


def schema(query, table):
    quoted(table)
    columns = [json.loads(line) for line in query("SELECT JSON_ARRAY(COLUMN_NAME,DATA_TYPE,IS_NULLABLE) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='"+table+"' ORDER BY ORDINAL_POSITION;").splitlines()]
    assert columns, 'Missing public table: '+table
    types = {name: (kind.lower(), nullable) for name,kind,nullable in columns}
    floats = [name for name,(kind,_) in types.items() if kind == 'float']
    if not floats: return None
    indexes = {}
    for line in query("SELECT JSON_ARRAY(INDEX_NAME,COLUMN_NAME,SUB_PART) FROM information_schema.STATISTICS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='"+table+"' AND NON_UNIQUE=0 ORDER BY INDEX_NAME,SEQ_IN_INDEX;").splitlines():
        name,column,prefix = json.loads(line)
        indexes.setdefault(name,[]).append((column,prefix))
    safe = [(name,[column for column,_ in entries]) for name,entries in indexes.items()
        if entries and all(column in types and prefix is None and types[column][1]=='NO'
                           and types[column][0] in KEY_TYPES for column,prefix in entries)]
    assert safe, 'FLOAT companion needs a complete non-null integer/text unique key: '+table
    name,keys = min(safe,key=lambda row:(row[0]!='PRIMARY',len(row[1]),row[0]))
    assert not set(keys)&set(floats)
    return dict(table=table,key_name=name,keys=keys,floats=floats)


def values(query, meta):
    keys = ["HEX(CAST("+quoted(key)+" AS CHAR CHARACTER SET utf8mb4))" for key in meta['keys']]
    floats = ['CAST(CAST('+quoted(field)+' AS DOUBLE) AS CHAR)' for field in meta['floats']]
    statement = ('START TRANSACTION READ ONLY; SELECT JSON_ARRAY('+','.join(keys+floats)+') FROM '+
                 quoted(meta['table'])+' ORDER BY '+','.join(map(quoted,meta['keys']))+'; ROLLBACK;')
    lines = query(statement).splitlines()
    rows = [json.loads(line) for line in lines]
    key_count = len(keys)
    seen = set()
    for row in rows:
        assert len(row)==key_count+len(floats)
        key=tuple(row[:key_count]);assert key not in seen;seen.add(key)
        assert all(isinstance(v,str) and len(v)%2==0 and re.fullmatch('[0-9A-F]*',v) for v in key)
        assert all(v is None or isinstance(v,str) and NUMBER.fullmatch(v) for v in row[key_count:])
    return rows


def digest(rows):
    return hashlib.sha256(json.dumps(rows,separators=(',',':'),ensure_ascii=True).encode()).hexdigest()


def capture(query, public_tables, schema_only, destination):
    assert not set(public_tables)&set(schema_only)
    assert not destination.exists()
    destination.mkdir(mode=0o700)
    result=[]
    for table in sorted(public_tables):
        meta=schema(query,table)
        if meta is None: continue
        rows=values(query,meta)
        raw=json.dumps(rows,separators=(',',':'),ensure_ascii=True).encode()
        path=destination/(table+'.json.gz')
        with path.open('xb') as stream:stream.write(gzip.compress(raw,compresslevel=2,mtime=0))
        result.append(dict(meta,rows=len(rows),sha256=hashlib.sha256(raw).hexdigest(),file=path.name))
    return result


def restore(query, meta, rows):
    # This callback is ONLY the labelled disposable fixture, never live SQL.
    assert schema(query,meta['table']) == {key:meta[key] for key in ('table','key_name','keys','floats')}
    fields=meta['keys']+meta['floats'];columns=','.join(map(quoted,fields));table=quoted(meta['table'])
    statements=['START TRANSACTION;', 'CREATE TEMPORARY TABLE '+quoted(TEMP)+' AS SELECT '+columns+' FROM '+table+' WHERE 0;',
                'ALTER TABLE '+quoted(TEMP)+' ADD PRIMARY KEY ('+','.join(map(quoted,meta['keys']))+');']
    key_count=len(meta['keys'])
    for offset in range(0,len(rows),1000):
        literals=[]
        for row in rows[offset:offset+1000]:
            keys=["CONVERT(UNHEX('"+value+"') USING utf8mb4)" for value in row[:key_count]]
            floats=['NULL' if value is None else value for value in row[key_count:]]
            literals.append('('+','.join(keys+floats)+')')
        statements.append('INSERT INTO '+quoted(TEMP)+' ('+columns+') VALUES '+','.join(literals)+';')
    join=' AND '.join('a.'+quoted(key)+'=p.'+quoted(key) for key in meta['keys'])
    same=' AND '.join('(a.'+quoted(field)+' <=> p.'+quoted(field)+')' for field in meta['floats'])
    assignments=','.join('a.'+quoted(field)+'=p.'+quoted(field) for field in meta['floats'])
    statements += ['UPDATE '+table+' a JOIN '+quoted(TEMP)+' p ON '+join+' SET '+assignments+' WHERE NOT ('+same+');',
                   'DROP TEMPORARY TABLE '+quoted(TEMP)+';', 'COMMIT;']
    query('\n'.join(statements))
    assert digest(values(query,meta))==meta['sha256'], 'Disposable FLOAT roundtrip differs: '+meta['table']


def restore_verified(source_query, fixture_query, manifest, directory):
    proofs=[]
    for meta in manifest:
        assert Path(meta['file']).name==meta['file']
        raw=gzip.decompress((directory/meta['file']).read_bytes())
        assert hashlib.sha256(raw).hexdigest()==meta['sha256']
        rows=json.loads(raw);assert len(rows)==meta['rows']
        assert schema(source_query,meta['table']) == {key:meta[key] for key in ('table','key_name','keys','floats')}
        assert digest(values(source_query,meta))==meta['sha256'], 'Public FLOAT source drift: '+meta['table']
        restore(fixture_query,meta,rows)
        proofs.append(dict(table=meta['table'],rows=len(rows),fields=meta['floats'],keys=meta['keys'],sha256=meta['sha256']))
    return proofs
