"""LocalDev-only paired personal-era lifecycle. No implicit activation or recovery."""
import base64
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import time

SCOPES = {'tasks': 'id=9840', 'task_activities': 'taskid=9840'}
REFERENCES = {'character_tasks':'taskid','character_activities':'taskid','completed_tasks':'taskid','tasksets':'taskid','character_task_timers':'task_id','shared_tasks':'task_id','completed_shared_tasks':'task_id','character_enabledtasks':'taskid'}
QUESTS = {'plugins/personal_era.pl':'personal_era.pl', 'quests/ecommons/The_Ancient_Chronicler.pl':'The_Ancient_Chronicler.pl'}
TERMINAL = ('activation-started.json','held.json','opening.json','deployed.json','recovery-started.json','independent-verified.json','task-sql-started.json','quest-install-started.json')

def sha(path):
    with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def literal(v):
    return 'NULL' if v is None else "CONVERT(X'"+str(v).encode().hex()+"' USING utf8mb4)"

def parse_columns(raw):
    rows=[r.split('\t') for r in raw.splitlines()]
    if rows and len(rows[-1])==5:rows[-1].append('')
    assert rows and all(len(r)==6 for r in rows)
    return rows

class TaskProjection:
    def __init__(self,before,after):
        self.before,self.after=before,after
        assert before['scopes']==after['scopes']==SCOPES
        assert before['references']==after['references']==REFERENCES
        assert before['schemas']==after['schemas']
        assert set(before['counts'])==set(REFERENCES) and not any(before['counts'].values())
        assert before['counts']==after['counts']
        assert set(before['rows'])==set(after['rows'])==set(SCOPES)
        assert not any(before['rows'].values())
        assert len(after['rows']['tasks'])==1 and len(after['rows']['task_activities'])==5
        assert after['rows']['tasks'][0]['id']=='9840'
        assert {r['activityid'] for r in after['rows']['task_activities']}==set(map(str,range(5)))
        assert all(r['taskid']=='9840' for r in after['rows']['task_activities'])
        for t,rows in after['rows'].items():
            cols={c[0] for c in before['schemas'][t]['columns']}
            assert all(set(row)==cols for row in rows)
    def outside(self,sql):
        result={}
        for table,scope in SCOPES.items():
            cols=self.before['schemas'][table]['columns']
            assert parse_columns(sql(f'SHOW COLUMNS FROM `{table}`;'))==cols
            fields=','.join(literal(c[0])+f',CAST(`{c[0]}` AS CHAR)' for c in cols)
            rows=sql(f'SELECT SHA2(JSON_OBJECT({fields}),256) FROM `{table}` WHERE NOT ({scope});').splitlines()
            assert all(re.fullmatch('[0-9a-f]{64}',r) for r in rows)
            result[table]=dict(rows=len(rows),sha256=hashlib.sha256(('\n'.join(sorted(rows))+'\n').encode()).hexdigest())
        return result
    def verify(self,sql,state,outside,allow_progress=False):
        assert state in ('before','after') and (not allow_progress or state=='after')
        expected=self.before if state=='before' else self.after
        assert self.outside(sql)==outside,'Unrelated task content changed'
        for table,scope in SCOPES.items():
            assert sql(f'SELECT COUNT(*) FROM `{table}` WHERE {scope};').strip()==str(len(expected['rows'][table]))
            for row in expected['rows'][table]:
                clauses=' AND '.join(f'BINARY CAST(`{k}` AS CHAR) <=> BINARY {literal(v)}' for k,v in row.items())
                assert sql(f'SELECT COUNT(*) FROM `{table}` WHERE {clauses};').strip()=='1'
        for table,col in REFERENCES.items():
            assert parse_columns(sql(f'SHOW COLUMNS FROM `{table}`;'))==self.before['schemas'][table]['columns']
            # This is a solo Quest, never a shared task or static taskset entry.
            if not allow_progress or table in ('tasksets','shared_tasks','completed_shared_tasks'):
                assert sql(f'SELECT COUNT(*) FROM `{table}` WHERE `{col}`=9840;').strip()=='0'
        return {'state':state,'allow_progress':allow_progress}

def apply_forward(rt, projection, outside, lock):
    """Only call after admission drain, clean stop, full backup and boot lock."""
    # assert_closed needs a running world's IsLocked RPC on LocalDev. Once
    # stopped, admission safety is proved by process state and the verified
    # locked startup configuration, not an RPC to the stopped process.
    rt.assert_stopped()
    assert json.loads((rt.stage/'locked-boot.json').read_bytes()) == lock
    rt.ensure_locked_boot(lock)
    assert not (rt.stage/'task-sql-started.json').exists(), 'Never replay uncertain SQL'
    forward = rt.stage/'tasks-forward.sql'
    assert sha(forward) == rt.m['files']['tasks-forward.sql']
    projection.verify(rt.sql, 'before', outside)
    rt.save('task-sql-started.json', dict(forward_sha256=sha(forward)))
    rt.sql(forward.read_text(encoding='utf8'))
    proof = projection.verify(rt.sql, 'after', outside)
    rt.save('task-sql-verified.json', proof)


def verify(rt, policy, prepared, projection, binary, candidate=False, closed=False):
    # Keep all retained native/cache/item/AA/client/config checks unchanged.
    expected_prepared = dict(prepared, baseline=dict(prepared['baseline']))
    if candidate:
        expected_prepared['baseline']['runtime'] = rt.m['runtime_after']
    rt.task_rules()
    current = binary.verify(rt, policy, expected_prepared, candidate, closed)
    rt.verify_quests(candidate)
    projection.verify(rt.sql, 'after' if candidate else 'before', prepared['task_outside'], allow_progress=candidate and not closed and (rt.stage/'opening.json').exists())
    return current


def activate_local(rt, policy, prepared, authorization, projection, binary, check=verify):
    assert rt.m['environment']=='local','Production requires separate reviewed promotion'
    return activate(rt,policy,prepared,authorization,projection,binary,check)

def activate(rt, policy, prepared, authorization, projection, binary, check=verify):
    assert __debug__ and rt.m['environment'] in ('local','production')
    assert not any((rt.stage/n).exists() for n in TERMINAL), 'Never replay uncertain activation'
    assert authorization['status'] == 'PASS' and authorization['source'] == rt.m['source']
    assert authorization['environment'] == rt.m['environment']
    if rt.m['environment']=='production':
        import promotion
        assert authorization['local_validation_sha256']==rt.m['files']['local-validation.json']
        promotion.validate_pair(json.loads((rt.stage/'local-validation.json').read_bytes()),rt.m)
        assert re.fullmatch('[0-9a-f]{40}',authorization['main'])
    assert 0 <= time.time()-authorization['captured_unix'] <= 900
    assert all(re.fullmatch('[0-9a-f]{40}', authorization[k]) for k in ('source', 'test'))
    assert prepared['manifest'] == sha(rt.stage/'manifest.json') and prepared['image'] == rt.candidate
    assert prepared['task_rehearsal']['status'] == 'PASS'
    assert prepared['task_rehearsal']['forward_sha256'] == rt.m['files']['tasks-forward.sql']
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
        apply_forward(rt, projection, prepared['task_outside'], lock)
        rt.install_quests()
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
            task_sql_sha256=rt.m['files']['tasks-forward.sql']))
    except BaseException:
        try:
            rt.hold(stopping and not opening)
        finally:
            rt.save('held.json', dict(stop_attempted=stopping, opening_attempted=opening))
        raise

# Full quest/plugin/module tree includes non-script files and modes. Reject symlinks
# rather than silently following a destination outside the authenticated tree.
TREE_CODE = r"""
import base64,hashlib,json,os,stat
from pathlib import Path
base=Path('/srv/nightcap')
result={}
for folder in ('quests','plugins','lua_modules'):
 root=base/folder
 assert root.is_dir() and not root.is_symlink()
 for p in sorted(root.rglob('*')):
  assert not p.is_symlink(),str(p)
  if p.is_file():
   raw=p.read_bytes();result[p.relative_to(base).as_posix()]={'sha256':hashlib.sha256(raw).hexdigest(),'mode':stat.S_IMODE(p.stat().st_mode)}
print(json.dumps(result))
"""

def expected_quests(before,files):
    assert set(files)==set(QUESTS)
    assert QUESTS.keys()-before.keys()=={'plugins/personal_era.pl'}
    result=dict(before)
    for name,v in files.items():
        assert re.fullmatch('[0-9a-f]{64}',v['sha256'])
        assert v['mode']==(before[name]['mode'] if name in before else 0o644)
        result[name]=v
    return result

def image_dockerfile(base,user):
    assert re.fullmatch('[a-zA-Z0-9_.:-]+',base)
    assert re.fullmatch(r'[0-9]+(?::[0-9]+)?',user),'Explicit numeric runtime user required'
    # COPY --chmod also applies to a newly created destination directory.
    # Repair its traversal bit after COPY, then restore the inherited user.
    return ('FROM '+base+'\nCOPY --chmod=0755 zone /opt/nightcap/bin/zone\n'
            'COPY --chmod=0644 personal_era.pl The_Ancient_Chronicler.pl /opt/nightcap/personal-era/\n'
            'USER 0\nRUN chmod 0755 /opt/nightcap/personal-era\nUSER '+user+'\n')

PAYLOAD_MODE_PROBE = r"""
import hashlib,json,stat
from pathlib import Path
root=Path('/opt/nightcap/personal-era')
assert stat.S_IMODE(root.stat().st_mode)==0o755
result={}
for name in ('personal_era.pl','The_Ancient_Chronicler.pl'):
 p=root/name
 assert stat.S_IMODE(p.stat().st_mode)==0o644
 result[name]=hashlib.sha256(p.read_bytes()).hexdigest()
assert stat.S_IMODE(Path('/opt/nightcap/bin/zone').stat().st_mode)==0o755
print(json.dumps(result))
"""

def runtime_class(base):
    class Runtime(base):
        def task_rules(self):
            # Resolve configured zone/default rulesets through captured runtime rule map.
            rules=self.rules()
            self.assert_task_rules(rules)
        def assert_task_rules(self,rules):
            assert rules==self.m['baseline']['rules'],'Global rules changed'
            ids=self.sql("SELECT ruleset_id FROM rule_sets WHERE name='default';").splitlines()
            assert len(ids)==1 and ids[0].isdigit(),'Unambiguous default ruleset required'
            default=int(ids[0]);values={}
            names=('Expansion:CurrentExpansion','Character:MaxLevel','Character:MaxExpLevel','TaskSystem:EnableTaskSystem','TaskSystem:RecordCompletedTasks')
            rows=self.sql("SELECT ruleset_id,rule_name,rule_value FROM rule_values WHERE rule_name IN ("+','.join(literal(n) for n in names)+") ORDER BY ruleset_id,rule_name;").splitlines()
            for row in rows:
                sid,name,value=row.split('\t');values.setdefault(int(sid),{})[name]=value
            assert default in values
            # Unused historical sets are not active. Check the default plus all
            # actual zone assignments; ruleset0 inherits the active default.
            assigned={int(v) for v in self.sql('SELECT DISTINCT ruleset FROM zone;').splitlines()}
            assert assigned
            for sid in (assigned-{0})|{default}:
                effective=dict(values[default],**values.get(sid,{}))
                assert int(effective['Expansion:CurrentExpansion'])==0,'Unreviewed global era'
                exp=int(effective.get('Character:MaxExpLevel','0'))
                assert (exp if exp>0 else int(effective['Character:MaxLevel']))==50,'Unreviewed global XP cap'
                for name in names[-2:]:assert effective[name].lower() in ('true','1'),name
        def volume_command(self,code):
            self.assert_stopped()
            if self.local:return self.rt.volume_command(code)
            state=self.state()
            return self.command('docker','run','--rm','--network','none','--user','0','--volumes-from',state['Id']+':rw','--entrypoint','python3',state['Image'],'-c',code)
        def command(self,*args):
            return subprocess.check_output(list(args),cwd=self.root,stderr=subprocess.STDOUT,timeout=900)
        def quest_tree(self):
            if self.state()['State']['Running']:
                raw=self.command('docker','exec',self.state()['Id'],'python3','-c',TREE_CODE)
            else:raw=self.volume_command(TREE_CODE)
            return json.loads(raw)
        def verify_quests(self,candidate):
            assert self.quest_tree()==self.m['quests_after' if candidate else 'quests_before'],'Full quest tree or mode drift'
        def image(self):
            assert self.candidate is None and self.state()['Image']==self.m['baseline']['image']
            self.storage();self.verify_quests(False)
            context=self.archive/(self.stage.name+'-image');context.mkdir(mode=0o700)
            for name in ('zone',*QUESTS.values()):
                shutil.copyfile(self.stage/name,context/name)
                assert sha(context/name)==self.m['files'][name]
            tag='nightcap-'+self.m['environment']+':'+self.stage.name
            assert re.fullmatch('[a-zA-Z0-9_.:-]+',tag)
            self.command('docker','tag',self.m['baseline']['image'],tag+'-base')
            assert self.command('docker','image','inspect','--format','{{.Id}}',tag+'-base').decode().strip()==self.m['baseline']['image']
            runtime_user=self.command('docker','image','inspect','--format','{{.Config.User}}',self.m['baseline']['image']).decode().strip()
            (context/'Dockerfile').write_text(image_dockerfile(tag+'-base',runtime_user))
            self.command('docker','build','--network','none','--pull=false','-t',tag,str(context))
            candidate=self.command('docker','image','inspect','--format','{{.Id}}',tag).decode().strip()
            assert self.command('docker','image','inspect','--format','{{.Config.User}}',candidate).decode().strip()==runtime_user
            payload=json.loads(self.command('docker','run','--rm','--network','none','--entrypoint','python3',candidate,'-c',PAYLOAD_MODE_PROBE))
            assert payload=={name:self.m['files'][name] for name in QUESTS.values()}
            expected=dict(self.m['baseline']['binaries'],**self.m['binaries'])
            for name,pin in expected.items():
                assert self.command('docker','run','--rm','--network','none','--entrypoint','sha256sum',candidate,'/opt/nightcap/bin/'+name).split()[0].decode()==pin
            for path,name in QUESTS.items():
                assert self.command('docker','run','--rm','--network','none','--entrypoint','sha256sum',candidate,'/opt/nightcap/personal-era/'+name).split()[0].decode()==self.m['files'][name]
            assert b'not found' not in self.command('docker','run','--rm','--network','none','--entrypoint','ldd',candidate,'/opt/nightcap/bin/zone')
            self.command('docker','run','--rm','--network','none','--entrypoint','python3',candidate,'-c','import sys;sys.path.insert(0,"/opt/nightcap");import start;start.validate_native()')
            old=json.loads(self.command('docker','image','inspect',self.m['baseline']['image']))[0]['RootFS']['Layers']
            new=json.loads(self.command('docker','image','inspect',candidate))[0]['RootFS']['Layers']
            assert new[:-3]==old and len(new)==len(old)+3
            self.candidate=candidate
            self.save('image-built.json',dict(image=candidate,binaries=expected,quests=self.m['quest_files'],quests_after=self.m['quests_after']))
            self.storage();return candidate
        def install_quests(self):
            self.assert_stopped();self.verify_quests(False)
            assert not (self.stage/'quest-install-started.json').exists()
            files={path:dict(raw=base64.b64encode((self.stage/name).read_bytes()).decode(),**self.m['quest_files'][path]) for path,name in QUESTS.items()}
            # Retain exact preimage bytes and mode before the first write. Never
            # use this evidence to restore players or auto-replay a held release.
            precode="import base64,json,stat;from pathlib import Path;b=Path('/srv/nightcap');paths="+repr(list(QUESTS))+";print(json.dumps({n:({'raw':base64.b64encode((b/n).read_bytes()).decode(),'mode':stat.S_IMODE((b/n).stat().st_mode)} if (b/n).exists() else None) for n in paths}))"
            pre=json.loads(self.volume_command(precode))
            for name,v in pre.items():
                if v is None:assert name not in self.m['quests_before']
                else:assert {'sha256':hashlib.sha256(base64.b64decode(v['raw'],validate=True)).hexdigest(),'mode':v['mode']}==self.m['quests_before'][name]
            self.save('quest-preimages.json',pre)
            self.save('quest-install-started.json',{'payload':self.m['quest_files'],'preimages_sha256':sha(self.stage/'quest-preimages.json')})
            code=quest_write_code(files,self.m['quests_before'])
            self.volume_command(code)
            self.verify_quests(True)
            self.save('quest-installed.json',{'quests_after':self.m['quests_after'],'image':self.candidate})
    return Runtime

QUEST_WRITE_CODE = r"""
import base64,hashlib,os,stat
from pathlib import Path
base=Path('/srv/nightcap');files=__PAYLOAD__;before=__BEFORE__
for name,v in files.items():
 p=base/name
 assert not p.is_symlink() and all(not q.is_symlink() for q in p.parents)
 if name in before:
  assert p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==before[name]['sha256'] and stat.S_IMODE(p.stat().st_mode)==before[name]['mode']
 else:assert not p.exists()
 raw=base64.b64decode(v['raw'],validate=True);assert hashlib.sha256(raw).hexdigest()==v['sha256']
 tmp=p.with_name(p.name+'.personal-era-pending');assert not tmp.exists()
 with tmp.open('xb') as f:
  f.write(raw);os.fchmod(f.fileno(),v['mode']);f.flush();os.fsync(f.fileno())
 os.replace(tmp,p)
 fd=os.open(p.parent,os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)
"""


def quest_write_code(files, tree):
    # The full tree is verified around installation. Only target preimages
    # belong in Docker's command line, which is size-limited on both hosts.
    assert set(files)==set(QUESTS)
    before={name:tree[name] for name in files if name in tree}
    code=QUEST_WRITE_CODE.replace('__PAYLOAD__',repr(files)).replace('__BEFORE__',repr(before))
    assert len(subprocess.list2cmdline([code]).encode('utf-8')) < 30000
    return code
