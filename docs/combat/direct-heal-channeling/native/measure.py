"""Fresh current-object diagnostic links; no runtime installation or DB mutations."""
import argparse,base64,hashlib,json,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=(HERE/'../../../..').resolve()
STAGE=Path('/tmp/nightcap-direct-heal-channeling-20261206-v2')
CONTAINER='nightcap-qa-build-20261127'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run(command,cwd,log):
 with Path(log).open('wb') as f:p=subprocess.run(list(map(str,command)),cwd=cwd,stdout=f,stderr=subprocess.STDOUT,timeout=600)
 if p.returncode:raise RuntimeError(str(log)+'\n'+Path(log).read_text(errors='replace')[-6000:])
def validate_results(b,a):
 assert len(a['heals'])==len(b['heals'])==25 and b['heals'].keys()==a['heals'].keys()
 for key,row in a['heals'].items():
  expected=[(symp,mode) for symp in [False,True] for mode in range(5)]
  for rr in [row,b['heals'][key]]:
   assert len(rr['pressure'])==10
   assert [(r['sympathetic'],r['mode']) for r in rr['pressure']]==expected
   assert all(r['attempts']==100 for r in rr['pressure'])
  assert row['strength']==b['heals'][key]['strength'],('strength changed',key)
  for before,after in zip(b['heals'][key]['pressure'],row['pressure']):
   if before['landed'] and after['landed']:
    assert before['healing']*after['landed']==after['healing']*before['landed'],('per-landed healing changed',key,before,after)
   assert after['attempts']==100
   if after['mode']<=2:assert after['landed']==100,(key,after)
   assert after['attacked_count_sum']==0,(key,after)
  for symp in [False,True]:
   rr=[x for x in row['pressure'] if x['sympathetic']==symp];assert rr[3]['landed']==rr[4]['landed'],('movement',key,rr)
 assert a['actual_stun_interrupts'] and b['actual_stun_interrupts']
 assert a['bash_with_stun_resist']['casting_survived']==300 and b['bash_with_stun_resist']['casting_survived']<300
 assert a['delivery_counter']=={'0':0,'1':1,'2':1,'3':1}
 for key in ['rule_off_counter','self_damage_counter','invalid_zero_counter']:assert a[key]==b[key]==1,key
 assert a['skill_counter']=={'7':1,'51':1,'30':0,'8':0},a['skill_counter']

def native(d):
 import shutil
 target=d['target'];folder=STAGE/target;rec=json.loads((folder/'candidate.json').read_bytes());old=json.loads((folder/'baseline.json').read_bytes())
 assert rec['status']=='PASS' and old['status']=='PASS'
 for p,h in rec['link_inputs'].items():assert sha(p)==h
 for p,h in rec['header_inputs'].items():assert sha(p)==h
 assert sha(folder/'candidate/zone')==rec['zone']
 fixture=folder/'fixture';fixture.mkdir(exist_ok=True);original=Path('/tmp/nightcap-balance-current-aa-rounding-20261205')
 for name in ['maps','plugins','quests','lua_modules']:
  dest=fixture/name
  if not dest.exists():dest.symlink_to(original/name)
 shared=fixture/'shared'
 if shared.is_symlink():shared.unlink()
 shared.mkdir(exist_ok=True)
 current=Path('/tmp/nightcap-direct-heal-current-caches-20261206-v1')/target
 for src in (original/'shared').iterdir():
  dest=shared/src.name
  selected=current/src.name if src.name in ['items','spells'] and (current/src.name).is_file() else src
  if dest.is_symlink():dest.unlink()
  if src.name in ['items','spells'] and selected!=src:
   shutil.copyfile(selected,dest);dest.chmod(0o600)
  elif not dest.exists():dest.symlink_to(selected)
 shutil.copyfile(original/'eqemu_config.json',fixture/'eqemu_config.json')
 conf=json.loads((fixture/'eqemu_config.json').read_bytes())['server'];assert conf['database']['host']=='nightcap-current-aa-db-20261205' and conf['database']['username']=='balance_rounding' and conf['database']['db']=='peq' and conf['auto_database_updates']=='false'
 (fixture/'logs').mkdir(exist_ok=True)
 cache_pins={n:sha(fixture/'shared'/n) for n in ['items','spells']}
 spell=fixture/'shared/spells';assert sha(spell)==('81ef565bcd7d4b6cbf15af2935dd122f2943456bfa0e71c632bf73b3d5f05a35' if target=='local' else 'b3f795a4fd8ecd24af6c72a7f510c3c72520e00984a3c5cf66a70b04bb5a14c3')
 diag=folder/'measurement';diag.mkdir(exist_ok=True)
 for n,b in d['files'].items():(diag/n).write_bytes(base64.b64decode(b))
 flags=rec['compile_command'];source=Path(flags[-1]).parent.parent;build=Path(old['command'][old['command'].index('-o')+1]).parent
 # Absolute link inputs permit a dedicated cwd, but compilation retains original CMake cwd.
 build=Path('/tmp/thj-aa-completion-20261205/build') if target=='production' else Path('/tmp/nightcap-raid-augments-shipping-20261112-v3/build')
 flags=flags[:flags.index('-o')];clean=[];i=0
 while i<len(flags):
  if flags[i]=='-Xclang' and i+1<len(flags) and flags[i+1] in ('-include-pch','-include'):i+=4;continue
  if flags[i]=='-Winvalid-pch':i+=1;continue
  clean.append('-g0' if flags[i]=='-g' else flags[i]);i+=1
 preamble=diag/'preamble.h';preamble.write_bytes((build/'zone/CMakeFiles/zone.dir/cmake_pch.hxx').read_bytes())
 clean+=['-include',str(preamble),'-I'+str(source),'-I'+str(source/'zone')]
 namespace={'__name__':'adapter'};exec(compile((diag/'adapter.py').read_bytes(),str(diag/'adapter.py'),'exec'),namespace)
 main=source/'zone/main.cpp';(diag/'main.cpp').write_text(namespace['patched_main'](main.read_text()))
 for unit in ['main','probe']:run(clean+['-o',diag/(unit+'.o'),'-c',diag/(unit+'.cpp')],build,diag/(unit+'-compile.log'))
 mains=[p for p in rec['link_inputs'] if p.endswith('/main.cpp.o') or Path(p).name=='main.o'];assert len(mains)==1
 links={};results={}
 for phase,command in [('baseline',old['command']),('candidate',rec['link_command'])]:
  link=[str(diag/'main.o') if x==mains[0] else x for x in command];link[link.index('-o')+1]=str(diag/('zone-'+phase));link[1:1]=[str(diag/'probe.o'),'-Wl,--wrap=_ZNSt13random_device9_M_getvalEv']
  run(link,build,diag/(phase+'-link.log'));links[phase]=link
  result=diag/(phase+'.json');run([diag/('zone-'+phase),'tests:balance',result],fixture,diag/(phase+'-run.log'));results[phase]=json.loads(result.read_bytes())
 validate_results(results['baseline'],results['candidate'])
 assert cache_pins=={n:sha(fixture/'shared'/n) for n in ['items','spells']},'Fixture cache changed during native run'
 receipt=dict(status='PASS',target=target,baseline=old['zone'],zone=rec['zone'],source_after=rec['source_after'],patch_sha256=rec['patch_sha256'],candidate_receipt_sha256=sha(folder/'candidate.json'),probe_sha256=sha(diag/'probe.cpp'),main_original_sha256=sha(main),main_adapter_sha256=sha(diag/'main.cpp'),spell_cache_sha256=sha(spell),item_cache_sha256=sha(fixture/'shared/items'),no_equipment=True,class_spell_pairs=len(a['heals']),attempts_per_mode=100,raw_results={phase:sha(diag/(phase+'.json')) for phase in results},diagnostic_binaries={phase:sha(diag/('zone-'+phase)) for phase in results},links=links,scope=a['scope'])
 (folder/'measurement.json').write_text(json.dumps(receipt,indent=2)+'\n');print(target+' native measurements PASS',flush=True)
def main():
 p=argparse.ArgumentParser();p.add_argument('--target',choices=['local','production'],required=True);a=p.parse_args()
 files={'measure.py':Path(__file__),'probe.cpp':HERE/'probe.cpp','adapter.py':ROOT/'docs/items/stat-rounding-20261205/balance/current-aa/adapter.py'}
 d=dict(target=a.target,files={n:base64.b64encode(p.read_bytes()).decode() for n,p in files.items()})
 loader="import json,sys,base64;d=json.load(sys.stdin);n={'__name__':'measurement','__file__':'/tmp/measure.py'};exec(compile(base64.b64decode(d['files']['measure.py']),n['__file__'],'exec'),n);n['native'](d)"
 subprocess.run(['docker','exec','-i',CONTAINER,'python3','-B','-c',loader],input=json.dumps(d).encode(),check=True)
 out=ROOT/'artifacts/direct-heal-channeling/native/v2'/a.target;subprocess.run(['docker','cp',CONTAINER+':'+str(STAGE/a.target/'measurement'),str(out)],check=True)
 subprocess.run(['docker','cp',CONTAINER+':'+str(STAGE/a.target/'measurement.json'),str(out/'measurement.json')],check=True)
 r=json.loads((out/'measurement.json').read_bytes());r.pop('links');(HERE/(a.target+'-measurement.json')).write_text(json.dumps(r,indent=2)+'\n')
if __name__=='__main__':main()
