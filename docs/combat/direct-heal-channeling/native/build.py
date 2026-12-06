"""Isolated exact-link reproduction and scoped attack.cpp successor builds."""
import argparse
import base64
import difflib
import hashlib
import json
from pathlib import Path
import subprocess

HERE=Path(__file__).resolve().parent
ROOT=(HERE/'../../../..').resolve()
PRIOR=Path('E:/EQ_Local_Dev/_worktrees/item-stat-rounding-scope-20261206/artifacts/item-stat-rounding-scope-20261206/native')
CONTAINER='nightcap-qa-build-20261127'
STAGE=Path('/tmp/nightcap-direct-heal-channeling-20261206-v2')
TARGETS={
 'local':dict(receipt='local',source='/tmp/nightcap-raid-augments-shipping-20261112-v3/source',build='/tmp/nightcap-raid-augments-shipping-20261112-v3/build',vfs='/tmp/nightcap-item-stat-rounding-scope-20261206-v2/local/after/vfs.json',attack='/tmp/heroic-shield-ac-20261203-local/candidate/source/zone/attack.cpp',zone='f48924f19aca10676f9aeab3a0c38b9045d69260962408e33abe7102118c620c',strip=True),
 'production':dict(receipt='production-successor-v1',source='/tmp/thj-aa-completion-20261205/source',build='/tmp/thj-aa-completion-20261205/build',vfs='/tmp/nightcap-item-stat-rounding-scope-20261206-v3/production/after/vfs.json',attack='/tmp/twin-grip-dual-wield-yt9xfbqr/attack.cpp',zone='b58d6d6dc5442719907cd8e65844374626df8cc91bdf9325b41664b8f8369f30',strip=True),
}

def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,v):Path(p).write_text(json.dumps(v,indent=2)+'\n')
def run(command,cwd,log):
 with Path(log).open('wb') as f:p=subprocess.run(list(map(str,command)),cwd=cwd,stdout=f,stderr=subprocess.STDOUT)
 if p.returncode:raise RuntimeError(str(log)+'\n'+Path(log).read_text(errors='replace')[-4000:])
def pins(inputs):
 for name,pin in inputs.items():assert sha(name)==pin,name
def is_input(token):return token.endswith(('.o','.a')) or '.so' in Path(token).name

def native(payload):
 target=payload['target'];phase=payload['phase'];c=TARGETS[target];r=payload['receipt']
 assert r['status']=='PASS' and r['exact_baseline_reproduced']
 folder=STAGE/target;folder.mkdir(parents=True,exist_ok=True)
 incoming=payload['files'];incoming_pins=payload['pins']
 for name,data in incoming.items():assert hashlib.sha256(base64.b64decode(data)).hexdigest()==incoming_pins[name]
 inputs=r['candidate_link_inputs'];assert len(inputs)==144;pins(inputs);pins(r['source_inputs'])
 old=r['baseline_link_inputs'];removed=set(old)-set(inputs);added=set(inputs)-set(old)
 assert len(removed)==len(added)==1
 command=[next(iter(added)) if x in removed else x for x in r['link_recipe']]
 assert {x for x in command if is_input(x)}==set(inputs)
 baseline=folder/'baseline';source=Path(c['source']);build=Path(c['build'])
 attack_inputs=[p for p in inputs if Path(p).name in ('attack.o','attack.cpp.o')];assert len(attack_inputs)==1
 attack_input=attack_inputs[0]
 assert sha(c['attack'])==r['source_inputs'][c['attack']]
 assert sha(c['vfs'])==r['vfs_sha256']
 if phase=='baseline':
  assert not (folder/'baseline.json').exists(),'Never overwrite an existing baseline receipt'
  baseline.mkdir(exist_ok=True)
  (folder/'retained-build.json').write_bytes(base64.b64decode(incoming['retained-build.json']))
  link=command.copy();link[link.index('-o')+1]=str(baseline/'zone.unstripped')
  run(link,build,baseline/'link.log')
  run(['objcopy','--strip-debug',baseline/'zone.unstripped',baseline/'zone'],build,baseline/'strip.log')
  assert sha(baseline/'zone')==c['zone'],'Exact current baseline link reproduction failed'
  if target=='production':assert sha(baseline/'zone.unstripped')==r['candidate']
  save(folder/'baseline.json',dict(status='PASS',target=target,zone=sha(baseline/'zone'),unstripped=sha(baseline/'zone.unstripped'),receipt_sha256=sha(folder/'retained-build.json'),inputs=inputs,source_inputs=r['source_inputs'],attack_source=sha(c['attack']),attack_object=attack_input,command=link,scope='Exact fresh relink of authenticated current144 inputs; baseline objects reused, not a full-source rebuild'))
  print(target+' baseline reproduced '+c['zone'],flush=True)
 else:
  assert phase=='candidate' and not (folder/'candidate.json').exists()
  recorded=json.loads((folder/'baseline.json').read_bytes());assert recorded['zone']==c['zone'];pins(recorded['inputs'])
  assert sha(folder/'retained-build.json')==incoming_pins['retained-build.json']
  candidate=folder/'candidate';candidate.mkdir(exist_ok=True)
  patch=base64.b64decode(incoming['feature.patch']);(candidate/'feature.patch').write_bytes(patch)
  tree=candidate/'source';(tree/'zone').mkdir(parents=True,exist_ok=True)
  attack=tree/'zone/attack.cpp';attack.write_bytes(Path(c['attack']).read_bytes())
  run(['patch','--fuzz=0','--forward','-p1','-i',candidate/'feature.patch'],tree,candidate/'patch.log')
  overlay=json.loads(Path(c['vfs']).read_bytes());mapping={}
  if target=='local':
   retained_overlay=json.loads(Path('/tmp/heroic-shield-ac-20261203-local/candidate/vfs.json').read_bytes())
   mapping.update({x['name']:x['external-contents'] for x in retained_overlay['roots']})
  else:
   for relative in ['zone/mob.h','common/berserker_twin_grip_aa.h','common/nightcap_aa_policy.h']:
    path='/tmp/berserker-twin-grip-20261205/source/'+relative
    assert sha(path)==r['source_inputs'][path];mapping[str(source/relative)]=path
   path='/tmp/twin-grip-native-20261206/v3/source/zone/client.h'
   assert sha(path)==r['source_inputs'][path];mapping[str(source/'zone/client.h')]=path
  mapping.update({x['name']:x['external-contents'] for x in overlay['roots']})
  mapping[str(source/'zone/attack.cpp')]=str(attack)
  # The existing canonical catalog is included, never regenerated from DB values.
  catalog=Path(mapping.get(str(source/'common/spell_class_catalog.h'),source/'common/spell_class_catalog.h'));assert hashlib.sha256(catalog.read_text().encode()).hexdigest()==incoming_pins['spell_class_catalog.h'],'Canonical class catalog mismatch'
  overlay['roots']=[dict(type='file',name=n,**{'external-contents':p}) for n,p in mapping.items()]
  vfs=candidate/'vfs.json';vfs.write_text(json.dumps(overlay))
  flags=r['compile_flags']
  if target=='production':
   clean=[];i=0
   while i<len(flags):
    if flags[i]=='-Xclang' and i+1<len(flags) and flags[i+1] in ('-include-pch','-include'):i+=4;continue
    if flags[i]=='-Winvalid-pch':i+=1;continue
    clean.append(flags[i]);i+=1
   preamble=candidate/'preamble.h';preamble.write_bytes((build/'zone/CMakeFiles/zone.dir/cmake_pch.hxx').read_bytes())
   flags=clean+['-include',str(preamble)]
  compile_command=flags+['-ivfsoverlay',str(vfs),'-o',str(candidate/'attack.o'),'-c',str(source/'zone/attack.cpp')]
  run(compile_command,build,candidate/'compile.log')
  link=[str(candidate/'attack.o') if x==attack_input else x for x in command];link[link.index('-o')+1]=str(candidate/'zone.unstripped')
  run(link,build,candidate/'link.log');run(['objcopy','--strip-debug',candidate/'zone.unstripped',candidate/'zone'],build,candidate/'strip.log')
  namespace={'__name__':'strip_proof','__file__':str(folder/'strip_successor.py')}
  exec(compile(base64.b64decode(incoming['strip_successor.py']),namespace['__file__'],'exec'),namespace)
  unstripped=(candidate/'zone.unstripped').read_bytes();stripped=(candidate/'zone').read_bytes()
  proof=namespace['compare'](unstripped,stripped)
  dep=subprocess.check_output(['ldd','-r',str(candidate/'zone')],stderr=subprocess.STDOUT,text=True);assert 'not found' not in dep and 'undefined symbol' not in dep
  (candidate/'ldd.log').write_text(dep);empty=candidate/'empty';empty.mkdir(exist_ok=True)
  smoke=subprocess.run([str(candidate/'zone')],cwd=empty,capture_output=True,text=True,timeout=45)
  output=smoke.stdout+smoke.stderr;(candidate/'startup.log').write_text(output)
  assert smoke.returncode==1 and 'Loading server configuration failed' in output and 'Connecting to MySQL' not in output
  pins(inputs);pins(r['source_inputs'])
  after=dict(inputs);del after[attack_input];after[str(candidate/'attack.o')]=sha(candidate/'attack.o')
  save(folder/'candidate.json',dict(status='PASS',target=target,baseline=c['zone'],zone=sha(candidate/'zone'),unstripped=sha(candidate/'zone.unstripped'),retained_inputs=143,link_inputs=after,source_before=sha(c['attack']),source_after=sha(attack),catalog_sha256=sha(catalog),patch_sha256=sha(candidate/'feature.patch'),compile_command=compile_command,link_command=link,vfs_sha256=sha(vfs),strip_proof=proof,dependencies='PASS',missing_config_smoke='PASS before any DB connection',header_inputs={v:sha(v) for n,v in mapping.items() if n.endswith('.h')},scope='Shipping candidate; separate runtime/cast tests and deployment still required'))
  print(target+' candidate '+sha(candidate/'zone'),flush=True)

def main():
 p=argparse.ArgumentParser();p.add_argument('--target',choices=TARGETS,required=True);p.add_argument('--phase',choices=['baseline','candidate'],required=True);a=p.parse_args()
 files={'build.py':Path(__file__),'retained-build.json':PRIOR/TARGETS[a.target]['receipt']/'build.json'}
 raw={n:path.read_bytes() for n,path in files.items()}
 if a.phase=='candidate':
  before=subprocess.check_output(['git','show','8d63e14bd24650ae40e57011af263d163bcf8f17:server-mods/code/zone/attack.cpp'],cwd=ROOT).decode()
  after=(ROOT/'server-mods/code/zone/attack.cpp').read_text()
  patch=''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile='a/zone/attack.cpp',tofile='b/zone/attack.cpp'))
  assert patch,'No candidate delta'
  raw.update({'feature.patch':patch.encode(),'spell_class_catalog.h':(ROOT/'server-mods/code/common/spell_class_catalog.h').read_text().encode(),'strip_successor.py':(ROOT/'docs/items/stat-rounding-scope-20261206/native/strip_successor.py').read_bytes()})
 payload=dict(target=a.target,phase=a.phase,receipt=json.loads(raw['retained-build.json']),files={n:base64.b64encode(data).decode() for n,data in raw.items()},pins={n:hashlib.sha256(data).hexdigest() for n,data in raw.items()})
 loader="import json,base64,sys;d=json.load(sys.stdin);n={'__name__':'builder','__file__':'/tmp/nightcap-direct-heal-channeling-20261206-v2/build.py'};exec(compile(base64.b64decode(d['files']['build.py']),n['__file__'],'exec'),n);n['native'](d)"
 subprocess.run(['docker','exec','-i',CONTAINER,'python3','-B','-c',loader],input=json.dumps(payload).encode(),check=True)
 out=ROOT/'artifacts/direct-heal-channeling/native'/'v2'/a.target;out.mkdir(parents=True,exist_ok=True)
 subprocess.run(['docker','cp',CONTAINER+':'+str(STAGE/a.target)+'/.',str(out)],check=True)
 receipt=json.loads((out/(a.phase+'.json')).read_bytes());save(HERE/(a.target+'-'+a.phase+'.json'),{k:v for k,v in receipt.items() if k not in ('inputs','source_inputs','link_inputs','command','compile_command','link_command')})

if __name__=='__main__':main()
