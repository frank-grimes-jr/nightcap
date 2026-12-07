"""Production promotion gates and explicit held-on-failure lifecycle.

Preserves the reviewed local implementation; no CLI or automatic recovery.
"""
import hashlib
import json
from pathlib import Path
import re
import time
from yael_release import sha, TERMINAL, apply_forward, verify

RECEIPTS=('manifest.json','prepared.json','image-built.json','activation-started.json',
 'stopped.json','backup.json','locked-boot.json','spawn-sql-started.json','spawn-sql-verified.json',
 'verified-closed.json','opening.json','deployed.json','independent-verified.json',
 'native-candidate.json','yael-after.json','yael-forward.sql','yael-rehearsal.json')
BINDINGS=('server-mods/code/zone/dungeon_service.cpp','tools/master_yael.py',
 'tools/master_yael_capture.py','tools/content_patch.py','tools/pok_hub_migration.py',
 'tools/tests/test_dungeon_lifecycle.py','docs/quests/master-yael/ops/yael_release.py')


def local_validation(stage):
 assert stage.is_dir() and not stage.is_symlink()
 assert not any((stage/n).exists() for n in ('held.json','recovery-started.json'))
 value={'receipts':{n:(stage/n).read_bytes().decode('utf8') for n in RECEIPTS},
        'independent_sha256':sha(stage/'independent-verified.json')}
 validate_local(value)
 return value


def validate_local(value):
 raw=value['receipts'];assert set(raw)==set(RECEIPTS)
 def digest(n):return hashlib.sha256(raw[n].encode('utf8')).hexdigest()
 def read(n):return json.loads(raw[n])
 m,p,d,i=(read(n) for n in ('manifest.json','prepared.json','deployed.json','independent-verified.json'))
 assert m['kind']=='master-yael-spawn-v1' and m['environment']=='local'
 assert all(x['status']=='PASS' for x in (p,d,i))
 pin=digest('manifest.json')
 assert p['manifest']==d['manifest']==i['manifest']==pin
 assert p['baseline']==m['baseline'] and p['aa_catalog']==m['aa_catalog']
 assert p['image_built_sha256']==digest('image-built.json')
 assert i['prepared_sha256']==digest('prepared.json') and i['deployed_sha256']==digest('deployed.json')
 assert p['image']==d['image']==i['image']==read('image-built.json')['image']==read('opening.json')['image']
 assert read('image-built.json')['binaries']==dict(m['baseline']['binaries'],**m['binaries'])
 assert read('activation-started.json')['manifest']==pin
 assert read('activation-started.json')['ancestry']['source']==m['source']
 assert read('stopped.json')=={'clean':True}
 lock=read('locked-boot.json')
 assert lock['before']==m['baseline']['config_sha256']
 assert re.fullmatch('[0-9a-f]{64}',lock['locked'])
 assert read('backup.json')['gzip_integrity'] and d['backup']==read('backup.json')['sha256']
 assert i['started']==read('verified-closed.json')['started']
 assert len(i['workers'])==12 and len({w[0] for w in i['workers']})==12
 assert all(w[2]==m['binaries']['zone'] for w in i['workers'])
 assert m['source']==d['source']==i['source'] and i['native_binding']==m['native_binding']
 assert digest('independent-verified.json')==value['independent_sha256']
 for n in ('native-candidate.json','yael-after.json','yael-forward.sql','yael-rehearsal.json'):
  assert digest(n)==m['files'][n],n
 forward=m['files']['yael-forward.sql']
 assert d['spawn_sql_sha256']==i['spawn_sql_sha256']==read('spawn-sql-started.json')['forward_sha256']==forward
 assert read('spawn-sql-verified.json')=={'state':'after','counts':{'spawngroup':1,'spawnentry':1,'spawn2':1}}
 assert p['spawn_rehearsal']==read('yael-rehearsal.json') and p['spawn_rehearsal']['status']=='PASS'
 assert p['spawn_rehearsal']['forward_sha256']==forward
 assert read('native-candidate.json')['zone']==m['binaries']['zone']
 assert read('native-candidate.json')['baseline']==m['baseline']['binaries']['zone']
 assert read('native-candidate.json')['exact_baseline_reproduced'] is True
 return m


def validate_pair(value,production,proof):
 local=validate_local(value)
 assert production['kind']=='master-yael-spawn-v1' and production['environment']=='production'
 assert all(local['native_binding'][p]==production['native_binding'][p] for p in BINDINGS), 'Untested gameplay/compiler/lifecycle change'
 assert local['files']['yael-forward.sql']==production['files']['yael-forward.sql'], 'Untested SQL change'
 tested=json.loads(value['receipts']['native-candidate.json'])
 assert tested['status']==proof['status']=='PASS' and tested['target']=='local' and proof['target']=='production'
 assert tested['patch_sha256']==proof['patch_sha256']
 assert proof['zone']==production['binaries']['zone'] and proof['baseline']==production['baseline']['binaries']['zone']
 assert proof['exact_baseline_reproduced'] is True and proof['retained_inputs']==143
 return {'status':'PASS','local_source':local['source'],'local_manifest':hashlib.sha256(value['receipts']['manifest.json'].encode()).hexdigest(),
         'local_independent_sha256':value['independent_sha256'],'production_source':production['source'],
         'gameplay_bindings':{p:production['native_binding'][p] for p in BINDINGS},'forward_sha256':production['files']['yael-forward.sql']}


def activate_production(rt, policy, prepared, authorization, projection, binary, check=verify):
    assert __debug__ and rt.m['environment'] == 'production'
    assert not any((rt.stage/n).exists() for n in TERMINAL), 'Never replay uncertain activation'
    assert authorization['status'] == 'PASS' and authorization['source'] == rt.m['source']
    assert authorization['environment'] == 'production'
    assert 0 <= time.time()-authorization['captured_unix'] <= 900
    assert all(re.fullmatch('[0-9a-f]{40}', authorization[k]) for k in ('source', 'test', 'main'))
    assert prepared['manifest'] == sha(rt.stage/'manifest.json') and prepared['image'] == rt.candidate
    assert prepared['spawn_rehearsal']['status'] == 'PASS'
    assert prepared['spawn_rehearsal']['forward_sha256'] == rt.m['files']['yael-forward.sql']
    assert authorization['local_validation_sha256'] == rt.m['files']['local-validation.json']
    validate_pair(json.loads((rt.stage/'local-validation.json').read_bytes()), rt.m,
                  json.loads((rt.stage/'native-candidate.json').read_bytes()))
    rt.check_locks(); rt.storage(); rt.assert_open_zero()
    current = check(rt, policy, prepared, projection, binary)
    assert current['started'] == prepared['baseline']['started'] and current['workers'] == prepared['baseline']['workers']
    rt.assert_open_zero()
    rt.save('activation-started.json', dict(manifest=prepared['manifest'], image=prepared['image'], ancestry=authorization))
    stopping = opening = False
    try:
        rt.close_admission(); rt.assert_closed(); rt.assert_generation(prepared['baseline'])
        rt.save('admission-drained.json', {'zero_players': True})
        stopping = True
        rt.stop(); rt.save('stopped.json', {'clean': True})
        saved, market = rt.saved(), rt.market()
        rt.aa_check()
        copied = rt.backup()
        assert copied['gzip_integrity'] and sha(copied['path']) == copied['sha256']
        rt.save('backup.json', copied)
        rt.storage()
        assert rt.saved() == saved and rt.market() == market
        lock = rt.lock_boot(prepared['baseline'])
        rt.save('locked-boot.json', lock); rt.ensure_locked_boot(lock)
        rt.stopped_guard(prepared)
        assert policy.verify(rt.sql, 'after') == prepared['items']
        rt.contract('after'); rt.aa_check()
        apply_forward(rt, projection, prepared['spawn_outside'], lock)
        assert rt.saved() == saved and rt.market() == market
        expected = rt.boot_state(saved)
        rt.select(prepared['image']); rt.start()
        current = check(rt, policy, prepared, projection, binary, candidate=True, closed=True)
        assert rt.saved() == expected
        rotation = rt.verify_market(market, current['started'])
        rt.restore_boot(lock)
        rt.save('boot-config-restored.json', {'sha256': prepared['baseline']['config_sha256']})
        rt.assert_closed(); rt.assert_config(prepared['baseline'])
        assert rt.saved() == expected
        rt.save('verified-closed.json', dict(started=current['started'], market=rotation))
        rt.save('opening.json', {'image': prepared['image']})
        opening = True
        rt.open_admission()
        final = check(rt, policy, prepared, projection, binary, candidate=True)
        assert final['started'] == current['started']
        rt.assert_open()
        rt.save('deployed.json', dict(status='PASS', image=prepared['image'], source=rt.m['source'],
            manifest=prepared['manifest'], backup=copied['sha256'], player_qa='open',
            spawn_sql_sha256=rt.m['files']['yael-forward.sql']))
    except BaseException:
        try:
            rt.hold(stopping and not opening)
        finally:
            rt.save('held.json', dict(stop_attempted=stopping, opening_attempted=opening))
        raise
