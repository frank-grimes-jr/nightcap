"""Rehearse both eras on an isolated MariaDB using only LocalDev content."""
from collections import defaultdict
from pathlib import Path
import json
import subprocess
import sys
import time
import uuid

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import tunnel_market as market


def run():
    source = 'akk-stack-mariadb-1'
    name = 'nc-market-qa-' + uuid.uuid4().hex[:12]
    image = subprocess.check_output(['docker', 'inspect', '-f', '{{.Image}}', source], text=True).strip()
    ids = ','.join(str(row[0]) for row in market.catalog())
    auth = '--defaults-extra-file=/run/local-secrets/client.cnf'

    def read(query):
        return subprocess.check_output(['docker', 'exec', source, 'mariadb', auth, '-NB', 'peq', '-e', query])

    def dump(*tables, where=None, schema=False):
        args = ['docker', 'exec', source, 'mariadb-dump', auth, '--skip-triggers', '--skip-lock-tables',
                '--single-transaction', '--skip-add-locks', '--compact']
        if schema:
            args.append('--no-data')
        if where:
            args.append('--where=' + where)
        return subprocess.check_output(args + ['peq', *tables])

    def sql(query, fail=None):
        data = query.encode() if isinstance(query, str) else query
        result = subprocess.run(['docker', 'exec', '-i', name, 'mariadb', '-uroot', '-NB', 'trial'],
                                input=data, capture_output=True)
        if fail:
            assert result.returncode and fail in result.stderr.decode(), result.stderr[-900:]
        elif result.returncode:
            raise RuntimeError(result.stderr.decode()[-1600:])
        return result.stdout.decode().strip()

    drops = read(f"""SELECT DISTINCT d.item_id,s.zone FROM lootdrop_entries d
        JOIN loottable_entries t ON t.lootdrop_id=d.lootdrop_id JOIN npc_types n ON n.loottable_id=t.loottable_id
        JOIN spawnentry e ON e.npcID=n.id JOIN spawn2 s ON s.spawngroupID=e.spawngroupID
        WHERE d.item_id IN ({ids}) AND s.version=0 AND d.chance>0 AND n.name NOT LIKE '%Fabled%'""")
    for item, _, zone, _ in market.CLASSIC + market.KUNARK:
        assert f'{item}\t{zone}' in drops.decode().splitlines(), (item, zone)
    snapshot = b'\n'.join([
        dump('nightcap_market_catalog', 'nightcap_market_actors', 'nightcap_market_state'),
        dump('nightcap_market_offers', 'nightcap_market_trades', schema=True),
        dump('items', where=f'id in ({ids}) OR id IN (SELECT item_id FROM nightcap_market_catalog)'),
        dump('npc_types', where='id IN (SELECT npc_id FROM nightcap_market_actors)'),
        dump('merchantlist', where=f'item in ({ids}) OR item IN (SELECT item_id FROM nightcap_market_catalog)'),
    ])
    subprocess.run(['docker', 'run', '--rm', '-d', '--network', 'none', '--name', name,
                    '-e', 'MARIADB_ALLOW_EMPTY_ROOT_PASSWORD=1', '-e', 'MARIADB_DATABASE=trial',
                    image, '--skip-networking'], check=True, stdout=subprocess.DEVNULL)
    try:
        for _ in range(30):
            # The container only has a Unix socket. Wait for the final server
            # after the image's temporary bootstrap server exits.
            if subprocess.run(['docker', 'exec', name, 'sh', '-c',
                               'test "$(cat /proc/1/comm)" = mariadbd && mariadb -uroot trial -e "SELECT 1"'],
                              capture_output=True).returncode == 0:
                break
            time.sleep(0.5)
        else:
            raise RuntimeError('Disposable MariaDB did not finish initialization')
        sql(snapshot)
        catalog = 'SELECT * FROM nightcap_market_catalog ORDER BY item_id'
        original = sql(catalog)
        sql('UPDATE items SET nodrop=0 WHERE id=7222')
        sql(market.render(), 'Check item identities')
        assert sql(catalog) == original
        sql('UPDATE items SET nodrop=1 WHERE id=7222')
        sql(market.render())
        sql(market.render(), 'Unexpected market baseline')
        state = 'SELECT epoch FROM nightcap_market_state WHERE id=1'
        offers = 'SELECT * FROM nightcap_market_offers ORDER BY npc_id,item_id'
        cities = ('SELECT npc_id,zone_id,kind,item_id,price_cp,remaining FROM nightcap_market_offers '
                  "WHERE kind='find' ORDER BY npc_id")
        tick = 'CALL nightcap_market_refresh(1,4,2.5,0);'
        due = 'UPDATE nightcap_market_state SET rotated_at=NOW()-INTERVAL 3 HOUR;'
        sql('CALL nightcap_market_rotate(0,4,2.5);')
        assert sql("""SELECT COUNT(*),SUM(c.min_expansion) FROM nightcap_market_offers o
            JOIN nightcap_market_catalog c USING(item_id) WHERE o.zone_id=22""") == '32\t0'
        sql('CALL nightcap_market_rotate(1,4,2.5);')
        sql("UPDATE nightcap_market_offers SET remaining=0 WHERE kind='find' LIMIT 1; "
            "INSERT INTO nightcap_market_trades(epoch,npc_id,character_id,kind,item_id,price_cp) "
            "SELECT epoch,npc_id,77,kind,item_id,price_cp FROM nightcap_market_offers WHERE npc_id=999500 LIMIT 1; "
            "UPDATE nightcap_market_offers SET remaining=0 WHERE npc_id=999500 LIMIT 1;")
        preserved = sql(cities)
        assert len(preserved.splitlines()) == 10
        receipt = sql('SELECT * FROM nightcap_market_trades')
        baseline = sql(offers)
        epoch = int(sql(state))
        sql('UPDATE nightcap_market_state SET rotated_at=NOW()-INTERVAL 179 MINUTE;'+tick)
        assert sql(offers) == baseline and int(sql(state)) == epoch
        sql(due+'CALL nightcap_market_refresh(1,5,2.5,0);', 'Reprice market')
        sql('UPDATE items SET questitemflag=1 WHERE id=7222;'+tick, 'Incomplete tunnel')
        assert sql(offers) == baseline and int(sql(state)) == epoch
        sql('UPDATE items SET questitemflag=0 WHERE id=7222;')
        seen = defaultdict(set)
        previous = {}
        totals = []
        prices = {row[0]: row for row in market.catalog()}
        # Check all rotations in one connection so Windows Docker startup
        # overhead does not dominate the rehearsal.
        sample = (state + "; SELECT 'offers'; " + offers + "; SELECT 'cities'; " +
                  cities + "; SELECT 'receipt'; SELECT * FROM nightcap_market_trades;")
        batches = sql(sample + ("SELECT 'next';" + due + tick + tick + sample) * 14).split('\nnext\n')
        assert len(batches) == 15
        for offset, batch in enumerate(batches):
            generation, batch = batch.split('\noffers\n')
            rows, batch = batch.split('\ncities\n')
            city_rows, audit = batch.split('\nreceipt\n')
            assert int(generation) == epoch + offset
            current = {}
            payout = 0
            for line in rows.splitlines():
                npc, gen, zone, kind, item, cost, left = line.split('\t')
                assert int(gen) == epoch + offset
                if zone != '22':
                    continue
                entry = prices[int(item)]
                key = npc, entry[2]
                assert key not in current and previous.get(key) != item
                assert int(cost) == entry[6 if kind == 'buy' else 5]
                if kind == 'buy':
                    payout += int(cost) // 1000
                assert not offset or left == '1'
                current[key] = item
                seen[key].add(item)
            assert len(current) == 32 and len({k[0] for k in current}) == 16
            assert city_rows == preserved
            assert audit == receipt
            totals.append(payout)
            previous = current
        assert all(len(pool) == 14 for pool in seen.values())
        sql(market.render(rollback=True))
        assert sql(catalog) == original
        sql('CALL nightcap_market_rotate(1,4,2.5);')
        assert sql('SELECT COUNT(*) FROM nightcap_market_offers') == '42'
        assert sql('SELECT * FROM nightcap_market_trades') == receipt
        return dict(version=sql('SELECT VERSION()'), verified_drops=28, actors=16, classic_only=32,
                    mixed_epochs=15, distinct_items_per_actor=28, min_bid_total_pp=min(totals),
                    max_bid_total_pp=max(totals), retained_city_finds=10, retained_receipt=True,
                    rejected=['unsafe item','replay','rules drift','invalid pool'], rollback='exact catalog')
    finally:
        subprocess.run(['docker', 'stop', name], check=True, stdout=subprocess.DEVNULL)


if __name__ == '__main__':
    print(json.dumps(run(), indent=2))
