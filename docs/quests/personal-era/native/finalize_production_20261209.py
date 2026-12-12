"""Retain exact original attack flags in a fresh production successor stage."""
import base64
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

ROOT=Path(__file__).resolve().parents[4]
CONTAINER='nightcap-qa-build-20261127'
STAGE=Path('/tmp/nightcap-personal-progression-successor-20261209/production-v2')

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def native(data):
    old=STAGE.parent/'production-v1';r=json.loads((old/'build.json').read_bytes())
    STAGE.mkdir(exist_ok=False)
    for name in ['sources','patches','new']:
        shutil.copytree(old/name,STAGE/name)
    for name in ['vfs.json','before-vfs.json','retained-source-provenance.json','transplant-review.json','appearance-build.json','prior-build.json']:
        shutil.copyfile(old/name,STAGE/name)
    candidate=STAGE/'candidate';candidate.mkdir();pre=STAGE/'preimages';pre.mkdir()
    original=json.loads(Path('/tmp/nightcap-direct-heal-channeling-20261206-v2/production/candidate.json').read_bytes())
    command=original['compile_command'].copy();command[command.index('-ivfsoverlay')+1]=str(old/'vfs.json');command[command.index('-o')+1]=str(candidate/'attack.o')
    cwd=Path('/tmp/thj-aa-completion-20261205/build')
    def run(cmd,log):
        with Path(log).open('w') as f:subprocess.run(list(map(str,cmd)),cwd=cwd,stdout=f,stderr=subprocess.STDOUT,check=True)
    run(command,candidate/'attack.log')
    assert json.loads((old/'preimages/attack-original-flags-comparison.json').read_bytes())['different']=={}
    shutil.copyfile(old/'preimages/attack-original-flags.o',pre/'attack.o')
    for unit in r['replaced_units']:
        if unit!='attack':shutil.copyfile(old/'preimages'/f'{unit}.o',pre/f'{unit}.o')
        name=unit+'-comparison.json'
        src=old/'preimages'/('attack-original-flags-comparison.json' if unit=='attack' else name)
        shutil.copyfile(src,pre/name)
    previous_attack=r['replaced_units']['attack']['after_object']
    old_inputs=dict(r['link_inputs']);del r['link_inputs'][previous_attack]
    r['link_inputs'][str(candidate/'attack.o')]=sha(candidate/'attack.o')
    r['replaced_units']['attack'].update(after_object=str(candidate/'attack.o'),after_sha256=sha(candidate/'attack.o'))
    r['compile_commands']['attack']=command
    link=[str(candidate/'attack.o') if x==previous_attack else x for x in r['link_command']]
    link[link.index('-o')+1]=str(candidate/'zone.unstripped');run(link,candidate/'link.log')
    run(['objcopy','--strip-debug',candidate/'zone.unstripped',candidate/'zone'],candidate/'strip.log')
    prelink=list(link)
    for unit,row in r['replaced_units'].items():prelink=[str(pre/f'{unit}.o') if x==row['after_object'] else x for x in prelink]
    prelink.remove(r['added_units']['nightcap_progression']['object'])
    prelink[prelink.index('-o')+1]=str(pre/'zone');run(prelink,pre/'link.log')
    (pre/'link-command.json').write_text(json.dumps(prelink,indent=2)+'\n')
    proof={'__name__':'proof','__file__':str(STAGE/'strip_successor.py')};exec(base64.b64decode(data['strip']),proof)
    r.update(zone=sha(candidate/'zone'),unstripped=sha(candidate/'zone.unstripped'),link_command=link,
             strip_proof=proof['compare']((candidate/'zone.unstripped').read_bytes(),(candidate/'zone').read_bytes()))
    for path,pin in r['link_inputs'].items():assert sha(path)==pin,path
    for name,binary in [('candidate',candidate/'zone'),('preimage',pre/'zone')]:
        empty=STAGE/(name+'-empty');empty.mkdir();result=subprocess.run([binary],cwd=empty,capture_output=True,timeout=45);text=result.stdout+result.stderr
        assert result.returncode==1 and b'Loading server configuration failed' in text and b'Connecting to MySQL' not in text
        (STAGE/(name+'-startup.log')).write_bytes(text)
    deps=subprocess.check_output(['ldd','-r',candidate/'zone'],stderr=subprocess.STDOUT);assert b'not found' not in deps and b'undefined symbol' not in deps;(candidate/'ldd.log').write_bytes(deps)
    r['attack_flag_provenance']={'reason':'Original -g flags reproduce all239 unchanged attack functions; use same flags for successor. No PCH bypass.',
        'original_receipt':'/tmp/nightcap-direct-heal-channeling-20261206-v2/production/candidate.json',
        'original_receipt_sha256':sha('/tmp/nightcap-direct-heal-channeling-20261206-v2/production/candidate.json'),
        'unchanged_object_sha256':sha(pre/'attack.o'),'initial_build_sha256':sha(old/'build.json')}
    (STAGE/'build.json').write_text(json.dumps(r,indent=2)+'\n')
    print('Final production candidate '+r['zone'],flush=True)

def main():
    d={'script':base64.b64encode(Path(__file__).read_bytes()).decode(),'strip':base64.b64encode((ROOT/'docs/items/stat-rounding-scope-20261206/native/strip_successor.py').read_bytes()).decode()}
    loader="import json,sys,base64;d=json.load(sys.stdin);n={'__name__':'native','__file__':'/tmp/nightcap/docs/quests/personal-era/native/finalize.py'};exec(base64.b64decode(d['script']),n);n['native'](d)"
    subprocess.run(['docker','exec','-i',CONTAINER,'python3','-c',loader],input=json.dumps(d).encode(),check=True)
    out=ROOT/'artifacts/personal-progression/native/successor-20261209/production-final';out.mkdir(parents=True,exist_ok=False)
    subprocess.run(['docker','cp',CONTAINER+':'+str(STAGE)+'/.',str(out)],check=True)

if __name__=='__main__':main()
