"""Repair float text rounding in a fresh, unstarted Single Class seed only."""
import re

TABLES = {
    'grid_entries': ['gridid','zoneid','number'],
    'nightcap_dungeon_spawns': ['zone_id','spawn_id'],
    'nightcap_waypoints': ['zone'],
    'zone': ['id'],
}


def repair(m):
    assert __debug__ and m.DEST=='nightcap-single-db-single-1'
    assert m.sql(m.DEST,'SELECT COUNT(*) FROM account; SELECT COUNT(*) FROM character_data; SELECT epoch FROM nightcap_market_state;')=='0\n0\n0'
    edits, totals = [], {}
    for table, keys in TABLES.items():
        cols=m.sql(m.ORIGINAL,"SELECT column_name FROM information_schema.columns "
            f"WHERE table_schema='peq' AND table_name='{table}' AND data_type IN ('float','double') ORDER BY ordinal_position").splitlines()
        assert cols and all(re.fullmatch('[a-z0-9_]+', c) for c in cols)
        query='SELECT '+','.join(keys+[f'CAST(`{c}` AS DOUBLE)' for c in cols])+' FROM '+table+' ORDER BY '+','.join(keys)
        original=m.sql(m.ORIGINAL,query).splitlines()
        fresh=m.sql(m.DEST,query).splitlines()
        assert len(original)==len(fresh)
        n=len(keys)
        totals[table]=0
        for x,y in zip(original,fresh):
            if x==y:continue
            a,b=x.split('\t'),y.split('\t')
            assert a[:n]==b[:n] and len(a)==len(b)==n+len(cols)
            assert all(re.fullmatch('[a-zA-Z0-9_]+',v) for v in a[:n])
            predicates=[f"`{k}`='{v}'" for k,v in zip(keys,a[:n])]
            assignments=[]
            for col,v,w in zip(cols,a[n:],b[n:]):
                if v==w:continue
                assert all(re.fullmatch(r'[-+0-9.eE]+',z) for z in (v,w))
                assert abs(float(v)-float(w)) <= max(abs(float(v)),1)*0.000006
                assignments.append(f"`{col}`={v}")
                predicates.append(f"CAST(`{col}` AS DOUBLE)=CAST('{w}' AS DOUBLE)")
            edits.append(f"UPDATE `{table}` SET "+','.join(assignments)+' WHERE '+' AND '.join(predicates)+'; SELECT ROW_COUNT();')
            totals[table]+=1
        del original,fresh
    if edits:
        assert len(edits)<1200
        result=m.sql(m.DEST,'START TRANSACTION;\n'+'\n'.join(edits)+'\nCOMMIT;')
        assert result.splitlines()==['1']*len(edits)
    return totals
