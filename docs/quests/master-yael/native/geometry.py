"""Read-only copies of current Hole assets; isolated native ground/LOS/nav proof."""
import base64,hashlib,json,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=(HERE/'../../../..').resolve()
CONTAINER='nightcap-qa-build-20261127'
STAGE='/tmp/nightcap-master-yael-geometry-20261206-v1'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def function(s,sig):
 assert s.count(sig)==1;start=s.index(sig);opening=s.index('{',start);depth=0
 for end in range(opening,len(s)):
  depth+=(s[end]=='{')-(s[end]=='}')
  if depth==0:return s[start:end+1]
 raise AssertionError(sig)
def native(d):
 root=Path(STAGE);source=Path('/tmp/thj-aa-completion-20261205/source');lib='/home/eqemu/code/build/vcpkg_installed/x64-linux';root.mkdir(exist_ok=True)
 for n,b in d['files'].items():(root/n).write_bytes(base64.b64decode(b))
 for n,h in d['assets'].items():assert sha(root/n)==h
 subprocess.run(['python3',root/'build_map_probe.py','--source',source,'--output',root/'map'],check=True,capture_output=True)
 s=(source/'zone/pathfinder_nav_mesh.cpp').read_text();selected='\n'.join(function(s,sig) for sig in ['void PathfinderNavmesh::Load(','void PathfinderNavmesh::Clear(','IPathfinder::IPath PathfinderNavmesh::FindRoute('])
 code=(root/'nav_header.txt').read_text()+selected+(root/'nav_main.txt').read_text();(root/'nav.cpp').write_text(code)
 subprocess.run(['g++','-std=c++17','-O2','-I'+lib+'/include','-I'+str(source),root/'nav.cpp','-o',root/'nav-probe','-L'+lib+'/lib','-lDetour','-lz'],check=True,capture_output=True)
 points=[dict(label='historical_yael',x=210,y=733,z=-892.9),dict(label='guardian',x=210.5,y=743.88,z=-876.88),dict(label='brewall_xy',x=260,y=720,z=-893),dict(label='approach_207',x=207,y=696,z=-907),dict(label='approach_179',x=179,y=716.38,z=-905.75)]
 def call(binary,payload):return json.loads(subprocess.check_output([root/binary],input=json.dumps(payload).encode()))
 geometry=call('map/map-probe',dict(map=str(root/'hole.map'),points=points,segments=[]))
 center=geometry['points'][0]['samples'][0];assert center['ground_hit'];ground=center['ground_z']
 destination=dict(label='yael_native_ground',x=210,y=733,z=ground+1)
 routes=[];segments=[]
 for approach in geometry['points'][3:]:
  sample=approach['samples'][0];assert sample['ground_hit'];a=[approach['x'],approach['y'],sample['ground_z']+1]
  result=call('nav-probe',dict(nav=str(root/'hole.nav'),arrival=a,points=[destination]));routes.append(dict(approach=approach['label'],routes=result))
  segments.append(dict(label=approach['label'],**{'from':[a[0],a[1],a[2]+5],'to':[210,733,ground+6]}))
 los=call('map/map-probe',dict(map=str(root/'hole.map'),points=[destination],segments=segments))
 result=dict(map_sha256=sha(root/'hole.map'),nav_sha256=sha(root/'hole.nav'),native_sources={n:sha(source/n) for n in ['zone/map.cpp','zone/raycast_mesh.cpp','zone/pathfinder_nav_mesh.cpp']},geometry=geometry,ground_z=ground,probe_destination=destination,navigation=routes,torso_los=los['segments'],map_probe_sha256=sha(root/'map/map-probe'),nav_probe_sha256=sha(root/'nav-probe'),scope='Current LocalDev asset bytes; native retained map/raycast and nav loader/FindRoute extraction; no DB/game runtime calls; visual placement and encounter balance not established')
 exact=dict(label='final_spawn',x=210,y=733,z=-892.9000244140625);exact_routes=[];exact_segments=[]
 for a in [[207,696,-908.625],[179,716.38,-908.625]]:
  exact_routes.extend(call('nav-probe',dict(nav=str(root/'hole.nav'),arrival=a,points=[exact])))
  exact_segments.append({'from':[a[0],a[1],a[2]+5],'to':[210,733,exact['z']+5]})
 exact_geometry=call('map/map-probe',dict(map=str(root/'hole.map'),points=[exact],segments=exact_segments))
 assert all(r['complete'] for r in exact_routes) and all(not r['blocked'] for r in exact_geometry['segments'])
 (root/'final-spawn-geometry.json').write_text(json.dumps(dict(status='PASS',position=exact,routes=exact_routes,geometry=exact_geometry),indent=2)+'\n')
 (root/'geometry.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'ground_z':ground,'navigation_complete':all(r['complete'] for a in routes for r in a['routes']),'los_clear':all(not x['blocked'] for x in los['segments'])}),flush=True)
def main():
 out=ROOT/'artifacts/master-yael/native/geometry';out.mkdir(parents=True,exist_ok=True)
 assets={}
 for name,directory in [('hole.map','base'),('hole.nav','nav')]:
  source='/srv/nightcap/maps/'+directory+'/'+name
  expected=subprocess.check_output(['docker','exec','akk-stack-eqemu-server-1','sha256sum',source],text=True).split()[0]
  subprocess.run(['docker','cp','akk-stack-eqemu-server-1:'+source,str(out/name)],check=True);assert sha(out/name)==expected;assets[name]=expected
 subprocess.run(['docker','exec',CONTAINER,'mkdir','-p',STAGE],check=True)
 for n in assets:subprocess.run(['docker','cp',str(out/n),CONTAINER+':'+STAGE+'/'+n],check=True)
 files={n:base64.b64encode((HERE/n).read_bytes()).decode() for n in ['geometry.py','build_map_probe.py','nav_header.txt','nav_main.txt']};d=dict(files=files,assets=assets)
 loader="import json,sys,base64;d=json.load(sys.stdin);n={'__name__':'geometry','__file__':'/tmp/geometry.py'};exec(compile(base64.b64decode(d['files']['geometry.py']),n['__file__'],'exec'),n);n['native'](d)"
 subprocess.run(['docker','exec','-i',CONTAINER,'python3','-B','-c',loader],input=json.dumps(d).encode(),check=True)
 subprocess.run(['docker','cp',CONTAINER+':'+STAGE+'/geometry.json',str(out/'geometry.json')],check=True)
 (HERE/'geometry.json').write_bytes((out/'geometry.json').read_bytes())
 subprocess.run(['docker','cp',CONTAINER+':'+STAGE+'/final-spawn-geometry.json',str(HERE/'final-spawn-geometry.json')],check=True)
if __name__=='__main__':main()
