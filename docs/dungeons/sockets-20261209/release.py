"""Sealed rehearsal and guarded installation through the retained paired runtime."""
import gzip
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import time
import types


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def save(stage,name,value):
    with (stage/name).open('x',encoding='utf8') as stream:
        json.dump(value,stream,indent=2)
        stream.flush()
        os.fsync(stream.fileno())
    if os.name=='posix':
        fd=os.open(stage,os.O_RDONLY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)


def authenticate(stage,pin):
    assert __debug__ and sha(stage/'manifest.json')==pin
    m=read(stage/'manifest.json')
    assert m['kind']=='dungeon-sockets-20261209' and m['environment'] in ('production','local')
    for name,digest in m['files'].items():
        p=stage/name
        assert Path(name).name==name and not p.is_symlink() and sha(p)==digest,name
    for path,digest in m['helpers'].items():
        assert sha(path)==digest
    proof=read(stage/'build.json')
    assert proof['status']=='PASS' and proof['target']==m['environment']
    assert proof['baseline']==m['baseline']['binaries']['zone'] and proof['baseline_reproduced']
    assert proof['zone']==m['files']['zone']==m['binaries']['zone']
    assert proof['cache_validator']==m['files']['cache-validator']
    assert proof['retained_inputs']==144 and proof['progression_parent_reproduced']
    assert m['progression_verified'] and m['predecessor_manifest'] and m['task_outside']
    assert proof['layout']==m['layout'] and proof['header']==m['header']
    return m


def authorization(m,auth):
    assert auth['status']=='PASS' and auth['source']==m['source'] and auth['environment']==m['environment']
    assert 0<=time.time()-auth['captured_unix']<=900
    assert re.fullmatch('[a-f0-9]{40}',auth['test'])
    if m['environment']=='production':
        assert re.fullmatch('[a-f0-9]{40}',auth['main'])
        local=auth['local']
        assert local['status']=='PASS' and local['environment']=='local'
        for field in ('source','header','plan'):
            assert local[field]==m[field]
        assert local['changed']==390 and len(local['workers'])==12


def occupied_sql(ids):
    # An empty slot may previously have held a virtual appearance ornament.
    # Check all six indexed inserts in current, trade and recovery storage.
    queries=[]
    for table in ('inventory','sharedbank','character_pet_armor','nightcap_bazaar_items','starting_items',
                  'character_corpse_items','character_parcels','character_parcels_containers',
                  'trader','object_contents','inventory_snapshots'):
        ident='item_id'
        if table in ('object_contents','inventory_snapshots'):
            ident='itemid'
            fields=[f'augslot{i}' for i in range(1,7)]
        elif table=='character_corpse_items':
            fields=[f'aug_{i}' for i in range(1,7)]
        elif table in ('character_parcels','character_parcels_containers','trader'):
            fields=[f'aug_slot_{i}' for i in range(1,7)]
        else:
            fields=['augment_'+n for n in ('one','two','three','four','five','six')]
        nonempty=' OR '.join(f'COALESCE({k},0)<>0' for k in fields)
        queries.append(f"SELECT '{table}',COUNT(*) FROM {table} WHERE {ident} IN ({ids}) AND ({nonempty})")
    return ' UNION ALL '.join(queries)+';'


def item_runtime(paired, isolated, policy):
    # Only item definitions change. Clone the loader's seven public dependencies,
    # run every item predicate there and keep all 722 checks on the live targets.
    paired.PUBLIC_TABLES=isolated.TABLES
    paired.SCHEMA_ONLY=isolated.SCHEMA_ONLY
    class ItemRuntime(paired.Runtime):
        def contract(self,state='before',sql=None):
            if sql is None:
                import progression_release as progression
                projection=progression.TaskProjection(read(self.stage/'tasks-before.json'),read(self.stage/'tasks-after.json'))
                projection.verify(self.sql,'after',self.m['task_outside'],allow_progress=True)
                return super().contract(state)
            checks=read(self.stage/('runtime-contract-'+state+'.json'))['content']
            checks=[r for r in checks if r['label'].startswith(('items/','compact/items/','vigil/items/'))]
            assert len(checks)==58
            values=sql('START TRANSACTION READ ONLY;\n'+';\n'.join(r['sql'] for r in checks)+';\nROLLBACK;')
            assert values.splitlines()==[r['expected'] for r in checks], 'Fixture item contract drift'
            return dict(item_checks=len(checks))

        def storage(self):
            if self.local:
                return super().storage()
            # Stream the public tables directly. The prior identical 7-table fixture
            # occupied 750 MiB plus a 417 MiB cache. Production reads the old cache
            # in place. Reserve two caches, the full DB, layers and 1 GiB headroom.
            import binary_release
            result=binary_release.runtime_class(paired.Runtime).storage(self)
            result['archive_required']+=2*self.m['cache_bytes']+512*1024**2
            if not (self.stage/'rehearsal.json').exists():
                tables=','.join("'"+t+"'" for t in isolated.TABLES+isolated.SCHEMA_ONLY)
                clone=int(self.sql("SELECT SUM(data_length+index_length) FROM information_schema.tables WHERE table_schema='peq' AND table_name IN ("+tables+")"))
                result['archive_required']+=max(5*clone//2,1280*1024**2)
                result['root_required']=max(result['root_required'],2*clone+1024**3+3*result['zone_bytes']+128*1024**2)
            assert result['archive_free']>=result['archive_required'],result
            assert result['root_free']>=result['root_required'],result
            return result

        def apply(self, action):
            self.assert_stopped()
            # Pre-existing hidden augments must be investigated before exposing
            # sockets. Never allow a live inverse to strand player-owned inserts.
            assert action=='forward', 'Live socket removal requires a separate ownership review'
            ids=','.join(map(str,policy.ids))
            counts=self.sql(occupied_sql(ids)).splitlines()
            assert len(counts)==11 and all(line.endswith('\t0') for line in counts), 'Occupied dungeon sockets require an ownership audit'
            return super().apply(action)
    return ItemRuntime


def batch_checksums(keep):
    # Same EXTENDED checksums as the retained guard, one DB connection.
    def hashes(tables,database='peq'):
        assert database=='peq' and tables and all(re.fullmatch('[a-zA-Z_][a-zA-Z0-9_]*',n) for n in tables)
        result={}
        for line in keep.sql('CHECKSUM TABLE '+','.join('`'+n+'`' for n in sorted(tables))+' EXTENDED;').splitlines():
            name,value=line.split('\t')
            assert name.startswith('peq.') and value.isdigit()
            result[name[4:]]=value
        assert set(result)==set(tables)
        return result
    keep.hashes=hashes


def run(action,pin,prepared_pin=None,auth_pin=None):
    stage=Path(__file__).resolve().parent
    m=authenticate(stage,pin)
    sys.path.insert(0,str(stage))
    import aa_catalog, socket_policy, content, paired_runtime, install_core as core, native_world_probe as native
    import isolated, preservation
    batch_checksums(preservation)
    paired_runtime.cache_check=socket_policy.cache_check
    policy=socket_policy.Policy(stage/'plan.json')
    base=item_runtime(paired_runtime,isolated,policy)
    assert sha(stage/'plan.json')==m['plan']
    for reverse,key in enumerate(('forward','rollback')):
        assert gzip.decompress((stage/(key+'.sql.gz')).read_bytes())==socket_policy.statement(list(policy.rows.values()),reverse).encode()
    def emit(name,value):
        save(stage,name,value)
        print(name,flush=True)
    if m['environment']=='local':
        Runtime=core.runtime_class(base,native,aa_catalog)
        rt=Runtime(stage,m,emit)
    else:
        import historical_guard as hist, production_release as production, item_stat_rounding
        for name,digest in hist.LEGACY_FILES.items():
            assert sha(hist.LEGACY.parent/name)==digest
        originals=types.SimpleNamespace(rows={r['id']:r for r in json.loads(gzip.decompress((stage/'original-preimages.json.gz').read_bytes()))['items']})
        projection=production.expected_originals(originals,content.Policy(stage/'correction.json.gz'),item_stat_rounding.apply,'after')
        Runtime=production.runtime_class(base,native,aa_catalog)
        with hist.rounded_guard(originals,item_stat_rounding.FIELDS,projection,[]):
            rt=Runtime(stage,m,emit)
    with rt.locks():
        assert authenticate(stage,pin)==m
        if action=='prepare':
            assert not any((stage/name).exists() for name in ('preparing.json','prepared.json','activation-started.json','held.json'))
            rt.check_locks()
            rt.storage()
            rt.assert_open()
            baseline=m['baseline']
            rt.assert_generation(baseline)
            rt.contract('before')
            emit('preparing.json',dict(manifest=pin))
            items=policy.verify(rt.sql,'before')
            image=rt.image()
            rehearsal=rt.rehearsal(policy)
            assert rehearsal['changed']==390 and rehearsal['records']==items['records']
            assert policy.verify(rt.sql,'before')==items
            rt.assert_generation(baseline)
            emit('prepared.json',dict(status='PASS',manifest=pin,baseline=baseline,items=items,
                image=image,rehearsal=rehearsal,aa_catalog=m['aa_catalog']))
            emit('install-envelope.json',dict(source=m['source'],manifest_sha256=pin,prepared_sha256=sha(stage/'prepared.json')))
            return
        assert sha(stage/'prepared.json')==prepared_pin
        prepared=read(stage/'prepared.json')
        envelope=read(stage/'install-envelope.json')
        assert envelope==dict(source=m['source'],manifest_sha256=pin,prepared_sha256=prepared_pin)
        assert prepared['manifest']==pin and prepared['baseline']==m['baseline']
        assert prepared['image']==read(stage/'image-built.json')['image']==rt.candidate
        assert prepared['status']=='PASS' and prepared['rehearsal']==read(stage/'rehearsal.json')
        assert prepared['rehearsal']['native_contract']['status']=='PASS'
        if action=='activate':
            assert sha(stage/'approval.json')==auth_pin
            authorization(m,read(stage/'approval.json'))
            core.activate(rt,policy,prepared,envelope)
            return
        assert action=='verify'
        core.verified_markers(stage,sha(stage/'install-envelope.json'),prepared,envelope)
        current=core.verify(rt,policy,'after',prepared)
        assert current['started']==read(stage/'verified-closed.json')['started']
        rt.assert_config(prepared['baseline'])
        rt.assert_open()
        emit('independent-verified.json',dict(status='PASS',environment=m['environment'],
            manifest=pin,prepared_sha256=prepared_pin,deployed_sha256=sha(stage/'deployed.json'),
            source=m['source'],header=m['header'],plan=m['plan'],changed=len(policy.ids),
            image=current['image'],workers=current['workers'],started=current['started'],
            cache=current['cache'],items=prepared['items'],native=prepared['rehearsal']['native_contract'],
            backup=read(stage/'backup.json')['sha256'],admission='open',player_qa='pending',
            predecessor=m['predecessor_manifest'],progression_source=m['progression_source'],
            progression_verified=m['progression_verified'],retained_inputs=144))


if __name__=='__main__':
    run(*sys.argv[1:])
