"""Exercise the real migration and C++ transaction in an isolated MariaDB container.

Run from the checkout with --local-schema and the SQL emitted by test_sell_all.py.
Only schema definitions and Packwell's public offer rows are read from LocalDev.
"""
import argparse
from pathlib import Path
import subprocess
import time
import uuid

ROOT = Path(__file__).resolve().parents[2]
MIGRATION = (ROOT/'eq-solo-gm/scripts/sale_satchel.sql').read_text()
TABLES = ('inventory character_currency merchantlist items merchantlist_temp '
          'trader starting_items ground_spawns sharedbank character_corpse_items '
          'nightcap_bazaar_items object_contents lootdrop_entries tradeskill_recipe_entries')
LOCAL = 'akk-stack-mariadb-1'


def run(sale, full):
    name = 'satchel-' + uuid.uuid4().hex[:12]
    image = subprocess.check_output(['docker', 'inspect', LOCAL, '--format', '{{.Image}}'], text=True).strip()
    local = ['docker', 'exec', LOCAL, 'mariadb', '--defaults-extra-file=/run/local-secrets/client.cnf',
             '--batch', '--raw', '-N', 'peq', '-e']

    def sql(script, error=None):
        result = subprocess.run(['docker', 'exec', '-i', name, 'mariadb', '-N', 'trial'],
                                input=script, text=True, capture_output=True)
        if error:
            assert result.returncode and error in result.stderr, result.stderr[-1200:]
        elif result.returncode:
            raise RuntimeError(result.stderr[-1200:])
        return result.stdout.strip()

    subprocess.run(['docker','run','--rm','--name',name,'--network','none','--tmpfs','/var/lib/mysql',
                    '-e','MARIADB_ALLOW_EMPTY_ROOT_PASSWORD=1','-e','MARIADB_DATABASE=trial','-d',image],check=True)
    try:
        for _ in range(60):
            if not subprocess.run(['docker','exec',name,'mariadb','-N','trial','-e','SELECT 1'],
                                  capture_output=True).returncode:
                break
            time.sleep(1)
        ddl = subprocess.check_output(local+[''.join('SHOW CREATE TABLE '+t+';' for t in TABLES.split())],
                                      text=True)
        import re
        ddl = re.sub(r'(?m)^[a-z_]+\tCREATE TABLE ', ';\nCREATE TABLE ', ddl).lstrip(';\n')
        stock = subprocess.check_output(local+["SELECT slot,item FROM merchantlist WHERE merchantid=99225 ORDER BY slot;"],
                                        text=True)
        sql(ddl+';\nCREATE TABLE npc_types(id INT PRIMARY KEY,name VARCHAR(80),class INT,merchant_id INT);'
            "INSERT INTO npc_types VALUES(999225,'Bartholomew_Packwell',41,99225);\n"
            'INSERT INTO merchantlist(merchantid,slot,item) VALUES '+
            ','.join('(99225,'+row.replace('\t',',')+')' for row in stock.splitlines())+';')
        sql('INSERT INTO inventory(character_id,slot_id,item_id) VALUES(2,23,900629);\n'+MIGRATION,
            'already referenced')
        sql('DELETE FROM inventory WHERE character_id=2; INSERT INTO merchantlist(merchantid,slot,item) VALUES(99225,23,1);\n'
            +MIGRATION,'Packwell stock')
        sql('DELETE FROM merchantlist WHERE slot=23;\n'+MIGRATION)
        sql(MIGRATION)
        assert sql('SELECT COUNT(*) FROM merchantlist WHERE merchantid=99225;')=='23'
        assert sql('SELECT name,bagslots,bagwr FROM items WHERE id=900629;')=='Sale Satchel\t200\t100'
        sql('UPDATE items SET bagwr=50 WHERE id=900629;')
        sql(MIGRATION, 'Unexpected Sale Satchel item')
        assert sql('SELECT bagwr FROM items WHERE id=900629;')=='50'
        sql("INSERT INTO inventory(character_id,slot_id,item_id,guid) VALUES(2,23,900629,501),(2,4209,100,502);"
            "UPDATE items SET bagwr=0 WHERE id=900629;")
        sql(MIGRATION)
        assert sql('SELECT bagwr FROM items WHERE id=900629;')=='100'
        assert sql('SELECT GROUP_CONCAT(guid ORDER BY slot_id) FROM inventory WHERE character_id=2;')=='501,502'
        sql("DELETE FROM inventory WHERE character_id=2;")
        print('Packwell stock, collision rejection and idempotent installation passed.',flush=True)
        if sale:
            test_sale(sql, sale)
            # The last child slot is immediately before the next bag. Keep that neighbor.
            sql("DELETE FROM inventory WHERE character_id=7 AND slot_id BETWEEN 4010 AND 4209; "
                "UPDATE character_currency SET platinum=10,gold=2,silver=3,copper=4 WHERE id=7; "
                "INSERT INTO inventory(character_id,slot_id,item_id,charges,guid) VALUES "+
                ','.join(f"(7,{4010+i},100,3,{200+i})" for i in range(200))+";")
            sql('DELIMITER //\n'+full.strip()+'//\nDELIMITER ;\n')
            assert sql('SELECT COUNT(*),SUM(paid_copper) FROM nightcap_satchel_sales WHERE item_id=100 AND paid_copper=750;')=='201\t150750'
            assert sql('SELECT GROUP_CONCAT(slot_id ORDER BY slot_id) FROM inventory WHERE character_id=7;')=='23,4210'
            assert sql('SELECT platinum FROM character_currency WHERE id=7;')=='160'
            print('All 200 bag slots committed. Adjacent bag, satchel and other character preserved.')
        sql('SET @retire_sale_satchel=1;\n'+MIGRATION)
        assert sql('SELECT COUNT(*) FROM merchantlist WHERE merchantid=99225;')=='22'
        assert sql('SELECT COUNT(*) FROM items WHERE id=900629;')=='1'
        sql(MIGRATION)
        print('Offer retirement, owned definition retention and reinstatement passed.')
    finally:
        subprocess.run(['docker','stop','--timeout','5',name],check=True)


def test_sale(sql, sale):
    sql("""INSERT INTO inventory(character_id,slot_id,item_id,charges,guid,augment_one) VALUES
      (7,23,900629,0,80,0),(7,4010,100,3,81,0),(7,4011,101,5,82,555),
      (7,4012,102,1,83,0),(7,4210,100,3,84,0),(8,4010,100,3,81,0);
      INSERT INTO character_currency(id,platinum,gold,silver,copper) VALUES(7,10,2,3,4);""")
    script = 'DELIMITER //\n'+sale.strip()+'//\nDELIMITER ;\n'
    def counts():
        return sql('SELECT (SELECT COUNT(*) FROM inventory),(SELECT COUNT(*) FROM nightcap_satchel_sales),'
                   '(SELECT platinum*1000+gold*100+silver*10+copper FROM character_currency WHERE id=7);')
    for table, column, change, initial, error in [
            ('inventory','guid',90,80,'Satchel changed'),
            ('inventory','augment_one',999,555,'contents changed'),
            ('inventory','charges',2,3,'contents changed'),
            ('character_currency','platinum',9,10,'wallet changed')]:
        where = {'guid':'character_id=7 AND slot_id=23','augment_one':'character_id=7 AND slot_id=4011',
                 'charges':'character_id=7 AND slot_id=4010','platinum':'id=7'}[column]
        template = f'UPDATE {table} SET {column}={{}} WHERE {where};'
        sql(template.format(change))
        sql(script,error)
        sql(template.format(initial))
        assert counts()=='6\t0\t10234'
    sql(script)
    assert counts()=='4\t2\t11984', counts()
    assert sql('SELECT SUM(paid_copper), COUNT(DISTINCT sale_uuid) FROM nightcap_satchel_sales;')=='1750\t1'
    assert sql('SELECT JSON_VALUE(metadata,"$[1]") FROM nightcap_satchel_sales WHERE item_id=101;')=='555'
    assert sql('SELECT GROUP_CONCAT(slot_id ORDER BY slot_id) FROM inventory WHERE character_id=7;')=='23,4012,4210'
    sql(script,'contents changed')
    assert counts()=='4\t2\t11984'
    print('Sale, two receipts, owner isolation, metadata, replay and late-wallet rollback passed.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--local-schema', action='store_true', required=True)
    parser.add_argument('--sale-sql',type=Path)
    args = parser.parse_args()
    run(args.sale_sql.read_text() if args.sale_sql else None,
        args.sale_sql.with_suffix('.full.sql').read_text() if args.sale_sql else None)
