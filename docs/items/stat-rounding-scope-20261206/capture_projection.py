"""Read-only target projection and offline SQL packaging. Never applies SQL."""
import argparse,base64,gzip,hashlib,json,subprocess,sys
from pathlib import Path
import correction_sql as migration
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
KEYS=('services','workers','binaries','caches','channel_sha256','release')
def sha(raw):return hashlib.sha256(raw).hexdigest()

def validate_inputs(environment,plan,captured,raw):
 migration.validate_plan(plan)
 s=plan['summary']
 if s['environment']!=environment or s['current_sha256']!=captured['rows_sha256']:raise ValueError('Wrong current capture')
 if sha(raw)!=captured['rows_sha256'] or plan['columns']!=captured['columns']:raise ValueError('Capture byte/schema drift')
 rows=[json.loads(line) for line in gzip.decompress(raw).splitlines()];current={r['id']:r for r in rows}
 if len(current)!=len(rows) or len(rows)!=captured['records']:raise ValueError('Current identity drift')
 for row in plan['items']:
  actual=current[row['id']]
  if actual['full_hash']!=row['before_hash'] or any(actual[f]!=row['before'][f] for f in migration.FIELDS):raise ValueError('Plan before vector/hash drift')
 keys=KEYS if environment=='production' else ('services','binaries','caches')
 expected={k:captured['after'][k] for k in keys}
 if any(expected[k]!=captured['before'][k] for k in keys):raise ValueError('Unstable current capture')
 if s['image']!=expected['services']['game']['image']:raise ValueError('Plan image drift')
 return expected

def production_code(query,expected,probe):
 return f'''import base64,gzip,hashlib,json,subprocess
from pathlib import Path
source=base64.b64decode({base64.b64encode(probe).decode()!r},validate=True)
assert hashlib.sha256(source).hexdigest()=={sha(probe)!r}
p={{'__name__':'projection_probe'}};exec(compile(source,'probe.py','exec'),p)
expected={expected!r}
def snapshot():
 services={{key:p['service'](key) for key in ('game','gateway','db','web','tunnel')}}
 lines=p['out']('docker','exec',p['GAME'],'sha256sum',*('/opt/nightcap/bin/'+n for n in ('zone','world','shared_memory','loginserver','ucs')))
 pointer=(p['ROOT']/'data/public/channel.json').read_bytes()
 package=json.loads(base64.b64decode(json.loads(pointer)['manifest']))
 return dict(services=services,workers=p['workers'](),binaries={{Path(row.split()[1]).name:row.split()[0] for row in lines.splitlines()}},caches={{key:p['sha'](p['ROOT']/'data/server/shared'/key) for key in ('items','spells')}},channel_sha256=hashlib.sha256(pointer).hexdigest(),release=package['release'])
before=snapshot();assert before==expected,'Runtime no longer matches capture'
query=gzip.decompress(base64.b64decode({base64.b64encode(gzip.compress(query.encode(),mtime=0)).decode()!r},validate=True))
assert hashlib.sha256(query).hexdigest()=={sha(query.encode())!r}
r=subprocess.run(['docker','compose','exec','-T','db','timeout','--signal=TERM','--kill-after=15s','900s','mariadb','--defaults-extra-file=/run/secrets/db_backup_config','--quick','--batch','--raw','-N','peq'],cwd=p['ROOT'],input=query,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=930)
if r.returncode:raise RuntimeError('Read-only projection failed; details suppressed')
after=snapshot();assert after==before,'Runtime changed during projection'
raw=gzip.compress(r.stdout,mtime=0)
print(json.dumps(dict(before=before,after=after,output_gzip=base64.b64encode(raw).decode(),output_sha256=hashlib.sha256(raw).hexdigest())))
'''

def execute(environment,query,expected):
 if environment=='production':
  sys.path.insert(0,str(ROOT/'docs/releases/thj-aa-completion/ops'))
  from transport import SSH
  probe=(ROOT/'docs/releases/berserker-twin-grip/ops/probe.py').read_bytes()
  result=subprocess.run([*SSH,'sudo -n python3 -B -'],input=production_code(query,expected,probe).encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=1200)
  if result.returncode:raise RuntimeError('Read-only remote projection failed; details suppressed')
  value=json.loads(result.stdout);raw=base64.b64decode(value.pop('output_gzip'),validate=True)
  if sha(raw)!=value.pop('output_sha256'):raise ValueError('Transport digest mismatch')
  return gzip.decompress(raw).decode(),value
 import capture_local as local
 baseline={'image':expected['services']['game']['image'],'binaries':expected['binaries'],'cache':{'items_sha256':expected['caches']['items']}}
 before=local.snapshot(baseline)
 if before!=expected:raise ValueError('Runtime no longer matches capture')
 raw=local.run(['docker','compose','exec','-T','mariadb','timeout','--signal=TERM','--kill-after=15s','900s','mariadb','--defaults-extra-file=/run/local-secrets/client.cnf','--quick','--batch','--raw','-N','peq'],query.encode(),timeout=930)
 after=local.snapshot(baseline)
 if after!=before:raise ValueError('Runtime changed during projection')
 return raw.decode(),dict(before=before,after=after)

def capture(environment,plan_path,current,output):
 if output.exists():raise ValueError('Fresh output directory required')
 inputs=[plan_path,current/'capture.json',current/'items.jsonl.gz',Path(__file__),Path(migration.__file__)]
 inputs+=([ROOT/'docs/releases/berserker-twin-grip/ops/probe.py',ROOT/'docs/releases/thj-aa-completion/ops/transport.py'] if environment=='production' else [HERE/'capture_local.py'])
 initial={str(p):sha(p.read_bytes()) for p in inputs}
 plan=migration.read_plan(plan_path);captured=json.loads((current/'capture.json').read_bytes())
 expected=validate_inputs(environment,plan,captured,(current/'items.jsonl.gz').read_bytes())
 query=migration.projection_sql(plan);text,runtime=execute(environment,query,expected)
 if runtime['before']!=expected or runtime['after']!=expected:raise ValueError('Projection runtime drift')
 proof=migration.bind_projection(plan,text,projection_sha256=sha(query.encode()))
 forward=migration.generate(plan,proof);inverse=migration.generate(plan,proof,reverse=True)
 if initial!={str(p):sha(p.read_bytes()) for p in inputs}:raise ValueError('Inputs changed during projection')
 files={'projection.sql.gz':gzip.compress(query.encode(),mtime=0),'projection.tsv.gz':gzip.compress(text.encode(),mtime=0),'projection-proof.json':(json.dumps(proof,indent=2)+'\n').encode(),'forward.sql.gz':gzip.compress(forward.encode(),mtime=0),'inverse.sql.gz':gzip.compress(inverse.encode(),mtime=0)}
 receipt=dict(status='READ_ONLY_PROJECTION_PASS',environment=environment,records=len(plan['items']),inputs=initial,runtime=runtime,files={n:sha(raw) for n,raw in files.items()},sql_applied=False)
 output.mkdir(parents=True)
 for name,raw in files.items():
  with (output/name).open('xb') as f:f.write(raw)
 with (output/'receipt.json').open('x',encoding='utf8') as f:json.dump(receipt,f,indent=2);f.write('\n')
 print(json.dumps(dict(status=receipt['status'],records=receipt['records'],environment=environment,receipt_sha256=sha((output/'receipt.json').read_bytes()),sql_applied=False)))

if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--environment',choices=('local','production'),required=True)
 parser.add_argument('--plan',type=Path,required=True);parser.add_argument('--current',type=Path,required=True);parser.add_argument('--output',type=Path,required=True)
 args=parser.parse_args();capture(args.environment,args.plan,args.current,args.output)
