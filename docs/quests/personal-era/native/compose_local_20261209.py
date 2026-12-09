"""Compose two independently reviewed, disjoint LocalDev object successors.

No game runtime or database operations. Both parent links must reproduce exactly.
"""
import base64
import copy
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[4]
CONTAINER = 'nightcap-qa-build-20261127'
STAGE = '/tmp/nightcap-personal-progression-successor-20261209/local-v2'
SOURCE = '95d9ff2a1168bea6fccd5dd8f3881f2fffae1890'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def native(payload):
    stage = Path(STAGE)
    stage.mkdir(parents=True, exist_ok=False)
    parents = stage/'parents'
    parents.mkdir()
    for name, raw in payload['parents'].items():
        (parents/name).write_bytes(base64.b64decode(raw))
    prior = json.loads((parents/'progression-build-reviewed.json').read_bytes())
    appearance = json.loads((parents/'appearance-build.json').read_bytes())
    yael_path = Path('/tmp/nightcap-master-yael-20261206-v2/local/build.json')
    yael = json.loads(yael_path.read_bytes())
    art = Path('/tmp/nightcap-raid-appearance-20261208-v1/local')
    assert prior['zone'] == '83c4e27c8ca71ece42a96cd589e4c1a5183fb196edd08445c6442fc57cde1797'
    assert appearance['zone'] == '7539b914d16d945f99166313d5f51e9284103214e0fb4a3d853e4fce9f923eab'
    assert appearance['baseline'] == prior['baseline'] == yael['zone']
    assert sha(art/'build.json') == sha(parents/'appearance-build.json')
    for manifest in (prior['link_inputs'], yael['link_inputs'], prior['retained_header_inputs'], prior['original_source_inputs']):
        for path, expected in manifest.items():
            assert sha(path) == expected, path
    dungeon = '/tmp/nightcap-master-yael-20261206-v2/local/candidate/dungeon_service.o'
    replacement = str(art/'dungeon_service.o')
    assert prior['link_inputs'][dungeon] == yael['link_inputs'][dungeon]
    assert sha(art/'dungeon_contract.h') == appearance['header']
    assert sha(art/'zone') == appearance['zone']
    appearance_inputs = dict(yael['link_inputs'])
    del appearance_inputs[dungeon]
    appearance_inputs[replacement] = sha(replacement)
    candidate_inputs = dict(prior['link_inputs'])
    del candidate_inputs[dungeon]
    candidate_inputs[replacement] = sha(replacement)
    assert len(appearance_inputs) == 144 and len(candidate_inputs) == 145
    root = Path('/tmp/nightcap-raid-augments-shipping-20261112-v3/source')
    cwd = root.parent/'build'
    def run(argv, name):
        with (stage/(name+'.log')).open('w') as log:
            subprocess.run(list(map(str,argv)),cwd=cwd,stdout=log,stderr=subprocess.STDOUT,check=True)
    def link(argv, name, expected=None):
        argv = list(argv)
        argv[argv.index('-o')+1] = str(stage/(name+'.full'))
        run(argv,name+'-link')
        run(['objcopy','--strip-debug',stage/(name+'.full'),stage/name],name+'-strip')
        if expected:
            assert sha(stage/name) == expected, name
        return argv
    appearance_link = [replacement if p == dungeon else p for p in yael['link_command']]
    link(appearance_link,'baseline',appearance['zone'])
    link(prior['link_command'],'progression-parent',prior['zone'])
    combined_link = [replacement if p == dungeon else p for p in prior['link_command']]
    command = link(combined_link,'zone')
    assert sha(stage/'zone') not in (prior['zone'],appearance['zone'])
    proof_namespace = {'__name__':'proof','__file__':str(stage/'strip_successor.py')}
    exec(base64.b64decode(payload['strip']),proof_namespace)
    strip = proof_namespace['compare']((stage/'zone.full').read_bytes(),(stage/'zone').read_bytes())
    dependencies = subprocess.check_output(['ldd','-r',stage/'zone'],stderr=subprocess.STDOUT)
    assert b'not found' not in dependencies and b'undefined symbol' not in dependencies
    (stage/'ldd.log').write_bytes(dependencies)
    empty = stage/'empty'
    empty.mkdir()
    smoke = subprocess.run([stage/'zone'],cwd=empty,capture_output=True,timeout=45)
    output = smoke.stdout+smoke.stderr
    assert smoke.returncode == 1 and b'Loading server configuration failed' in output and b'Connecting to MySQL' not in output
    (stage/'startup.log').write_bytes(output)
    old_vfs = Path('/tmp/nightcap-personal-progression-local-20261208-v1/vfs.json')
    assert sha(old_vfs) == prior['vfs_sha256']
    vfs = json.loads(old_vfs.read_bytes())
    entry, = [row for row in vfs['roots'] if row['name'] == str(root/'common/dungeon_contract.h')]
    previous_contract = entry['external-contents']
    entry['external-contents'] = str(art/'dungeon_contract.h')
    (stage/'vfs.json').write_text(json.dumps(vfs,indent=2)+'\n')
    result = copy.deepcopy(prior)
    result.update(target='local',source_ref=SOURCE,baseline=appearance['zone'],zone=sha(stage/'zone'),
                  unstripped=sha(stage/'zone.full'),baseline_link_inputs=appearance_inputs,link_inputs=candidate_inputs,
                  link_command=command,vfs_sha256=sha(stage/'vfs.json'),strip_proof=strip,
                  exact_baseline_reproduced=True,retained_inputs=136,dependencies='PASS',missing_config_smoke='PASS before DB',
                  composition=dict(method='Exact two-parent relink, disjoint object changes',
                      progression_parent=prior['zone'],appearance_parent=appearance['zone'],
                      replaced_object=dungeon,appearance_object=replacement,appearance_object_sha256=sha(replacement),
                      previous_contract=previous_contract,active_contract=str(art/'dungeon_contract.h'),
                      active_contract_sha256=appearance['header'],reviewed_gameplay_source=prior['source_ref']),
                  parent_receipts={str(p.relative_to(stage)):sha(p) for p in parents.iterdir()})
    result['retained_header_inputs'][str(art/'dungeon_contract.h')] = appearance['header']
    result['review_status'] = 'Pending independent exact composition review; historical preimage/transplant reviews retained'
    (stage/'build.json').write_text(json.dumps(result,indent=2)+'\n')
    print('Composed LocalDev candidate '+result['zone'],flush=True)


def main():
    old = ROOT/'artifacts/personal-progression/native/local-v1'
    appearance = ROOT.parent/'raid-appearance-20261208/artifacts/local/build.json'
    payload = {'parents':{'progression-build-reviewed.json':base64.b64encode((old/'build-reviewed.json').read_bytes()).decode(),
                         'appearance-build.json':base64.b64encode(appearance.read_bytes()).decode()},
               'strip':base64.b64encode((ROOT/'docs/items/stat-rounding-scope-20261206/native/strip_successor.py').read_bytes()).decode(),
               'script':base64.b64encode(Path(__file__).read_bytes()).decode()}
    loader = "import json,sys,base64;d=json.load(sys.stdin);n={'__name__':'native','__file__':'/tmp/nightcap/docs/quests/personal-era/native/compose.py'};exec(base64.b64decode(d['script']),n);n['native'](d)"
    subprocess.run(['docker','exec','-i',CONTAINER,'python3','-c',loader],input=json.dumps(payload).encode(),check=True)
    dest = ROOT/'artifacts/personal-progression/native/successor-20261209/local'
    dest.mkdir(parents=True,exist_ok=False)
    subprocess.run(['docker','cp',CONTAINER+':'+STAGE+'/.',str(dest)],check=True)
    for folder in ['sources','patches','new','evidence']:
        shutil.copytree(old/folder,dest/folder)
    for name in ['preimage-review.json','transplant-review.json']:
        shutil.copyfile(old/name,dest/name)


if __name__ == '__main__':
    main()
