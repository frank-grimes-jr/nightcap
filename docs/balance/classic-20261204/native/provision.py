"""Create a fresh private content-only fixture, never access an active game DB.

Run on the host: python provision.py --dump PUBLIC.sql.gz --artifacts OWNED_DIR
Requires already staged native build, mariadb:10.11 image and parent-captured dump.
Secrets are streamed to fixture processes and retained only in mode600 container config.
"""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import secrets
import subprocess
import time

BUILDER='nightcap-qa-build-20261127'
DB='nightcap_classic_balance_20261204'
USER='classic_balance_261204'
CONTAINER='nightcap-classic-balance-db-20261204'
NETWORK='nightcap-classic-balance-net-20261204'
R='/tmp/nightcap-balance-classic-20261204'
DUMP_HASH='d6742868a5d4f8ea5d8d1750ac6915557d50b1907b1ac997563dfcf887eb10dd'
LOADER_HASH='2bb1155da5f3b08cf1579d97329a9baf3f367cbee6e56e517857992dec76b5fe'


def run(args, data=None, timeout=300):
    result=subprocess.run(args,input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout)
    if result.returncode:
        raise RuntimeError('Fixture command failed ('+str(result.returncode)+'): '+result.stderr.decode(errors='replace')[-500:])
    return result.stdout


def docker(*args, **kwargs):
    return run(['docker',*args],**kwargs)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dump',type=Path,required=True)
    p.add_argument('--artifacts',type=Path,required=True)
    p.add_argument('--maps',type=Path,required=True)
    p.add_argument('--resume-empty-container',action='store_true',help='Resume only the named newly created container before schema import')
    a=p.parse_args()
    assert hashlib.file_digest(a.dump.open('rb'),'sha256').hexdigest()==DUMP_HASH
    loader=a.artifacts/'shared_memory'
    assert hashlib.file_digest(loader.open('rb'),'sha256').hexdigest()==LOADER_HASH
    existing=docker('ps','-a','--format','{{.Names}}').decode().splitlines()
    assert (CONTAINER in existing)==a.resume_empty_container,'Existing fixture requires explicit empty-container resume'
    networks=docker('network','ls','--format','{{.Name}}').decode().splitlines()
    assert (NETWORK in networks)==a.resume_empty_container,'Existing fixture network requires explicit resume'
    builder_networks=json.loads(docker('inspect',BUILDER,'--format','{{json .NetworkSettings.Networks}}'))
    assert set(builder_networks)<= {'none',NETWORK},'QA builder is attached to a non-isolated network'
    if not a.resume_empty_container:docker('network','create','--internal',NETWORK)
    assert docker('network','inspect',NETWORK,'--format','{{.Internal}}').strip()==b'true'
    # New database has no published ports, no host bind mount and ephemeral data.
    # Empty root password is accessible only on its private internal fixture network.
    # A fresh random, schema-scoped user password is used by the actual diagnostic.
    if not a.resume_empty_container:
        docker('run','-d','--name',CONTAINER,'--network',NETWORK,'--tmpfs','/var/lib/mysql:rw,size=2147483648',
               '-e','MARIADB_ALLOW_EMPTY_ROOT_PASSWORD=1','mariadb:10.11')
    if 'none' in builder_networks:docker('network','disconnect','none',BUILDER)
    if NETWORK not in builder_networks:docker('network','connect',NETWORK,BUILDER)
    for attempt in range(60):
        test=subprocess.run(['docker','exec',CONTAINER,'mariadb-admin','ping','--silent'],capture_output=True)
        if test.returncode==0:break
        time.sleep(1)
    else:raise RuntimeError('Fresh fixture MariaDB did not become ready')
    def sql(body):
        return docker('exec','-i',CONTAINER,'mariadb','-uroot','-N','-B',DB,data=body.encode())
    docker('exec','-i',CONTAINER,'mariadb','-uroot',data=('CREATE DATABASE '+DB+';').encode())
    proc=subprocess.Popen(['docker','exec','-i',CONTAINER,'mariadb','-uroot',DB],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    with gzip.open(a.dump,'rb') as source:
        while chunk:=source.read(1024*1024):proc.stdin.write(chunk)
    proc.stdin.close()
    error=proc.stderr.read()
    if proc.wait()!=0:raise RuntimeError('Public dump import failed: '+error.decode(errors='replace')[-500:])
    empty=sql('SELECT COUNT(*) FROM account; SELECT COUNT(*) FROM character_data;').decode().splitlines()
    assert empty==['0','0'],'Public fixture unexpectedly contains account/profile records'
    password=secrets.token_hex(30)
    sql("CREATE USER '"+USER+"'@'%' IDENTIFIED BY '"+password+"'; GRANT ALL ON "+DB+".* TO '"+USER+"'@'%';")
    config={'server':{'world':{'shortname':'classic_diag','longname':'Isolated Classic diagnostic','tcp':{'ip':'127.0.0.1','port':'1'}},
        'auto_database_updates':'false','database':{'host':CONTAINER,'port':'3306','db':DB,'username':USER,'password':password},
        'directories':{'quests':'quests','plugins':'plugins','lua_modules':'lua_modules','logs':'logs','maps':'maps','shared_memory':'shared/'}}}
    code="from pathlib import Path;import sys;r=Path('"+R+"');[(r/d).mkdir(exist_ok=True) for d in ('quests','plugins','lua_modules','logs','shared','maps')];p=r/'eqemu_config.json';p.write_text(sys.stdin.read());p.chmod(0o600)"
    docker('exec','-u','root','-i',BUILDER,'python3','-c',code,data=json.dumps(config).encode())
    docker('cp',str(loader),BUILDER+':'+R+'/shared_memory')
    for sub,filename in [('base','soldungb.map'),('nav','soldungb.nav'),('water','soldungb.wtr')]:
        docker('exec','-u','root',BUILDER,'mkdir','-p',R+'/maps/'+sub)
        docker('cp',str(a.maps/sub/filename),BUILDER+':'+R+'/maps/'+sub+'/'+filename)
    docker('exec','-u','root',BUILDER,'chmod','755',R+'/shared_memory')
    result=docker('exec','-u','root','-w',R,BUILDER,'./shared_memory',timeout=300)
    (a.artifacts/'cache-build.log').write_bytes(result)
    tables=sql('SELECT COUNT(*) FROM items; SELECT COUNT(*) FROM spells_new; SELECT COUNT(*) FROM aa_ranks; SELECT COUNT(*) FROM npc_types;').decode().splitlines()
    hashes=json.loads(docker('exec','-u','root',BUILDER,'python3','-c',"import json,hashlib;from pathlib import Path;r=Path('"+R+"/shared');print(json.dumps({p.name:hashlib.file_digest(p.open('rb'),'sha256').hexdigest() for p in r.iterdir() if p.is_file()}))"))
    receipt={'dump_sha256':DUMP_HASH,'loader_sha256':LOADER_HASH,'container':CONTAINER,'internal_network':NETWORK,'published_ports':[],
             'empty_account_profile_counts':[0,0],'content_counts':dict(zip(['items','spells_new','aa_ranks','npc_types'],map(int,tables))),
             'cache_hashes':hashes,'synthetic_profiles':'not inserted yet','measurements':'not run yet'}
    (a.artifacts/'fixture-results.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt,indent=2))


if __name__=='__main__':main()
