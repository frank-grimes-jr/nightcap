"""Exercise the release SQL and pre-admission rollback in a private, disposable MariaDB."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import types

if os.name=='nt':
    # The driver takes a Linux flock only when invoked as a production operator.
    sys.modules['fcntl']=types.ModuleType('fcntl')
import rollout

IMAGE='mariadb@sha256:7f22313fc130a377a44999965bcb0a08dd5b21e8502824c1b864f792f9bc66ab'


def docker(*args, sql=None, check=True):
    result=subprocess.run(['docker',*args],input=sql,capture_output=True,text=True,timeout=90)
    if check and result.returncode:raise RuntimeError(result.stderr[-1400:])
    return result


def check(container):
    def query(statement, good=True):
        result=docker('exec','-i',container,'mariadb','-uroot','-BN','grip_fixture',sql=statement,check=good)
        if not good: assert result.returncode and 'Twin Grip recovery precondition failed' in result.stderr
        return result.stdout.strip()
    for attempt in range(90):
        name=docker('exec',container,'cat','/proc/1/comm').stdout.strip()
        if name in ('mariadbd','mysqld') and docker('exec',container,'mariadb','-uroot','-e','SELECT 1',check=False).returncode==0:break
        time.sleep(1)
    else:raise TimeoutError('Fixture database did not become ready')
    docker('exec',container,'mariadb','-uroot','-e','CREATE DATABASE grip_fixture')
    rollout.S=Path(__file__).resolve().parent.parent
    forward=(rollout.S/'aa-forward.sql').read_text()
    for table in ('aa_ability','aa_ranks'):
        match=re.search('INSERT INTO '+table+r' \(([^)]+)\)',forward)
        fields=[f.strip('`') for f in match.group(1).split(',')]
        query('CREATE TABLE '+table+'('+','.join('`'+field+'` '+('VARCHAR(64)' if field=='name' else 'INT') for field in fields)+', PRIMARY KEY(id)) ENGINE=InnoDB')
    query("""CREATE TABLE aa_rank_effects(rank_id INT,slot INT) ENGINE=InnoDB;
CREATE TABLE aa_rank_prereqs(rank_id INT,aa_id INT) ENGINE=InnoDB;
CREATE TABLE character_alternate_abilities(id INT,aa_id INT) ENGINE=InnoDB;
CREATE TABLE inventory(character_id INT,slot_id INT,item_id INT) ENGINE=InnoDB;
CREATE TABLE items(id INT PRIMARY KEY,itemtype INT) ENGINE=InnoDB;
CREATE TABLE command_settings(command VARCHAR(128) PRIMARY KEY, access INT NOT NULL DEFAULT 0,aliases VARCHAR(256) NOT NULL DEFAULT '') ENGINE=InnoDB;
INSERT INTO character_alternate_abilities VALUES(1,113);
INSERT INTO items VALUES(1,1),(2,4),(3,35);
INSERT INTO inventory VALUES(1,13,1);
INSERT INTO command_settings (command) VALUES ('help');""")
    query(forward)
    query("INSERT INTO command_settings(command) VALUES('twingrip')")
    rollback=rollout.guarded_removal()
    for set_up,undo in (
        ('INSERT INTO character_alternate_abilities VALUES(1,49984)','DELETE FROM character_alternate_abilities WHERE aa_id=49984'),
        ('INSERT INTO inventory VALUES(1,14,3)','DELETE FROM inventory WHERE slot_id=14'),
        ('UPDATE aa_ranks SET cost=10','UPDATE aa_ranks SET cost=9'),
        ("UPDATE command_settings SET aliases='other' WHERE command='twingrip'","UPDATE command_settings SET aliases='' WHERE command='twingrip'"),
        ("INSERT INTO aa_rank_prereqs VALUES(2,30205)","DELETE FROM aa_rank_prereqs WHERE rank_id=2")):
        query(set_up);query(rollback,False)
        assert query('SELECT COUNT(*) FROM aa_ability WHERE id=30205')=='1'
        assert query('SELECT COUNT(*) FROM aa_ranks WHERE id=49984')=='1'
        query(undo)
    query(rollback)
    assert query('SELECT COUNT(*) FROM aa_ability;SELECT COUNT(*) FROM aa_ranks;')=='0\n0'
    assert query('SELECT command FROM command_settings')=='help'
    assert query('SELECT * FROM character_alternate_abilities')=='1\t113'
    assert query('SELECT * FROM inventory')=='1\t13\t1'
    print(json.dumps(dict(status='passed',rejected=5,exact_removal=True,retained_ownership_and_inventory=True)))


if __name__=='__main__':
    cid=docker('run','-d','--rm','--pull=never','--network=none','--tmpfs','/var/lib/mysql:rw,size=768m',
               '-e','MARIADB_ALLOW_EMPTY_ROOT_PASSWORD=1',IMAGE).stdout.strip()
    assert re.fullmatch('[a-f0-9]{64}',cid)
    try:check(cid)
    finally:docker('stop','--time=15',cid)
