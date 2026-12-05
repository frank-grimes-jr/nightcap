"""Read-only post-rounding verifier; immutable helpers and package stay untouched."""
import argparse,contextlib,copy,hashlib,importlib.machinery,json,sys
from pathlib import Path
PIN='8fc3ca8c6cdd9959ec25354d7a6e0a04b6f607e9ae14008b554912baead16b29'
STAGE=Path('/mnt/archive/item-stat-rounding-20261205/release-production-v7')
LEGACY=Path('/opt/nightcap/releases/augment-audit-20261106-v1/rollout.py')
LEGACY_FILES={'rollout.py':'74405efab6770a17e0b00eb368a39cfa974036e5186df12258ee52c5a8b4aeb1',
 'manifest.json':'9bcb69acbef62ecaecbe6f4983a26621f68eb3dc8f17ef1566aeda30d662bc95',
 'item-preimages.json':'aab03552de59cb5d3ac884a864b2c539d6ae6eefbc90f35fed408a01aa8318e4',
 'zone-preimages.json':'32735e67b1ab8ed970dc3871ca80614e81b89fd71be8091c340a02b64ec73803'}

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def deployed_binding(manifest,prepared,deployed,policy):
    assert prepared['manifest']==PIN
    assert deployed['image']==prepared['image'] and deployed['source']==manifest['source']
    assert deployed['definitions']==prepared['items']['changed']==len(policy.ids)

def authenticate(stage,expected):
    assert expected==PIN and stage==STAGE and sha(stage/'manifest.json')==PIN
    manifest=json.loads((stage/'manifest.json').read_bytes())
    for name,pin in manifest['files'].items():
        p=stage/name;assert Path(name).name==name and p.is_file() and not p.is_symlink() and sha(p)==pin,name
    for path,pin in manifest['helpers'].items():assert sha(path)==pin,path
    assert manifest['helpers'][str(LEGACY)]==LEGACY_FILES['rollout.py']
    for name,pin in LEGACY_FILES.items():assert sha(LEGACY.parent/name)==pin,name
    return manifest

def project_rows(rows,policy,fields,apply):
    assert len(rows)==232
    ids=[int(row['after']['id']) for row in rows]
    assert len(set(ids))==232 and all(int(row['before']['id'])==ident for row,ident in zip(rows,ids))
    projected=copy.deepcopy(rows);changes=[]
    for pair,ident in zip(projected,ids):
        expected=pair['after']
        if ident not in policy.rows:continue
        before=policy.rows[ident];after=apply(before)
        for field in sorted(fields & expected.keys()):
            assert int(expected[field])==before[field], 'Historical stat is not current exact preimage: '+str(ident)+'/'+field
            if after[field]!=before[field]:
                old=expected[field];expected[field]=str(after[field]) if isinstance(old,str) else after[field]
                changes.append(dict(id=ident,field=field,before=old,after=expected[field]))
    assert changes, 'No historical stat projection needed'
    return projected,changes

def install_owned(module,policy,fields,apply,receipts):
    original=module.owned
    def owned(after=False,database='peq'):
        assert after is True and database=='peq', 'Read-only adapter accepts exact post-state only'
        rows=module.rows;zones=copy.deepcopy(module.zones)
        assert len(zones)==56 and len({int(z['zone_id']) for z in zones})==56
        projected,changes=project_rows(rows,policy,fields,apply)
        try:
            module.rows=projected
            original(after,database)  # Original 232 full-row +56 exact config predicates.
            assert module.zones==zones
            receipts.append(dict(items=232,zones=56,changed_stat_fields=len(changes),changed_items=len({r['id'] for r in changes}),projection_sha256=hashlib.sha256(json.dumps(changes,sort_keys=True).encode()).hexdigest()))
        finally:module.rows=rows
    module.owned=owned

@contextlib.contextmanager
def rounded_guard(policy,fields,apply,receipts):
    original=importlib.machinery.SourceFileLoader.exec_module;seen=[]
    def execute(loader,module):
        target=Path(loader.path)
        if target==LEGACY:
            raw=target.read_bytes()
            assert not target.is_symlink() and hashlib.sha256(raw).hexdigest()==LEGACY_FILES['rollout.py']
            assert not seen, 'Historical guard imported more than once'
            # Execute the exact authenticated bytes, never a same-size/mtime .pyc.
            exec(compile(raw,str(target),'exec'),module.__dict__)
            install_owned(module,policy,fields,apply,receipts);seen.append(module)
        else:original(loader,module)
    importlib.machinery.SourceFileLoader.exec_module=execute
    try:
        yield
        assert len(seen)==1 and len(receipts)==1, 'Expected original historical guard was not verified exactly once'
    finally:importlib.machinery.SourceFileLoader.exec_module=original

def verify(stage=STAGE,expected=PIN):
    if not __debug__:raise RuntimeError('Assertions required')
    manifest=authenticate(stage,expected)  # Before any package/historical source import.
    assert (stage/'deployed.json').is_file() and not (stage/'held.json').exists()
    sys.path.insert(0,str(stage))
    from content import Policy
    from item_stat_rounding import FIELDS,apply
    assert len(FIELDS)==24
    import release_core as core
    from aa_preserving_runtime import Runtime
    from aa_catalog_check import authenticate as aa_authenticate
    import aa_catalog
    assert core.manifest()==manifest
    policy=Policy(stage/'preimages.json.gz');historical=[];contracts=[]
    prepared=json.loads((stage/'prepared.json').read_bytes())
    deployed=json.loads((stage/'deployed.json').read_bytes());deployed_sha=sha(stage/'deployed.json')
    deployed_binding(manifest,prepared,deployed,policy)
    def no_save(*args):raise AssertionError('Read-only verification attempted receipt mutation')
    class ReadOnlyRuntime(Runtime):
        def contract(self,state='before',sql=None):
            assert state=='after' and sql is None
            result=super().contract(state,sql);contracts.append(result);return result
    with rounded_guard(policy,FIELDS,apply,historical):
        runtime=ReadOnlyRuntime(stage,manifest,no_save)
    # Retain original locks and all current policy/content/cache/runtime checks.
    with runtime.locks():
        current=core.verify(runtime,policy,'after',prepared)
        assert current['started']==json.loads((stage/'verified-closed.json').read_bytes())['started']
        runtime.assert_config(prepared['baseline']);runtime.assert_open()
        checked,aa=aa_authenticate(stage,expected);assert checked==manifest
        aa_result=aa_catalog.verify(runtime.sql,aa['tables'])
    assert len(contracts)==1 and contracts[0]['schema']==51 and contracts[0]['content']==671
    assert sha(stage/'deployed.json')==deployed_sha
    return dict(status='PASS',manifest_sha256=expected,adapter_sha256=sha(__file__),deployed_sha256=deployed_sha,prepared_sha256=sha(stage/'prepared.json'),policy_sha256=manifest['files']['item_stat_rounding.py'],preimages_sha256=manifest['files']['preimages.json.gz'],historical_guard=historical[0],historical_sources=LEGACY_FILES,contracts=contracts[0],aa_catalog_preservation=dict(status='PASS',manifest_sha256=expected,tables=aa_result),started=current['started'],workers=len(current['workers']),scope='Read-only exact after-state verification; no lifecycle action',original_failure=dict(path=str(LEGACY),function='owned(True)',message='Exact augment/config preimage or afterimage drift'))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--manifest-sha256',required=True);args=parser.parse_args()
    print(json.dumps(verify(expected=args.manifest_sha256)))
