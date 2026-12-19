"""Render the paired MariaDB catalog and routines. Never connects to a realm."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SQL = ROOT / 'server-mods/sql'
# Normal drop ID, PEQ name, verified source, asking price in whole platinum.
# New Nightcap prices reflect the three-hour supply. No external auction quotes.
CLASSIC = [
    (1360, 'Shining Metallic Robes', 'gukbottom', 3200),
    (1365, 'Flowing Black Silk Sash', 'gukbottom', 4600),
    (1401, 'Embroidered Black Cape', 'gukbottom', 1200),
    (1409, 'Hooded Black Cloak', 'mistmoore', 2000),
    (1412, 'Green Silken Drape', 'soldungb', 1800),
    (2406, 'Thick Banded Belt', 'gukbottom', 2800),
    (2468, 'Executioners Hood', 'gukbottom', 1400),
    (4403, 'Enameled Black Chestplate', 'gukbottom', 2400),
    (4407, 'Golden Efreeti Boots', 'soldungb', 4000),
    (5500, 'Short Sword of the Ykesha', 'gukbottom', 4200),
    (7502, 'Serrated Bone Dirk', 'gukbottom', 1800),
    (10141, 'Runed Cowl', 'gukbottom', 1600),
    (10151, 'Adamantite Band', 'gukbottom', 2600),
    (10165, 'Diamondine Earring', 'mistmoore', 1000),
]
KUNARK = [
    (5161, 'Blade of the Green Dragon Eye', 'sebilis', 9400),
    (5626, 'Luminary Two Handed Sword', 'kaesora', 5600),
    (7222, 'Sebilite Croaking Dirk', 'sebilis', 9800),
    (7224, 'Kylong War Dagger', 'kaesora', 6000),
    (7225, 'Kylong Hunting Knife', 'kaesora', 5400),
    (7252, 'Dagger of Frost', 'kaesora', 6800),
    (9027, 'Shield of Spectral Essence', 'kaesora', 5800),
    (9028, 'Strathbone Shell Shield', 'kaesora', 5000),
    (11974, 'Tree Weave', 'dreadlands', 8200),
    (14713, 'Mantle of Mirth', 'droga', 5200),
    (14714, 'Earring of Essence', 'droga', 7600),
    (14715, 'Gauntlets of Potence', 'droga', 6600),
    (14721, 'Essence of Dol', 'droga', 6400),
    (14722, 'Idol of the Thorned', 'droga', 7800),
]


def original():
    capture = json.loads((ROOT / 'docs/economy/generated/catalog.json').read_text())
    return [(i['id'], 'tunnel', 0, -1, i['find_cp'], i['sell_cp'], i['buy_cp'],
             i['source_url'], capture['captured_at'][:10])
            for i in capture['items'] if i['pool'] == 'tunnel']


def catalog():
    return [(item, 'tunnel', era, -1, pp * 1000, pp * 1000, pp * 250,
             f'docs/economy/tunnel-market.md#{zone}', '2026-12-19')
            for era, pool in enumerate((CLASSIC, KUNARK)) for item, _, zone, pp in pool]


def values(rows):
    return ',\n'.join(str(row) for row in rows)


def render(rollback=False):
    before, after = original(), catalog()
    routines = (SQL / '2026-12-19-tunnel-market.sql').read_text()
    if rollback:
        before, after = after, before
        old = (SQL / '2026-09-21-multi-offer-market.sql').read_text()
        routines = old[old.rindex('DELIMITER //'):] + '\nDROP PROCEDURE IF EXISTS nightcap_market_refresh;\n'
    items = [(item, name) for item, name, _, _ in CLASSIC + KUNARK]
    return f"""-- Stopped game only. Run in batch mode, abort on first error.
CREATE TEMPORARY TABLE expected_market LIKE nightcap_market_catalog;
INSERT INTO expected_market VALUES {values(before)};
CREATE TEMPORARY TABLE target_market LIKE nightcap_market_catalog;
INSERT INTO target_market VALUES {values(after)};
CREATE TEMPORARY TABLE market_names (item_id INT PRIMARY KEY, label VARCHAR(100));
INSERT INTO market_names VALUES {values(items)};
DELIMITER //
BEGIN NOT ATOMIC
  DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;
  START TRANSACTION;
  IF (SELECT COUNT(*) FROM nightcap_market_state WHERE id=1 AND loot_multiplier=4 AND buy_cost_mod=2.5)<>1
     OR (SELECT COUNT(*) FROM nightcap_market_catalog WHERE pool='tunnel')<>{len(before)}
     OR (SELECT COUNT(*) FROM expected_market e JOIN nightcap_market_catalog c
         USING(item_id,pool,min_expansion,max_expansion,find_cp,sell_cp,buy_cp,source_url,captured_at))<>{len(before)}
     OR (SELECT COUNT(*) FROM nightcap_market_actors WHERE zone_id=22 AND kind='sell')<>10
     OR (SELECT COUNT(*) FROM nightcap_market_actors WHERE zone_id=22 AND kind='buy')<>6 THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Unexpected market baseline';
  END IF;
  IF (SELECT COUNT(*) FROM target_market t JOIN market_names m ON m.item_id=t.item_id
      JOIN items i ON i.id=t.item_id AND BINARY i.name=BINARY m.label
      WHERE i.nodrop<>0 AND i.norent<>0 AND i.stackable=0 AND i.maxcharges=0
        AND i.itemclass=0 AND i.questitemflag=0 AND i.attuneable=0
        AND t.sell_cp>i.price*2.5*1.04 AND t.sell_cp>i.price*i.sellrate*1.05*1.04
        AND NOT EXISTS (SELECT 1 FROM merchantlist l WHERE l.item=i.id))<>{len(after)} THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Check item identities, pricing and merchant sources';
  END IF;
  DELETE c FROM nightcap_market_catalog c JOIN expected_market e ON e.item_id=c.item_id;
  INSERT INTO nightcap_market_catalog SELECT * FROM target_market;
  COMMIT;
END //
DELIMITER ;
DROP TEMPORARY TABLE expected_market,target_market,market_names;
{routines}"""


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rollback', action='store_true')
    print(render(parser.parse_args().rollback))
