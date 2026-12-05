"""Explicit one-shot LocalDev activation after verified test-branch preparation."""
import json,sys,subprocess,os,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];HERE=Path(__file__).resolve().parent;art=ROOT/'artifacts/stat-rounding-20261205';stage=art/'release-local-v3'
assert not (stage/'activation-request.json').exists(),'Existing request: inspect receipts, never replay'
prepared=json.loads((stage/'prepared.json').read_bytes());assert prepared['manifest']==hashlib.sha256((stage/'manifest.json').read_bytes()).hexdigest()
manifest=json.loads((stage/'manifest.json').read_bytes())
assert manifest['kind']=='item-zone-pair'
build=json.loads((stage/'candidate-build.json').read_bytes())
assert build['status']=='PASS'
for name,pin in build['headers'].items():
 assert hashlib.sha256((ROOT/'server-mods/code/common'/name).read_bytes()).hexdigest()==pin
assert json.loads((HERE/'balance/results.json').read_bytes())['native_cases']==420
for name in ('tools/item_stat_rounding.py','tools/rounded_item_migration.py','tools/item_stat_contracts.py','tools/dungeon_refresh_contract.py','tools/last_lantern_content.py','server-mods/code/common/dungeon_contract.h','server-mods/code/common/last_lantern_catalog.h','docs/dungeons/runtime-contract.json'):
 tested=subprocess.check_output(['git','show','origin/test:'+name],cwd=ROOT).decode().replace('\r\n','\n')
 assert tested==(ROOT/name).read_text(encoding='utf8')
 staged_source=subprocess.check_output(['git','show',manifest['source']+':'+name],cwd=ROOT).decode().replace('\r\n','\n')
 assert staged_source==tested,'Staged source differs from tested policy/generator'
 if name.endswith('/item_stat_rounding.py'):
  staged=(stage/'item_stat_rounding.py').read_bytes()
  assert hashlib.sha256(staged).hexdigest()==manifest['files']['item_stat_rounding.py']
  assert staged.decode().replace('\r\n','\n')==tested,'Staged executable policy differs from test'
with (stage/'activation-request.json').open('x',encoding='utf8') as f:
 json.dump(dict(source=json.loads((stage/'manifest.json').read_bytes())['source'],manifest=prepared['manifest']),f);f.flush();os.fsync(f.fileno())
log=art/'local-activation-v3.log'
with log.open('xb') as f:p=subprocess.run([sys.executable,str(stage/'release.py'),'activate'],cwd=ROOT,stdout=f,stderr=subprocess.STDOUT)
if p.returncode:print(log.read_text(errors='replace')[-2800:]);raise SystemExit(p.returncode)
print('LocalDev activation completed; perform separate read-only verification')

