"""Offline exact correction plan from immutable originals and a fresh capture."""
import argparse
import collections
import gzip
import hashlib
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'tools'))
import item_stat_rounding as historical
import item_bonus_rounding as policy
from item_bonus_scope import classify, authored_scaled

ORIGINAL_SHA='94d0efdaa10865611d27d0031866934de640eb233ff139a104b29593eeb5d347'
ORIGINALS={'production':ORIGINAL_SHA,
    'local':'d3ac442a6f8fdc751909a09f8260661f6ab5ddb58373bc92a8f96157fe58e03b'}


def plan(original, current):
    bases={ident:row for ident,row in current.items() if 0<ident<200000}
    fields=sorted(historical.FIELDS)
    changed=collections.Counter();scopes=collections.Counter();records=[]
    for saved in original:
        ident=saved['id']
        if ident not in current:raise ValueError(f'Missing current item {ident}')
        row=current[ident]
        if row['full_hash']!=saved['after_hash']:
            raise ValueError(f'Full item drift after December 5: {ident}')
        target=policy.correction(saved,row,bases)
        delta=[f for f in fields if target[f]!=row[f]]
        if not delta:continue
        scope=classify(saved,bases);scopes[scope]+=1;changed.update(delta)
        records.append(dict(id=ident,Name=row['Name'],scope=scope,
            original_hash=saved['before_hash'],before_hash=row['full_hash'],
            before={f:row[f] for f in fields},after={f:target[f] for f in fields}))
    saved_ids={row['id'] for row in original}
    if len(saved_ids)!=len(original):raise ValueError('Duplicate original item identity')
    for ident,row in current.items():
        if ident not in saved_ids:
            candidate=policy.apply(row,bases)
            if any(candidate[f]!=row[f] for f in policy.FIELDS):
                raise ValueError(f'Unreviewed bonus change outside original migration: {ident}')
    target_ids={r['id'] for r in records}
    outside=hashlib.sha256()
    for ident,row in sorted(current.items()):
        if ident not in target_ids:outside.update(f"{ident}\t{row['full_hash']}\n".encode())
    return records,dict(records=len(current),verified_original_afterimages=len(original),
        correction_definitions=len(records),untouched_definitions=len(current)-len(records),
        changed_fields=dict(sorted(changed.items())),changed_scopes=dict(sorted(scopes.items())),
        outside_sha256=outside.hexdigest())


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--original',type=Path,required=True)
    parser.add_argument('--environment',choices=sorted(ORIGINALS),default='production')
    parser.add_argument('--current',type=Path,required=True);parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();assert not args.output.exists()
    original_sha=ORIGINALS[args.environment]
    raw=args.original.read_bytes();assert hashlib.sha256(raw).hexdigest()==original_sha
    original=json.loads(gzip.decompress(raw))
    captured=json.loads((args.current/'capture.json').read_bytes())
    raw_current=(args.current/'items.jsonl.gz').read_bytes()
    assert hashlib.sha256(raw_current).hexdigest()==captured['rows_sha256']
    rows=[json.loads(line) for line in gzip.decompress(raw_current).splitlines()]
    current={r['id']:r for r in rows};assert len(current)==len(rows)==captured['records']
    assert original['columns']==captured['columns'], 'Item schema changed; review required'
    source_paths={name:ROOT/'tools'/name for name in ('item_stat_rounding.py','item_bonus_rounding.py','item_bonus_scope.py',
        'dungeon_catalog.py','chapterhouse_content.py','warhelm_content.py','last_lantern_content.py','zone_hunt.py')}
    source_paths['hunt-approved-catalog.json']=ROOT/'docs/releases/zone-loot-20261009/approved-catalog.json'
    source_hashes={name:hashlib.sha256(path.read_bytes()).hexdigest() for name,path in source_paths.items()}
    authored_hash=hashlib.sha256(json.dumps(sorted(authored_scaled().items()),separators=(',',':')).encode()).hexdigest()
    records,summary=plan(original['items'],current)
    assert source_hashes=={name:hashlib.sha256(path.read_bytes()).hexdigest() for name,path in source_paths.items()}, 'Policy source changed during planning'
    summary.update(status='OFFLINE_PLAN_ONLY',environment=args.environment,original_sha256=original_sha,
        current_sha256=captured['rows_sha256'],image=captured['before']['services']['game']['image'],
        source_hashes=source_hashes,authored_scope_sha256=authored_hash)
    args.output.mkdir(parents=True)
    payload=dict(columns=captured['columns'],items=records,summary=summary)
    compressed=gzip.compress(json.dumps(payload,separators=(',',':')).encode(),mtime=0)
    (args.output/'correction.json.gz').write_bytes(compressed)
    summary['plan_sha256']=hashlib.sha256(compressed).hexdigest()
    (args.output/'summary.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf8')
    print(json.dumps(summary))


if __name__=='__main__':main()
