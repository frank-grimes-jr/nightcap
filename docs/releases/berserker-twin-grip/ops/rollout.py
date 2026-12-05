"""OVH only. Isolated preparation and a separately invoked, closed-admission activation."""
import datetime
import fcntl
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time

import probe

S = Path(__file__).resolve().parent
ROOT = probe.ROOT
BASE = 'sha256:cecb1364044201d147304b199f4c853057ebd218f3eaf8f5971a8cef751fb12d'
OLD_ZONE = '332483e245b6b9cb2ffab9abc20be022a5f761ba582e9516babf96e4c869cd8c'
ZONE = '54b97db728d6a38b47424d429ecef431286a5c510f2f4c8414240b174510bbe9'
SOURCE = 'de5575c38de9a032fe8c4d0783b19c923452765d'
OLD_CHANNEL = 'd0ee777df25d13b3226b17e385473739d11e5dd401076f1cffae763f2ad756ac'
NEW_CHANNEL = '7e9f341cd9480c5fb56f3bbcf875aa5a039665aca934efc0d30ec1b4b152ac59'
PUBLISHER = '99fb70665410d15e68be8d34fdef4d3f1828aa7bf59e4c5c47434a4106db7a4a'
PUBLIC = ROOT/'data/public/channel.json'
TAG = 'nightcap-game:berserker-twin-grip-20261205'
FILES = ('rollout.py','probe.py','preservation.py','world_start.py','aa-forward.sql','bin/zone','native-proof.json')
RUNTIME = Path('/opt/nightcap/releases/zone-hunt-20261009/runtime_ops.py')
OLD = S.parent/'item-attunement-all-20261204-v1/release.py'
sha = probe.sha


def read(name):
    return json.loads((S/name).read_bytes())


def save(name, data):
    with (S/name).open('x') as f:
        json.dump(data,f,indent=2); f.write('\n'); f.flush(); os.fsync(f.fileno())
    fd = os.open(S, os.O_RDONLY)
    try: os.fsync(fd)
    finally: os.close(fd)
    print(name,flush=True)


def module(name, path):
    spec = importlib.util.spec_from_file_location(name,path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod


def sql(statement, db='peq'):
    assert db == 'peq'
    p = subprocess.run(['docker','compose','exec','-T','db','mariadb',
                        '--defaults-extra-file=/run/secrets/db_backup_config','--batch','--raw','-N','peq'],
                       input=statement,text=True,capture_output=True,cwd=ROOT,timeout=180)
    if p.returncode: raise RuntimeError('PEQ request failed: '+p.stderr[-750:])
    return p.stdout.strip()


def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def pins():
    manifest = read('bundle.json')
    assert set(manifest['files']) == set(FILES) and manifest['source'] == SOURCE
    for name, pin in manifest['files'].items():
        assert (S/name).resolve().is_relative_to(S) and sha(S/name)==pin, name
    assert sha(S/'bin/zone')==ZONE and sha(S/'client/publish.py')==PUBLISHER
    assert sha(S/'native-proof.json')=='ae21ed32b10527e1c61f07238d49f69d037718c66b91a9496751b8a1d72803cf'
    proof=read('native-proof.json')
    assert (proof['main_gameplay_source'],proof['active_image'],proof['reproduced_baseline_zone_sha256'],
            proof['host_binaries']['zone'])==(SOURCE,BASE,OLD_ZONE,ZONE)
    assert sha(probe.ROUNDING/'manifest.json')=='8fc3ca8c6cdd9959ec25354d7a6e0a04b6f607e9ae14008b554912baead16b29'
    assert sha(probe.ROUNDING/'deployed.json')==proof['rounding_deployed_receipt_sha256']
    assert sha(S/'client/channel.json')==NEW_CHANNEL
    assert sha(RUNTIME)=='a3242bee3e8d4a7e60ea81bbd6fd34587201b712247665f3c03673733b95a811'
    assert sha(OLD)=='9b416e960a5eea9638de982c4a8da39ae0f53cf8865a6521d6cc2148a659d763'
    return sha(S/'bundle.json')


def config():
    return sha(ROOT/'private/eqemu_config.json')


def stable():
    # Only hashes of ordered content/configuration leave the process.
    tables = dict(aa_ability=('id<>30205','id'),aa_ranks=('id<>49984','id'),
                  aa_rank_effects=('1','rank_id,slot'),aa_rank_prereqs=('1','rank_id,aa_id'),
                  command_settings=("`command`<>'twingrip'","`command`"),
                  rule_values=('1','ruleset_id,rule_name'))
    return dict(config=config(), scripts=digest(r.runtime()),catalog={
        table:digest(sql(f'SELECT * FROM {table} WHERE {where} ORDER BY {order}'))
        for table,(where,order) in tables.items()})


def command_access(expected):
    return sql("SELECT access,COALESCE(aliases,'') FROM command_settings WHERE command='twingrip'") == expected


def aliases_clear():
    assert sql("SELECT COUNT(*) FROM command_settings WHERE LOWER(aliases) REGEXP "
               "'(^|[^a-z0-9_])twingrip([^a-z0-9_]|$)'")=='0'


def contract():
    stage=probe.ROUNDING
    pins=json.loads((stage/'manifest.json').read_bytes())['files']
    for name in ('runtime-contract-after.json','lantern_contract.py','lantern-after.json','item_stat_rounding.py'):
        assert sha(stage/name)==pins[name]
    checks=json.loads((stage/'runtime-contract-after.json').read_bytes())
    result={}
    for family, entries in checks.items():
        queries=';\n'.join(row['sql'] for row in entries)
        got=sql('SET SESSION group_concat_max_len=1048576; SET SESSION max_session_mem_used=134217728; '
                'START TRANSACTION READ ONLY;\n'+queries+';\nROLLBACK;').splitlines()
        assert len(got)==len(entries)
        bad=[row['label'] for row,value in zip(entries,got) if value!=row['expected']]
        assert not bad,'Contract drift: '+','.join(bad[:12])
        result[family]=len(entries)
    assert result=={'schema':51,'content':671}
    sys.path.insert(0,str(stage))
    try:
        lantern=module('twingrip_lantern',stage/'lantern_contract.py')
        result['lantern']=lantern.check(sql,json.loads((stage/'lantern-after.json').read_bytes()))
    finally:sys.path.remove(str(stage))
    return result


def content(after):
    checks=sql('SELECT COUNT(*) FROM aa_ability WHERE id=30205; SELECT COUNT(*) FROM aa_ranks WHERE id=49984;').splitlines()
    assert checks==(['1','1'] if after else ['0','0'])
    if after:
        assert sql('SELECT '+', '.join(afterconditions())).strip()=='1\t1\t1\t1'
    assert sql('SELECT COUNT(*) FROM aa_rank_effects WHERE rank_id=49984; '
               'SELECT COUNT(*) FROM aa_rank_prereqs WHERE rank_id=49984 OR aa_id=30205;').splitlines()==['0','0']


def afterconditions():
    groups=re.findall(r'^ IF NOT (.+) THEN$',(S/'aa-forward.sql').read_text(),re.M)
    assert len(groups)==4 and all('SELECT COUNT(*)' in x for x in groups)
    return groups


def init():
    global r,keep,old,world
    pins()
    r = module('runtime',RUNTIME)
    keep = module('keep',S/'preservation.py');keep.sql=sql;keep.save=save
    old = module('backup',OLD);old.r=r;old.sql=sql
    old.BACKUP_ROOT=Path('/mnt/archive/twin-grip-stopped-20261205')
    world=module('world_start',S/'world_start.py')


def world_anchor(service, binary):
    assert service['user']=='1000:1000' and probe.service('game')==service
    data=json.loads(subprocess.check_output(['docker','exec','--user','1000:1000','-i',service['container'],'python3','-'],
                                           input=(S/'world_start.py').read_bytes(),timeout=30))
    assert probe.service('game')==service
    return world.anchor(service['started'],data,binary)


def readiness(p, image, channel, *, after=False, command=None):
    snap=probe.capture()
    assert snap['channel_sha256']==channel and snap['services']['game']['image']==image
    assert snap['services']['game']['restarts']==0 and snap['services']['game']['health']=='healthy'
    for key in ('db','web','tunnel'): assert snap['services'][key]==p['services'][key], key
    assert snap['caches']==p['caches'] and snap['binaries']==dict(p['binaries'],zone=ZONE if after else OLD_ZONE)
    runtime=r.running(image,snap['binaries']); r.closed_ports()
    assert not any(runtime['errors'].values()) and stable()==p['stable']
    content(after)
    if command is not None: assert command_access(command), 'Unexpected Twin Grip command setting'
    return snap


def prepare():
    assert not (S/'prepared.json').exists() and not (S/'started.json').exists()
    p=probe.capture()
    assert p['services']['game']['image']==BASE and p['binaries']['zone']==OLD_ZONE
    assert r.out('docker','image','inspect','--format','{{.Id}}',p['services']['game']['configured_image']).strip()==BASE
    proof=read('native-proof.json')
    assert all(p['binaries'][n]==proof['host_binaries'][n] for n in ('world','shared_memory'))
    assert p['channel_sha256']==OLD_CHANNEL and not any(p['twin_grip_counts'].values())
    assert p['separate_archive'] and p['root_free']>=1200*1024**2
    assert p['services']['gateway']['running'] and command_access('')
    aliases_clear()
    p['contract']=contract()
    p['world']=world_anchor(p['services']['game'],p['binaries']['world'])
    p['stable']=stable();readiness(p,BASE,OLD_CHANNEL,command='')
    assert 'deployed.json' in p['rounding_markers']
    assert not sql("SELECT routine_name FROM information_schema.routines WHERE routine_schema='peq' AND routine_name='install_nightcap_twin_grip'")
    # Validate current command table and DDL permissions before touching admission.
    assert sql("SELECT COUNT(*) FROM information_schema.tables WHERE TABLE_SCHEMA='peq' AND ENGINE='InnoDB' "
               "AND TABLE_NAME IN ('aa_ability','aa_ranks','aa_rank_effects','aa_rank_prereqs')")=='4'
    assert sql("SELECT COUNT(*) FROM information_schema.columns WHERE table_schema='peq' "
               "AND table_name='command_settings' AND column_name='aliases' AND is_nullable='NO' "
               "AND column_default IN ('',CHAR(39,39))")=='1'
    assert int(sql("SELECT SUM(data_length) FROM information_schema.tables WHERE table_schema='peq'"))+512*1024**2 < p['archive_free']
    r.call('docker','tag',BASE,TAG+'-base')
    layer='FROM '+TAG+'-base\nCOPY --chmod=0755 zone /opt/nightcap/bin/zone\n'
    subprocess.run(['docker','build','--network','none','--pull=false','-t',TAG,'-f','-',str(S/'bin')],
                   input=layer,text=True,check=True)
    target=r.out('docker','image','inspect','--format','{{.Id}}',TAG).strip()
    def layers(image):
        return json.loads(r.out('docker','image','inspect','--format','{{json .RootFS.Layers}}',image))
    base_layers=layers(BASE);candidate_layers=layers(target)
    assert candidate_layers[:-1]==base_layers and len(candidate_layers)==len(base_layers)+1
    hashes=r.image_hashes(BASE)
    assert hashes['bin/zone']==OLD_ZONE and r.image_hashes(target)=={**hashes,'bin/zone':ZONE}
    log=r.out('docker','run','--rm','--network','none','--entrypoint','ldd',target,'-r','/opt/nightcap/bin/zone')
    assert 'not found' not in log and 'undefined symbol' not in log
    r.call('docker','run','--rm','--network','none','--entrypoint','python3',target,'-c',
           'import sys;sys.path.insert(0,"/opt/nightcap");import start;start.validate_native()')
    end=readiness(p,BASE,OLD_CHANNEL,command='')
    assert end['services']==p['services'] and end['workers']==p['workers']
    save('prepared.json',dict(baseline=p,target=target,bundle=pins(),base_image_files=hashes))


def closed():
    assert not probe.service('gateway')['running']


def stop():
    closed(); assert probe.players()==0
    t=time.monotonic(); r.compose('stop','-t','90','game'); elapsed=time.monotonic()-t
    state=r.state('game')['State']
    assert not state['Running'] and not state['OOMKilled'] and state['ExitCode']==0 and elapsed<70
    return elapsed


def start(image, ref=None):
    ref=ref or image
    assert r.out('docker','image','inspect','--format','{{.Id}}',ref).strip()==image
    closed();r.select(ref);r.compose('up','-d','--no-deps','game')
    deadline=time.monotonic()+600
    identity=None
    while time.monotonic()<deadline:
        closed();s=r.state('game');st=s['State']
        assert s['Image']==image and s['Config']['Image']==ref and s['RestartCount']==0 and st['Running'] and not st['OOMKilled'] and not st['Restarting']
        now=(s['Id'],st['StartedAt'])
        if identity is None: identity=now
        assert identity==now
        if st.get('Health',{}).get('Status')=='healthy' and probe.players()==0:
            return identity
        time.sleep(3)
    raise TimeoutError('Candidate startup timed out without retrying')


def activate():
    m=read('prepared.json');p=m['baseline'];image=m['target']
    assert pins()==m['bundle'] and not (S/'started.json').exists()
    snap=readiness(p,BASE,OLD_CHANNEL,command='')
    assert snap['services']==p['services'] and snap['workers']==p['workers']
    assert snap['players']==0 and not any(snap['twin_grip_counts'].values())
    aliases_clear();assert contract()==p['contract']
    assert snap['root_free']>=1200*1024**2 and snap['separate_archive']
    assert r.image_hashes(image)=={**m['base_image_files'],'bin/zone':ZONE}
    save('started.json',dict(source=SOURCE,image=image,bundle=m['bundle'],players=0))
    try:
        r.compose('stop','gateway');closed()
        # Existing gateway sessions may need time to leave the world service.
        time.sleep(125); assert probe.players()==0 and probe.service('game')==p['services']['game']
        save('stopped.json',dict(seconds=stop()))
        baseline=keep.saved_state(); market=keep.market()
        backup=old.backup_database(); assert backup['gzip_integrity'] and sha(Path(backup['path']))==backup['sha256']
        save('backup.json',backup);assert keep.saved_state()==baseline
        assert shutil.disk_usage(ROOT).free>=1024**3
        closed();assert not r.state('game')['State']['Running']; content(False)
        assert not sql("SELECT routine_name FROM information_schema.routines WHERE routine_schema='peq' AND routine_name='install_nightcap_twin_grip'")
        save('before-sql.json',dict(sha256=sha(S/'aa-forward.sql'),state=digest(baseline)))
        sql((S/'aa-forward.sql').read_text());content(True);assert stable()==p['stable']
        assert keep.saved_state()==baseline
        expected=keep.boot_state(baseline)
        cid,started=start(image)
        current=readiness(p,image,OLD_CHANNEL,after=True,command='0')
        closed();assert current['services']['game']['container']==cid
        assert keep.saved_state()==expected
        anchor=world_anchor(current['services']['game'],p['binaries']['world'])
        rotation=keep.verify_market(market,anchor['world_started'])
        assert contract()==p['contract']
        logs=r.out('docker','compose','logs','--no-color','--since',started,'game')
        assert 'Failed to process \'Injected Commands\'' not in logs and not any(
            'duplicate' in line.lower() and 'twingrip' in line.lower() for line in logs.splitlines())
        time.sleep(15); assert probe.service('game')==current['services']['game'] and probe.players()==0
        assert probe.workers()==current['workers'] and world_anchor(current['services']['game'],p['binaries']['world'])==anchor
        save('verified-closed.json',dict(image=image,source=SOURCE,world=anchor,market=rotation,
             player_state=digest(expected),workers=12,command_access=0,caches=current['caches']))
        closed();subprocess.run(['python3','-B',str(S/'client/publish.py'),'--activate-closed'],check=True,timeout=300)
        closed();published=readiness(p,image,NEW_CHANNEL,after=True,command='0')
        assert published['workers']==current['workers']
        assert keep.saved_state()==expected and probe.players()==0
        save('opening.json',dict(channel=NEW_CHANNEL,image=image))
        r.compose('up','-d','--no-deps','--wait','--wait-timeout','90','gateway')
        final=readiness(p,image,NEW_CHANNEL,after=True,command='0')
        assert final['services']['game']==current['services']['game'] and final['services']['gateway']['running']
        assert final['workers']==current['workers']
        save('deployed.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),source=SOURCE,
             image=image,binaries=final['binaries'],backup_sha256=backup['sha256'],workers=12,gateway_open=True,
             aa_family=30205,aa_rank=49984,level=1,cost=9,command_access=0,signed_release=final['release'],
             channel=NEW_CHANNEL,caches=final['caches'],preserved_closed_state=digest(expected),manual_qa='open'))
    except BaseException:
        r.compose('stop','gateway');closed()
        save('held.json',dict(opening_attempted=(S/'opening.json').exists()))
        raise


def guarded_removal():
    exact=' AND '.join(afterconditions())
    return f"""DELIMITER //
BEGIN NOT ATOMIC
 DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;
 SET TRANSACTION ISOLATION LEVEL SERIALIZABLE;
 START TRANSACTION;
 IF NOT ({exact})
 OR EXISTS (SELECT 1 FROM character_alternate_abilities WHERE aa_id=49984)
 OR EXISTS (SELECT 1 FROM inventory i JOIN items d ON d.id=i.item_id WHERE i.slot_id=14 AND d.itemtype IN (1,4,35))
 OR EXISTS (SELECT 1 FROM aa_ability WHERE id<>30205 AND (first_rank_id=49984 OR name='Twin Grip'))
 OR EXISTS (SELECT 1 FROM aa_ranks WHERE id<>49984 AND (next_id=49984 OR prev_id=49984 OR
   50016 IN (title_sid,desc_sid,upper_hotkey_sid,lower_hotkey_sid)))
 OR EXISTS (SELECT 1 FROM aa_rank_prereqs WHERE aa_id=30205)
 OR EXISTS (SELECT 1 FROM command_settings WHERE command='twingrip' AND (access<>0 OR aliases<>''))
 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Twin Grip recovery precondition failed'; END IF;
 DELETE FROM aa_ranks WHERE id=49984;
 DELETE FROM aa_ability WHERE id=30205;
 DELETE FROM command_settings WHERE command='twingrip' AND access=0 AND aliases='';
 COMMIT;
END//
DELIMITER ;
"""


def recover_closed():
    closed()
    assert (S/'started.json').exists() and not any((S/n).exists() for n in (
        'opening.json','deployed.json','recovery-started.json'))
    # Once the signed channel has moved, deploy a higher signed paired release.
    assert sha(PUBLIC)==OLD_CHANNEL
    m=read('prepared.json'); p=m['baseline']
    assert pins()==m['bundle'] and stable()==p['stable'] and r.image_hashes(BASE)==m['base_image_files']
    assert all(probe.service(n)==p['services'][n] for n in ('db','web','tunnel'))
    game=probe.service('game')
    assert game['image'] in (BASE,m['target'])
    assert sql('SELECT COUNT(*) FROM character_alternate_abilities WHERE aa_id=49984')=='0'
    assert sql('SELECT COUNT(*) FROM inventory i JOIN items d ON d.id=i.item_id '
               'WHERE i.slot_id=14 AND d.itemtype IN (1,4,35)')=='0'
    assert command_access('') or command_access('0')
    save('recovery-started.json',dict(image=game['image'],channel=OLD_CHANNEL))
    if game['running']:
        assert probe.players()==0
        stop()
    closed()
    state=keep.saved_state(); market=keep.market()
    backup=old.backup_database()
    assert backup['gzip_integrity'] and sha(Path(backup['path']))==backup['sha256']
    save('recovery-backup.json',backup)
    if sql('SELECT COUNT(*) FROM aa_ability WHERE id=30205')=='1':
        content(True);sql(guarded_removal())
    content(False);assert command_access('') and stable()==p['stable'] and keep.saved_state()==state
    keep.save=lambda name,data:save('recovery-'+name,data)
    expected=keep.boot_state(state)
    start(BASE,p['services']['game']['configured_image'])
    baseline=readiness(p,BASE,OLD_CHANNEL,command='')
    anchor=world_anchor(baseline['services']['game'],p['binaries']['world'])
    assert keep.saved_state()==expected and contract()==p['contract']
    rotation=keep.verify_market(market,anchor['world_started'])
    closed()
    save('recovered-closed.json',dict(image=BASE,backup_sha256=backup['sha256'],world=anchor,
         market=rotation,state=digest(expected),channel=OLD_CHANNEL))


if __name__=='__main__':
    assert __debug__ and len(sys.argv)==2
    os.umask(0o077); init()
    with (ROOT/'.deployment.lock').open('a') as lock, open('/var/lock/nightcap-gm.lock','a') as gm:
        for handle in (lock,gm): fcntl.flock(handle,fcntl.LOCK_EX|fcntl.LOCK_NB)
        assert not (ROOT/'private/gm-maintenance.json').exists() and sql("SELECT IS_FREE_LOCK('nightcap_gm_writes')")=='1'
        {'prepare':prepare,'activate':activate,'recover-closed':recover_closed}[sys.argv[1]]()
