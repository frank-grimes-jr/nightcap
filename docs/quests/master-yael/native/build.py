"""Exact current-zone relink plus one-consumer public-only Master Yael gate build."""
import argparse,base64,difflib,hashlib,json,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=(HERE/'../../../..').resolve()
CONTAINER='nightcap-qa-build-20261127'
STAGE=Path('/tmp/nightcap-master-yael-20261206-v2')
PRIOR=Path('E:/EQ_Local_Dev/_worktrees/direct-heal-channeling-20261206/artifacts/direct-heal-channeling/native/v2')
EXPECTED={'local':'1e89d3bf91b2c2c686eca503a82d401cca69c9573d7678241a771c2822ff0f83','production':'0d41b6bff045f006bc3935989254912fdd2754367c8c12a165ebc4b71f3773c7'}
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,v):Path(p).write_text(json.dumps(v,indent=2)+'\n')
def pins(d):
 for p,h in d.items():assert sha(p)==h,p
def run(cmd,cwd,log):
 with Path(log).open('wb') as f:p=subprocess.run(list(map(str,cmd)),cwd=cwd,stdout=f,stderr=subprocess.STDOUT)
 if p.returncode:raise RuntimeError(str(log)+'\n'+Path(log).read_text(errors='replace')[-5000:])
def native(d):
 target=d['target'];folder=STAGE/target;assert not (folder/'build.json').exists(),'Never overwrite completed evidence'
 folder.mkdir(parents=True,exist_ok=True)
 raw={n:base64.b64decode(v) for n,v in d['files'].items()}
 for n,b in raw.items():assert hashlib.sha256(b).hexdigest()==d['pins'][n]
 r=json.loads(raw['current-build.json']);retained=json.loads(raw['retained-build.json'])
 assert r['status']=='PASS' and r['zone']==EXPECTED[target] and len(r['link_inputs'])==144
 pins(r['link_inputs']);pins(r['header_inputs']);pins(retained['source_inputs'])
 for n in ['current-build.json','retained-build.json','feature.patch']:(folder/n).write_bytes(raw[n])
 source=Path('/tmp/thj-aa-completion-20261205/source' if target=='production' else '/tmp/nightcap-raid-augments-shipping-20261112-v3/source');build=source.parent/'build'
 link=r['link_command'].copy();before=folder/'baseline';before.mkdir(exist_ok=True);link[link.index('-o')+1]=str(before/'zone.unstripped')
 run(link,build,before/'link.log');run(['objcopy','--strip-debug',before/'zone.unstripped',before/'zone'],build,before/'strip.log');assert sha(before/'zone')==EXPECTED[target] and sha(before/'zone.unstripped')==r['unstripped']
 overlay_path=Path('/tmp/nightcap-direct-heal-channeling-20261206-v2')/target/'candidate/vfs.json';assert sha(overlay_path)==r['vfs_sha256']
 overlay=json.loads(overlay_path.read_bytes());mapping={x['name']:x['external-contents'] for x in overlay['roots']}
 old_header=Path(mapping.get(str(source/'common/dungeon_catalog.h'),source/'common/dungeon_catalog.h'))
 source_inputs=[p for p in retained['source_inputs'] if p.endswith('/zone/dungeon_service.cpp')];assert len(source_inputs)==1
 unit=Path(source_inputs[0]);assert sha(unit)==retained['source_inputs'][str(unit)]
 candidate=folder/'candidate';tree=candidate/'source';(tree/'zone').mkdir(parents=True,exist_ok=True)
 changed=tree/'zone/dungeon_service.cpp';changed.write_text(unit.read_text())
 run(['patch','--fuzz=0','--forward','-p1','-i',folder/'feature.patch'],tree,candidate/'patch.log')
 expected='\t// Restored Master Yael belongs only to the public Hole. Legacy instances\n\t// also inherit version-zero spawns, so this precedes the managed-run gate.\n\tif (zone && zone->GetZoneID()==39 && zone->GetInstanceID()!=0 && npc==39138) { return false; }\n'
 assert changed.read_text().replace(expected,'',1)==unit.read_text(),'Only approved public-only spawn guard may change'
 mapping[str(source/'zone/dungeon_service.cpp')]=str(changed)
 overlay['roots']=[dict(type='file',name=n,**{'external-contents':v}) for n,v in mapping.items()];vfs=candidate/'vfs.json';save(vfs,overlay)
 flags=retained['compile_flags'];clean=[];i=0
 while i<len(flags):
  if flags[i]=='-Xclang' and i+1<len(flags) and flags[i+1] in ('-include-pch','-include'):i+=4;continue
  if flags[i]=='-Winvalid-pch':i+=1;continue
  clean.append(flags[i]);i+=1
 preamble=candidate/'preamble.h';preamble.write_bytes((build/'zone/CMakeFiles/zone.dir/cmake_pch.hxx').read_bytes())
 compile_command=clean+['-include',str(preamble),'-ivfsoverlay',str(vfs),'-o',str(candidate/'dungeon_service.o'),'-c',str(source/'zone/dungeon_service.cpp')]
 run(compile_command,build,candidate/'compile.log')
 replaced=[p for p in r['link_inputs'] if Path(p).name in ['dungeon_service.o','dungeon_service.cpp.o']];assert len(replaced)==1
 link=[str(candidate/'dungeon_service.o') if x==replaced[0] else x for x in r['link_command']];link[link.index('-o')+1]=str(candidate/'zone.unstripped')
 run(link,build,candidate/'link.log');run(['objcopy','--strip-debug',candidate/'zone.unstripped',candidate/'zone'],build,candidate/'strip.log')
 ns={'__name__':'proof','__file__':str(folder/'strip_successor.py')};exec(compile(raw['strip_successor.py'],ns['__file__'],'exec'),ns)
 proof=ns['compare']((candidate/'zone.unstripped').read_bytes(),(candidate/'zone').read_bytes())
 dep=subprocess.check_output(['ldd','-r',str(candidate/'zone')],stderr=subprocess.STDOUT,text=True);assert 'not found' not in dep and 'undefined symbol' not in dep;(candidate/'ldd.log').write_text(dep)
 empty=candidate/'empty';empty.mkdir(exist_ok=True);p=subprocess.run([str(candidate/'zone')],cwd=empty,capture_output=True,text=True,timeout=45);out=p.stdout+p.stderr;(candidate/'startup.log').write_text(out);assert p.returncode==1 and 'Loading server configuration failed' in out and 'Connecting to MySQL' not in out
 pins(r['link_inputs']);pins(r['header_inputs']);pins(retained['source_inputs'])
 after=dict(r['link_inputs']);del after[replaced[0]];after[str(candidate/'dungeon_service.o')]=sha(candidate/'dungeon_service.o')
 save(folder/'build.json',dict(status='PASS',target=target,baseline=EXPECTED[target],exact_baseline_reproduced=True,zone=sha(candidate/'zone'),unstripped=sha(candidate/'zone.unstripped'),retained_inputs=143,baseline_link_inputs=r['link_inputs'],link_inputs=after,current_receipt_sha256=d['pins']['current-build.json'],patch_sha256=d['pins']['feature.patch'],catalog_sha256=sha(old_header),source_before=sha(unit),source_after=sha(changed),header_inputs={v:sha(v) for n,v in mapping.items() if n.endswith('.h')},compile_command=compile_command,link_command=link,vfs_sha256=sha(vfs),strip_proof=proof,dependencies='PASS',missing_config_smoke='PASS before DB',scope='Isolated shipping successor; no runtime installation or database changes; current direct-heal combat and all other inputs preserved'))
 print(target+' PASS '+sha(candidate/'zone'),flush=True)
def main():
 p=argparse.ArgumentParser();p.add_argument('--target',choices=EXPECTED,required=True);a=p.parse_args()
 before=subprocess.check_output(['git','show','0a346f8:server-mods/code/zone/dungeon_service.cpp'],cwd=ROOT).decode();after=(ROOT/'server-mods/code/zone/dungeon_service.cpp').read_text();assert after!=before
 patch=''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile='a/zone/dungeon_service.cpp',tofile='b/zone/dungeon_service.cpp'))
 files={'build.py':Path(__file__),'current-build.json':PRIOR/a.target/'candidate.json','retained-build.json':PRIOR/a.target/'retained-build.json','strip_successor.py':ROOT/'docs/items/stat-rounding-scope-20261206/native/strip_successor.py'}
 raw={n:p.read_bytes() for n,p in files.items()};raw['feature.patch']=patch.encode();d=dict(target=a.target,files={n:base64.b64encode(b).decode() for n,b in raw.items()},pins={n:hashlib.sha256(b).hexdigest() for n,b in raw.items()})
 loader="import json,sys,base64;d=json.load(sys.stdin);n={'__name__':'build','__file__':'/tmp/yael-build.py'};exec(compile(base64.b64decode(d['files']['build.py']),n['__file__'],'exec'),n);n['native'](d)"
 subprocess.run(['docker','exec','-i',CONTAINER,'python3','-B','-c',loader],input=json.dumps(d).encode(),check=True)
 out=ROOT/'artifacts/master-yael/native/v2'/a.target;out.mkdir(parents=True,exist_ok=True);subprocess.run(['docker','cp',CONTAINER+':'+str(STAGE/a.target)+'/.',str(out)],check=True)
 r=json.loads((out/'build.json').read_bytes());save(HERE/(a.target+'-build.json'),{k:v for k,v in r.items() if k not in ['baseline_link_inputs','link_inputs','header_inputs','compile_command','link_command']})
if __name__=='__main__':main()
