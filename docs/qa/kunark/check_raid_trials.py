"""Run beside pool.json and extracted paired and extended private trial directories."""
import csv, json, statistics as st, collections as co
from pathlib import Path
bosses = json.load(open('pool.json'))['raid']

def read(p):
    return json.load(open(p))

def save(file, rows):
    with open(file, 'w', newline='') as out:
        w = csv.DictWriter(out, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
for folder in ['raidpre', 'raidpost', 'raidlong']:
    R = []
    L = {}
    costs = co.Counter()
    for f in sorted(Path(folder).glob('*.json')):
        policy, mode, i, t, k, seed, heal = f.stem.split('-')
        x = read(f)
        b = x['builds'][0]
        e = x['encounter']
        end = e['elapsed_ms']
        tr = e['trace']
        a = tr[-1]
        sec = end / 1000
        assert e['initial_state']['npc_ai'] and e['initial_state']['npc_engaged'] and (e['npc_id'] == int(k))
        assert b['aa_spent'] == 200
        if folder != 'raidlong':
            assert (Path('raidpre') / f.with_suffix('.in').name).read_bytes() == f.with_suffix('.in').read_bytes()
        if folder == 'raidlong' and policy != 'mend':
            prior = read(Path('raidpost') / f.name)['encounter']
            assert tr[:len(prior['trace']) - 1] == prior['trace'][:-1], f
        for z, n in zip(tr, tr[1:]):
            if z['player_casting'] == 1518 and n['player_casting'] == 0:
                costs[z['player_mana'] - n['player_mana']] += 1
        exp = 105 if policy == 'cap' else 0 if policy in ('plain', 'def', 'evade') else 75
        assert e.get('stunAA', 0) == exp and e.get('stunItem', 0) == 0
        if folder != 'raidlong' and i == '7' and (policy in ('plain', 'def', 'evade')):
            L[k, seed, policy] = e
        starts = co.Counter((v['spell'] for v in e['attempts'] if v['accepted']))
        intr = co.Counter()
        last = None
        resists = 0
        for v in e['events']:
            if v['ms'] > end:
                continue
            if v.get('string_id') == 9077:
                resists += 1
            if v.get('source') != e['player_entity_id']:
                continue
            if v['type'] == 'begin_cast':
                last = v
            if v['type'] == 'interruption' and v['id'] == 439 and last and (0 <= v['ms'] - last['ms'] <= last['raw_cast_ms']):
                intr[last['spell']] += 1
                last = None
        hl = [v for v in e['player_ledger']['healing'] if 0 < v['ms'] <= end]

        def total(field):
            return sum((z[field] for z in hl))
        stun = sum((z['stunned'] for z in tr[:-1]))
        R.append(dict(plan=policy, profile='Monk' if i == '7' else 'Wizard', boss=bosses[k].replace('_', ' '), seed=seed, aa=b['aa_spent'], stun_AA=exp, stunned_samples=stun, samples=len(tr) - 1, resist_messages=resists, outcome=e['result'], seconds=sec, left_pct=round(100 * max(0, a['npc_hp']) / tr[0]['npc_hp'], 2), mana=a['player_mana'], died_low=int(e['result'] == 'player_death' and a['player_mana'] < (167 if policy in ('fast', 'cap', 'protect', 'dodge', 'mend') else 185)), superior=starts[9], remedy=starts[1518], divine=starts[1519], interrupts=sum((intr[j] for j in [9, 1518, 1519])), healed=total('healed'), requested=total('requested'), hps=round(total('healed') / sec, 1)))
    print(folder, costs.most_common(6))
    assert len(R) == (72 if folder == 'raidlong' else 180) and len({(x['profile'], x['plan'], x['seed'], x['boss']) for x in R}) == len(R)
    save(folder + 'outcomes.csv', R)
    if not L:
        continue
    M = []
    for k, seed in sorted({(k, n) for k, n, _ in L}):
        runs = [L[k, seed, p] for p in ('plain', 'def', 'evade')]
        end = min([150000] + [e['elapsed_ms'] for e in runs])
        for p, e in zip(['plain', 'def', 'evade'], runs):
            if p != 'plain':
                assert e['discs'][0]['started']
                assert all((any((v['spell'] == e['discs'][0]['id'] for v in z['aa_state']['buffs'])) for z in e['trace'] if 500 <= z['ms'] < end))
            hits = [v for v in e['damage_ledger'] if v['depth'] == 0 and v['source'] == e['player_entity_id'] and (v['spell'] == 65535) and (500 <= v['ms'] < end)]
            dmg = sum((max(0, v['hp_before'] - max(0, v['hp_after'])) for v in hits))
            inc = sum((max(0, v['lost_hp']) for v in e['player_ledger']['incoming'] if 500 <= v['ms'] < end))
            M.append(dict(plan=p, boss=bosses[k].replace('_', ' '), seed=seed, seconds=(end - 500) / 1000, attempts=len(hits), hits=sum((v['hp_after'] < v['hp_before'] for v in hits)), damage=dmg, incoming=inc))
    save(folder + 'melee.csv', M)
    for p in ['plain', 'def', 'evade']:
        v = [r for r in M if r['plan'] == p]
        s = lambda c: sum((x[c] for x in v))
        print(p, *[round(n, 2) for n in [s('seconds'), s('damage') / s('seconds'), s('incoming') / s('seconds'), s('hits') / s('attempts'), s('damage') / s('hits')]])
    for i in ['Monk', 'Wizard']:
        for p in sorted({r['plan'] for r in R}):
            v = [r for r in R if r['profile'] == i and r['plan'] == p]
            if not v:
                continue
            print(i, p, len(v), sum((x['outcome'] == 'npc_death' for x in v)), sum((x['outcome'] == 'player_death' for x in v)), *[round(st.median((x[c] for x in v)), 1) for c in ('seconds', 'left_pct')], *[sum((x[c] for x in v)) for c in ('stunned_samples', 'resist_messages', 'died_low', 'remedy')])
