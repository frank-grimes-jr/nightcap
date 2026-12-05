"""Import only the captured public content into a new isolated database."""
import gzip,hashlib,importlib.util,json,secrets,subprocess,time,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
ART=ROOT/'artifacts/stat-rounding-20261205/balance/current-aa/public'
DB='nightcap-current-aa-db-20261205'
NET='nightcap-current-aa-balance-20261205'
BUILD='nightcap-qa-build-20261127'
R='/tmp/nightcap-balance-current-aa-rounding-20261205'
IMAGE='sha256:7f22313fc130a377a44999965bcb0a08dd5b21e8502824c1b864f792f9bc66ab'
def run(args,data=None):
    p=subprocess.run(args,input=data,capture_output=True,timeout=900)
    if p.returncode:raise RuntimeError('Isolated command failed '+repr(args[:5])+': '+p.stderr.decode(errors='replace')[-1200:])
    return p.stdout
def sql(q):
    return run(['docker','exec','-i',DB,'mariadb','-uroot','-NBr','peq'],q.encode()).decode()
def main():
    resume='--resume-empty' in sys.argv
    existing=subprocess.run(['docker','inspect',DB],capture_output=True)
    assert (existing.returncode==0)==resume,'Fixture existence differs from requested empty-resume mode'
    receipt=json.loads((HERE/'capture.json').read_bytes())
    raw=(ART/'public.sql.gz').read_bytes();assert hashlib.sha256(raw).hexdigest()==receipt['public_sql_sha256']
    if not resume:
        run(['docker','network','create','--internal',NET])
        run(['docker','run','-d','--name',DB,'--network',NET,'--label','nightcap.scope=disposable-public-balance','-e','MARIADB_ALLOW_EMPTY_ROOT_PASSWORD=1','-e','MARIADB_ROOT_HOST=localhost','-e','MARIADB_DATABASE=peq',IMAGE])
    else:
        state=json.loads(existing.stdout)[0]
        assert state['Config']['Labels']['nightcap.scope']=='disposable-public-balance'
        assert state['Image']==IMAGE and not state['HostConfig']['PortBindings']
    for _ in range(90):
        if subprocess.run(['docker','exec',DB,'mariadb','-uroot','peq','-e','SELECT 1'],capture_output=True).returncode==0:break
        time.sleep(1)
    else:raise RuntimeError('Isolated database did not initialize')
    assert sql("SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA='peq';").strip()=='0'
    run(['docker','exec','-i',DB,'mariadb','-uroot','peq'],gzip.decompress(raw))
    spec=importlib.util.spec_from_file_location('public_float',HERE.parents[1]/'ops/public_float.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    for meta in receipt['precision']:
        raw=gzip.decompress((ART/'precision'/meta['file']).read_bytes());assert hashlib.sha256(raw).hexdigest()==meta['sha256']
        module.restore(sql,meta,json.loads(raw))
        assert module.digest(module.values(sql,meta))==meta['sha256']
    for table,count in receipt['table_counts'].items():
        assert int(sql('SELECT COUNT(*) FROM `'+table+'`;'))==count,table
    zero={table:int(sql('SELECT COUNT(*) FROM `'+table+'`;')) for table in receipt['schema_only_tables'] if table!='variables'}
    assert not any(zero.values()),'Schema-only table contains rows'
    password=secrets.token_hex(24)
    sql("CREATE USER 'balance_rounding'@'%' IDENTIFIED BY '"+password+"'; GRANT ALL ON peq.* TO 'balance_rounding'@'%';")
    run(['docker','network','connect',NET,BUILD])
    cfg={'server':{'auto_database_updates':'false','world':{'shortname':'nightcap_balance','longname':'Isolated current AA balance','tcp':{'ip':'127.0.0.1','port':'1'}},'database':{'host':DB,'port':'3306','db':'peq','username':'balance_rounding','password':password},'directories':{'quests':'quests','plugins':'plugins','lua_modules':'lua_modules','logs':'logs','maps':'maps','shared_memory':'shared/','patches':'/home/eqemu/server','opcodes':'/home/eqemu/server'}}}
    setup="""import json,os,sys,shutil
from pathlib import Path
r=Path('/tmp/nightcap-balance-current-aa-rounding-20261205')
for n in ('quests','plugins','lua_modules','logs','maps','shared'): (r/n).mkdir(exist_ok=True)
p=r/'eqemu_config.json';p.write_text(json.dumps(json.load(sys.stdin)));os.chmod(p,0o600)
shutil.copy2('/tmp/thj-aa-completion-20261205/build/bin/shared_memory',r/'shared_memory')
"""
    run(['docker','exec','-i',BUILD,'python3','-c',setup],json.dumps(cfg).encode())
    report=dict(status='PASS',database=DB,image=IMAGE,network=NET,published_ports=[],public_tables=receipt['table_counts'],schema_only_zero=zero,precision=receipt['precision'],capture_sha256=hashlib.sha256((HERE/'capture.json').read_bytes()).hexdigest())
    (HERE/'fixture-result.json').write_text(json.dumps(report,indent=2)+'\n')
    print('PASS isolated current-AA public fixture; all schema-only tables empty',flush=True)
if __name__=='__main__':main()
