"""Offline release-evidence gates; never reads or writes runtime receipts."""
import copy
import importlib.util
import hashlib
import io
import json
from pathlib import Path
import tempfile
import tarfile
import unittest
from unittest.mock import patch

import verify_prepare_retry_v7 as retry

SPEC = importlib.util.spec_from_file_location('finalize_evidence', Path(__file__).with_name('finalize_evidence.py'))
m = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(m)


def receipts():
    check = dict(schema=51, content=671)
    cache = dict(records=324798, changed=216965, unchanged=107833,
                 native_contract=dict(status='PASS', dungeon=441, lantern=128, item_size=1332),
                 checks_before=check,
                 timings=[dict(action=a, checks=check) for a in ['forward', 'forward', 'rollback', 'forward']])
    local = dict(result='PASS', workers=12, admission_open=True, errors=dict(native=0, quest=0, database=0), source=m.DELTA, cache=cache)
    local['native_user_probe_source'] = 'docs/items/stat-rounding-20261205/native_world_probe.py'
    for key in ('native_user_probe_sha256', 'continuation_v2_manifest_sha256', 'continuation_v2_terminal_sha256', 'continuation_v2_helper_sha256'):
        local[key] = 'a'*64
    prod = copy.deepcopy(local)
    prod.update(gateway_open=True, manifest_sha256='a'*64, main='b'*40,
                source_provenance=dict(rounding_delta_source=m.DELTA, baseline_source=m.AA_SOURCE,
                    baseline_evidence_source=m.AA_EVIDENCE, packaging_source=m.PACKAGING, capture_source='c'*40),
                source_semantics='source identifies reviewed rounding delta; baseline_source identifies retained AA native base',
                aa_catalog_preservation=dict(status='PASS'))
    prod['cache'].update(records=324799, unchanged=107834)
    prepared = dict(prepared=True, result='PASS', manifest_sha256=prod['manifest_sha256'],
                    rehearsal=copy.deepcopy(prod['cache']), source_provenance=copy.deepcopy(prod['source_provenance']))
    suffixes = []
    for profile in ['aug-palwar', 'aug-palwarwiz', 'war-clr-wiz']:
        suffixes.append(profile+'-direct')
        for mode in ['sustain'] if profile == 'aug-palwar' else ['sustain', 'blaze']:
            suffixes.extend(profile+'-'+mode+'-'+str(seed) for seed in range(1, 4))
    matrix = dict(status='PASS', complete=True, expected_count=36, count=36,
                  cases=[arm+'-'+s for arm in ['before', 'after'] for s in suffixes],
                  baseline_zone=m.AA_ZONE, build_receipt_sha256='d'*64,
                  diagnostic_zone_sha256='e'*64, selected_input_sha256='f'*64)
    build = dict(status='PASS', wrong_directory_refused=True, baseline_zone=m.AA_ZONE, diagnostic_zone='e'*64)
    return local, prod, prepared, matrix, build, 'd'*64


def bound_receipts():
    local,prod,_,matrix,_,_=receipts()
    local['manifest_sha256']='8'*64
    local['binaries']={'zone':'local-zone','world':'local-world','shared_memory':'local-loader'}
    lm={'source':m.DELTA,'baseline':{'binaries':dict(local['binaries'])},'binaries':{'zone':'local-zone'}}
    baseline=dict(image=m.aa_baseline.IMAGE,restarts=0,binaries=dict(m.aa_baseline.BINARIES),
        cache=dict(m.aa_baseline.CACHE),runtime=dict(m.aa_baseline.RUNTIME),
        publication={'channels':{'channel.json':m.aa_baseline.CHANNEL}})
    pm=dict(source=m.DELTA,baseline=baseline,binaries={'zone':'paired-zone'},
        source_provenance=copy.deepcopy(prod['source_provenance']),
        files={'native_world_probe.py':'a'*64,'baseline-capture.json':'1'*64,'preimages.json.gz':'2'*64})
    prod['binaries']=dict(baseline['binaries'],**pm['binaries'])
    aa=dict(baseline_sha256='1'*64,preimages_sha256='2'*64,
        provenance=m.aa_baseline.provenance(prod['source_provenance']['capture_source']),
        tables={name:{'row_count':1,'rows_sha256':'b'*64,'schema_sha256':'c'*64} for name in ('aa_ability','aa_ranks','aa_rank_effects','aa_rank_prereqs')})
    prod['aa_catalog_preservation']=dict(status='PASS',manifest_sha256=prod['manifest_sha256'],tables=copy.deepcopy(aa['tables']))
    selected={'builds':[dict(profile=p,classes=classes,level=50,aa_budget=200) for p,classes in (
        ('aug-palwar',[3,1]),('aug-palwarwiz',[3,1,12]),('war-clr-wiz',[1,2,12]))]}
    analysis=dict(encounters=[{'case':case} for case in matrix['cases'] if not case.endswith('-direct')],
        direct=[dict(profile=b['profile'],spells_before=[dict(spell_id=15,raw_cast_ms=100,raw_mana=50,mean=600)],
            spells_after=[dict(spell_id=15,raw_cast_ms=100,raw_mana=50,mean=610)]) for b in selected['builds']])
    matrix['analysis_sha256']='7'*64
    matrix['case_hashes']={case:{'input_sha256':hashlib.sha256((case+'input').encode()).hexdigest(),
                               'output_sha256':hashlib.sha256((case+'output').encode()).hexdigest()} for case in matrix['cases']}
    controlled=dict(status='PASS',wrong_directory_refused=True,baseline_zone=m.AA_ZONE,diagnostic_zone='9'*64)
    rows=[]
    for arm in ('before','after'):
        for profile in ('aug-palwarwiz','war-clr-wiz'):
            case=arm+'-'+profile+'-mana-blaze';mana=1000 if arm=='before' else 1200
            rows.append(dict(case=case,profile=profile,aa_spent=200,max_mana=mana,mana_spent=mana*40//100,
                damage=(mana*40//100)*48//10,begin_ms=0,landing_ms=1000,raw_cast_ms=1000,
                input_sha256=hashlib.sha256((case+'input').encode()).hexdigest(),
                output_sha256=hashlib.sha256((case+'output').encode()).hexdigest()))
    blaze=dict(status='PASS',complete=True,native_damage_landed=True,count=4,expected_count=4,
        cases=[row['case'] for row in rows],rows=rows,matrix_receipt_sha256='3'*64,
        controlled_build_receipt_sha256='4'*64,baseline_zone=m.AA_ZONE,diagnostic_zone_sha256='9'*64)
    hashes=copy.deepcopy(matrix['case_hashes'])
    hashes.update({row['case']:{key:row[key] for key in ('input_sha256','output_sha256')} for row in rows})
    resolution={key:local[key] for key in ('native_user_probe_sha256','native_user_probe_source',
        'continuation_v2_manifest_sha256','continuation_v2_terminal_sha256','continuation_v2_helper_sha256')}
    evidence=dict(local_manifest=lm,local_manifest_sha256=local['manifest_sha256'],production_manifest=pm,
        production_manifest_sha256=prod['manifest_sha256'],native_user_probe_sha256='a'*64,
        local_resolution=resolution,aa_catalog=aa,selected=selected,selected_sha256=matrix['selected_input_sha256'],
        analysis=analysis,analysis_sha256='7'*64,matrix_sha256='3'*64,controlled_build=controlled,
        controlled_build_sha256='4'*64,blaze=blaze,case_hashes=hashes)
    return local,prod,matrix,evidence


class BindingTests(unittest.TestCase):
    def test_exact_artifact_bindings(self):
        m.validate_bindings(*bound_receipts())

    def test_rejects_changed_runtime_probe_or_native_binaries(self):
        mutations=[(0,lambda r:r.update(native_user_probe_sha256='9'*64)),
                   (0,lambda r:r.update(continuation_v2_terminal_sha256='9'*64)),
                   (1,lambda r:r['binaries'].update(world='wrong')),
                   (1,lambda r:r['binaries'].update(shared_memory='wrong')),
                   (3,lambda r:r.update(native_user_probe_sha256='9'*64))]
        for index,mutate in mutations:
            with self.subTest(index=index,mutate=mutate):
                args=list(bound_receipts());mutate(args[index])
                with self.assertRaises(AssertionError):m.validate_bindings(*args)

    def test_rejects_status_only_aa_proof_or_catalog_drift(self):
        mutations=[(1,lambda r:r.update(aa_catalog_preservation={'status':'PASS'})),
                   (1,lambda r:r['aa_catalog_preservation'].update(manifest_sha256='9'*64)),
                   (1,lambda r:r['aa_catalog_preservation']['tables']['aa_ranks'].update(row_count=2)),
                   (3,lambda r:r['aa_catalog'].update(preimages_sha256='9'*64))]
        for index,mutate in mutations:
            with self.subTest(index=index,mutate=mutate):
                args=list(bound_receipts());mutate(args[index])
                with self.assertRaises(AssertionError):m.validate_bindings(*args)

    def test_rejects_unbound_matrix_inputs_analysis_or_archive(self):
        mutations=[(2,lambda r:r.update(selected_input_sha256='9'*64)),
                   (2,lambda r:r.update(analysis_sha256='9'*64)),
                   (2,lambda r:r['case_hashes'][r['cases'][0]].update(output_sha256='9'*64)),
                   (3,lambda r:r['selected']['builds'][0].update(profile='unexpected')),
                   (3,lambda r:r['analysis']['direct'][0]['spells_after'][0].update(mean=1))]
        for index,mutate in mutations:
            with self.subTest(index=index,mutate=mutate):
                args=list(bound_receipts());mutate(args[index])
                with self.assertRaises(AssertionError):m.validate_bindings(*args)

    def test_rejects_unlanded_or_unbound_controlled_blaze(self):
        mutations=[lambda r:r['blaze'].update(native_damage_landed=False),
                   lambda r:r['blaze'].update(matrix_receipt_sha256='9'*64),
                   lambda r:r['blaze'].update(controlled_build_receipt_sha256='9'*64),
                   lambda r:r['controlled_build'].update(wrong_directory_refused=False),
                   lambda r:r['blaze']['rows'][0].update(damage=1),
                   lambda r:r['blaze']['rows'][0].update(mana_spent=1),
                   lambda r:r['blaze']['rows'][0].update(output_sha256='9'*64),
                   lambda r:r['blaze']['rows'].pop()]
        for mutate in mutations:
            with self.subTest(mutate=mutate):
                args=list(bound_receipts());mutate(args[3])
                with self.assertRaises(AssertionError):m.validate_bindings(*args)

    def test_archive_hashes_actual_members_and_refuses_missing_duplicate_or_links(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'results.tar.gz'
            def write(mode):
                with tarfile.open(path,'w:gz') as tar:
                    for name in ('results/case.input.json','results/case.json'):
                        if mode=='missing' and name.endswith('.input.json'):continue
                        data=name.encode();member=tarfile.TarInfo(name);member.size=len(data)
                        if mode=='link':member.type=tarfile.SYMTYPE;member.linkname='/private';member.size=0
                        tar.addfile(member,io.BytesIO(data) if member.isfile() else None)
                    if mode=='duplicate':tar.addfile(member,io.BytesIO(data))
            write('valid');actual=m.archive_hashes(path,{'case'})
            self.assertEqual(actual['case']['output_sha256'],hashlib.sha256(b'results/case.json').hexdigest())
            for mode in ('missing','duplicate','link'):
                write(mode)
                with self.subTest(mode=mode),self.assertRaises(AssertionError):m.archive_hashes(path,{'case'})

    def test_completed_public_native_export_when_available(self):
        # Runtime summaries here remain synthetic. This checks only the real
        # exported native schemas/hashes against the finalizer, not deployment.
        folder=Path(__file__).parent/'balance/current-aa'
        archive=m.ROOT/'artifacts/stat-rounding-20261205/balance/current-aa/native-results.tar.gz'
        if not (folder/'export-result.json').exists() or not archive.exists():
            self.skipTest('Completed public native export not available')
        exported=m.read(folder/'export-result.json')
        self.assertEqual(m.sha(archive),exported['archive_sha256'])
        self.assertEqual(archive.stat().st_size,exported['archive_bytes'])
        for name,pin in exported['files'].items():self.assertEqual(m.sha(folder/name),pin)
        local,prod,_,e=bound_receipts();matrix=m.read(folder/'matrix-result.json')
        e.update(selected=m.read(folder/'selected.json'),selected_sha256=m.sha(folder/'selected.json'),
            analysis=m.read(folder/'analysis.json'),analysis_sha256=m.sha(folder/'analysis.json'),
            matrix_sha256=m.sha(folder/'matrix-result.json'),blaze=m.read(folder/'mana-blaze-result.json'),
            controlled_build=m.read(folder/'controlled-build-result.json'),
            controlled_build_sha256=m.sha(folder/'controlled-build-result.json'))
        e['case_hashes']=m.archive_hashes(archive,set(matrix['cases'])|set(e['blaze']['cases']))
        m.validate_bindings(local,prod,matrix,e)


class RetryTests(unittest.TestCase):
    def fixture(self):
        def raw(value):return json.dumps(value).encode()
        def digest(value):return hashlib.sha256(value).hexdigest()
        _,prod,status,*_=receipts()
        files=dict(manifest=raw({'source_provenance':prod['source_provenance']}),
            image_built=raw({'image':retry.IMAGE}),original_request=b'original',helper=b'helper',
            failed_log=b'AssertionError: Insufficient measured database/archive headroom\n')
        pins=dict(PIN=digest(files['manifest']),BUILT=digest(files['image_built']),
                  REQUEST=digest(files['original_request']),HELPER=digest(files['helper']))
        files['request']=raw(dict(unit=retry.UNIT,manifest_sha256=pins['PIN'],helper_sha256=pins['HELPER'],
            reviewed_source=m.RETRY_SOURCE,failed_log_sha256=digest(files['failed_log'])))
        files['started']=raw(dict(manifest=pins['PIN'],image_built=pins['BUILT'],original_request=pins['REQUEST'],
            request_sha256=digest(files['request']),helper_sha256=pins['HELPER']))
        files['prepared']=raw(dict(manifest=pins['PIN'],image=retry.IMAGE,rehearsal=prod['cache'],storage={'root_free':123}))
        files['terminal']=raw(dict(status='PASS',prepared_sha256=digest(files['prepared']),manifest=pins['PIN'],image=retry.IMAGE))
        prod.update(image=retry.IMAGE,manifest_sha256=pins['PIN'])
        status.update(manifest_sha256=pins['PIN'],storage={'root_free':123},retry_verifier_sha256=m.RETRY_VERIFIER)
        with patch.multiple(retry,**pins):status['retry_resolution']=retry.verify(files)
        prod.update(retry_verifier_sha256=m.RETRY_VERIFIER,retry_resolution=copy.deepcopy(status['retry_resolution']))
        return prod,status,files,pins

    def validate(self,args):
        prod,status,files,pins=args
        with patch.multiple(retry,**pins),patch.object(m,'RETRY_HELPER',pins['HELPER']):
            return m.validate_retry(prod,status,files,retry.verify)

    def test_exact_retry_file_bytes_and_summary_pass(self):
        args=self.fixture()
        self.assertEqual(self.validate(args),args[1]['retry_resolution'])

    def test_retry_summary_drift_or_status_only_proof_refused(self):
        changes=[lambda x:x[1].update(retry_resolution={'status':'PASS'}),
            lambda x:x[1].update(retry_verifier_sha256='0'*64),
            lambda x:x[1]['retry_resolution'].update(prepared_sha256='0'*64),
            lambda x:x[1]['storage'].update(root_free=999),
            lambda x:x[0].update(image='wrong'),
            lambda x:x[0].update(manifest_sha256='0'*64),
            lambda x:x[0].update(retry_verifier_sha256='0'*64),
            lambda x:x[0]['retry_resolution'].update(prepared_sha256='0'*64),
            lambda x:x[0].update(retry_resolution={'status':'PASS'})]
        for change in changes:
            args=self.fixture();change(args)
            with self.subTest(change=change),self.assertRaises(AssertionError):self.validate(args)

    def test_every_retry_file_is_authenticated(self):
        for key in self.fixture()[2]:
            args=self.fixture()
            if key in ('started','terminal'):
                value=json.loads(args[2][key]);value['manifest']='wrong';args[2][key]=json.dumps(value).encode()
            else:args[2][key]+=b' '
            with self.subTest(key=key),self.assertRaises(AssertionError):self.validate(args)

    def test_different_reviewed_source_even_with_consistent_chain_refused(self):
        args=self.fixture();prod,status,files,pins=args
        request=json.loads(files['request']);request['reviewed_source']='a'*40;files['request']=json.dumps(request).encode()
        started=json.loads(files['started']);started['request_sha256']=hashlib.sha256(files['request']).hexdigest()
        files['started']=json.dumps(started).encode()
        with patch.multiple(retry,**pins):status['retry_resolution']=retry.verify(files)
        prod['retry_resolution']=copy.deepcopy(status['retry_resolution'])
        with self.assertRaises(AssertionError):self.validate(args)

    def test_failed_or_missing_terminal_refused(self):
        args=self.fixture();args[2].pop('terminal')
        with self.assertRaises(AssertionError):self.validate(args)
        args=self.fixture();terminal=json.loads(args[2]['terminal']);terminal['status']='FAIL';args[2]['terminal']=json.dumps(terminal).encode()
        with self.assertRaises(AssertionError):self.validate(args)

    def test_reviewed_retry_must_be_ancestor_of_verified_production_main(self):
        root=Path('checkout');main='b'*40
        with patch.object(m.subprocess,'run') as run:
            run.return_value.returncode=0;m.require_retry_ancestor(root,main)
            run.assert_called_once_with(['git','merge-base','--is-ancestor',m.RETRY_SOURCE,main],cwd=root,capture_output=True,timeout=30)
            for code in (1,128):
                run.return_value.returncode=code
                with self.subTest(code=code),self.assertRaises(AssertionError):m.require_retry_ancestor(root,main)


class IndependentProofTests(unittest.TestCase):
    def fixture(self):
        _,prod,_,bindings=bound_receipts()
        manifest=bindings['production_manifest']
        manifest['files'].update({'item_stat_rounding.py':'1'*64,'preimages.json.gz':'2'*64})
        manifest['helpers']={m.HISTORICAL_PATH:m.HISTORICAL_FILES['rollout.py']}
        retry=dict(manifest_sha256=prod['manifest_sha256'],prepared_sha256='3'*64)
        source=b'# Reviewed read-only verifier\n';prod['verification_source']='4'*40
        checks=dict(schema=51,content=671,native_storage=dict(innodb_tables=15,triggers=0,minimum_group_concat=4096),
                    lantern=dict(items=128,tasks=16,task_activities=64,npc_types=19))
        prod['cache']['timings'][-1]['checks']=copy.deepcopy(checks)
        prod['independent_verification']=dict(status='PASS',workers=12,manifest_sha256=prod['manifest_sha256'],
            adapter_sha256=hashlib.sha256(source).hexdigest(),prepared_sha256=retry['prepared_sha256'],deployed_sha256='5'*64,
            policy_sha256=manifest['files']['item_stat_rounding.py'],preimages_sha256=manifest['files']['preimages.json.gz'],
            historical_sources=copy.deepcopy(m.HISTORICAL_FILES),
            historical_guard=dict(items=232,zones=56,changed_items=230,changed_stat_fields=839,projection_sha256='6'*64),
            contracts=checks,aa_catalog_preservation=copy.deepcopy(prod['aa_catalog_preservation']),
            started='2026-12-05T22:00:00.000000000Z',scope='Read-only exact after-state verification; no lifecycle action',
            original_failure=dict(path=m.HISTORICAL_PATH,function='owned(True)',message='Exact augment/config preimage or afterimage drift'))
        return prod,manifest,retry,source,source

    def test_complete_independent_proof(self):
        m.validate_independent(*self.fixture())

    def test_missing_or_mismatched_independent_proof_refused(self):
        changes=[lambda p:p.pop('independent_verification'),
            lambda p:p.update(verification_source='uncommitted'),
            lambda p:p['independent_verification'].update(status='FAIL'),
            lambda p:p['independent_verification'].update(workers=11),
            lambda p:p['independent_verification'].update(manifest_sha256='0'*64),
            lambda p:p['independent_verification'].update(adapter_sha256='0'*64),
            lambda p:p['independent_verification'].update(prepared_sha256='0'*64),
            lambda p:p['independent_verification'].update(deployed_sha256=''),
            lambda p:p['independent_verification'].update(policy_sha256='0'*64),
            lambda p:p['independent_verification'].update(preimages_sha256='0'*64),
            lambda p:p['independent_verification']['historical_guard'].update(items=231),
            lambda p:p['independent_verification']['historical_guard'].update(zones=55),
            lambda p:p['independent_verification']['historical_guard'].update(changed_items=229),
            lambda p:p['independent_verification']['historical_guard'].update(changed_stat_fields=838),
            lambda p:p['independent_verification']['historical_sources'].update(**{'rollout.py':'0'*64}),
            lambda p:p['independent_verification']['contracts'].update(content=613),
            lambda p:p['independent_verification']['contracts']['lantern'].update(items=127),
            lambda p:p['independent_verification']['aa_catalog_preservation'].update(status='FAIL'),
            lambda p:p['independent_verification'].update(started='')]
        for change in changes:
            args=self.fixture();change(args[0])
            with self.subTest(change=change),self.assertRaises((AssertionError,KeyError)):m.validate_independent(*args)

    def test_recorded_commit_bytes_and_current_verifier_must_match(self):
        args=list(self.fixture());args[-1]=b'# Different committed source\n'
        with self.assertRaises(AssertionError):m.validate_independent(*args)
        args=list(self.fixture());args[-2]=b'# Changed current source\n'
        with self.assertRaises(AssertionError):m.validate_independent(*args)

    def test_loader_uses_recorded_revision_and_exact_current_bytes(self):
        prod,manifest,retry,source,_=self.fixture()
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);path=root/m.ADAPTER_PATH;path.parent.mkdir(parents=True);path.write_bytes(source)
            with patch.object(m.subprocess,'check_output',return_value=source) as git:
                m.load_independent(root,prod,manifest,retry)
                git.assert_called_once_with(['git','show',prod['verification_source']+':'+m.ADAPTER_PATH],cwd=root,timeout=30)

    def test_main_requires_independent_gate_before_rendering(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);report=root/'balance/current-aa/RESULTS.md';report.parent.mkdir(parents=True);report.write_text('Scope')
            with patch.object(m,'HERE',root),patch.object(m,'ROOT',root),patch.object(m,'read',return_value={}),\
                 patch.object(m,'sha',return_value='a'*64),patch.object(m,'validate'),patch.object(m,'validate_blaze'),\
                 patch.object(m,'load_bindings',return_value={'production_manifest':{}}),patch.object(m,'validate_bindings'),\
                 patch.object(m,'load_retry',return_value={}),patch.object(m,'load_independent',side_effect=AssertionError('Rejected proof')) as gate,\
                 patch.object(m,'render') as render:
                with self.assertRaisesRegex(AssertionError,'Rejected proof'):m.main()
                gate.assert_called_once_with(root,{},{},{})
                render.assert_not_called()


class EvidenceTests(unittest.TestCase):
    def test_reviewed_passage_replacement_rejects_unreviewed_or_duplicate_input(self):
        self.assertEqual(m.reviewed_replacement('old','old','new'),'new')
        self.assertEqual(m.reviewed_replacement('new','old','new'),'new')
        for text in ('unknown','old old','new new'):
            with self.subTest(text=text),self.assertRaises(AssertionError):m.reviewed_replacement(text,'old','new')

    def test_actual_readme_and_milestone_finalize_without_stale_claims(self):
        readme=m.finalized_readme((m.HERE/'README.md').read_text(encoding='utf8'))
        report=m.finalized_milestone((m.ROOT/'docs/milestones/phase-20261205-item-stat-rounding-report.md').read_text(encoding='utf8'))
        for stale in ('Candidate; not deployed.','held on test','Initial test hold','first test activation',
                      'recovery restores','required before promotion','eventual recovery/deployment'):
            self.assertNotIn(stale,readme)
        for expected in ('Initial LocalDev hold','recovery restored','completed independent runtime verification',
                         'Player acceptance remains open'):
            self.assertIn(expected,readme)
        for stale in ('The candidate changes216965of269661','Each cache checks','Source is on dev/test'):
            self.assertNotIn(stale,report)
        for expected in ('269,661 eligible LocalDev','269,662 on production','324,798 cache records (107,833 unchanged)',
                         'production verified 324,799','107,834 unchanged','420 pre-AA','36-case current-AA',
                         'four controlled Mana Blaze','No full-build parity or human QA claim'):
            self.assertIn(expected,report)
        self.assertEqual(m.finalized_readme(readme),readme)
        self.assertEqual(m.finalized_milestone(report),report)

    def test_controlled_blaze_requires_complete_landed_bound_pairs(self):
        cases=[arm+'-'+profile+'-mana-blaze' for arm in ('before','after') for profile in ('aug-palwarwiz','war-clr-wiz')]
        result=dict(status='PASS',complete=True,native_damage_landed=True,cases=cases,count=4,expected_count=4,
                    matrix_receipt_sha256='a'*64,controlled_build_receipt_sha256='b'*64,
                    baseline_zone=m.AA_ZONE,diagnostic_zone_sha256='c'*64)
        build=dict(status='PASS',baseline_zone=m.AA_ZONE,diagnostic_zone='c'*64)
        m.validate_blaze(result,build,'a'*64,'b'*64)
        for key,value in [('native_damage_landed',False),('complete',False),('matrix_receipt_sha256','d'*64),
                          ('controlled_build_receipt_sha256','d'*64),('diagnostic_zone_sha256','d'*64),('count',3),
                          ('cases',[cases[0]]*4)]:
            changed=copy.deepcopy(result);changed[key]=value
            with self.subTest(key=key),self.assertRaises(AssertionError):m.validate_blaze(changed,build,'a'*64,'b'*64)

    def test_valid_separate_environment_receipts(self):
        m.validate(*receipts())

    def test_rejects_stale_partial_or_unbound_evidence(self):
        mutations = [
            (0, lambda x: x.update(admission_open=False)),
            (0, lambda x: x.update(continuation_v2_terminal_sha256='')),
            (1, lambda x: x['cache'].update(records=324798, unchanged=107833)),
            (1, lambda x: x['aa_catalog_preservation'].update(status='FAIL')),
            (1, lambda x: x['source_provenance'].update(baseline_source=m.DELTA)),
            (2, lambda x: x.update(prepared=False)),
            (2, lambda x: x.update(manifest_sha256='0'*64)),
            (3, lambda x: x.update(complete=False)),
            (3, lambda x: x.update(build_receipt_sha256='0'*64)),
            (3, lambda x: x.update(count=420, expected_count=420)),
            (3, lambda x: x['cases'].__setitem__(0, 'before-wrong-direct')),
            (4, lambda x: x.update(baseline_zone='0'*64)),
            (4, lambda x: x.update(wrong_directory_refused=False)),
        ]
        for index, mutate in mutations:
            with self.subTest(index=index, mutation=mutate):
                args = list(receipts()); mutate(args[index])
                with self.assertRaises(AssertionError): m.validate(*args)

    def test_named_section_preserves_aa_and_is_idempotent(self):
        aa = '# Status\n\n## December 5, 2026 · THJ AA deployed\n\nExact AA evidence.\n\n'
        tail = '## Older release\n\nPreserved.\n'
        original = aa+'## December 5, 2026 · Existing gear rounding candidate\n\nPending.\n\n'+tail
        replacement = '## December 5, 2026 · Existing gear rounding deployed\n\nVerified.'
        actual = m.section(original, m.ROUNDING_HEADING, replacement)
        self.assertTrue(actual.startswith(aa)); self.assertTrue(actual.endswith(tail))
        self.assertEqual(actual, m.section(actual, m.ROUNDING_HEADING, replacement))
        appended = m.section('Existing\n', 'Evidence', '## Evidence\n\nDone.', append=True)
        self.assertEqual(appended, m.section(appended, 'Evidence', '## Evidence\n\nDone.', append=True))

    def test_missing_or_duplicate_section_refused(self):
        for text in ['## Other\n', '## Target\nA\n## Target\nB\n']:
            with self.assertRaises(AssertionError): m.section(text, 'Target', '## Target\nDone')

    def test_main_missing_receipt_does_not_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); sentinel = root/'CHANGES.md'; sentinel.write_text('Untouched')
            with patch.object(m, 'HERE', root), patch.object(m, 'ROOT', root):
                with self.assertRaises(FileNotFoundError): m.main()
            self.assertEqual(sentinel.read_text(), 'Untouched')

    def test_render_all_docs_keeps_aa_and_separates_scope(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); here = root/'docs/items/stat-rounding-20261205'; here.mkdir(parents=True)
            (root/'docs/milestones').mkdir()
            aa = '# Status\n\n## THJ AA deployed\n\nAA evidence stays exact.\n\n'
            rounding = '## December 5, 2026 · Existing gear rounding candidate\n\nPending.\n'
            (root/'CHANGES.md').write_text(aa+rounding, encoding='utf8')
            (root/'docs/status.md').write_text(aa+rounding, encoding='utf8')
            (here/'release-status.json').write_text('{}')
            (here/'README.md').write_text((m.HERE/'README.md').read_text(encoding='utf8'),encoding='utf8')
            (root/'docs/milestones/phase-20261205-item-stat-rounding-report.md').write_text(
                (m.ROOT/'docs/milestones/phase-20261205-item-stat-rounding-report.md').read_text(encoding='utf8'),encoding='utf8')
            local, prod, _, matrix, _, _ = receipts()
            updates = m.render(root, here, local, prod, matrix, dict(dev='a'*40, test='b'*40))
            self.assertEqual(len(updates), 5)
            for path in [root/'CHANGES.md', root/'docs/status.md']:
                self.assertTrue(updates[path].startswith(aa))
                self.assertEqual(path.read_text(encoding='utf8'), aa+rounding)
            report = updates[here/'README.md']
            for phrase in ['v7-prepare', '324,798', '324,799', '420 pre-AA', '36-case current-AA', m.AA_SOURCE, m.DELTA]:
                self.assertIn(phrase, report)
            status = json.loads(updates[here/'release-status.json'])
            self.assertEqual(status['current_aa_native_cases'], 36)
            self.assertNotEqual(status['local_cache'], status['production_cache'])


if __name__ == '__main__':
    unittest.main()
