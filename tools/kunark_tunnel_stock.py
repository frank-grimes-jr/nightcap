"""Compile only reviewed vendor assignments. Pair with the zone purchase gate."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLASSES = 'WAR CLR PAL RNG SHD DRU MNK BRD ROG SHM NEC WIZ MAG ENC BST BER'.split()
CLASSIC = [4,164,66,64,66,236,5,63,4,165,176,204,181,275,71,3]


def additions():
    slots = CLASSIC.copy()
    result = []
    with (ROOT/'config/kunark-classes.csv').open(encoding='utf8') as source:
        for row in csv.DictReader(source):
            if row['decision'] not in ('allow','continuity') or row['route'] not in ('Era vendor','Bypass vendor'):
                continue
            index = CLASSES.index(row['class'])
            slots[index] += 1
            # Preserve the primary stock scroll ID, including 19338 for Fetter.
            item = int(row['items'].split('|')[0])
            assert item != 19436 and 51 <= int(row['level']) <= 60
            result.append((99300+index, slots[index], item, int(row['id'])))
    assert len(result) == len({(m,i) for m,_,i,_ in result}) == 210
    assert max(slots) <= 500
    return result


def insert_sql():
    values = ','.join(f'({m},{s},{i},1)' for m,s,i,_ in additions())
    return 'INSERT INTO merchantlist (merchantid,slot,item,min_expansion) VALUES '+values+';'


def rollback_sql():
    keys = ','.join(f'({m},{s},{i})' for m,s,i,_ in additions())
    return 'DELETE FROM merchantlist WHERE min_expansion=1 AND (merchantid,slot,item) IN ('+keys+');'
