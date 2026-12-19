"""Run the two real migrations in an ephemeral, network-isolated MariaDB.

Only public stock and CREATE TABLE definitions are read from LocalDev.
"""
from pathlib import Path
import re
import subprocess as sp
import time
import uuid

from test_sale_satchel_storage import LOCAL, TABLES, MIGRATION as SATCHEL

ROOT = Path(__file__).resolve().parents[2]
MIGRATION = (ROOT / 'eq-solo-gm/scripts/packwell_reliquary.sql').read_text(encoding='utf8')


def main():
    local = ['docker', 'exec', LOCAL, 'mariadb', '--defaults-extra-file=/run/local-secrets/client.cnf',
             '--batch', '--raw', '-N', 'peq', '-e']
    ddl = sp.check_output(local+[''.join('SHOW CREATE TABLE '+t+';' for t in
                          (TABLES+' titles player_titlesets').split())], text=True)
    ddl = re.sub(r'(?m)^[a-z_]+\tCREATE TABLE ', ';\nCREATE TABLE ', ddl).lstrip(';\n')
    stock = sp.check_output(local+['SELECT slot,item FROM merchantlist WHERE merchantid=99225 '
                                   'AND slot BETWEEN 1 AND 22 ORDER BY slot'], text=True)
    assert len(stock.splitlines()) == 22
    image = sp.check_output(['docker','inspect',LOCAL,'--format','{{.Image}}'],text=True).strip()
    name = 'relic-trial-'+uuid.uuid4().hex[:12]
    sp.run(['docker','run','--rm','--network','none','--name',name,'--tmpfs','/var/lib/mysql',
            '-e','MARIADB_ALLOW_EMPTY_ROOT_PASSWORD=1','-e','MARIADB_DATABASE=trial','-d',image],check=True)

    def sql(query, error=None):
        result=sp.run(['docker','exec','-i',name,'mariadb','--batch','-N','trial'],
                      input=query,text=True,capture_output=True)
        if error:
            assert result.returncode and error in result.stderr, result.stderr[-450:]
        elif result.returncode:
            raise ValueError(result.stderr[-550:])
        return result.stdout.strip()

    try:
        for _ in range(60):
            try:
                sql('SELECT 1;')
                break
            except ValueError:
                time.sleep(1)
        sql(ddl+';\nCREATE TABLE npc_types(id INT PRIMARY KEY,name VARCHAR(80),class INT,merchant_id INT);'
            "INSERT INTO npc_types VALUES(999225,'Bartholomew_Packwell',41,99225);\n"
            'INSERT INTO merchantlist(merchantid,slot,item) VALUES '+
            ','.join('(99225,'+record.replace('\t',',')+')' for record in stock.splitlines())+';')
        sql(MIGRATION, 'Packwell or storage changed')
        sql(SATCHEL)
        sql('ALTER TABLE nightcap_relic_journal ADD UNIQUE KEY wrong(item_id);\n'+MIGRATION,
            'Packwell or storage changed')
        sql('ALTER TABLE nightcap_relic_journal DROP INDEX wrong;')
        sql('INSERT INTO titles(id,title_set) VALUES (995509,93);\n'+MIGRATION, 'Relic title collision')
        assert sql('SELECT COUNT(*) FROM items WHERE id=900630;') == '0'
        sql('DELETE FROM titles WHERE id=995509; INSERT INTO inventory(character_id,slot_id,item_id) '
            'VALUES(7,23,900630);\n'+MIGRATION,'already referenced')
        sql('DELETE FROM inventory WHERE character_id=7; INSERT INTO merchantlist(merchantid,slot,item) '
            'VALUES(99225,24,14);\n'+MIGRATION, 'Packwell or storage changed')
        sql('DELETE FROM merchantlist WHERE merchantid=99225 AND slot=24;\n'+MIGRATION)
        sql(MIGRATION)
        assert sql('SELECT COUNT(*) FROM merchantlist WHERE merchantid=99225;') == '24'
        assert sql('SELECT bagslots,bagwr,loregroup,price FROM items WHERE id=900630;') == '40\t100\t-1\t100000'
        assert sql('SELECT COUNT(*) FROM titles WHERE title_set BETWEEN 102 AND 109;') == '8'
        sql('INSERT INTO inventory(character_id,slot_id,item_id) VALUES(7,23,900630);'
            'INSERT INTO nightcap_relic_journal(character_id,item_id) VALUES(7,2463),(7,2463),(8,2463) '
            'ON DUPLICATE KEY UPDATE item_id=VALUES(item_id);'
            'UPDATE nightcap_relic_journal SET shortcuts=19 WHERE character_id=7 AND item_id=2463;')
        sql('SET @retire_reliquary=1;\n'+MIGRATION)
        assert sql('SELECT COUNT(*) FROM merchantlist WHERE merchantid=99225;') == '23'
        assert sql('SELECT item_id FROM inventory WHERE character_id=7;') == '900630'
        assert sql('SELECT shortcuts FROM nightcap_relic_journal ORDER BY character_id;') == '19\n0'
        sql(MIGRATION)
        assert sql('SELECT item FROM merchantlist WHERE merchantid=99225 AND slot>=23 ORDER BY slot;') == '900629\n900630'
        print('Passed predecessor, collision rollback, owner isolation, unique credit, titles, retire and reinstall.')
    finally:
        sp.run(['docker','stop','-t','5',name],check=True)


if __name__ == '__main__':
    main()
