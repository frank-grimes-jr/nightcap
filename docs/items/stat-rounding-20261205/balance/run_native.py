"""Run retained native diagnostics against cache-loaded before/rounded items.

Only the isolated public fixture is writable. Raw observed-loadout inputs and
outputs stay in private local artifacts, never the repository or public wiki.
"""
import argparse,gzip,hashlib,json,os,subprocess,time
from pathlib import Path
R=Path('/tmp/nightcap-balance-classic-20261204');HERE=R/'rounding-20261205'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    ap=argparse.ArgumentParser();ap.add_argument('arm',choices=['before','after']);ap.add_argument('--smoke',action='store_true');a=ap.parse_args()
    cfg=json.loads((R/'eqemu_config.json').read_bytes())['server'];db=cfg['database']
    assert db['db']=='nightcap_classic_balance_20261204' and db['host']=='nightcap-classic-balance-db-20261204'
    assert cfg['auto_database_updates']=='false' and 'content_database' not in cfg
    env=dict(os.environ,MYSQL_PWD=db['password'])
    def sql(q):
        p=subprocess.run(['mariadb','-h',db['host'],'-u',db['username'],'-NB',db['db']],input=q,text=True,env=env,capture_output=True)
        if p.returncode:raise RuntimeError('Isolated fixture SQL failed: '+p.stderr[-800:])
        return p.stdout
    assert sql('SELECT COUNT(*) FROM account;SELECT COUNT(*) FROM character_data;SELECT COUNT(*) FROM spawn2;').splitlines()==['0','0','0']
    inp=json.loads((HERE/'input.json').read_bytes())
    actual=set(map(int,sql('SELECT id FROM items WHERE id IN ('+','.join(inp['vectors'])+');').splitlines()))
    assert actual==set(map(int,inp['vectors'])),'Missing current test definition in retained public fixture'
    for ident,cl in inp['members'].items():
        assert 924000<int(ident)<929000 and 2<=len(cl)<=3
        c2,c3=(cl[1:]+[0])[:2]
        sql(f'INSERT INTO character_multiclass(character_id,class2,class3) VALUES({ident},{c2},{c3}) ON DUPLICATE KEY UPDATE class2=VALUES(class2),class3=VALUES(class3);')
    for ident,v in inp['vectors'].items():
        assert 0<int(ident)<=1048575
        allowed=set('ac hp mana healamt spelldmg astr asta aagi adex awis aint acha heroic_str heroic_sta heroic_agi heroic_dex heroic_wis heroic_int heroic_cha heroic_mr heroic_fr heroic_cr heroic_dr heroic_pr'.split())
        assert set(v[a.arm])==allowed and all(type(x) is int for x in v[a.arm].values())
        sql('UPDATE items SET '+','.join('`'+f+'`='+str(value) for f,value in v[a.arm].items())+' WHERE id='+ident+';')
    loader=R/'shared_memory';assert sha(loader)=='2bb1155da5f3b08cf1579d97329a9baf3f367cbee6e56e517857992dec76b5fe'
    out=HERE/('results-'+a.arm+('-smoke' if a.smoke else ''));out.mkdir(exist_ok=True)
    with (out/'cache.log').open('wb') as f:
        done=subprocess.run([str(loader)],cwd=R,stdout=f,stderr=subprocess.STDOUT,timeout=300)
    assert done.returncode==0,'Native cache build failed'
    binaries={'pressure':R/'combined/diagnostic-after/zone','melee':R/'combined/diagnostic-after/zone','full':R/'melee-full/candidate/zone'}
    pins={k:sha(p) for k,p in binaries.items()}
    assert pins['pressure']=='a214dee8715cdcf6fcf28b616725abc4b0880ababba346368325dabf4e6fb2ca'
    assert pins['full']=='df3b65737de644a269de16dbc6cf9fe4dd1e486e2b962d974d707facf032da20'
    start=time.monotonic();receipts=[];rows=[]
    for kind in ('pressure','melee','full'):
        cases=inp[kind]
        if a.smoke:cases=[cases[0],next(c for c in cases if c['id'].startswith('observed-worn'))]
        for c in cases:
            if kind=='full':
                value=c['input'];char=value['builds'][0]['test_character_id'];sql(f'DELETE FROM timers WHERE char_id={char};')
            else:value=dict(rules=inp['rules'],policy={},cases=[c] if kind=='pressure' else [],**({'melee_cases':[c]} if kind=='melee' else {}))
            source=R/'rounding-case-input.json';dest=R/'rounding-case-output.json';source.write_text(json.dumps(value));input_pin=sha(source)
            with (out/(kind+'-'+c['id']+'.log')).open('wb') as f:
                done=subprocess.run([str(binaries[kind]),'tests:balance',str(source),str(dest)],cwd=R,
                                    env=dict(os.environ,NIGHTCAP_BALANCE_RNG_SEED=str(c['seed'])),stdout=f,stderr=subprocess.STDOUT,timeout=180)
            if done.returncode:raise RuntimeError('Native case failed '+kind+' '+c['id']+'; inspect isolated log')
            raw=dest.read_bytes();result=json.loads(raw)
            (out/(kind+'-'+c['id']+'.json.gz')).write_bytes(gzip.compress(raw,mtime=0))
            row=(result['cases'][0] if kind=='pressure' else result['melee_cases'][0] if kind=='melee' else result['encounter'])
            rows.append(dict(kind=kind,id=c['id'],arm=a.arm,result=row))
            receipts.append(dict(kind=kind,id=c['id'],input_sha256=input_pin,output_sha256=hashlib.sha256(raw).hexdigest(),binary_sha256=pins[kind]))
            if len(rows)%20==0:print(a.arm,len(rows),'native cases',flush=True)
    assert all(sha(binaries[k])==v for k,v in pins.items())
    (out/'summary.json.gz').write_bytes(gzip.compress(json.dumps(rows,separators=(',',':')).encode(),mtime=0))
    receipt=dict(arm=a.arm,case_count=len(rows),binaries=pins,input_sha256=sha(HERE/'input.json'),loader_sha256=sha(loader),
                 caches={p.name:sha(p) for p in (R/'shared').iterdir() if p.is_file()},cases=receipts,seconds=round(time.monotonic()-start,2),
                 scope='Same compiled Classic combat code and same cases; actual native item cache loaded from current captured versus rounded item fields; not player acceptance or current whole-binary reproduction')
    (out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({'arm':a.arm,'cases':len(rows),'seconds':receipt['seconds']}))
if __name__=='__main__':main()
