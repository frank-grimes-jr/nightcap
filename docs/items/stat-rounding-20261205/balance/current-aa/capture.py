"""Capture explicit public content and schema-only ownership for a new fixture."""
import base64,gzip,hashlib,json,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[4]
sys.path.insert(0,str(ROOT/'docs/balance/classic-20261204/release'))
from control import SSH
IMAGE='sha256:b92fdb4f526630047379345918687e846ab8c26d292dafd641ad07486e1bc946'
def main():
    tables=json.loads((ROOT/'docs/balance/classic-20261204/fixture-capture.json').read_bytes())['tables']
    assert len(tables)==len(set(tables)) and {'aa_ability','aa_ranks','aa_rank_effects','aa_rank_prereqs','items','spells_new'}<=set(tables)
    assert not any(t.startswith(('character_','account','inventory','data_bucket')) for t in tables)
    helper=ROOT/'docs/items/stat-rounding-20261205/ops/public_float.py'
    code=r'''import base64,gzip,hashlib,json,os,subprocess,tempfile,types
from pathlib import Path
tables=__PUBLIC_TABLES__
root=Path('/mnt/archive');assert root.is_mount()
out=root/'item-stat-rounding-20261205/current-aa-balance-public-v1';assert not out.exists()
os.umask(0o077);out.mkdir()
module=types.ModuleType('float_copy');exec(compile(base64.b64decode(__HELPER_SOURCE__),'public_float.py','exec'),module.__dict__)
base=['docker','compose','exec','-T','db'];cwd='/opt/nightcap/deploy/production'
def state():
 s=json.loads(subprocess.check_output(['docker','inspect','nightcap-production-game-1']))[0]
 assert s['Image']==__EXPECTED_IMAGE__ and s['State']['Running'] and s['State']['Health']['Status']=='healthy' and s['RestartCount']==0
 return dict(image=s['Image'],started=s['State']['StartedAt'],id=s['Id'])
def run(args,body=None):
 p=subprocess.run(base+args,cwd=cwd,input=body,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=900)
 if p.returncode:raise RuntimeError('Public capture command failed; private diagnostics suppressed')
 return p.stdout
def sql(q):return run(['mariadb','--defaults-extra-file=/run/secrets/db_backup_config','--quick','--batch','--raw','-N','peq'],q.encode()).decode().strip()
before=state()
names=sql("SELECT TABLE_NAME FROM information_schema.TABLES WHERE TABLE_SCHEMA='peq' AND TABLE_TYPE='BASE TABLE' ORDER BY TABLE_NAME;").splitlines()
assert set(tables)<=set(names)
precision=module.capture(sql,('items','npc_types','spells_new','zone','zone_points'),(),out/'precision')
counts={t:int(sql('SELECT COUNT(*) FROM `'+t+'`;')) for t in tables}
dump=['mariadb-dump','--defaults-extra-file=/run/secrets/db_backup_config','--skip-triggers','--skip-add-locks','--skip-disable-keys','--skip-lock-tables','--hex-blob']
schema=run(dump+['--no-data','peq',*names])
data=run(dump+['--single-transaction','--quick','--no-create-info','peq',*tables])
variables=run(dump+['--single-transaction','--no-create-info',"--where=varname IN ('RuleSet','ServerType')",'peq','variables'])
blob=gzip.compress(schema+b'\n'+data+b'\n'+variables,compresslevel=2,mtime=0)
(out/'public.sql.gz').write_bytes(blob)
for meta in precision:assert module.digest(module.values(sql,meta))==meta['sha256']
assert counts=={t:int(sql('SELECT COUNT(*) FROM `'+t+'`;')) for t in tables} and state()==before
proof=dict(status='PASS',baseline=before,tables=tables,table_counts=counts,schema_only_tables=sorted(set(names)-set(tables)-{'variables'}),precision=precision,public_sql_sha256=hashlib.sha256(blob).hexdigest(),variables=['RuleSet','ServerType'],player_rows=False,precision_scope='Direct stat/spell/NPC/zone inputs; other public tables use ordinary dump formatting')
result=dict(proof=proof,dump=base64.b64encode(blob).decode(),precision={p.name:base64.b64encode(p.read_bytes()).decode() for p in (out/'precision').iterdir()})
(out/'capture.json').write_text(json.dumps(proof,indent=2))
print(json.dumps(result))
'''.replace('__PUBLIC_TABLES__',repr(tables)).replace('__HELPER_SOURCE__',repr(base64.b64encode(helper.read_bytes()).decode())).replace('__EXPECTED_IMAGE__',repr(IMAGE))
    p=subprocess.run([*SSH,'sudo -n python3 -'],input=code.encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=900)
    if p.returncode:raise RuntimeError(p.stderr.decode(errors='replace')[-2000:])
    result=json.loads(p.stdout)
    out=ROOT/'artifacts/stat-rounding-20261205/balance/current-aa/public';out.mkdir(parents=True,exist_ok=False)
    blob=base64.b64decode(result['dump']);assert hashlib.sha256(blob).hexdigest()==result['proof']['public_sql_sha256']
    (out/'public.sql.gz').write_bytes(blob);(out/'precision').mkdir()
    for name,value in result['precision'].items():assert Path(name).name==name;(out/'precision'/name).write_bytes(base64.b64decode(value))
    (HERE/'capture.json').write_text(json.dumps(result['proof'],indent=2)+'\n',encoding='utf8')
    print(json.dumps(dict(result='PASS',tables=len(tables),bytes=len(blob),sha256=result['proof']['public_sql_sha256'],player_rows=False)))
if __name__=='__main__':main()
