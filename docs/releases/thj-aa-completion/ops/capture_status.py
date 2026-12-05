"""Record public game identities and scoped production receipts without exporting player rows."""
import json
import shlex
import subprocess
import transport

PROBE=r"""from pathlib import Path
import datetime,hashlib,json,subprocess,sys
stage=Path(sys.argv[1]);root=Path('/opt/nightcap/deploy/production')
def read(p):return json.loads(p.read_bytes())
def sha(p):
 with p.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def state(service):
 raw=json.loads(subprocess.check_output(['docker','inspect','nightcap-production-'+service+'-1']))[0]
 return dict(image=raw['Image'],running=raw['State']['Running'],health=raw['State'].get('Health',{}).get('Status'),
             started=raw['State']['StartedAt'],restarts=raw['RestartCount'])
client=root/'data/public/channel.json'
import base64
release=json.loads(base64.b64decode(read(client)['manifest']))['release']
rows=subprocess.check_output(['docker','compose','exec','-T','db','mariadb','--defaults-extra-file=/run/secrets/db_backup_config','-BN','peq','-e',
 'START TRANSACTION READ ONLY; SELECT a.id,a.first_rank_id,r.spell,s.teleport_zone FROM aa_ability a JOIN aa_ranks r ON r.id=a.first_rank_id JOIN spells_new s ON s.id=r.spell WHERE a.id=2220; ROLLBACK;'],cwd=root,text=True).strip().split('\t')
active=state('game'); gateway=state('gateway'); image=read(stage/'image.json')
result=dict(captured_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),source='32313f239e7a385b71d6095b8b42b5d07689904a',
            candidate_image=image,active_game=active,access_gateway=gateway,public_client_release=release,
            public_client_sha256=sha(client),recall=dict(family=int(rows[0]),rank=int(rows[1]),spell=int(rows[2]),destination=rows[3]),
            staged_inputs_sha256=sha(stage/'inputs-v2.json'),prepared=(stage/'prepared.json').exists(),
            actor='OVH production',manual_player_qa='pending',wiki_publication='pending')
if result['prepared']:
 p=read(stage/'prepared.json');result['preflight']=dict(input_hash=p['input_hash'],target=p['target'],caches=p['caches'],players_at_preflight=p['players'])
if (stage/'deployed.json').exists():
 dep=read(stage/'deployed.json')
 assert active['image']==dep['image'] and gateway['running'] and result['public_client_sha256']==dep['channel_sha256']
 checks=read(stage/'cache-result.json')
 assert checks['hashes']==dep['caches'] and active['health']=='healthy' and active['restarts']==0
 result.update(dep,gameplay_activated=True,cache_comparison=checks['changes'])
 verification=stage/'verify-v2.log'
 if verification.is_file() and verification.stat().st_size:
  assert json.loads(verification.read_text().strip().splitlines()[-1])==dep
  result['post_open_verification_utc']=datetime.datetime.fromtimestamp(verification.stat().st_mtime,datetime.timezone.utc).isoformat()
else:
 assert active['image']!=image['target']
 result['gameplay_activated']=False
 result['activation_started']=(stage/'started.json').exists()
print(json.dumps(result))
"""

if __name__=='__main__':
    raw=subprocess.check_output([*transport.SSH,shlex.join(['sudo','-n','python3','-c',PROBE,transport.STAGE])],timeout=60)
    result=json.loads(raw)
    (transport.HERE/'production-status.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:result[k] for k in ('captured_utc','public_client_release','recall','prepared')}))
