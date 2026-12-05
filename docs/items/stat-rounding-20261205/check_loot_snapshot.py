"""Read-only live wiki/loot observation; writes only a fresh local receipt."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'docs/balance/classic-20261204/release'))
from activate_job import remote
sys.path.insert(0,str(ROOT/'tools'))
import item_stat_rounding as policy
FIELDS=sorted(policy.FIELDS-{'heroic_mr','heroic_fr','heroic_cr','heroic_dr','heroic_pr'})
PUBLIC_MANIFEST=Path('E:/EQ_Local_Dev/artifacts/ascended-seven-20261127/wiki-public-candidate/20261127-ascended-seven-final.tar.json')
PUBLIC_MANIFEST_SHA256='25d30a222e7716f69532e94d8f927e1270f6865ed50b81fbfcb0097b73c7ee38'
PREIMAGES_SHA256='94d0efdaa10865611d27d0031866934de640eb233ff139a104b29593eeb5d347'
POLICY_SHA256='35641da5dfda6937f3afa81a79dd6fef3c04756bd1adc647351d861823850711'
READ_GZIP='''
def read_gzip(path,limit):
 assert path.is_file() and not path.is_symlink() and path.stat().st_size<=8*1024*1024
 with gzip.open(path,'rb') as stream:raw=stream.read(limit+1)
 assert len(raw)<=limit,'Oversized public JSON'
 return json.loads(raw)
'''


def observe(preimages, after=False):
    if after:
        from prepare_public_wiki import receipt_gate
        receipt_gate(HERE/'ops/production-verified.json')
    raw=preimages.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==PREIMAGES_SHA256,'Reviewed preimages changed'
    assert hashlib.sha256(Path(policy.__file__).read_bytes()).hexdigest()==POLICY_SHA256,'Reviewed policy changed'
    assert hashlib.sha256(PUBLIC_MANIFEST.read_bytes()).hexdigest()==PUBLIC_MANIFEST_SHA256,'Reviewed public manifest changed'
    first=remote('import gzip,json,hashlib,subprocess,datetime,re\n'+READ_GZIP+'''
from pathlib import Path
root=Path('/opt/nightcap/deploy/production/data/public')
def digest(p):
 assert p.is_file() and not p.is_symlink() and p.stat().st_size<=16*1024*1024
 return hashlib.sha256(p.read_bytes()).hexdigest()
wiki=root/'wiki/current';assert wiki.is_symlink()
resolved=wiki.resolve();assert resolved.is_relative_to((root/'wiki/releases').resolve())
paths=list(resolved.rglob('*'));assert len(paths)<=3000 and not any(p.is_symlink() for p in paths)
files=[p for p in paths if p.is_file()];assert sum(p.stat().st_size for p in files)<=128*1024*1024
manifest={p.relative_to(resolved).as_posix():digest(p) for p in files}
loot=root/'wiki-data/current';assert loot.is_symlink()
target=loot.resolve();assert target.parent==(root/'wiki-data').resolve() and re.fullmatch('[0-9a-f]{16}',target.name)
index=read_gzip(target/'index.json.gz',32*1024*1024)
assert index['snapshot']==target.name and index['base_url']=='/loot-data/'+target.name+'/'
assert 0<len(index['items'])<=100000
def state(unit):
 return dict(line.split('=',1) for line in subprocess.check_output(['systemctl','show',unit,'--property=ActiveState,SubState,UnitFileState,Result,ExecMainStatus,LastTriggerUSec,NextElapseUSecRealtime'],text=True,timeout=20).splitlines() if '=' in line)
print(json.dumps(dict(observed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),wiki_selector=str(wiki.readlink()),wiki_manifest=manifest,snapshot=index['snapshot'],captured_at=index['captured_at'],ids=[i['id'] for i in index['items']],timer=state('nightcap-wiki-loot.timer'),service=state('nightcap-wiki-loot.service'))))
''')
    data=json.loads(gzip.decompress(raw))
    public_ids=set(first['ids'])
    assert len(public_ids)==len(first['ids']) and 0<len(public_ids)<=100000
    assert all(type(i) is int and 1<=i<=1048575 for i in public_ids)
    rows={row['id']:row for row in data['items'] if row['id'] in public_ids}
    assert rows,'No changed item overlap in public snapshot'
    rounded={i:policy.apply(row) for i,row in rows.items()}
    changed={i:{f for f in FIELDS if rounded[i][f]!=row[f]} for i,row in rows.items()}
    remaining=set(FIELDS);selected=[]
    while remaining and len(selected)<19:
        ident=max(rows,key=lambda i:len(changed[i]&remaining))
        covered=changed[ident]&remaining
        if not covered:break
        selected.append(ident);remaining-=covered
    for ident in (1001,201001,401001,601001,601074):
        if ident in rows and ident not in selected:selected.append(ident)
    revision=first['snapshot'];assert len(revision)==16 and all(c in '0123456789abcdef' for c in revision)
    second=remote('import gzip,json\n'+READ_GZIP+f'''
from pathlib import Path
root=Path('/opt/nightcap/deploy/production/data/public/wiki-data');p=root/{revision!r}
assert p.is_dir() and not p.is_symlink()
items={{}}
for ident in {selected!r}:
 d=read_gzip(p/('item-'+str(ident)+'.json.gz'),1024*1024)
 assert d['id']==ident
 items[str(ident)]={{f:d[f] for f in {FIELDS!r}}}
print(json.dumps(dict(items=items,current_selector=str((root/'current').readlink()))))
''')
    expected={str(i):{f:policy.apply(rows[i])[f] for f in FIELDS} for i in selected}
    before={str(i):{f:rows[i][f] for f in FIELDS} for i in selected}
    actual=second['items']
    assert set(actual)==set(expected)
    assert all(set(row)==set(FIELDS) and all(type(v) is int for v in row.values()) for row in actual.values())
    baseline=json.loads(PUBLIC_MANIFEST.read_bytes())
    manifest=first.pop('wiki_manifest');ids=first.pop('ids')
    return dict(**first,phase='after-verified-deployment' if after else 'baseline',
        static_wiki_files=len(manifest),static_wiki_matches_reviewed_base=manifest==baseline,
        static_wiki_manifest_sha256=hashlib.sha256((json.dumps(manifest,sort_keys=True,separators=(',',':'))).encode()).hexdigest(),
        public_items=len(ids),preimages_sha256=hashlib.sha256(preimages.read_bytes()).hexdigest(),
        selected_ids=selected,fields=FIELDS,changed_fields_covered=sorted(set(FIELDS)-remaining),
        unsupported_heroic_resists=['heroic_mr','heroic_fr','heroic_cr','heroic_dr','heroic_pr'],
        current_selector_after=second['current_selector'],observed=actual,expected_after=expected,
        snapshot_still_current=second['current_selector']==revision,
        matches_before=actual==before,matches_after=actual==expected)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--after',action='store_true');parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();assert not args.output.exists()
    result=observe(ROOT/'artifacts/stat-rounding-20261205/production-preimages-v3.json.gz',args.after)
    with args.output.open('x',encoding='utf8') as stream:json.dump(result,stream,indent=2);stream.write('\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('observed','expected_after','fields')}))
