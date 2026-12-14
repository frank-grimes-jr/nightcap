"""Validate pre/post QA catalogs and write the raid spell and ability review."""
import csv
import re
from collections import defaultdict
from pathlib import Path
import sys

ROOT = Path(__file__).parent


def rows(file):
    with file.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def check(old, new):
    def records(root, file):
        return set((root / file).read_text(encoding='utf8').splitlines())

    for name in ('lists.tsv', 'entries.tsv'):
        assert records(old,name) == records(new,name)
    base = records(old,'npcs.tsv')
    current = records(new,'npcs.tsv')
    assert current == {r for r in base if r.split('\t')[1] not in ('89139','103161')}
    assert len(current) == 3229
    timers = {r['spawn']:r for r in rows(ROOT/'timers.csv')}
    expected = set()
    for line in records(old,'spawns.tsv'):
        r = line.split('\t')
        if r[13] in ('89139','103161'):
            continue
        if r[1] in timers:
            change = timers[r[1]]
            assert r[13] == change['npc']
            r[4:6] = [change['new_time'],change['new_var']]
        expected.add('\t'.join(r))
    assert records(new,'spawns.tsv') == expected
    def active(root):
        return {r['Spawn'] for r in rows(root/'Spawns.csv')}

    assert active(old) == active(new) and len(active(new)) == 7018
    assert records(new,'loot.tsv') == {r for r in records(old,'loot.tsv')
                                       if r.split('\t')[0] not in ('89139','103161')}
    pool_header = ROOT.parents[2]/'server-mods/code/common/kunark_single_roll.h'
    limited = {(n,t,p) for z,n,t,p in re.findall(
        r'\{(\d+), (\d+), (\d+), (\d+)\}', pool_header.read_text())}
    assert len(limited)==25
    # Triggered Skargus is absent from the static spawn graph.
    unseen = limited.copy()
    items = {}
    for line in records(new,'loot.tsv'):
        npc,table,pool,prob,mult,cap,minimum,item,_,chance,copies,*_ = line.split('\t')
        if (npc,table,pool) in limited:
            unseen.remove((npc,table,pool))
            assert chance=='100' and copies==mult=='1'
            assert prob==('20' if 963220<=int(item)<=963228 else '100')
            items[npc,item]=float(prob)
    assert unseen=={('81126','13492','22260')}
    def odds(root):
        return {(r['NPC_ID'],r['Item_ID']):r for r in rows(root/'Odds.csv')}
    baseline=odds(old)
    for key,row in odds(new).items():
        if key in items:
            assert float(row['Any_pct'])==items[key]
            assert float(row['Expected_count'])==items[key]/100
        else:
            assert row==baseline[key],key
    catalog = defaultdict(set)
    for r in rows(ROOT.parents[2]/'config/kunark-classes.csv'):
        catalog[r['id']].add(r['decision'])
    bosses = {r['ID']:r for r in rows(new/'Raids.csv')}
    assert len(bosses)==16
    audit=[]
    for s in rows(new/'Spells.csv'):
        n = bosses.get(s['NPC_ID'])
        if n:
            decisions=catalog[s['Spell_ID']]
            audit.append([n['NPC'],n['ID'],s['List'],s['Spell_ID'],s['Spell'],
                          '/'.join(sorted(decisions)) or 'outside player 51-60 list'])
    assert len([r for r in audit if r[-1]=='hold'])==9
    for n in bosses.values():
        assert n['Slot_pct']=='100.0' and n['Untargetable']=='0'
        assert n['Proc'] or n['Spells']
        if n['Zone']=='veeshan':
            assert n['Base_h']=='12.0'
            assert all(flag in n['Abilities'] for flag in ('Summon','Flurry','QuadrupleAttack'))
    with (new/'Raid-spells.csv').open('w',newline='',encoding='utf8') as f:
        w=csv.writer(f)
        w.writerow(['NPC','NPC_ID','Source list','Spell ID','Name','Player catalog only'])
        w.writerows(audit)
    print(len(audit),'raid spell candidates, 9 held overlaps, 16 raids; spawn, HP, damage, ability and drop catalog checks passed')


if __name__=='__main__':
    check(*map(Path,sys.argv[1:]))
