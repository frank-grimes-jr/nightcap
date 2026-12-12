"""Production successor from current appearance, preserving compiled Twin Grip source authority."""
import argparse,base64,difflib,hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4]
BASE='548d79f06e93cdf0a09b47c6b5310013d9e7e4f3'
SOURCE='95d9ff2a1168bea6fccd5dd8f3881f2fffae1890'
UNITS=['aa','attack','client_packet','client_process','effects','exp','task_client_state','zoning']
STAGE=Path('/tmp/nightcap-personal-progression-successor-20261209/production-v1')
CONTAINER='nightcap-qa-build-20261127'
def digest(b):return hashlib.sha256(b).hexdigest()
def sha(p):return digest(Path(p).read_bytes())
def canonical(b):return b.decode('utf-8').replace('\r\n','\n')
def patch(a,b,n):return ''.join(difflib.unified_diff(a.splitlines(True),b.splitlines(True),fromfile='a/zone/'+n+'.cpp',tofile='b/zone/'+n+'.cpp'))
def save(p,r):Path(p).write_text(json.dumps(r,indent=2)+'\n')
def run(cmd,cwd,log):
 with Path(log).open('w') as f:r=subprocess.run(list(map(str,cmd)),cwd=cwd,stdout=f,stderr=subprocess.STDOUT)
 if r.returncode:raise RuntimeError(str(log)+'\n'+Path(log).read_text()[-4000:])
def native(d):
 folder=STAGE;assert not folder.exists(),'Fresh immutable directory required';folder.mkdir()
 root=Path('/tmp/thj-aa-completion-20261205/source');build=root.parent/'build'
 prior=Path('/tmp/nightcap-master-yael-20261206-v2/production/build.json');r=json.loads(prior.read_bytes())
 assert r['zone']=='ceac213ea820eaab2f98a9cbb5e286dc0f2da631e82ed53a48b739b9fb880c8f' and len(r['link_inputs'])==144
 for p,h in r['link_inputs'].items():assert sha(p)==h,p
 for p,h in r['header_inputs'].items():assert sha(p)==h,p
 (folder/'prior-build.json').write_bytes(prior.read_bytes())
 art=Path('/tmp/nightcap-raid-appearance-20261208-v1/production')
 appearance=json.loads((art/'build.json').read_bytes());assert appearance['baseline']==r['zone'] and appearance['zone']=='ef2d73e6fd39c175dfe5f8157631d87e3ebe1a43e9ddc7193fcf5b8b716742e0'
 dungeon='/tmp/nightcap-master-yael-20261206-v2/production/candidate/dungeon_service.o';newdungeon=str(art/'dungeon_service.o')
 del r['link_inputs'][dungeon];r['link_inputs'][newdungeon]=sha(newdungeon);r['link_command']=[newdungeon if x==dungeon else x for x in r['link_command']]
 r['zone']=appearance['zone'];r['unstripped']=sha(art/'zone.full');assert sha(art/'zone')==r['zone']
 r['header_inputs'][str(art/'dungeon_contract.h')]=appearance['header'];assert sha(art/'dungeon_contract.h')==appearance['header']
 (folder/'appearance-build.json').write_bytes((art/'build.json').read_bytes())
 baseline=folder/'baseline';baseline.mkdir();link=r['link_command'].copy();link[link.index('-o')+1]=str(baseline/'zone.unstripped')
 run(link,build,baseline/'link.log');run(['objcopy','--strip-debug',baseline/'zone.unstripped',baseline/'zone'],build,baseline/'strip.log')
 assert sha(baseline/'zone')==r['zone'] and sha(baseline/'zone.unstripped')==r['unstripped']
 print('exact original144 baseline reproduced',flush=True)
 before=folder/'sources/before';after=folder/'sources/after';patchdir=folder/'patches'
 for p in [before,after,patchdir]:p.mkdir(parents=True)
 oldvfs=art/'vfs.json';v=json.loads(oldvfs.read_bytes());mapping={e['name']:e['external-contents'] for e in v['roots']}
 provenance={}
 for unit,version in [('aa','v2'),('client_packet','v3')]:
  receipt=Path('/tmp/twin-grip-native-20261206')/version/'sources.json';pins=json.loads(receipt.read_bytes());physical=receipt.parent/'source/zone'/f'{unit}.cpp'
  assert sha(physical)==pins['zone/'+unit+'.cpp']['compiled']
  mapping[str(root/'zone'/f'{unit}.cpp')]=str(physical)
  provenance[unit]=dict(receipt=str(receipt),receipt_sha256=sha(receipt),compiled_source=str(physical),compiled_source_sha256=sha(physical))
 save(folder/'retained-source-provenance.json',provenance)
 reviewed={};replaced={};original_sources={}
 for n in UNITS:
  physical=Path(mapping.get(str(root/'zone'/f'{n}.cpp'),root/'zone'/f'{n}.cpp'));raw=physical.read_bytes();old=canonical(raw);original_sources[str(physical)]=digest(raw)
  (before/f'{n}.cpp').write_text(old);(after/f'{n}.cpp').write_text(old)
  repo_before=d['units'][n]['before'];repo_after=d['units'][n]['after'];delta=patch(repo_before,repo_after,n)
  includes=[line for line in repo_after.splitlines(True) if ('#include ' in line and ('nightcap_progression.h' in line or 'common/personal_era_policy.h' in line)) and line not in repo_before.splitlines(True)]
  assert includes,n
  without=repo_after
  for line in includes:without=without.replace(line,'',1)
  if n=='aa':
   line='\t\tif (!NightcapProgression::AllowsAA(CastToClient(), rank->id)) { return false; }\n'
   assert line in without and without.replace(line,'',1)==repo_before
   anchor='\t\tif (!required || GetLevel() < required) { return false; }\n';assert old.count(anchor)==1
   updated=old.replace(anchor,anchor+line,1)
  else:
   semantic=patch(repo_before,without,n);temp=folder/(n+'-reviewed-body.patch');temp.write_text(semantic)
   if semantic:run(['patch','--fuzz=0','--forward','-p2','-i',temp],after,folder/(n+'-transplant.log'))
   updated=(after/f'{n}.cpp').read_text()
  updated=''.join(includes)+updated
  (after/f'{n}.cpp').write_text(updated);actual=patch(old,updated,n);(patchdir/f'{n}.patch').write_text(actual)
  oldobject=next(p for p in r['link_inputs'] if Path(p).name in [n+'.o',n+'.cpp.o'])
  replaced[n]=dict(before_object=oldobject,before_sha256=r['link_inputs'][oldobject],source_before=digest(old.encode()),source_before_raw=digest(raw),source_after=digest(updated.encode()),reviewed_repo_source_sha256=digest(repo_after.encode()),reviewed_repo_delta_sha256=digest(delta.encode()),patch_sha256=digest(actual.encode()),patch_file=f'patches/{n}.patch',source_before_file=f'sources/before/{n}.cpp',source_after_file=f'sources/after/{n}.cpp')
  reviewed[n]={k:replaced[n][k] for k in ['source_before','source_after','patch_sha256','reviewed_repo_delta_sha256']}
  reviewed[n]['preservation_notes']='Only reviewed body patch and new includes; LF normalization. '+('Preserve production level-checked AA eligibility and compiled Twin Grip source; add only permission check.' if n=='aa' else 'Retained source differences outside exact no-fuzz hunks preserved.')
  mapping[str(root/'zone'/f'{n}.cpp')]=str(after/f'{n}.cpp')
 new_inputs={};new_files={}
 for name,raw64 in d['new'].items():
  raw=base64.b64decode(raw64);text=canonical(raw);new_inputs[name]=digest(text.encode());short=name.removeprefix('server-mods/code/');dest=folder/'new'/short;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(text);mapping[str(root/short)]=str(dest);new_files[name]=str(dest.relative_to(folder))
 # Physical new unit resolves its sibling header plus preserved zone headers.
 v['roots']=[dict(type='file',name=k,**{'external-contents':x}) for k,x in mapping.items()];vfs=folder/'vfs.json';save(vfs,v)
 save(folder/'transplant-review.json',dict(status='PASS',source_ref=SOURCE,source_base_ref=BASE,units=reviewed))
 candidate=folder/'candidate';candidate.mkdir();flags=r['compile_command'][:];flags=[x for x in flags[:flags.index('-o')] if x!='-g'];flags[flags.index('-ivfsoverlay')+1]=str(vfs);commands={}
 # Compile actual unchanged source with identical successor flags before feature objects.
 beforemap=dict(mapping)
 for n in UNITS:beforemap[str(root/'zone'/f'{n}.cpp')]=str(before/f'{n}.cpp')
 beforevfs=folder/'before-vfs.json';save(beforevfs,dict(v,roots=[dict(type='file',name=k,**{'external-contents':x}) for k,x in beforemap.items()]))
 pre=folder/'preimages';pre.mkdir();beforeflags=flags.copy();beforeflags[beforeflags.index('-ivfsoverlay')+1]=str(beforevfs)
 compare_namespace={'__name__':'compare'};exec(base64.b64decode(d['comparator']),compare_namespace);before_commands={};comparisons={}
 for n in UNITS:
  cmd=beforeflags+['-I'+str(root/'zone'),'-o',str(pre/f'{n}.o'),'-c',str(root/'zone'/f'{n}.cpp')];before_commands[n]=cmd;run(cmd,build,pre/(n+'.log'))
  comparisons[n]=compare_namespace['compare'](replaced[n]['before_object'],pre/f'{n}.o');save(pre/(n+'-comparison.json'),comparisons[n]);print(n+' preimage compiled: '+str(comparisons[n]['exact_count'])+'/'+str(comparisons[n]['old_count'])+' equivalent',flush=True)
 save(pre/'compiles.json',before_commands);save(pre/'summary.json',comparisons)
 prelink=r['link_command'].copy()
 for n,row in replaced.items():prelink=[str(pre/f'{n}.o') if x==row['before_object'] else x for x in prelink]
 prelink[prelink.index('-o')+1]=str(pre/'zone');run(prelink,build,pre/'link.log');save(pre/'link-command.json',prelink)
 
 for n in UNITS+['nightcap_progression']:
  source=folder/'new/zone/nightcap_progression.cpp' if n=='nightcap_progression' else root/'zone'/f'{n}.cpp'
  cmd=flags+['-I'+str(root/'zone'),'-o',str(candidate/f'{n}.o'),'-c',str(source)];commands[n]=cmd;run(cmd,build,candidate/(n+'.log'));print(n+' compiled',flush=True)
  if n in replaced:replaced[n].update(after_object=str(candidate/f'{n}.o'),after_sha256=sha(candidate/f'{n}.o'),transplant_review_file='transplant-review.json',transplant_review_sha256=sha(folder/'transplant-review.json'))
 link=r['link_command'].copy();inputs=dict(r['link_inputs'])
 for n,row in replaced.items():link=[row['after_object'] if x==row['before_object'] else x for x in link];del inputs[row['before_object']];inputs[row['after_object']]=row['after_sha256']
 newobject=str(candidate/'nightcap_progression.o');link.insert(link.index(next(p for p in link if p in inputs)),newobject);inputs[newobject]=sha(newobject);assert len(inputs)==145
 link[link.index('-o')+1]=str(candidate/'zone.unstripped');run(link,build,candidate/'link.log');run(['objcopy','--strip-debug',candidate/'zone.unstripped',candidate/'zone'],build,candidate/'strip.log')
 ns={'__name__':'proof','__file__':str(folder/'strip_successor.py')};exec(base64.b64decode(d['strip']),ns);proof=ns['compare']((candidate/'zone.unstripped').read_bytes(),(candidate/'zone').read_bytes())
 dep=subprocess.check_output(['ldd','-r',str(candidate/'zone')],stderr=subprocess.STDOUT,text=True);assert 'not found' not in dep and 'undefined symbol' not in dep;(candidate/'ldd.log').write_text(dep)
 empty=candidate/'empty';empty.mkdir();p=subprocess.run([str(candidate/'zone')],cwd=empty,capture_output=True,text=True,timeout=45);output=p.stdout+p.stderr;(candidate/'startup.log').write_text(output);assert p.returncode==1 and 'Loading server configuration failed' in output and 'Connecting to MySQL' not in output
 retained_headers=dict(r['header_inputs']);aapolicy=Path('/tmp/berserker-twin-grip-20261205/source/common/nightcap_aa_policy.h');retained_headers[str(aapolicy)]=sha(aapolicy);assert retained_headers[str(aapolicy)]=='0c15363df0ffc60da63e4c14af52d9ff10ae884532332d6e9ae29ff40e5a13ca'
 for pins in [r['link_inputs'],retained_headers,original_sources]:
  for p,h in pins.items():assert sha(p)==h,p
 save(folder/'build.json',dict(status='PASS',target='production',source_ref=SOURCE,source_base_ref=BASE,baseline=r['zone'],zone=sha(candidate/'zone'),unstripped=sha(candidate/'zone.unstripped'),exact_baseline_reproduced=True,baseline_link_inputs=r['link_inputs'],link_inputs=inputs,retained_inputs=136,replaced_units=replaced,added_units=dict(nightcap_progression=dict(source_sha256=new_inputs['server-mods/code/zone/nightcap_progression.cpp'],object=newobject,sha256=sha(newobject),source_file=new_files['server-mods/code/zone/nightcap_progression.cpp'])),new_source_inputs=new_inputs,new_source_files=new_files,header_inputs={k:h for k,h in new_inputs.items() if k.endswith('.h')},retained_header_inputs=retained_headers,compile_commands=commands,link_command=link,strip_proof=proof,dependencies='PASS',missing_config_smoke='PASS before DB',vfs_sha256=sha(vfs),preimage_review_file='preimage-review.json',preimage_review_sha256=None,review_status='Pending independent preimage review; not sealable',original_source_inputs=original_sources))
 print('candidate '+sha(candidate/'zone'),flush=True)
def main():
 d=dict(units={},new={});
 for n in UNITS:
  path='server-mods/code/zone/'+n+'.cpp';after=canonical(subprocess.check_output(['git','show',SOURCE+':'+path],cwd=ROOT))
  before=canonical((ROOT/'../restore-yael-20261206/artifacts/master-yael/native/next-quest-planning/local/zoning.cpp').read_bytes()) if n=='zoning' else canonical(subprocess.check_output(['git','show',BASE+':'+path],cwd=ROOT))
  d['units'][n]=dict(before=before,after=after)
 for name in ['server-mods/code/zone/nightcap_progression.h','server-mods/code/zone/nightcap_progression.cpp','server-mods/code/common/personal_era_policy.h']:
  d['new'][name]=base64.b64encode(subprocess.check_output(['git','show',SOURCE+':'+name],cwd=ROOT)).decode()
 d['comparator']=base64.b64encode((ROOT/'docs/quests/personal-era/native/elf_equivalence.py').read_bytes()).decode()
 d['strip']=base64.b64encode((ROOT/'docs/items/stat-rounding-scope-20261206/native/strip_successor.py').read_bytes()).decode();d['script']=base64.b64encode(Path(__file__).read_bytes()).decode()
 loader="import sys,json,base64;d=json.load(sys.stdin);n={'__name__':'native','__file__':'/tmp/nightcap/source/docs/quests/personal-era/native/local_build.py'};exec(base64.b64decode(d['script']),n);n['native'](d)"
 subprocess.run(['docker','exec','-i',CONTAINER,'python3','-c',loader],input=json.dumps(d).encode(),check=True)
 out=ROOT/'artifacts/personal-progression/native/successor-20261209/production';out.mkdir(parents=True,exist_ok=True);subprocess.run(['docker','cp',CONTAINER+':'+str(STAGE)+'/.',str(out)],check=True)
if __name__=='__main__':main()

