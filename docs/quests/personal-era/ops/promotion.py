"""Production requires the complete successful local progression receipt chain."""
import hashlib
import json
from pathlib import Path
RECEIPTS=('manifest.json','prepared.json','image-built.json','activation-started.json','stopped.json','backup.json','locked-boot.json','task-sql-started.json','task-sql-verified.json','quest-preimages.json','quest-install-started.json','quest-installed.json','verified-closed.json','opening.json','deployed.json','independent-verified.json','native-candidate.json','tasks-after.json','tasks-forward.sql','tasks-rehearsal.json')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def local_validation(stage):
    assert stage.is_dir() and not stage.is_symlink()
    assert not any((stage/n).exists() for n in ('held.json','recovery-started.json'))
    value={'receipts':{n:(stage/n).read_bytes().decode() for n in RECEIPTS},'independent_sha256':sha(stage/'independent-verified.json')}
    validate_local(value);return value

def validate_local(value):
    raw=value['receipts'];assert set(raw)==set(RECEIPTS)
    read=lambda n:json.loads(raw[n])
    digest=lambda n:hashlib.sha256(raw[n].encode()).hexdigest()
    m,p,d,i=(read(n) for n in ('manifest.json','prepared.json','deployed.json','independent-verified.json'))
    assert m['kind']=='personal-era-successor-v2' and m['environment']=='local'
    assert p['status']==d['status']==i['status']=='PASS'
    assert p['manifest']==d['manifest']==i['manifest']==digest('manifest.json')
    assert p['baseline']==m['baseline'] and p['aa_catalog']==m['aa_catalog']
    assert p['image_built_sha256']==digest('image-built.json')
    assert i['prepared_sha256']==digest('prepared.json') and i['deployed_sha256']==digest('deployed.json')
    assert p['image']==d['image']==i['image']==read('image-built.json')['image']==read('opening.json')['image']
    assert read('image-built.json')['binaries']==dict(m['baseline']['binaries'],**m['binaries'])
    assert read('image-built.json')['quests']==m['quest_files']
    assert read('image-built.json')['quests_after']==m['quests_after']
    assert read('activation-started.json')['manifest']==digest('manifest.json')
    assert read('activation-started.json')['ancestry']['source']==m['source']
    assert read('stopped.json')=={'clean':True}
    assert read('locked-boot.json')['before']==m['baseline']['config_sha256']
    assert read('backup.json')['gzip_integrity'] and d['backup']==read('backup.json')['sha256']
    assert i['started']==read('verified-closed.json')['started']
    assert len(i['workers'])==12 and len({w[0] for w in i['workers']})==12
    assert all(w[2]==m['binaries']['zone'] for w in i['workers'])
    assert m['source']==d['source']==i['source'] and i['native_binding']==m['native_binding']
    assert digest('independent-verified.json')==value['independent_sha256']
    for n in ('native-candidate.json','tasks-after.json','tasks-forward.sql','tasks-rehearsal.json'):assert digest(n)==m['files'][n]
    forward=m['files']['tasks-forward.sql']
    assert d['task_sql_sha256']==i['task_sql_sha256']==read('task-sql-started.json')['forward_sha256']==forward
    assert read('task-sql-verified.json')=={'state':'after','allow_progress':False}
    assert p['task_rehearsal']==read('tasks-rehearsal.json') and p['task_rehearsal']['status']=='PASS'
    assert p['task_rehearsal']['forward_sha256']==forward
    assert read('quest-install-started.json')['payload']==m['quest_files']
    assert read('quest-install-started.json')['preimages_sha256']==digest('quest-preimages.json')
    assert read('quest-installed.json')=={'quests_after':m['quests_after'],'image':p['image']}
    assert i['quests_after']==m['quests_after']
    assert read('native-candidate.json')['zone']==m['binaries']['zone']
    assert read('native-candidate.json')['baseline']==m['baseline']['binaries']['zone']
    assert read('native-candidate.json')['exact_baseline_reproduced'] is True
    return m

def validate_pair(value,production):
    local=validate_local(value)
    assert production['kind']=='personal-era-successor-v2' and production['environment']=='production'
    assert local['progression_binding']==production['progression_binding'],'Untested progression source or operator'
    for name in ('tasks-forward.sql','personal_era.pl','The_Ancient_Chronicler.pl'):
        assert local['files'][name]==production['files'][name],name
    return {'status':'PASS','local_manifest':hashlib.sha256(value['receipts']['manifest.json'].encode()).hexdigest(),'local_independent_sha256':value['independent_sha256']}
