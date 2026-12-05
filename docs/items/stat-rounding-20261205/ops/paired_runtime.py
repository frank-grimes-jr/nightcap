"""Paired zone/item lifecycle; all immutable v1 stages remain untouched."""
import json
import hashlib
import re
import shutil
import subprocess
import time
from pathlib import Path

import data_runtime as previous
import isolated
import lantern_contract as lantern
import world_start
import public_float
from content import cache_check, read, sha

# All data-bearing tables below contain public content/configuration. Tables
# that can contain character/run/ownership identifiers are schema-only.
PUBLIC_TABLES = tuple(sorted(set(previous.TABLES) | set(lantern.PUBLIC_TABLES) | {
    'doors','fishing','forage','grid','grid_entries','ground_spawns','lootdrop','lootdrop_entries',
    'loottable','loottable_entries','nightcap_dungeon_spawns','nightcap_waypoints','npc_faction',
    'npc_faction_entries','npc_spells','npc_spells_entries','npc_types','object','spawn2','spawnentry',
    'spawngroup','spells_new','task_activities','tasks','traps','zone_points'}))
SCHEMA_ONLY = tuple(sorted(set(previous.SCHEMA_ONLY) | lantern.STATE_TABLES | {
    'nightcap_ashen_characters','nightcap_ashen_state','nightcap_dungeon_checkpoints',
    'nightcap_dungeon_corpses','nightcap_dungeon_deaths','nightcap_dungeon_kills','nightcap_dungeon_loot',
    'nightcap_dungeon_members','nightcap_dungeon_respawns','nightcap_dungeon_runs','nightcap_dungeon_state',
    'nightcap_vigil_characters','nightcap_vigil_state'} - set(PUBLIC_TABLES)))
assert not set(PUBLIC_TABLES) & set(SCHEMA_ONLY)

DUNGEON_STORAGE = ('nightcap_dungeon_state','nightcap_dungeon_runs','nightcap_dungeon_members',
    'nightcap_dungeon_kills','nightcap_dungeon_deaths','nightcap_dungeon_loot','nightcap_dungeon_spawns',
    'nightcap_dungeon_checkpoints','nightcap_dungeon_corpses','nightcap_dungeon_respawns',
    'instance_list','instance_list_player','character_advloot_claims','nightcap_vigil_state','nightcap_vigil_characters')
assert len(DUNGEON_STORAGE) == 15 and set(DUNGEON_STORAGE) <= set(PUBLIC_TABLES) | set(SCHEMA_ONLY)


def dungeon_storage(sql):
    names = ','.join(repr(table) for table in DUNGEON_STORAGE)
    assert sql("SELECT COUNT(*) FROM information_schema.tables WHERE table_schema=DATABASE() AND engine='InnoDB' AND table_name IN ("+names+');') == '15'
    assert sql('SELECT COUNT(*) FROM information_schema.triggers WHERE trigger_schema=DATABASE() AND event_object_table IN ('+names+');') == '0'
    assert int(sql('SELECT @@GLOBAL.group_concat_max_len;')) >= 4096
    return {'innodb_tables':15,'triggers':0,'minimum_group_concat':4096}


def wait_startup(state, guard, ready, expected_image, expected_ref, previous_started,
                 deadline, clock=time.monotonic, pause=time.sleep):
    """Observe a single fresh boot; never create/restart a container or relax gates."""
    generation = None
    polls = 0
    def budget():
        remaining = deadline-clock()
        if remaining <= 0: raise TimeoutError('Startup readiness deadline expired')
        return remaining
    while clock() < deadline:
        current = state()
        native = current['State']
        assert current['Image'] == expected_image and current['Config']['Image'] == expected_ref, 'Startup image drift'
        assert native['Running'] and not native['Restarting'] and not native['OOMKilled'], 'Startup exited, restarted or OOMed'
        assert native['ExitCode'] == 0 and current['RestartCount'] == 0, 'Startup exit/restart detected'
        assert native['StartedAt'] != previous_started, 'Previous stopped generation did not start'
        identity = current['Id'], native['StartedAt']
        if generation is None: generation = identity
        assert generation == identity, 'Startup generation changed'
        guard(current, budget())
        health = native['Health']['Status']
        assert health in ('starting','unhealthy','healthy'), 'Unexpected health state'
        polls += 1
        if health == 'healthy' and ready(current, budget()):
            final = state()
            assert (final['Id'],final['State']['StartedAt']) == generation
            assert final['Image'] == expected_image and final['Config']['Image'] == expected_ref
            assert final['RestartCount'] == 0 and final['State']['Running'] and final['State']['ExitCode'] == 0
            assert not final['State']['Restarting'] and not final['State']['OOMKilled']
            assert final['State']['Health']['Status'] == 'healthy'
            guard(final, budget())
            assert clock() <= deadline, 'Startup readiness deadline expired'
            return dict(container=generation[0],started=generation[1],polls=polls)
        remaining = deadline-clock()
        if remaining > 0: pause(min(5,remaining))
    raise TimeoutError('Startup readiness deadline expired; no restart or SQL replay attempted')


class Runtime(previous.Runtime):
    def __init__(self, stage, manifest, save):
        super().__init__(stage, manifest, save)
        self.candidate = None
        prepared = stage / 'prepared.json'
        if prepared.exists():
            receipt = read(prepared)
            assert receipt['manifest'] == sha(stage / 'manifest.json')
            self.candidate = receipt['image']

    def snapshot(self):
        current = self.state()
        original = self.m
        expected_ref = self.candidate if current['Image'] == self.candidate else self.m['baseline_image_ref']
        assert current['Config']['Image'] == expected_ref, 'Configured image reference drift'
        if current['Image'] != original['baseline']['image']:
            assert self.candidate and current['Image'] == self.candidate, 'Unreviewed runtime image'
            self.m = dict(original, baseline=dict(original['baseline'], image=self.candidate,
                                                 binaries=dict(original['baseline']['binaries'], **original['binaries'])))
        try:
            result = super().snapshot()
            result['image_ref'] = current['Config']['Image']
            if self.local:
                selector = self.m['image_selector']
                pin = selector['before_sha256']
                if current['Image'] == self.candidate:
                    pin = read(self.stage/'image-selected.json')['after_sha256']
                assert sha(self.rt.ops.PTR) == pin, 'Image selector drift'
                assert result['publication'].pop(selector['publication_key']) == pin
            return result
        finally:
            self.m = original

    def stable(self):
        before = self.snapshot()
        time.sleep(15)
        after = self.snapshot()
        assert before == after, 'Runtime changed during worker stability interval'
        assert len(after['workers']) == 12 and all(row[2] == after['binaries']['zone'] for row in after['workers'])
        return after

    def assert_stopped(self):
        current = self.state()
        assert current['Image'] in {self.m['baseline']['image'], self.candidate}
        assert not current['State']['Running'] and not current['State']['Restarting'] and not current['State']['OOMKilled']
        if not self.local:
            assert not self.r.compact('gateway')['running']

    def image(self):
        assert self.candidate is None
        assert self.state()['Image'] == self.m['baseline']['image']
        self.storage()
        context = self.archive / (self.stage.name+'-image')
        context.mkdir(mode=0o700)
        shutil.copyfile(self.stage/'zone', context/'zone')
        assert sha(context/'zone') == self.m['binaries']['zone']
        tag = 'nightcap-'+self.m['environment']+':'+self.stage.name
        assert re.fullmatch('[a-zA-Z0-9_.:-]+',tag)
        command = lambda *args: subprocess.check_output(list(args),cwd=self.root,stderr=subprocess.STDOUT,timeout=900)
        command('docker','tag',self.m['baseline']['image'],tag+'-base')
        assert command('docker','image','inspect','--format','{{.Id}}',tag+'-base').decode().strip() == self.m['baseline']['image']
        (context/'Dockerfile').write_text('FROM '+tag+'-base\nCOPY --chmod=0755 zone /opt/nightcap/bin/zone\n')
        command('docker','build','--network','none','--pull=false','-t',tag,str(context))
        candidate = command('docker','image','inspect','--format','{{.Id}}',tag).decode().strip()
        expected = dict(self.m['baseline']['binaries'], **self.m['binaries'])
        for name, pin in expected.items():
            assert command('docker','run','--rm','--network','none','--entrypoint','sha256sum',candidate,'/opt/nightcap/bin/'+name).split()[0].decode() == pin
        assert b'not found' not in command('docker','run','--rm','--network','none','--entrypoint','ldd',candidate,'/opt/nightcap/bin/zone')
        command('docker','run','--rm','--network','none','--entrypoint','python3',candidate,'-c',
                'import sys;sys.path.insert(0,"/opt/nightcap");import start;start.validate_native()')
        # Docker ancestry proves only the intended zone layer was added; the
        # four untouched native binaries are separately checked above.
        old = json.loads(command('docker','image','inspect',self.m['baseline']['image']))[0]['RootFS']['Layers']
        new = json.loads(command('docker','image','inspect',candidate))[0]['RootFS']['Layers']
        assert new[:-1] == old
        self.candidate = candidate
        self.save('image-built.json',dict(image=candidate,binaries=expected))
        self.storage()
        return candidate

    def select(self, target):
        self.assert_stopped()
        assert target in {self.m['baseline']['image'],self.candidate}
        if self.local:
            old = self.rt.ops.PTR.read_bytes()
            before = self.m['image_selector']['before_sha256']
            selected = self.stage/'image-selected.json'
            allowed = {before}
            if selected.exists():allowed.add(read(selected)['after_sha256'])
            assert hashlib.sha256(old).hexdigest() in allowed
            desired = self.m['baseline_image_ref'] if target == self.m['baseline']['image'] else target
            matches = re.findall(rb'^    image: (.+)\r?$',old,re.M)
            assert len(matches) == 1
            oldref = matches[0].rstrip(b'\r').decode()
            assert oldref in {self.m['baseline_image_ref'],self.m['baseline']['image'],self.candidate}
            expected,count = re.subn(rb'(?m)^    image: '+re.escape(oldref.encode())+rb'(?=\r?$)',
                                    lambda _:b'    image: '+desired.encode(),old)
            assert count == 1
            self.rt.select_current({oldref},desired)
            assert self.rt.ops.PTR.read_bytes() == expected
            if target == self.m['baseline']['image']:
                assert hashlib.sha256(expected).hexdigest() == before
            receipt = 'image-selected.json' if target == self.candidate else 'recovery-image-selected.json'
            self.save(receipt,dict(image=target,before_sha256=hashlib.sha256(old).hexdigest(),after_sha256=hashlib.sha256(expected).hexdigest()))
        else:
            self.r.select(target)
        self.selected_image = target

    def startup_output(self, args, deadline):
        remaining=deadline-time.monotonic()
        if remaining <= 0: raise TimeoutError('Startup transport deadline expired')
        return subprocess.check_output(['docker',*args],cwd=self.root,stderr=subprocess.STDOUT,
                                       timeout=min(30,remaining))

    def startup_state(self, deadline, service=None):
        cid=self.startup_output(['compose','ps','-aq',service or self.service],deadline).decode().strip()
        assert cid and '\n' not in cid
        return json.loads(self.startup_output(['inspect',cid],deadline))[0]

    def startup_compose(self, deadline):
        remaining=deadline-time.monotonic()
        if remaining <= 0: raise TimeoutError('Startup transport deadline expired')
        subprocess.run(['docker','compose','up','-d','--no-deps','--wait','--wait-timeout','300',self.service],
            cwd=self.root,check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=min(330,remaining))

    def startup_guard(self, current, remaining):
        if self.local:
            subprocess.run(['docker','exec','--user','0',current['Id'],'python3','-c',
                (self.stage/'boot_config.py').read_text(),'verify',json.dumps(self.startup_lock)],
                cwd=self.root,check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=min(30,remaining))
        else:
            assert not self.startup_state(time.monotonic()+remaining,'gateway')['State']['Running'], 'Startup admission opened'
            assert sha(self.root/'private/eqemu_config.json') == self.m['baseline']['config_sha256']

    def startup_ready(self, current, remaining):
        # Reuse the reviewed read-only world protocol. Only socket refusal/timeouts
        # mean pending readiness; malformed responses, player presence or lost lock fail.
        world = (self.stage/'world_count.py').read_text()
        assert world.count("method = 'EQW::GetPlayerCount'") == 1
        code = r'''import contextlib,io,json,socket,sys
from pathlib import Path
sys.path.insert(0,"/opt/nightcap")
import start
expected={'world':1,'zone':12,'ucs':1,'loginserver':1}
counts={}
for proc in Path('/proc').glob('[0-9]*'):
 try:
  exe=(proc/'exe').readlink()
  if exe.parent==Path('/opt/nightcap/bin') and exe.name in expected:
   counts[exe.name]=counts.get(exe.name,0)+1
 except (FileNotFoundError,ProcessLookupError):pass
assert all(count<=expected[name] for name,count in counts.items()), 'Duplicate native workers'
ready=counts==expected
if ready:
 try:start.health()
 except (ConnectionRefusedError,TimeoutError):ready=False
 except RuntimeError as exc:
  if str(exc)!='native listeners not ready':raise
  ready=False
if ready:
 try:
  for method in (['GetPlayerCount','IsLocked'] if sys.argv[2]=='local' else ['GetPlayerCount']):
   output=io.StringIO()
   code=sys.argv[1].replace("method = 'EQW::GetPlayerCount'","method = 'EQW::"+method+"'")
   with contextlib.redirect_stdout(output):exec(compile(code,'world_count.py','exec'),{})
   value=json.loads(output.getvalue())
   assert value==0 if method=='GetPlayerCount' else value in (True,1)
 except (ConnectionRefusedError,TimeoutError):ready=False
print(json.dumps({'ready':ready,'counts':counts}))
'''
        result=subprocess.run(['docker','exec',current['Id'],'python3','-c',code,world,self.m['environment']],
            cwd=self.root,check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=min(30,remaining))
        return json.loads(result.stdout)['ready']

    def start(self):
        self.assert_stopped()
        assert self.selected_image in {self.m['baseline']['image'],self.candidate}
        recovery=(self.stage/'recovery-started.json').exists()
        self.startup_lock=read(self.stage/('recovery-locked-boot.json' if recovery else 'locked-boot.json'))
        self.ensure_locked_boot(self.startup_lock)
        previous_started=self.state()['State']['StartedAt']
        started=time.monotonic()
        deadline=started+600
        compose_error=None
        try:
            self.startup_compose(deadline)
        except subprocess.CalledProcessError as error:
            # Compose can fail immediately on health=unhealthy while the same
            # supervised boot is still progressing. Inspection below decides.
            assert error.returncode > 0
            compose_error=error.returncode
        expected_ref=(self.m['baseline_image_ref'] if self.selected_image==self.m['baseline']['image']
                      else self.selected_image)
        result=wait_startup(lambda:self.startup_state(deadline),self.startup_guard,self.startup_ready,self.selected_image,
            expected_ref,previous_started,deadline)
        result.update(compose_returncode=compose_error or 0,seconds=time.monotonic()-started,image=self.selected_image)
        self.save(('recovery-' if recovery else '')+'startup-ready.json',result)

    def world_start_evidence(self, container):
        result=subprocess.run(['docker','exec','--user','0',container,'python3','-c',
            (self.stage/'world_start.py').read_text()],cwd=self.root,check=True,
            stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60)
        return json.loads(result.stdout)

    def verify_market(self, before, started):
        recovery=(self.stage/'recovery-started.json').exists()
        prefix='recovery-' if recovery else ''
        boot=read(self.stage/(prefix+'startup-ready.json'))
        expected_ref=(self.m['baseline_image_ref'] if self.selected_image==self.m['baseline']['image']
                      else self.selected_image)
        def identity():
            current=self.state();native=current['State']
            assert current['Id']==boot['container'] and current['Image']==boot['image']==self.selected_image
            assert current['Config']['Image']==expected_ref and native['StartedAt']==boot['started']==started
            assert current['RestartCount']==0 and native['Running'] and native['ExitCode']==0
            assert not native['Restarting'] and not native['OOMKilled'] and native['Health']['Status']=='healthy'
            return current['Id']
        container=identity()
        evidence=self.world_start_evidence(container)
        anchored=world_start.anchor(started,evidence,self.m['baseline']['binaries']['world'])
        self.save(prefix+'market-world-start.json',dict(container=container,image=self.selected_image,**anchored))
        # The existing one-epoch, 60-second rotation window, offer, price and
        # capacity guards are unchanged; only their authenticated boot anchor changes.
        result=previous.keep.verify_market(before,anchored['world_started'])
        assert identity()==container and self.world_start_evidence(container)==evidence, 'World changed during market verification'
        result['world_start']=anchored
        return result

    def contract(self, state='before', sql=None):
        assert state in ('before','after')
        query = self.sql if sql is None else sql
        checks = read(self.stage/('runtime-contract-'+state+'.json'))
        assert set(checks) == {'schema','content'} and all(checks.values())
        counts = {'native_storage':dungeon_storage(query)}
        for family, entries in checks.items():
            statement = ('SET SESSION group_concat_max_len=1048576; SET SESSION max_session_mem_used=134217728; '
                'START TRANSACTION READ ONLY;\n'+';\n'.join(row['sql'] for row in entries)+';\nROLLBACK;')
            values = query(statement).splitlines()
            assert len(values) == len(entries)
            mismatches = [row['label'] for row,value in zip(entries,values,strict=True) if value != row['expected']]
            assert not mismatches, 'Contract drift: '+','.join(mismatches[:12])
            counts[family] = len(entries)
        counts['lantern'] = lantern.check(query,read(self.stage/('lantern-'+state+'.json')))
        if sql is None and not self.local:
            values = query("SELECT COUNT(*) FROM aa_ability WHERE id=30202 OR first_rank_id IN (49998,50001);"
                "SELECT COUNT(*) FROM aa_ranks WHERE id IN (49998,50001) OR next_id IN (49998,50001);"
                "SELECT COUNT(*) FROM aa_ranks WHERE title_sid=50001 OR desc_sid=50001 OR upper_hotkey_sid=50001 OR lower_hotkey_sid=50001;"
                "SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME IN ('inventory','character_data') AND ENGINE='InnoDB';"
                "SELECT COUNT(*) FROM information_schema.TRIGGERS WHERE TRIGGER_SCHEMA=DATABASE() AND EVENT_OBJECT_TABLE IN ('inventory','character_data');"
                "SELECT COUNT(*) FROM character_alternate_abilities WHERE aa_id=50001;")
            assert values.splitlines() == ['0','0','0','2','0','0']
        return counts

    def storage(self):
        # Reuse reviewed filesystem gates with the larger public/schema fixture.
        old = previous.TABLES, previous.SCHEMA_ONLY
        previous.TABLES, previous.SCHEMA_ONLY = PUBLIC_TABLES, SCHEMA_ONLY
        try:
            result = super().storage()
        finally:
            previous.TABLES, previous.SCHEMA_ONLY = old
        zone = (self.stage/'zone').stat().st_size
        root_need = result['root_required']+3*zone+128*1024**2
        archive_need = result['archive_required']+2*zone
        shared = result['shared_volume_required'] is not None
        combined = previous.space_gate(result['root_free'],result['archive_free'],root_need,archive_need,shared)
        return dict(result,root_required=root_need,archive_required=archive_need,shared_volume_required=combined)

    def rehearsal(self, policy):
        assert self.candidate
        self.storage()
        work = self.archive/('rehearsal-'+self.stage.name)
        assert not work.exists()
        db_image = (json.loads(self.rt.run('docker','inspect',self.database_id()))[0]['Image']
                    if self.local else self.r.state('db')['Image'])
        old_tables = isolated.TABLES, isolated.SCHEMA_ONLY
        isolated.TABLES, isolated.SCHEMA_ONLY = PUBLIC_TABLES, SCHEMA_ONLY
        fixture = isolated.Fixture(work,db_image,sha(self.stage/'manifest.json'),self.root)
        fixture.live_service, fixture.live_options = self.db,self.options
        try:
            fixture.start()
            timeout = self.sql_timeout(fixture.container_id)
            self.sql_timeout(self.database_id())
            precision_dir=work/'public-float-precision'
            precision=public_float.capture(self.sql,PUBLIC_TABLES,SCHEMA_ONLY,precision_dir)
            fixture.copy_public()
            float_proof=public_float.restore_verified(self.sql,fixture.query,precision,precision_dir)
            self.save('rehearsal-public-float.json',dict(tables=float_proof,directory=str(precision_dir)))
            before = policy.verify(fixture.query,'before')
            before_checks = self.contract('before',fixture.query)
            timings = []
            for action,side in (('forward','after'),('forward','after'),('rollback','before'),('forward','after')):
                elapsed = self.sql_file(action,['docker','exec','-i',fixture.container_id,*timeout,'mariadb','-uroot','--binary-mode','--batch','--raw','-N','peq'])
                assert policy.verify(fixture.query,side) == before
                checks = self.contract(side,fixture.query)
                timings.append(dict(action=action,seconds=elapsed,checks=checks))
            if self.local:
                conf = json.loads(self.rt.compose('exec','-T',self.service,'cat','/srv/nightcap/eqemu_config.json'))
                old = work/'old-items'
                self.rt.run('docker','cp',self.state()['Id']+':/srv/nightcap/shared/items',old)
            else:
                conf = read(self.root/'private/eqemu_config.json')
                old = self.root/'data/server/shared/items'
            assert sha(old) == self.m['baseline']['cache']['items']
            fixture.loader(conf,self.candidate)
            result = cache_check(old,work/'shared/items',self.m['layout'],policy)
            cache_check(work/'shared/items',old,self.m['layout'],policy,reverse=True)
            validator = self.stage/'cache-validator'
            assert sha(validator) == self.m['files']['cache-validator']
            # Run the actual compiled guards against the generated after-cache,
            # inside the candidate runtime image, with no network connectivity.
            execute = ('import os,shutil; p="/tmp/nightcap-cache-validator"; '
                       'shutil.copyfile("/cache-validator",p); os.chmod(p,0o700); '
                       'os.execv(p,[p,"/evidence/shared/items"])')
            command = ['docker','run','--rm','--network','none','--user','0',
                '--mount','type=bind,src='+str(work)+',dst=/evidence,readonly',
                '--mount','type=bind,src='+str(validator)+',dst=/cache-validator,readonly',
                '--entrypoint','python3',self.candidate,'-c',execute]
            checked = subprocess.run(command,cwd=self.root,check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=120)
            native = json.loads(checked.stdout)
            assert native['dungeon'] == 441 and native['lantern'] == 128 and native['status'] == 'PASS'
            result.update(image=self.candidate,native_contract=native,checks_before=before_checks,timings=timings,
                          public_tables=PUBLIC_TABLES,schema_only=SCHEMA_ONLY,public_float=float_proof,work=str(work),db_image=db_image)
            self.save('rehearsal.json',result)
            return result
        finally:
            fixture.close()
            isolated.TABLES, isolated.SCHEMA_ONLY = old_tables
