"""Exact historical guard projection, retaining the original predicate code."""
import ast,copy,importlib.util,json,os,py_compile,sys,tempfile,types,unittest
from pathlib import Path
from unittest.mock import patch
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'tools'))
from item_stat_rounding import FIELDS,apply
spec=importlib.util.spec_from_file_location('adapter',HERE/'verify_rounded_production_v1.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

def fixtures():
    rows=[];policy={}
    for ident in range(1,233):
        row=dict(id=str(ident),hp='7',astr='127',effect='555',delay='13')
        rows.append(dict(before=dict(row),after=dict(row)))
        policy[ident]=dict.fromkeys(FIELDS,0);policy[ident].update(id=ident,hp=7,astr=127,itemclass=0,slots=1,augtype=0)
    zones=[dict(zone_id=str(i),short_name='cazicthule' if i==1 else 'other',long_name='zone',enabled='0',chance='13') for i in range(1,57)]
    return rows,zones,types.SimpleNamespace(rows=policy)

def original_module(rows,zones):
    # Execute the actual retained owned/literal/predicate implementation, not a mirror.
    tree=ast.parse((ROOT/'docs/releases/augment-audit-20261106/rollout.py').read_text())
    functions=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('literal','predicate','owned')]
    module=types.ModuleType('original');module.rows=rows;module.zones=zones;module.TABLE='nightcap_zone_hunt_zones'
    exec(compile(ast.Module(body=functions,type_ignores=[]),'actual-owned','exec'),module.__dict__)
    return module

class ProjectionTests(unittest.TestCase):
    def test_same_size_same_mtime_cached_bytecode_cannot_replace_authenticated_source(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'rollout.py'
            old=b"marker='STALE'\ndef owned(after=False,database='peq'):pass\n"
            new=old.replace(b'STALE',b'FRESH');path.write_bytes(old);stamp=path.stat()
            py_compile.compile(str(path),doraise=True)
            path.write_bytes(new);os.utime(path,ns=(stamp.st_atime_ns,stamp.st_mtime_ns))
            loader=importlib.machinery.SourceFileLoader('guard',str(path))
            stale={};exec(loader.get_code('guard'),stale);self.assertEqual(stale['marker'],'STALE')
            module=types.ModuleType('guard');rows,zones,policy=fixtures();receipts=[]
            with patch.object(m,'LEGACY',path),patch.dict(m.LEGACY_FILES,{'rollout.py':m.sha(path)}):
                with m.rounded_guard(policy,FIELDS,apply,receipts):
                    loader.exec_module(module);module.rows=rows;module.zones=zones;module.owned(True)
            self.assertEqual(module.marker,'FRESH')

    def test_deployed_receipt_must_bind_real_image_source_and_definition_count(self):
        manifest={'source':'source'};prepared=dict(manifest=m.PIN,image='candidate',items={'changed':2})
        deployed=dict(image='candidate',source='source',definitions=2);policy=types.SimpleNamespace(ids=[1,2])
        m.deployed_binding(manifest,prepared,deployed,policy)
        for key,value in [('image','wrong'),('source','wrong'),('definitions',3)]:
            with self.subTest(key=key),self.assertRaises(AssertionError):m.deployed_binding(manifest,prepared,dict(deployed,**{key:value}),policy)

    def test_loader_hash_checked_before_execution_and_hook_restored(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'rollout.py';path.write_bytes(b'drift')
            loader=importlib.machinery.SourceFileLoader('guard',str(path))
            original=importlib.machinery.SourceFileLoader.exec_module
            with patch.object(m,'LEGACY',path),patch.object(importlib.machinery.SourceFileLoader,'exec_module') as execute:
                with self.assertRaises(AssertionError):
                    with m.rounded_guard(None,FIELDS,apply,[]):loader.exec_module(types.ModuleType('guard'))
                execute.assert_not_called()
                self.assertIs(importlib.machinery.SourceFileLoader.exec_module,execute)
            self.assertIs(importlib.machinery.SourceFileLoader.exec_module,original)

    def test_missing_exact_guard_import_refused(self):
        original=importlib.machinery.SourceFileLoader.exec_module
        with self.assertRaises(AssertionError):
            with m.rounded_guard(None,FIELDS,apply,[]):pass
        self.assertIs(importlib.machinery.SourceFileLoader.exec_module,original)

    def test_only_approved_stats_change_and_original_rows_preserved(self):
        rows,zones,policy=fixtures();before=copy.deepcopy(rows)
        projected,changes=m.project_rows(rows,policy,FIELDS,apply)
        self.assertEqual(rows,before);self.assertEqual(len(changes),232)
        self.assertTrue(all(p['after']==dict(r['after'],hp='10') and p['before']==r['before'] for p,r in zip(projected,rows)))

    def test_missing_duplicate_or_wrong_preimage_refused(self):
        for fault in ['missing','duplicate','stat']:
            rows,_,policy=fixtures()
            if fault=='missing':rows.pop()
            elif fault=='duplicate':rows[-1]=rows[0]
            else:rows[0]['after']['hp']='8'
            with self.subTest(fault=fault),self.assertRaises(AssertionError):m.project_rows(rows,policy,FIELDS,apply)

    def run_original(self,fault=None):
        rows,zones,policy=fixtures();module=original_module(rows,zones)
        expected,_=m.project_rows(rows,policy,FIELDS,apply)
        if fault=='protected':expected[0]['after']['effect']='999'
        if fault=='mixed':expected[0]['after']['hp']='7'
        if fault=='zone':zones=copy.deepcopy(zones);zones[1]['chance']='14'
        valid={'SELECT COUNT(*) FROM items WHERE '+module.predicate(row['after'],'id') for row in expected}
        for zone in zones:
            current={k:v for k,v in zone.items() if k not in ('short_name','long_name')}
            if zone['short_name'] in ('cazicthule','hateplaneb'):current['enabled']='1'
            valid.add('SELECT COUNT(*) FROM '+module.TABLE+' WHERE '+module.predicate(current,'zone_id'))
        def sql(query,database):
            self.assertEqual(database,'peq')
            return '\n'.join('1' if q.strip() in valid else '0' for q in query.rstrip(';').split(';\n'))
        module.sql=sql;receipts=[];m.install_owned(module,policy,FIELDS,apply,receipts)
        if fault:
            with self.assertRaises(AssertionError):module.owned(True)
            self.assertEqual(receipts,[])
        else:
            module.owned(True);self.assertEqual(receipts[0]['items'],232);self.assertEqual(receipts[0]['zones'],56)
        self.assertIs(module.rows,rows)
        for args in [(False,'peq'),(True,'other')]:
            with self.assertRaises(AssertionError):module.owned(*args)

    def test_original288predicates_pass_exact_after(self):self.run_original()
    def test_protected_effect_drift_refused(self):self.run_original('protected')
    def test_mixed_before_after_refused(self):self.run_original('mixed')
    def test_zone_config_drift_refused(self):self.run_original('zone')

    def test_real_captured_rows_project_without_protected_changes(self):
        import gzip
        capture=ROOT/'artifacts/stat-rounding-20261205/historical-augment-guard/item-preimages.json'
        preimages=ROOT/'artifacts/stat-rounding-20261205/release-production-v7/preimages.json.gz'
        if not capture.exists() or not preimages.exists():self.skipTest('Private exact captured fixtures not present')
        rows=json.loads(capture.read_bytes());data=json.loads(gzip.decompress(preimages.read_bytes()))
        policy=types.SimpleNamespace(rows={r['id']:r for r in data['items']})
        projected,changes=m.project_rows(rows,policy,FIELDS,apply)
        for old,new in zip(rows,projected):
            self.assertEqual(old['before'],new['before'])
            for key in old['after']:
                if key not in FIELDS:self.assertEqual(old['after'][key],new['after'][key])
        print('Actual captured projection:',len({r['id'] for r in changes}),'items,',len(changes),'stat fields')

if __name__=='__main__':unittest.main()
