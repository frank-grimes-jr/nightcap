"""Narrow PEQ operator for the THJ AA rollout. All public paths take the release directory."""
import base64
import gzip
import hashlib
import json
from pathlib import Path
import re
import subprocess

PRODUCTION = Path('/opt/nightcap/deploy/production')
KEYS = {'aa_ability': ['id'], 'aa_ranks': ['id'],
        'aa_rank_effects': ['rank_id', 'slot'], 'aa_rank_prereqs': ['rank_id', 'aa_id'],
        'items': ['id'], 'spells_new': ['id']}
FILTERS = {'items': ' WHERE id=990055', 'spells_new': ' WHERE id IN (11069,11070)'}
FORWARD = ('custom-forward.sql', 'pool-forward.sql', '2026-12-05-dimensional-armory.sql')
ROLLBACK = 'pool-rollback-after-play.sql'


def verify(ok, reason):
    if not ok:
        raise RuntimeError(reason)


def run(command, *, data=None, cwd=None):
    result = subprocess.run(command, input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            cwd=cwd, timeout=240)
    if result.returncode:
        raise RuntimeError(result.stderr.decode(errors='replace')[-1100:])
    return result.stdout


def digest(obj):
    return hashlib.sha256(json.dumps(obj, ensure_ascii=True, separators=(',', ':'), sort_keys=True).encode()).hexdigest()


def production_sql(statement):
    return run(['docker','compose','exec','-T','db','mariadb',
                '--defaults-extra-file=/run/secrets/db_backup_config','--batch','--raw',
                '--skip-column-names','--default-character-set=utf8mb4','peq'],
               data=statement.encode(), cwd=PRODUCTION).decode()


def readonly(sql, statement):
    return sql('START TRANSACTION READ ONLY;\n' + statement + '\nROLLBACK;')


def asset_sql(stage):
    stage = Path(stage)
    manifest = json.loads((stage/'content-manifest.json').read_bytes())
    verify(set(manifest) == {*FORWARD, ROLLBACK}, 'Unexpected content SQL files')
    assets = {}
    for name, expected in manifest.items():
        data = (stage/name).read_text(encoding='utf8')
        verify(hashlib.sha256(data.encode()).hexdigest() == expected, f'{name} failed content hash')
        assets[name] = data
    return assets


def conditions(sql, source):
    groups = re.findall(r'^ IF NOT \(([^\r\n]+)\) THEN\n  IF NOT \(([^\r\n]+)\) THEN SIGNAL',
                        source, re.M)
    verify(bool(groups), 'No guarded content groups found')
    statements = '\n'.join(f'SELECT ({pre}),({post});' for post, pre in groups)
    result = [tuple(map(int,row.split('\t'))) for row in readonly(sql,statements).splitlines()]
    verify(len(result) == len(groups) and all(pre or post for pre,post in result),
           'Guarded content group drift: '+str([i for i,pair in enumerate(result) if not any(pair)]))
    return {'groups':len(groups),'already_equal':sum(pre and post for pre,post in result),
            'before_only':result.count((1,0)), 'after_only':result.count((0,1))}


def guards(sql):
    tables = "', '".join(KEYS)
    engines = readonly(sql, f"SELECT TABLE_NAME,ENGINE FROM information_schema.TABLES WHERE "
                       f"TABLE_SCHEMA=DATABASE() AND TABLE_NAME IN ('{tables}') ORDER BY TABLE_NAME;")
    verify(dict(row.split('\t') for row in engines.splitlines()) == {t:'InnoDB' for t in KEYS},
           'Unexpected transactional content storage')
    count = readonly(sql, f"SELECT COUNT(*) FROM information_schema.TRIGGERS WHERE TRIGGER_SCHEMA=DATABASE() "
                     f"AND EVENT_OBJECT_TABLE IN ('{tables}');")
    verify(count.strip() == '0','Unexpected content trigger')
    custom = '17785,18973,18974,18975,18976,18977,16001,49980,49981,49982,49983'
    counts = readonly(sql, f"""
SELECT EXISTS(SELECT 1 FROM aa_ranks WHERE id=6549 AND cost=0) AND
       EXISTS(SELECT 1 FROM character_alternate_abilities WHERE aa_id=6546 AND aa_value>3);
SELECT EXISTS(SELECT 1 FROM aa_ability WHERE first_rank_id IN ({custom}) AND id NOT IN (17785,17786,16001,30203,30204))
  OR EXISTS(SELECT 1 FROM aa_ranks WHERE (prev_id IN ({custom}) OR next_id IN ({custom})) AND id NOT IN ({custom}));
SELECT EXISTS(SELECT 1 FROM aa_ability WHERE first_rank_id BETWEEN 18978 AND 18989) OR
       EXISTS(SELECT 1 FROM aa_ranks WHERE (prev_id BETWEEN 18978 AND 18989 OR next_id BETWEEN 18978 AND 18989)
               AND id<>13894 AND id NOT BETWEEN 18978 AND 18989) OR
       EXISTS(SELECT 1 FROM aa_rank_effects WHERE rank_id BETWEEN 18978 AND 18989 AND slot<>1) OR
       EXISTS(SELECT 1 FROM aa_rank_prereqs WHERE rank_id BETWEEN 18978 AND 18989);
""").splitlines()
    verify(counts == ['0','0','0'], 'Hunter spend or AA chain collision requires reconciliation: '+str(counts))


def inspect_content(sql, assets):
    guards(sql)
    return {name:conditions(sql,assets[name]) for name in FORWARD[:2]}


def metadata(sql):
    schema, columns = {}, {}
    for t in KEYS:
        result = readonly(sql, f'SHOW CREATE TABLE `{t}`;')
        schema[t] = result.rstrip().split('\t',1)[1]
        cols = readonly(sql, "SELECT COLUMN_NAME FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() "
                        f"AND TABLE_NAME='{t}' ORDER BY ORDINAL_POSITION;").splitlines()
        verify(cols and all(re.fullmatch(r'[A-Za-z0-9_]+', c) for c in cols), 'Invalid schema '+t)
        columns[t] = cols
    return schema,columns


def content_rows(sql, columns):
    # Transport data as hex text (including SQL NULL) to preserve bytes, avoid
    # tab/newline ambiguity, and keep character and account rows out of snapshots.
    queries = []
    for t,cols in columns.items():
        fields = ','.join(f'HEX(CAST(`{c}` AS BINARY))' for c in cols)
        queries.append(f"SELECT '{t}',JSON_ARRAY({fields}) FROM `{t}`{FILTERS.get(t,'')} ORDER BY "
                       +','.join(KEYS[t])+';')
    rows = {t:[] for t in KEYS}
    for line in readonly(sql,'\n'.join(queries)).splitlines():
        table, json_row = line.split('\t',1)
        rows[table].append(json.loads(json_row))
    return rows


def capture(sql, assets):
    checks = inspect_content(sql,assets)
    schema,columns = metadata(sql)
    rows = content_rows(sql,columns)
    verify(len(rows['spells_new'])==2,'Missing targeted spell preimage')
    return {'checks':checks,'schema':schema,'columns':columns,'rows':rows,
            'server':readonly(sql,'SELECT VERSION();').strip()}


def protected(sql):
    queries = {
        'ownership':'SELECT id,aa_id,aa_value,charges FROM character_alternate_abilities ORDER BY id,aa_id',
        'wallet':'SELECT id,aa_points,aa_points_spent,e_expended_aa_spent FROM character_data ORDER BY id',
    }
    # Hash SQL values on the operator host. Only row counts and digests leave it.
    result={}
    for name,query in queries.items():
        raw=readonly(sql,query+';')
        result[name]={'rows':len(raw.splitlines()),'sha256':hashlib.sha256(raw.encode()).hexdigest()}
    return result


def verify_closed():
    for name in ('game','gateway'):
        cid=run(['docker','compose','ps','--all','--quiet',name],cwd=PRODUCTION).decode().strip()
        verify(re.fullmatch('[a-f0-9]{12,64}',cid), 'No unique '+name+' container')
        state=run(['docker','inspect','-f','{{.State.Status}}',cid]).decode().strip()
        verify(state == 'exited',f'{name} must be stopped before SQL')


def changed_keys(assets, columns):
    groups = {name:set() for name in KEYS}
    # Obtain only the key expressions from the already pinned generator output.
    for name in FORWARD[:2]:
        for table,where in re.findall(r'^ IF NOT \(\(SELECT COUNT\(\*\) FROM (\w+) WHERE (.*?)\)=\d+ AND ',assets[name],re.M):
            verify(table in KEYS,'Invalid guarded table')
            key=tuple((col,int(v)) for col,v in re.findall(r'`(\w+)` <=> (-?\d+)',where))
            verify(key and all(c in KEYS[table] for c,_ in key),'Unexpected guarded key')
            groups[table].add(key)
    groups['items'].add((('id',990055),))
    return groups


def scope_state(rows,columns,assets,changed=False):
    keys=changed_keys(assets,columns)
    result={}
    for t,data in rows.items():
        pos={c:columns[t].index(c) for c in KEYS[t]}
        preserved=[]
        for row in data:
            ids={c:int(bytes.fromhex(row[idx])) for c,idx in pos.items()}
            included=any(all(ids[c]==v for c,v in key) for key in keys[t])
            if t=='spells_new' and not changed:
                preserved.append([v for c,v in zip(columns[t],row) if c!='buffdurationformula'])
            elif included == changed:
                preserved.append(row)
        result[t]=digest(preserved)
    return result


def verify_after(sql, assets, expected_ring):
    result=inspect_content(sql,assets)
    verify(all(r['before_only']==0 for r in result.values()),'Forward content incomplete')
    _,columns=metadata(sql)
    rows=content_rows(sql,columns)
    verify(digest(rows['items'])==expected_ring,'Dimensional Armory row differs from rehearsed definition')
    return result,rows,columns


def apply_closed(stage):
    assets=asset_sql(stage)
    approved=json.loads((Path(stage)/'content-rehearsal.json').read_bytes())
    verify(approved.get('passed') and approved['assets']=={k:hashlib.sha256(v.encode()).hexdigest() for k,v in assets.items()},
           'Rehearsal missing or for different content inputs')
    verify_closed()
    sql=production_sql
    pre=inspect_content(sql,assets)
    _,columns=metadata(sql)
    original=content_rows(sql,columns)
    ring=digest(original['items'])
    verify(not original['items'] or ring==approved['ring_digest'],'Occupied ring ID differs from rehearsal')
    before=protected(sql)
    untouched=scope_state(original,columns,assets)
    checkpoint=Path(stage)/'content-before-closed.json'
    if checkpoint.exists():
        saved=json.loads(checkpoint.read_bytes())
        verify(saved['protected']==before and saved['untouched']==untouched and saved['assets']==approved['assets'],
               'Resumption has different player, release or unrelated content state')
    else:
        verify(scope_state(original,columns,assets,True)==approved['before_scoped_digests'],
               'Fresh closed-window scoped content differs from rehearsal')
        with checkpoint.open('x',encoding='utf8') as stream:
            json.dump(dict(protected=before,untouched=untouched,assets=approved['assets']),stream)
            stream.flush()
            import os
            os.fsync(stream.fileno())
    for name in FORWARD:
        verify_closed()
        sql(assets[name])
    after,rows,cols=verify_after(sql,assets,approved['ring_digest'])
    verify(before==protected(sql) and untouched==scope_state(rows,cols,assets) and
           scope_state(rows,cols,assets,True)==approved['after_scoped_digests'],
           'Player progress or unrelated content changed')
    return {'preflight':pre,'after':after,'protected':before,'content_digests':{t:digest(v) for t,v in rows.items()}}


def rollback_closed(stage):
    verify_closed()
    assets=asset_sql(stage)
    before=protected(production_sql)
    conditions(production_sql,assets[ROLLBACK])
    production_sql(assets[ROLLBACK])
    post=conditions(production_sql,assets[ROLLBACK])
    verify(post['before_only']==0 and before==protected(production_sql),'Old-zone rollback invariant failed')
    return post


def rollback_preopen(stage):
    """Exact content reversal of this closed attempt, before player progression resumes."""
    verify_closed()
    stage=Path(stage)
    approved=json.loads((stage/'content-rehearsal.json').read_bytes())
    saved=json.loads((stage/'content-before-closed.json').read_bytes())
    assets=asset_sql(stage)
    inverse=(stage/'content-rollback-before-open.sql').read_bytes()
    verify(approved['passed'] and hashlib.sha256(inverse).hexdigest()==approved['preopen_rollback_sha256'],
           'Unrehearsed exact-content rollback')
    verify(saved['assets']==approved['assets'] and saved['protected']==protected(production_sql),
           'Player progress or content release changed after the closed-window checkpoint')
    guards(production_sql)
    if not approved['before_rows']['items']:
        # A post-boot item could exist even if the AA wallet did not change.
        # Locate the actual inventory/cursor, corpse, bank and parcel column spelling.
        ledgers=readonly(production_sql, "SELECT TABLE_NAME,COLUMN_NAME FROM information_schema.COLUMNS "
                    "WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME IN "
                    "('inventory','sharedbank','shared_bank','character_corpse_items','character_parcels',"
                    "'character_parcels_containers','character_pet_armor','object_contents') "
                    "AND COLUMN_NAME IN ('item_id','itemid') ORDER BY TABLE_NAME,COLUMN_NAME;")
        fields=[r.split('\t') for r in ledgers.splitlines()]
        verify(any(t=='inventory' for t,c in fields),'Missing saved inventory item identity')
        result=readonly(production_sql,'\n'.join(f'SELECT EXISTS(SELECT 1 FROM `{t}` WHERE `{c}`=990055);'
                                               for t,c in fields))
        verify(all(v=='0' for v in result.splitlines()),'Saved Dimensional Armory Ring requires after-play recovery')
    _,cols=metadata(production_sql)
    verify(scope_state(content_rows(production_sql,cols),cols,assets)==saved['untouched'],
           'Unrelated content has changed')
    production_sql(inverse.decode())
    rows=content_rows(production_sql,cols)
    verify(saved['protected']==protected(production_sql) and scope_state(rows,cols,assets)==saved['untouched'] and
           scope_state(rows,cols,assets,True)==approved['before_scoped_digests'],
           'Exact rollback did not restore the stopped state')
    return {'restored':True,'protected':saved['protected']}
