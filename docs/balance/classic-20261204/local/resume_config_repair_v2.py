"""Second distinct completion after the first stopped at a native expiry boundary.

No migration replay, player restore, or automatic retry. The failed v3 package
remains immutable. Original config bytes are known; original filesystem metadata
was not captured by v3. Repair access to the observed runtime identity 1000:1000
with mode0600, and record that limited metadata recovery explicitly.
"""
import hashlib,importlib.util,json,os,re,subprocess,sys
from pathlib import Path
STAGE=Path('E:/EQ_Local_Dev/_worktrees/classic-balance-20261204/artifacts/classic-balance-20261204/local-release-v3')
sys.path.insert(0,str(STAGE))
import release as prior
rt=prior.rt

def read(name):return json.loads((STAGE/name).read_bytes())
def save(name,data):prior.save('config-repair-v2-'+name,data)

def check_all_logs():
    current=rt.state()
    raw=subprocess.check_output(['docker','logs','--since',current['State']['StartedAt'],current['Id']],
                                cwd=rt.ROOT,stderr=subprocess.STDOUT,timeout=30)
    patterns=read('runtime-patterns.json')['patterns']
    counts={k:len(re.findall(v.encode(),raw,re.I)) for k,v in patterns.items()}
    assert not any(counts.values()),counts
    return counts

def repair_metadata(receipt):
    game=rt.state()
    assert not game['State']['Running'] and game['Image']==read('prepared.json')['image']
    assert game['Config']['User']=='1000:1000'
    mount=next(x for x in game['Mounts'] if x['Destination']=='/srv/nightcap')
    assert mount['Type']=='volume' and mount['Name']=='nightcap-parity-game-files-20261122'
    code="""import hashlib,json,os,sys
from pathlib import Path
r=json.loads(sys.argv[1]);p=Path('/srv/nightcap/eqemu_config.json');b=p.with_name('.classic-balance-original-config')
assert not p.is_symlink() and not b.is_symlink()
assert hashlib.sha256(p.read_bytes()).hexdigest()==r['locked']
assert hashlib.sha256(b.read_bytes()).hexdigest()==r['before']
assert json.loads(p.read_bytes())['server']['world']['locked']=='true'
before={x.name:[x.stat().st_uid,x.stat().st_gid,x.stat().st_mode&0o777] for x in (p,b)}
assert all(v==[0,0,384] for v in before.values()),'Unexpected failed-config metadata'
for x in (p,b):os.chown(x,1000,1000);os.chmod(x,0o600)
assert hashlib.sha256(p.read_bytes()).hexdigest()==r['locked'] and hashlib.sha256(b.read_bytes()).hexdigest()==r['before']
print(json.dumps({'before':before,'after':{x.name:[x.stat().st_uid,x.stat().st_gid,x.stat().st_mode&0o777] for x in (p,b)}}))
"""
    result=json.loads(rt.run('docker','run','--rm','--network','none','--user','0',
        '--mount','type=volume,src='+mount['Name']+',dst=/srv/nightcap',
        '--entrypoint','python3',game['Image'],'-c',code,json.dumps(receipt)))
    actual=rt.run('docker','run','--rm','--network','none','--user','1000:1000',
        '--mount','type=volume,src='+mount['Name']+',dst=/srv/nightcap,readonly',
        '--entrypoint','sha256sum',game['Image'],'/srv/nightcap/eqemu_config.json').split()[0].decode()
    assert actual==receipt['locked']
    return result

def main():
    rt.initialize(STAGE,prior.save)
    with rt.locks():
        m=prior.manifest();pre=read('prepared.json');cfg=read('locked-boot.json')
        assert pre['manifest']==rt.sha(STAGE/'manifest.json')
        assert not any((STAGE/n).exists() for n in ('opening.json','deployed.json','config-repair-v2-started.json'))
        assert (STAGE/'config-repair-started.json').exists() and (STAGE/'config-repair-backup.json').exists()
        assert not any((STAGE/('config-repair-'+n)).exists() for n in
                       ('metadata.json','native-expiry.json','expected-boot-state.json','verified-closed.json','deployed.json','held.json'))
        assert (STAGE/'stopped.json').exists() and (STAGE/'backup.json').exists()
        current=rt.state();assert not current['State']['Running'] and not current['State']['OOMKilled']
        assert current['Image']==pre['image'] and current['Config']['User']=='1000:1000'
        log=subprocess.check_output(['docker','logs',current['Id']],cwd=rt.ROOT,
                                    stderr=subprocess.STDOUT,timeout=30)
        normalized=re.sub(rb'\x1b\[[0-?]*[ -/]*[@-~]',b'',log)
        errors=re.findall(rb'^\w*(?:Error|Exception):.*$',normalized,re.M)
        error=b"PermissionError: [Errno 13] Permission denied: 'eqemu_config.json'"
        assert errors and all(line==error for line in errors)
        assert not re.search(rb'\b(?:World|Zone)\s*\|',normalized),'Native startup must be absent'
        save('started.json',dict(source=m['source'],reason='pre-native config ownership failure',failed_log_sha256=hashlib.sha256(log).hexdigest()))
        rt.policy().verify(rt.sql,'after')
        assert rt.outside()==pre['outside'] and rt.rules()==pre['rules'] and rt.services()==pre['services']
        expiry=read('native-expiry.json')
        assert expiry['expired_noncorpse_rows']==0 and expiry['expired_hashes']==[]
        before=rt.saved()
        assert before==read('expected-boot-state.json'),'Original stopped player state changed'
        reviewed=json.loads((Path(__file__).parent/'config-expiry-reviewed.json').read_bytes())
        cutoff=int(rt.sql('SELECT UNIX_TIMESTAMP(NOW() - INTERVAL 7 DAY);'))
        assert rt.sql(f'SELECT COUNT(*) FROM zone_state_spawns WHERE UNIX_TIMESTAMP(created_at) BETWEEN {cutoff} AND {cutoff+600}')=='0'
        expired=rt.keep.zone_rows(f'WHERE UNIX_TIMESTAMP(created_at)<{cutoff}')
        assert expired==reviewed['hashes'] and len(expired)==314
        assert rt.sql(f'SELECT COUNT(*) FROM zone_state_spawns WHERE UNIX_TIMESTAMP(created_at)<{cutoff} AND is_corpse<>0')=='0'
        market=rt.market();backup=rt.backup()
        assert backup['gzip_integrity'] and rt.sha(Path(backup['path']))==backup['sha256']
        save('backup.json',backup)
        expected=rt.boot_state(before,prefix='config-repair-v2-')
        modeled=read('config-repair-v2-native-expiry.json')
        assert modeled['expired_hashes']==reviewed['hashes'] and modeled['expired_noncorpse_rows']==314
        assert rt.saved()==before
        save('metadata.json',repair_metadata(cfg))
        # A fresh container resets failed pre-native restart counts; content SQL
        # is already at its guarded afterimage and is never applied again here.
        try:
            rt.compose('up','-d','--no-deps','--force-recreate','--wait','--wait-timeout','300',rt.SERVICE)
            result=prior.verify(m,True,pre)
            errors=check_all_logs()
            assert rt.saved()==expected
            rotation=rt.verify_market(market,result['started'])
            save('verified-closed.json',dict(result=result,market=rotation))
            rt.restore_boot(cfg)
            assert rt.snapshot()['config_sha256']==cfg['before']
            assert rt.world('IsLocked') and rt.world('GetPlayerCount')==0
            prior.save('opening.json',dict(image=pre['image'],completion='config-repair'))
            assert rt.world('Unlock')['status']=='complete' and not rt.world('IsLocked')
            final=prior.verify(m,True,pre,closed=False);assert final['started']==result['started']
            assert check_all_logs()==errors
            receipt=dict(image=pre['image'],source=m['source'],backup=backup['sha256'],player_qa='open',completion='config-repair',errors=errors)
            save('deployed.json',receipt);prior.save('deployed.json',receipt)
            print(json.dumps(receipt))
        except BaseException:
            # Do not replay. Preserve the locked config and receipts; after an
            # opening attempt only an RPC lock is permitted, never a blind stop.
            try:rt.hold(not (STAGE/'opening.json').exists())
            finally:save('held.json',dict(opening_attempted=(STAGE/'opening.json').exists()))
            raise

if __name__=='__main__':main()
