"""Lifecycle fault tests use no real SQL, Docker, network or runtime."""
import json
from pathlib import Path
import tempfile
import time
import unittest

import progression_release as release
import release_operator as operator


class Policy:
    def verify(self, sql, state):
        assert state == 'after'
        return {'same': True}


class Projection:
    def verify(self, sql, state, outside, allow_progress=False):
        rt = sql.__self__
        rt.event('projection_'+state)
        assert rt.task_state == state
        assert outside == {'unchanged': True}


class Fake:
    def __init__(self, stage, fail=None):
        self.stage, self.fail, self.calls = stage, fail, []
        (stage/'manifest.json').write_text('{}')
        (stage/'tasks-forward.sql').write_text('reviewed scoped migration')
        self.m = dict(environment='local', source='a'*40,
            files={'tasks-forward.sql': release.sha(stage/'tasks-forward.sql')})
        self.candidate = 'sha256:'+'b'*64
        self.prepared = dict(manifest=release.sha(stage/'manifest.json'), image=self.candidate,
            baseline=dict(started='before', workers=['worker'], config_sha256='config'),
            items={'same': True}, task_outside={'unchanged': True},
            task_rehearsal={'status': 'PASS', 'forward_sha256': self.m['files']['tasks-forward.sql']})
        self.task_state, self.new, self.running = 'before', False, True

    def event(self, name):
        self.calls.append(name)
        if name == self.fail:
            raise RuntimeError(name)

    def sql(self, statement):
        assert statement == 'reviewed scoped migration'
        self.event('sql')
        self.task_state = 'after'

    def save(self, name, value):
        with (self.stage/name).open('x') as stream:
            json.dump(value, stream)

    def __getattr__(self, name):
        def call(*args):
            self.event(name)
            if name == 'stop': self.running = False
            if name == 'start': self.new, self.running = True, True
            if name == 'assert_closed' and not self.running:
                raise RuntimeError('IsLocked RPC unavailable while world is stopped')
            if name in ('assert_stopped', 'ensure_locked_boot'):
                assert not self.running, 'Stopped-runtime operation requires stopped world'
            if name in ('saved', 'market', 'boot_state'): return 'preserved'
            if name == 'backup':
                p = self.stage/'backup.gz'; p.write_bytes(b'fixture')
                return dict(path=str(p), sha256=release.sha(p), gzip_integrity=True)
            if name == 'lock_boot': return {'locked': True}
            if name == 'verify_market': return {'rotation': 1}
        return call


def check(rt, policy, prepared, projection, binary, candidate=False, closed=False):
    rt.event('candidate_check' if candidate else 'baseline_check')
    projection.verify(rt.sql, 'after' if candidate else 'before', prepared['task_outside'])
    return dict(started='after' if rt.new else 'before', workers=['worker'])


class YaelReleaseTests(unittest.TestCase):
    def fixture(self, fail=None):
        temporary = tempfile.TemporaryDirectory(); self.addCleanup(temporary.cleanup)
        rt = Fake(Path(temporary.name), fail)
        auth = dict(status='PASS', environment='local', source='a'*40, test='c'*40, captured_unix=time.time())
        return rt, auth

    def activate(self, rt, auth):
        release.activate_local(rt, Policy(), rt.prepared, auth, Projection(), None, check)

    def test_sql_after_backup_before_start_and_never_replay(self):
        rt, auth = self.fixture(); self.activate(rt, auth)
        for before, after in [('stop', 'backup'), ('backup', 'sql'), ('stopped_guard', 'sql'),
                              ('sql', 'select'), ('select', 'start'), ('candidate_check', 'open_admission')]:
            self.assertLess(rt.calls.index(before), rt.calls.index(after))
        self.assertEqual(rt.calls.count('sql'), 1)
        self.assertTrue((rt.stage/'deployed.json').exists())
        with self.assertRaisesRegex(AssertionError, 'Never replay'):
            self.activate(rt, auth)

    def test_faults_hold_without_inverse_or_restart(self):
        for fault in ('close_admission', 'stop', 'backup', 'lock_boot', 'stopped_guard',
                      'sql', 'projection_after', 'select', 'start', 'candidate_check', 'open_admission'):
            with self.subTest(fault=fault):
                rt, auth = self.fixture(fault)
                with self.assertRaises(RuntimeError): self.activate(rt, auth)
                self.assertIn('hold', rt.calls)
                self.assertTrue((rt.stage/'held.json').exists())
                self.assertFalse((rt.stage/'deployed.json').exists())
                self.assertLessEqual(rt.calls.count('sql'), 1)
                self.assertLessEqual(rt.calls.count('start'), 1)

    def test_preflight_or_production_refusal_no_runtime_change(self):
        rt, auth = self.fixture('assert_open_zero')
        with self.assertRaises(RuntimeError): self.activate(rt, auth)
        self.assertNotIn('close_admission', rt.calls)
        rt, auth = self.fixture(); rt.m['environment'] = 'production'
        with self.assertRaisesRegex(AssertionError, 'Production'): self.activate(rt, auth)
        self.assertFalse(rt.calls)

    def test_sql_tamper_and_missing_rehearsal_fail_closed(self):
        rt, auth = self.fixture()
        rt.prepared['task_rehearsal']['status'] = 'FAIL'
        with self.assertRaises(AssertionError): self.activate(rt, auth)
        self.assertFalse(rt.calls)
        rt, auth = self.fixture()
        (rt.stage/'tasks-forward.sql').write_text('unexpected SQL')
        with self.assertRaises(AssertionError): self.activate(rt, auth)
        self.assertNotIn('sql', rt.calls)
        self.assertIn('hold', rt.calls)

    def test_source_ancestry_expires(self):
        rt, auth = self.fixture(); auth['captured_unix'] -= 901
        with self.assertRaises(AssertionError): self.activate(rt, auth)
        self.assertFalse(rt.calls)

    def test_stopped_sql_boundary_uses_locked_boot_not_world_rpc(self):
        rt, _ = self.fixture(); rt.running = False
        lock={'locked': True};rt.save('locked-boot.json',lock)
        release.apply_forward(rt,Projection(),rt.prepared['task_outside'],lock)
        self.assertNotIn('assert_closed',rt.calls)
        self.assertLess(rt.calls.index('assert_stopped'),rt.calls.index('sql'))
        self.assertLess(rt.calls.index('ensure_locked_boot'),rt.calls.index('sql'))

    def test_missing_mismatched_or_unverified_boot_lock_forbids_sql(self):
        rt, _ = self.fixture();rt.running=False
        with self.assertRaises(FileNotFoundError):
            release.apply_forward(rt,Projection(),rt.prepared['task_outside'],{'locked':True})
        self.assertNotIn('sql',rt.calls)
        rt.save('locked-boot.json',{'locked':False})
        with self.assertRaises(AssertionError):
            release.apply_forward(rt,Projection(),rt.prepared['task_outside'],{'locked':True})
        self.assertNotIn('sql',rt.calls)
        rt, _ = self.fixture('ensure_locked_boot');rt.running=False
        lock={'locked':True};rt.save('locked-boot.json',lock)
        with self.assertRaises(RuntimeError):
            release.apply_forward(rt,Projection(),rt.prepared['task_outside'],lock)
        self.assertNotIn('sql',rt.calls)
        self.assertFalse((rt.stage/'task-sql-started.json').exists())

    def test_package_authentication_rejects_file_drift_and_production(self):
        temporary=tempfile.TemporaryDirectory(); self.addCleanup(temporary.cleanup)
        stage=Path(temporary.name)
        names={'tasks-before.json','tasks-after.json','tasks-forward.sql','tasks-rollback.sql',
               'tasks-rehearsal.json','progression_release.py','binary_release.py','projection.json','zone','personal_era.pl','The_Ancient_Chronicler.pl','predecessor.py','appearance.py','plan.json','promotion.py'}
        for name in names:(stage/name).write_bytes(b'fixture')
        (stage/'release_operator.py').write_bytes(Path(operator.__file__).read_bytes())
        m=dict(kind='personal-era-successor-v2',environment='local',helpers={},
               binaries={'zone':release.sha(stage/'zone')},
               files={p.name:release.sha(p) for p in stage.iterdir()})
        (stage/'manifest.json').write_text(json.dumps(m))
        pin=release.sha(stage/'manifest.json')
        self.assertEqual(operator.authenticate(stage,pin),m)
        (stage/'tasks-forward.sql').write_bytes(b'tampered')
        with self.assertRaises(AssertionError):operator.authenticate(stage,pin)
        (stage/'tasks-forward.sql').write_bytes(b'fixture')
        m['environment']='production';(stage/'manifest.json').write_text(json.dumps(m))
        with self.assertRaisesRegex(AssertionError,'Wrong operator host'):
            operator.authenticate(stage,release.sha(stage/'manifest.json'))

    def test_outside_hash_detects_unrelated_row_or_schema_drift(self):
        p=object.__new__(release.TaskProjection)
        columns=[['id','int(11)','NO','PRI','NULL','']]
        p.before={'schemas':{t:{'columns':columns} for t in release.SCOPES}}
        def sql(q):
            return '\t'.join(columns[0]) if q.startswith('SHOW ') else 'a'*64+'\n'+'b'*64
        baseline=p.outside(sql)
        self.assertTrue(all(v['rows']==2 for v in baseline.values()))
        def changed(q):return sql(q).replace('b'*64,'c'*64)
        self.assertNotEqual(baseline,p.outside(changed))
        def schema(q):return sql(q).replace('int(11)','bigint(20)')
        with self.assertRaisesRegex(AssertionError,''):p.outside(schema)


    def test_retained_sql_strips_only_final_empty_extra(self):
        rows=[['id','int(11)','NO','PRI','NULL','auto_increment'],
              ['wp_tasks','tinyint(1) unsigned','NO','','0','']]
        raw='\n'.join('\t'.join(row) for row in rows)+'\n'
        self.assertEqual(release.parse_columns(raw),rows)
        self.assertEqual(release.parse_columns(raw.strip()),rows)
        for field,value in ((1,'int(11)'),(2,'YES'),(3,'MUL'),(4,'1'),(5,'STORED GENERATED')):
            changed=[r.copy() for r in rows];changed[-1][field]=value
            output='\n'.join('\t'.join(r) for r in changed).strip()
            self.assertNotEqual(release.parse_columns(output),rows)
        with self.assertRaisesRegex(AssertionError,''):
            release.parse_columns('id\tint(11)\tNO\tPRI\tNULL\n'+'\t'.join(rows[-1]))
        with self.assertRaisesRegex(AssertionError,''):
            release.parse_columns('wp_tasks\ttinyint(1) unsigned\tNO\t')


class ProgressionContracts(unittest.TestCase):
    def test_real_payload_with_large_quest_tree(self):
        import base64,hashlib
        root=Path(__file__).resolve().parents[4]/'server-mods'
        files={}
        for name in release.QUESTS:
            raw=(root/name).read_bytes()
            files[name]=dict(raw=base64.b64encode(raw).decode(),sha256=hashlib.sha256(raw).hexdigest(),mode=0o644)
        tree={f'quests/unrelated/{i}.pl':dict(sha256='c'*64,mode=0o644) for i in range(8200)}
        tree['quests/ecommons/The_Ancient_Chronicler.pl']=dict(sha256='a'*64,mode=0o644)
        code=release.quest_write_code(files,tree)
        compile(code,'quest-install','exec')
        self.assertIn('a'*64,code)
        self.assertNotIn('quests/unrelated',code)
        with self.assertRaises(AssertionError):
            release.quest_write_code(dict(files,extra={}),tree)

    def test_durable_exclusive_receipt_fence(self):
        temporary=tempfile.TemporaryDirectory();self.addCleanup(temporary.cleanup)
        stage=Path(temporary.name)
        operator.durable_save(stage,'receipt.json',{'status':'PASS'})
        self.assertEqual(json.loads((stage/'receipt.json').read_bytes()),{'status':'PASS'})
        self.assertFalse((stage/'receipt.json.pending').exists())
        with self.assertRaises(AssertionError):operator.durable_save(stage,'receipt.json',{'status':'different'})
        (stage/'held.json.pending').write_text('interrupted')
        with self.assertRaises(AssertionError):operator.durable_save(stage,'held.json',{})

    def test_full_quest_delta_and_modes(self):
        before={'quests/ecommons/The_Ancient_Chronicler.pl':{'sha256':'a'*64,'mode':0o600},'plugins/unrelated.pl':{'sha256':'c'*64,'mode':0o640}}
        files={name:{'sha256':'b'*64,'mode':before.get(name,{}).get('mode',0o644)} for name in release.QUESTS}
        after=release.expected_quests(before,files)
        self.assertEqual(after['plugins/unrelated.pl'],before['plugins/unrelated.pl'])
        self.assertEqual(len(after),len(before)+1)
        with self.assertRaises(AssertionError):release.expected_quests(after,files)
        files['plugins/personal_era.pl']['mode']=0o777
        with self.assertRaises(AssertionError):release.expected_quests(before,files)

    def test_task_references_only_relax_after_open_and_never_tasksets(self):
        import copy
        root=Path(__file__).resolve().parents[4]
        import sys
        sys.path.insert(0,str(root/'tools'))
        import personal_era_tasks as compiler
        before=json.loads((root/'docs/quests/personal-era/task-fixture.json').read_bytes())
        self.assertEqual(release.REFERENCES,compiler.REFERENCES)
        after=compiler.plan(before);p=release.TaskProjection(before,after)
        p.outside=lambda sql:{'protected':True}
        active='completed_tasks'
        def sql(q):
            if q.startswith('SHOW COLUMNS'):
                table=q.split('`')[1]
                return '\n'.join('\t'.join(c) for c in before['schemas'][table]['columns'])
            if q in ('SELECT COUNT(*) FROM `tasks` WHERE id=9840;','SELECT COUNT(*) FROM `task_activities` WHERE taskid=9840;'):
                return '1' if '`tasks`' in q else '5'
            if any(q==f'SELECT COUNT(*) FROM `{t}` WHERE `{col}`=9840;' for t,col in release.REFERENCES.items()):
                return '1' if '`'+active+'`' in q else '0'
            return '1'
        with self.assertRaises(AssertionError):p.verify(sql,'after',{'protected':True})
        p.verify(sql,'after',{'protected':True},allow_progress=True)
        active='tasksets'
        with self.assertRaises(AssertionError):p.verify(sql,'after',{'protected':True},allow_progress=True)
        malformed=copy.deepcopy(before);del malformed['counts']['character_enabledtasks']
        with self.assertRaises(AssertionError):release.TaskProjection(malformed,after)

    def test_global_task_rule_failures(self):
        cls=release.runtime_class(object)
        obj=object.__new__(cls);obj.m={'baseline':{'rules':{'unchanged':True}}}
        rows='1\tExpansion:CurrentExpansion\t0\n1\tCharacter:MaxLevel\t50\n1\tTaskSystem:EnableTaskSystem\ttrue\n1\tTaskSystem:RecordCompletedTasks\ttrue'
        obj.sql=lambda q:'1' if q.startswith(('SELECT ruleset_id FROM','SELECT DISTINCT ruleset')) else rows
        obj.assert_task_rules({'unchanged':True})
        for result in ('',rows.replace('true','false'),rows.replace('CurrentExpansion\t0','CurrentExpansion\t1'),rows.replace('MaxLevel\t50','MaxLevel\t60')):
            obj.sql=lambda q,v=result:'1' if q.startswith(('SELECT ruleset_id FROM','SELECT DISTINCT ruleset')) else v
            with self.assertRaises((AssertionError,KeyError)):obj.assert_task_rules({'unchanged':True})
        with self.assertRaises(AssertionError):obj.assert_task_rules({'changed':True})

    def test_payload_directory_mode_probe_rejects_inaccessible_or_changed_modes(self):
        import hashlib
        from unittest.mock import patch
        import stat
        class FakePath:
            def __init__(self,path):self.path=str(path)
            def __truediv__(self,name):return FakePath(self.path+'/'+name)
            def stat(self):
                return type('Stat',(),{'st_mode':modes[self.path]})()
            def read_bytes(self):
                if not modes['/opt/nightcap/personal-era'] & 0o001:raise PermissionError('No runtime traversal')
                return b'payload'
        modes={'/opt/nightcap/personal-era':0o755,'/opt/nightcap/personal-era/personal_era.pl':0o644,'/opt/nightcap/personal-era/The_Ancient_Chronicler.pl':0o644,'/opt/nightcap/bin/zone':0o755}
        with patch('pathlib.Path',FakePath),patch('builtins.print'):
            exec(release.PAYLOAD_MODE_PROBE,{})
            for name in modes:
                original=modes[name];modes[name]=0o644 if original==0o755 else 0o755
                with self.assertRaises(AssertionError):exec(release.PAYLOAD_MODE_PROBE,{})
                modes[name]=original
        dockerfile=release.image_dockerfile('fixture:base','1000:1000')
        self.assertIn('USER 0\nRUN chmod 0755 /opt/nightcap/personal-era\nUSER 1000:1000\n',dockerfile)
        for user in ('','root\nRUN bad','1000;bad'):
            with self.assertRaises(AssertionError):release.image_dockerfile('fixture:base',user)

    def test_offline_predecessor_capsule_authenticates_remote_helpers(self):
        import predecessor,base64,hashlib
        temporary=tempfile.TemporaryDirectory();self.addCleanup(temporary.cleanup)
        stage=Path(temporary.name);helper=b'approved remote helper\r\n'
        h=lambda raw:hashlib.sha256(raw).hexdigest()
        m={'kind':'raid-art-20261208','environment':'production','source':'source','header':'header','plan':'plan','files':{},'helpers':{'/remote/only/helper.py':h(helper)},'binaries':{'zone':'zone'}}
        mraw=json.dumps(m).encode();(stage/'manifest.json').write_bytes(mraw);pin=h(mraw)
        p={'status':'PASS','manifest':pin,'image':'image','rehearsal':{'items_sha256':'cache'},'baseline':{'cache':{'items':'old','spells':'spells'},'binaries':{'zone':'old'}}}
        d={'status':'PASS','source':'source','image':'image'}
        praw,draw=json.dumps(p).encode(),json.dumps(d).encode()
        independent={'status':'PASS','manifest':pin,'source':'source','image':'image','prepared_sha256':h(praw),'deployed_sha256':h(draw),'admission':'open','header':'header','plan':'plan','workers':[[n,'ticks','zone'] for n in range(12)],'cache':{'items':'cache','spells':'spells'},'started':'started'}
        capsule={'receipts':{n:base64.b64encode(raw).decode() for n,raw in {'manifest.json':mraw,'prepared.json':praw,'deployed.json':draw,'independent-verified.json':json.dumps(independent).encode(),'verified-closed.json':json.dumps({'started':'started'}).encode()}.items()},'helpers':{'/remote/only/helper.py':base64.b64encode(helper).decode()}}
        self.assertEqual(predecessor.authenticate(stage,pin,capsule)[2],independent)
        capsule['helpers']['/remote/only/helper.py']=base64.b64encode(b'tampered').decode()
        with self.assertRaises(AssertionError):predecessor.authenticate(stage,pin,capsule)
        capsule['helpers']={}
        with self.assertRaises(AssertionError):predecessor.authenticate(stage,pin,capsule)

    def test_production_activation_requires_reviewed_local_pair_and_main(self):
        from unittest.mock import patch
        import promotion
        # Fail before any runtime interaction when main/local evidence is absent.
        class Minimal:
            m={'environment':'production','source':'a'*40,'files':{'local-validation.json':'b'*64}}
        rt=Minimal();temporary=tempfile.TemporaryDirectory();self.addCleanup(temporary.cleanup);rt.stage=Path(temporary.name)
        (rt.stage/'local-validation.json').write_text('{}')
        auth={'status':'PASS','source':'a'*40,'environment':'production','local_validation_sha256':'b'*64}
        with patch.object(promotion,'validate_pair',return_value={'status':'PASS'}):
            with self.assertRaises(KeyError):release.activate(rt,None,{},auth,None,None)
        auth['main']='bad'
        with patch.object(promotion,'validate_pair',return_value={'status':'PASS'}):
            with self.assertRaises(AssertionError):release.activate(rt,None,{},auth,None,None)
        auth['main']='c'*40;auth['local_validation_sha256']='wrong'
        with self.assertRaises(AssertionError):release.activate(rt,None,{},auth,None,None)

    def test_production_volume_write_is_stopped_and_exact_existing_volume(self):
        cls=release.runtime_class(object);obj=object.__new__(cls);obj.local=False
        calls=[]
        obj.assert_stopped=lambda:calls.append('stopped')
        obj.state=lambda:{'Id':'container123','Image':'sha256:baseline'}
        obj.command=lambda *args:calls.append(args) or b'{}'
        self.assertEqual(obj.volume_command('probe code'),b'{}')
        self.assertEqual(calls[0],'stopped')
        self.assertEqual(calls[1],('docker','run','--rm','--network','none','--user','0','--volumes-from','container123:rw','--entrypoint','python3','sha256:baseline','-c','probe code'))
        obj.assert_stopped=lambda:(_ for _ in ()).throw(AssertionError('running'))
        with self.assertRaises(AssertionError):obj.volume_command('never executed')
        self.assertEqual(len(calls),2)

    def test_static_codegen_supporting_probe_is_required_and_raw_pinned(self):
        import package
        temporary=tempfile.TemporaryDirectory();self.addCleanup(temporary.cleanup)
        stage=Path(temporary.name);receipt=stage/'build.json'
        review={'units':{'aa':{'outcome':'REVIEWED_STATIC_CODEGEN'}}}
        with self.assertRaisesRegex(AssertionError,'supporting evidence'):
            package.supporting_evidence(review,receipt)
        probe=stage/'actual-probe.bin';probe.write_bytes(b'\x00\xff\r\nactual initialized data')
        review['supporting_evidence']={'actual-probe.bin':release.sha(probe)}
        self.assertEqual(package.supporting_evidence(review,receipt),{'actual-probe.bin':probe})
        probe.write_bytes(b'\x00\xff\nactual initialized data')
        with self.assertRaises(AssertionError):package.supporting_evidence(review,receipt)
        probe.unlink()
        with self.assertRaises(AssertionError):package.supporting_evidence(review,receipt)
        review['supporting_evidence']={'../outside':'a'*64}
        with self.assertRaises(AssertionError):package.supporting_evidence(review,receipt)

    def test_native_source_binding_reproduces_patch_and_rejects_tampering(self):
        import difflib
        import hashlib
        import package
        from unittest.mock import patch
        temporary=tempfile.TemporaryDirectory();self.addCleanup(temporary.cleanup)
        stage=Path(temporary.name);source='a'*40
        h=lambda raw:hashlib.sha256(raw).hexdigest()
        before=b'int old_value = 1;\n';after=b'int old_value = 1;\nint personal_gate = 2;\n'
        def save(name,raw):
            path=stage/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw);return h(raw)
        proof={'source_base_ref':package.SOURCE_BASE,'replaced_units':{},'added_units':{},'header_inputs':{}}
        review={'status':'PASS','units':{}};pre={'status':'PASS_BY_REVIEW','units':{}}
        for unit in package.REPLACED:
            delta=''.join(difflib.unified_diff(before.decode().splitlines(True),after.decode().splitlines(True),fromfile='a/zone/'+unit+'.cpp',tofile='b/zone/'+unit+'.cpp')).encode()
            row={'source_before_file':'before/'+unit+'.cpp','source_before':save('before/'+unit+'.cpp',before),'source_after_file':'after/'+unit+'.cpp','source_after':save('after/'+unit+'.cpp',after),'patch_file':'patches/'+unit+'.patch','patch_sha256':save('patches/'+unit+'.patch',delta),'reviewed_repo_source_sha256':h(after),'reviewed_repo_delta_sha256':h(delta),'before_sha256':'b'*64,'transplant_review_file':'transplant-review.json'}
            proof['replaced_units'][unit]=row
            review['units'][unit]={k:row[k] for k in ('source_before','source_after','patch_sha256','reviewed_repo_delta_sha256')}
            comparison=unit+'-comparison.txt'
            pre['units'][unit]={'shipping_object_sha256':'b'*64,'preimage_object_sha256':'c'*64,'comparison_file':comparison,'comparison_sha256':save(comparison,b'all functions exact'),'outcome':'EXACT_FUNCTIONS','notes':'Fixture comparison'}
        review_pin=save('transplant-review.json',json.dumps(review).encode())
        for row in proof['replaced_units'].values():row['transplant_review_sha256']=review_pin
        pre_pin=save('preimage-review.json',json.dumps(pre).encode());proof.update(preimage_review_file='preimage-review.json',preimage_review_sha256=pre_pin)
        newpaths={'server-mods/code/zone/nightcap_progression.cpp','server-mods/code/zone/nightcap_progression.h','server-mods/code/common/personal_era_policy.h'}
        proof['new_source_inputs']={p:h(after) for p in newpaths}
        proof['header_inputs']={p:h(after) for p in newpaths if p.endswith('.h')}
        proof['added_units']['nightcap_progression']={'source_file':'new/module.cpp','source_sha256':save('new/module.cpp',after)}
        def git_show(command,**kwargs):
            self.assertEqual(command[:2],['git','show'])
            return before if command[2].startswith(package.SOURCE_BASE+':') else after
        with patch.object(package,'ZONING_BASE_SHA256',h(before)),patch.object(package.subprocess,'check_output',side_effect=git_show):
            package.validate_sources(proof,stage/'build.json',source,review_pin,pre_pin)
            proof['header_inputs']['server-mods/code/common/personal_era_policy.h']='0'*64
            with self.assertRaises(AssertionError):package.validate_sources(proof,stage/'build.json',source,review_pin,pre_pin)
            proof['header_inputs']['server-mods/code/common/personal_era_policy.h']=h(after)
            (stage/'patches/aa.patch').write_bytes(b'tampered')
            with self.assertRaises(AssertionError):package.validate_sources(proof,stage/'build.json',source,review_pin,pre_pin)

    def test_native_input_set_cannot_hide_an_extra_change(self):
        import package
        temporary=tempfile.TemporaryDirectory();self.addCleanup(temporary.cleanup)
        zone=Path(temporary.name)/'zone';zone.write_bytes(b'candidate')
        left={f'keep{i}.o':'a'*64 for i in range(136)}
        right=dict(left);replaced={}
        for name in package.REPLACED:
            left['old/'+name+'.o']='b'*64;right['new/'+name+'.o']='c'*64
            replaced[name]={'before_object':'old/'+name+'.o','after_object':'new/'+name+'.o','before_sha256':'b'*64,'after_sha256':'c'*64,'patch_sha256':'d'*64}
        right['new/nightcap_progression.o']='e'*64
        proof=dict(status='PASS',target='local',baseline='f'*64,zone=release.sha(zone),exact_baseline_reproduced=True,baseline_link_inputs=left,link_inputs=right,retained_inputs=136,replaced_units=replaced,added_units={'nightcap_progression':{'object':'new/nightcap_progression.o','sha256':'e'*64}},dependencies='PASS',missing_config_smoke='PASS before DB',strip_proof={'pass':True},header_inputs={'x':'y'},compile_commands=['compile'],link_command='link')
        current={'environment':'local','current':{'binaries':{'zone':'f'*64}}}
        package.validate_native(proof,current,zone)
        right['keep0.o']='9'*64
        with self.assertRaises(AssertionError):package.validate_native(proof,current,zone)


if __name__ == '__main__':
    unittest.main()
