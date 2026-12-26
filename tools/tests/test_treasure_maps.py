"""Compile the shipped map functions, drive them against network-disabled MariaDB, and test the real terrain."""
import json
import os
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

from treasure_ground import ROOT, MAPS, points, mesh, verify
sys.path.insert(0,str(ROOT/'tools'))
from gilded_migration import generate
from test_gilded_court import DB,SCENE,ASSETS

SOURCE=ROOT/'server-mods/code'
SQL=ROOT/'server-mods/sql/2026-12-26-treasure.sql'
RELEASE=ROOT/'docs/economy/treasure-maps'
FMT=Path(os.getenv('NIGHTCAP_FMT_INCLUDE',ASSETS/'akk-stack/code/build/vcpkg_installed/x64-linux/include'))


def build(path):
    fixture=ROOT/'tools/tests/fixtures/treasure_maps.cpp'
    exe=path/'test.exe'
    if os.name=='nt':
        (path/'build.cmd').write_text('@echo off\ncall C:/BuildTools/VC/Auxiliary/Build/vcvars64.bat >nul || exit /b 1\n'
            f'cl /nologo /utf-8 /EHsc /std:c++20 /I"{SOURCE}" /I"{FMT}" "{fixture}" /Fe:test.exe\n')
        command=['cmd','/d','/c','build.cmd']
    else:
        command=['g++','-std=c++20','-I',str(SOURCE),'-I',str(FMT),str(fixture),'-o',str(exe)]
    subprocess.run(command,cwd=path,check=True,timeout=120)
    return exe


def block(sql):
    before,rest=sql.split('DELIMITER //\n')
    body=rest.split('END //')[0]
    return '\n'.join(l for l in before.splitlines() if not l.startswith('--'))+'\n'+' '.join(body.splitlines()).replace(' VALUES ','\nVALUES ')+' END;'


def fixture():
    # Schema only. No accounts, inventory or player state are read.
    schemas=json.loads((SCENE/'production-scoped-before.json').read_text())['schemas']
    yield 'CREATE DATABASE trial;\nUSE trial;'
    for t in ['npc_types','spawngroup','spawnentry','spawn2','object','doors','zone_state_spawns']:
        yield ' '.join(schemas[t]['create'].splitlines())+';'
    yield block(generate())
    yield """CREATE TABLE character_currency(id INT PRIMARY KEY, platinum INT, bank INT DEFAULT 200, gold INT DEFAULT 8) ENGINE=InnoDB;
CREATE TABLE character_advloot_claims(drop_id CHAR(36) PRIMARY KEY,character_id INT,item_id INT) ENGINE=InnoDB;
CREATE TABLE inventory(id INT PRIMARY KEY) ENGINE=InnoDB;
CREATE TABLE character_evolving_items(id INT PRIMARY KEY) ENGINE=InnoDB;
CREATE TABLE items(id INT PRIMARY KEY,name VARCHAR(128)) ENGINE=InnoDB;
INSERT INTO items VALUES(900000,'Essence of Ascension');
INSERT INTO character_currency(id,platinum) VALUES(42,1000000),(93,9000);"""
    yield block(SQL.read_text())
    yield """ALTER TABLE items ADD slots INT DEFAULT 1, ADD norent INT DEFAULT 1, ADD maxcharges INT DEFAULT 0,
ADD itemtype INT, ADD reqlevel INT, ADD augtype INT, ADD lore VARCHAR(100);
CREATE TABLE nightcap_ornament_design(id INT PRIMARY KEY,active INT);
INSERT INTO nightcap_ornament_design VALUES(1000001,1);
INSERT INTO items(id,itemtype,augtype,lore) VALUES(1000001,54,524288,'Nightcap appearance ornament');"""
    policy=(SOURCE/'common/treasure_policy.h').read_text()
    for group in ['Equipment','Materials']:
        ids=set(re.findall(r'\d+',policy.split(group+'[3]')[1].split('= {')[1].split('};')[0]))
        yield 'INSERT INTO items(id) VALUES '+','.join('('+id_+')' for id_ in ids)+';'
    for level,base in [(15,186408),(45,386424),(55,386432)]:
        yield 'INSERT INTO items(id,itemtype,augtype,reqlevel) VALUES '+','.join(
            f'({base+i+delta},54,64,{level})' for delta in (0,200000) for i in range(8))+';'


def switch(mode):
    return ' '.join(line for line in (RELEASE/f'sales-{mode}.sql').read_text().splitlines() if not line.startswith('--'))


class Treasure(unittest.TestCase):
    @unittest.skipUnless(MAPS.exists(),'requires EQEmu map and nav assets')
    def test_sites(self):
        routes=list(points())
        self.assertEqual(len(routes),24)
        self.assertEqual(len({z for z,p in routes}),12)
        prior=None
        for name,pt in routes:
            if name!=prior:
                triangles=list(mesh(name))
                prior=name
            with self.subTest(zone=name,point=pt):
                verify(name,pt,triangles)

    @unittest.skipUnless(Path(DB).exists() and SCENE.exists(),'requires EC DDL fixture and MariaDB')
    def test_paid_hunts(self):
        with tempfile.TemporaryDirectory(prefix='nc-map-') as tmp:
            path=Path(tmp)
            exe=build(path)
            args=[DB,'--no-defaults','--bootstrap','--skip-networking','--console',
                  '--datadir='+tmp,'--tmpdir='+tmp,'--innodb-buffer-pool-size=16M','--innodb-log-file-size=8M']
            with (path/'db.log').open('w+') as log,subprocess.Popen(args,cwd=tmp,stdin=subprocess.PIPE,
                    stdout=log,stderr=log,text=True) as db:
                seq=0
                def exchange(sql):
                    nonlocal seq
                    seq+=1
                    rows=path/f'r{seq}'
                    ack=path/f'a{seq}'
                    if sql.startswith('SELECT '):
                        # Preserve locking reads. Only the test adapter controls the temporary OUTFILE destination.
                        stmt=f"SELECT * FROM ({sql}) AS response INTO OUTFILE '{rows.as_posix()}';"
                    else:
                        stmt=sql.rstrip(';')+f";\nSELECT ROW_COUNT() INTO OUTFILE '{rows.as_posix()}';"
                    db.stdin.write(stmt+f"\nSELECT 1 INTO OUTFILE '{ack.as_posix()}';\n")
                    db.stdin.flush()
                    deadline=time.monotonic()+12
                    while not (ack.exists() and ack.stat().st_size):
                        if db.poll() is not None or time.monotonic()>deadline:
                            log.seek(0)
                            self.fail(sql[:120]+' '+log.read()[-1200:])
                        time.sleep(.002)
                    value=rows.read_text().rstrip('\n')
                    return value if sql.startswith('SELECT ') else 'N '+value
                try:
                    exchange('\n'.join(fixture()))
                    self.assertEqual(exchange('SELECT COUNT(*) FROM npc_types WHERE id BETWEEN 999850 AND 999852'),'3')
                    self.assertEqual(exchange('SELECT sales FROM nightcap_treasure_config'),'0')
                    for sabotage in ('UPDATE items SET slots=0 WHERE id=1401',
                                     'UPDATE items SET reqlevel=60 WHERE id=586439',
                                     'UPDATE nightcap_ornament_design SET active=0',
                                     'UPDATE npc_types SET exp_mod=100 WHERE id=999852',
                                     'UPDATE nightcap_treasure_config SET revision=1'):
                        exchange('START TRANSACTION')
                        exchange(sabotage)
                        self.assertEqual(exchange(switch('on')),'N 0')
                        exchange('ROLLBACK')
                    self.assertEqual(exchange(switch('on')),'N 1')
                    self.assertEqual(exchange(switch('on')),'N 0')
                    self.assertEqual(exchange(switch('off')),'N 1')
                    with subprocess.Popen([str(exe)],cwd=tmp,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as app:
                        try:
                            for line in app.stdout:
                                stmt=line.strip()
                                if stmt.startswith('UPDATE nightcap_treasure_config SET sales='):
                                    stmt=switch('on' if stmt.endswith('1') else 'off')
                                answer=exchange(stmt)
                                app.stdin.write(answer+'\n')
                                app.stdin.flush()
                            self.assertEqual(app.wait(timeout=10),0)
                        finally:
                            if app.poll() is None:
                                app.kill()
                    self.assertEqual(exchange('SELECT COUNT(*),COUNT(claimed_at),SUM(cost_pp),SUM(essence) FROM nightcap_treasure_maps'),'24\t24\t320000\t12')
                    self.assertEqual(exchange('SELECT COUNT(*) FROM character_advloot_claims'),'60')
                    self.assertEqual(exchange('SELECT platinum,bank,gold FROM character_currency WHERE id=42'),'680000\t200\t8')
                    self.assertEqual(exchange('SELECT platinum FROM character_currency WHERE id=93'),'9000')
                finally:
                    db.stdin.close()
                    db.wait(timeout=15)


if __name__=='__main__':
    unittest.main()
