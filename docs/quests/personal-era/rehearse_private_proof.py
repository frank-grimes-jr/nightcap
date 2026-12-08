"""Execute the actual native PrivateProof query against synthetic isolated rows."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import uuid

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'tools'))
from rehearse_master_yael import sql, CONTAINER
from pok_hub_migration import insert


def run():
    info=json.loads(subprocess.check_output(['docker','inspect',CONTAINER]))[0]
    assert info['HostConfig']['NetworkMode']=='none' and not info['HostConfig'].get('PortBindings')
    source=(ROOT/'server-mods/code/zone/nightcap_progression.cpp').read_text()
    body=source[source.index('bool PrivateProof('):source.index('\n}\n}',source.index('bool PrivateProof('))]
    start=body.index('"SELECT 1 FROM nightcap_dungeon_kills')
    end=body.index('Strings::Escape(run)',start)
    literals=re.findall(r'"(?:[^"\\]|\\.)*"',body[start:end])
    template=''.join(json.loads(s) for s in literals)
    assert template.count('{}')==5
    query=template.format('synthetic-approved-run',77,32,42,1)+';'
    schemas=json.loads((Path(__file__).with_name('private-proof-schema.json')).read_bytes())
    database='nightcap_era_proof_'+uuid.uuid4().hex[:12]
    sql('mysql',f'CREATE DATABASE `{database}`;')
    sql(database,'\n'.join(s['create']+';' for s in schemas.values()))
    def row(table):
        values={}
        for c in schemas[table]['columns']:
            v=None if c[4]=='NULL' else c[4].strip("'")
            if v is None and c[2]=='NO':
                v='' if any(x in c[1] for x in ['char','text']) else '0'
            if str(v).lower().startswith('current_timestamp'):v='2026-12-08 00:00:00'
            values[c[0]]=v
        return values
    cases=[('exact',{}, {},True),('shared_character_zero',{}, {'character_id':'0'},False),
           ('wrong_character',{}, {'character_id':'43'},False),
           ('wrong_run',{'run_id':'synthetic-other-run'},{'run_id':'synthetic-other-run'},False),
           ('other_run_kill',{}, {'run_id':'synthetic-other-run'},False),
           ('wrong_instance',{'instance_id':'78'},{},False),('wrong_zone',{'zone_id':'73'},{},False),
           ('grind_mode',{'mode':'0'},{},False),('wrong_objective',{}, {'boss_id':'2'},False)]
    result=[]
    for name,run_changes,kill_changes,expected in cases:
        run_row=dict(row('nightcap_dungeon_runs'),run_id='synthetic-approved-run',instance_id='77',zone_id='32',mode='1')
        kill_row=dict(row('nightcap_dungeon_kills'),run_id='synthetic-approved-run',character_id='42',boss_id='1')
        run_row.update(run_changes);kill_row.update(kill_changes)
        extra = insert('nightcap_dungeon_runs',dict(run_row,run_id='synthetic-other-run',instance_start='1')) if name=='other_run_kill' else ''
        output=sql(database,'START TRANSACTION;\n'+insert('nightcap_dungeon_runs',run_row)+'\n'+extra+'\n'+insert('nightcap_dungeon_kills',kill_row)+'\n'+query+'\nROLLBACK;').strip()
        assert (output=='1')==expected,(name,output)
        result.append(dict(case=name,accepted=expected,status='PASS'))
    sql(database,'RENAME TABLE nightcap_dungeon_kills TO fixture_unavailable_kills;')
    sql(database,query,False)
    result.append(dict(case='database_error',accepted=False,status='PASS',boundary='Actual SQL error; native unit verifies Success=false refuses credit'))
    return dict(status='PASS',query=template,query_sha256=hashlib.sha256(template.encode()).hexdigest(),
                schema_sha256=hashlib.sha256(Path(__file__).with_name('private-proof-schema.json').read_bytes()).hexdigest(),
                cases=result,scope='Synthetic rows in fresh network-none schema only; no real player/run rows captured',
                limitations='NPC committed stamp/Managed/current RunID and catalog/recipient gates are native tests, not SQL predicates.')


if __name__=='__main__':
    out=Path(sys.argv[1])
    if out.exists():raise ValueError('Fresh output required')
    out.write_text(json.dumps(run(),indent=2)+'\n')
