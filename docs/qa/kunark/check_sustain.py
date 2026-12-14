"""Validate and summarize the private sustain comparison from the checkout root."""
from collections import Counter, defaultdict
import csv
from pathlib import Path
import re
from statistics import median
import sys

ROOT = Path(__file__).resolve().parent
CODE = ROOT.parents[2] / 'server-mods/code'


def read_rows(path):
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def verify_catalog():
    header = (CODE/'common/kunark_sustain.h').read_text()
    ids = [int(n) for n in re.findall(r'\d+', header.split('Families[] = {')[1].split('};')[0])]
    source = [int(r['id']) for r in read_rows(ROOT/'combat.csv') if r['table']=='items']
    assert ids == sorted({n % 200000 for n in source}) and len(ids) == 122
    assert set(source) == {n+t for n in ids for t in (200000,400000,600000)}
    assert len(re.findall(r'case [0-9]+:',header)) == 16


def groups(path):
    trials = read_rows(path)
    assert len(trials)==414
    lookup = {(r['profile'],r['policy'],r['boss'],r['seed']):r for r in trials}
    assert len(lookup)==414
    grouped = defaultdict(list)
    for (profile,policy,boss,seed),r in lookup.items():
        assert seed in ('1','2','3') and 0 < float(r['seconds']) <= 600
        assert r['outcome'] in ('player_death','npc_death','timeout')
        assert int(r['tenacity_starts']) <= 1
        if policy in ('none','control'):
            other = lookup[profile,'packet',boss,seed]
            assert all(r[k]==other[k] for k in ('outcome','seconds','end_mana','boss_left'))
        else:
            grouped[profile,policy,boss].append(r)
    assert all(len(v)==3 for v in grouped.values())
    return grouped


def summarize(directory):
    before = groups(directory/'sustain/sustain.csv')
    after = groups(directory/'tuned/tuned.csv')
    assert before.keys()==after.keys()
    lines = []
    for key in sorted(after):
        for version,rows in [('before',before[key]),('after',after[key])]:
            counts = Counter(r['outcome'] for r in rows)
            lines.append([*key,version,counts['npc_death'],counts['player_death'],counts['timeout'],
                          *[median(float(r[f]) for r in rows) for f in ('seconds','boss_left','end_mana')],
                          *[sum(int(r[f]) for r in rows) if rows[0][f] else '' for f in
                            ('low_death','stun_death','heal_interrupts','heal_starts','nuke_interrupts','nuke_starts')]])
    return lines


if __name__=='__main__':
    verify_catalog()
    if len(sys.argv)>1:
        rows = summarize(Path(sys.argv[1]))
        dest = ROOT/'sustain-results.csv'
        if '--write' in sys.argv:
            with dest.open('w',newline='') as out:
                writer=csv.writer(out,lineterminator='\n')
                writer.writerow('profile policy boss version wins deaths timeouts seconds boss_pct mana low_deaths stun_deaths heal_interrupts heal_starts nuke_interrupts nuke_starts'.split())
                writer.writerows(rows)
        assert [list(x.values()) for x in read_rows(dest)] == [[str(i) for i in row] for row in rows]
        print('Verified paired trials and duplicate controls')
