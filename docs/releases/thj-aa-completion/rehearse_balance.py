"""Paired diagnostic encounters for the restored offensive and sustain AAs."""
import contextlib
from dataclasses import replace
import io
import json
from pathlib import Path
from statistics import mean
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / name) for name in ('tools', 'tools/balance', 'tools/tests')]
from aa_tbs_policy import compile_policy
from encounter import Action, Actor, simulate
from encounter_cli import parse_actor
from test_aa_availability import execute
import thj_aa_completion_pool as pool

SEEDS = range(1729, 1761)
TIERS = ('Base', 'Polished', 'Exalted', 'Ascended')
GEAR = ROOT / 'docs/balance/native-equipped-stats.json'
NAGAFEN = ROOT / 'tools/balance/fixtures/nagafen-melee-control.json'


def costs(catalog, policy):
    """Return the price of all legally reachable ranks and their prerequisites."""
    legal = {(r['ability_id'], r['ordinal']): r['rank_id'] for r in compile_policy(catalog, policy)}
    ranks = {r['id']: r for r in catalog['aa_ranks']}
    prerequisites = {}
    for r in catalog['aa_rank_prereqs']:
        prerequisites.setdefault(r['rank_id'], []).append((r['aa_id'], r['points']))

    def spend(family, ordinal):
        bought = set()

        def visit(a, n):
            for previous in range(1, n + 1):
                rank = legal[a, previous]
                if rank not in bought:
                    bought.add(rank)
                    for required, depth in prerequisites.get(rank, []):
                        visit(required, depth)
        visit(family, ordinal)
        return sum(ranks[r]['cost'] for r in bought)

    return spend, legal


def measurements(gear, catalog, legal):
    # Ordered base effects from the RoF2 Warlord's Tenacity spell rows
    # 4925 / 4927 / 5938, respectively SPA 69, 79 and 0.
    source = (ROOT / 'tools/tests/fixtures/thj_aa_execute.cpp').read_text().split('int main()')[0]
    source += '#include <iostream>\nint main(){\n'
    rows = []
    for tier in TIERS:
        mana = gear['war-clr-wiz', tier]['mana']
        for rank in (1, 2, 3):
            spell = 11067 + rank
            rows.append((f'blaze/{tier}/{rank}',
                         f'NightcapTHJ::ManaBurnDamage({spell},NightcapTHJ::PercentMana({mana},40))',
                         f'NightcapTHJ::PercentMana({mana},40)'))
    for rank, values in [(1, (500, 567, -67)), (3, (1500, 1700, -200)), (6, (5000, 5680, -680))]:
        rows.append((f'tenacity/{rank}', *(f'NightcapTHJ::TenacityValue({v},50)' for v in values)))
    source += 'Mob attacker,target; attacker.client=true;target.hp=1000;\n'
    for level, rank in [(10, 1), (35, 3), (50, 7)]:
        rank_id = legal[218, rank]
        raw = next(e['base2'] for e in catalog['aa_rank_effects']
                   if e['rank_id'] == rank_id and e['effect_id'] == 217)
        source += f'attacker.level=target.level={level};\n'
        for flag in ('ordinary', 'rare', 'raid'):
            source += f'target.raid={str(flag=="raid").lower()};target.rare={str(flag=="rare").lower()};\n'
            source += f'std::cout<<"headshot/{level}/{flag} "<<NightcapAAExecute::Damage(&attacker,&target,{raw})<<"\\n";\n'
    for name, *expressions in rows:
        source += f'std::cout<<"{name}"' + ''.join('<<" "<<' + e for e in expressions) + '<<"\\n";\n'
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        execute(source + '}')
    return {name: list(map(int, values)) for name, *values in (
        line.split() for line in output.getvalue().splitlines())}


def simulate_pair(build, enemy, before_actions, after_actions, debts=(0, 0)):
    metrics = []
    for actions, debt in zip((before_actions, after_actions), debts):
        player = Actor(build['profile'], build['hp'], build['mana'], actions=actions, level=50,
                       mitigation=build['ac_sum'], avoidance=build['avoidance'],
                       shielding=build['shielding'], incoming_melee_modifier=-5)
        pressure = replace(enemy, actions=(Action('Tenacity debt', 'dot', debt, duration_ms=18000,
                                                  recast_ms=3600000, first_ready_ms=6000),))
        metrics.append([simulate(player, pressure, seed=s, duration_ms=24000) for s in SEEDS])
    summary = {}
    for name in ('damage', 'healing', 'hp', 'mana'):
        totals = [[r['player'][name] for r in group] for group in metrics]
        summary[name] = [round(mean(values), 2) for values in totals]
    summary['survivors'] = [sum(r['player']['hp'] > 0 for r in group) for group in metrics]
    return summary


def run():
    before, _, catalog, policy = pool.build()
    old_spend, old_legal = costs(before, json.loads((HERE / 'policy-before.json').read_text()))
    new_spend, legal = costs(catalog, policy)
    assert (625, 1) in old_legal and (625, 2) not in old_legal
    assert (300, 1) not in old_legal and (218, 1) not in old_legal
    source = json.loads(GEAR.read_text())['builds']
    gear = {(b['profile'], b['tier']): b for b in source}
    enemy = parse_actor(json.loads(NAGAFEN.read_text())['enemy'])
    native = measurements(gear, catalog, legal)
    results = []
    for tier, blaze, tenacity in zip(TIERS, (0, 1, 2, 3), (0, 1, 3, 6)):
        before_rank = min(1, blaze)
        after = native[f'blaze/{tier}/{blaze}'] if blaze else (0, 0)
        prior = native[f'blaze/{tier}/{before_rank}'] if before_rank else (0, 0)

        def cast(values):
            return (Action('Volatile Mana Blaze', 'damage', values[0], mana=values[1],
                           first_ready_ms=1000, recast_ms=3600000),)

        wizard = gear['war-clr-wiz', tier]
        results.append(dict(profile=wizard['profile'], gear=tier, line='Volatile Mana Blaze',
                            before_rank=before_rank, after_rank=blaze,
                            spent=[old_spend(625, before_rank), new_spend(625, blaze)],
                            measured=simulate_pair(wizard, enemy, cast(prior), cast(after))))
        monk = gear['war-clr-mnk', tier]
        cap, heal, debt = native[f'tenacity/{tenacity}'] if tenacity else (0, 0, 0)
        def heal_action(n):
            return (Action('Warlord Tenacity', 'heal', n, first_ready_ms=6000,
                           recast_ms=3600000),)
        results.append(dict(profile=monk['profile'], gear=tier, line='Warlord Tenacity',
                            before_rank=0, after_rank=tenacity, spent=[0, new_spend(300, tenacity)],
                            additional_cap=cap, heal=heal, periodic_debt=debt,
                            measured=simulate_pair(monk, enemy, heal_action(0), heal_action(heal),
                                                   (0, -debt))))
        results.append(dict(profile=wizard['profile'], gear=tier, line='Volatile Mana Blaze + Warlord Tenacity',
                            before_ranks=[before_rank, 0], after_ranks=[blaze, tenacity],
                            spent=[old_spend(625, before_rank), new_spend(625, blaze) + new_spend(300, tenacity)],
                            measured=simulate_pair(wizard, enemy, cast(prior) + heal_action(0),
                                                   cast(after) + heal_action(heal), (0, -debt))))
    shots = []
    for level, rank in ((10, 1), (35, 3), (50, 7)):
        for flag in ('ordinary', 'rare', 'raid'):
            amount, = native[f'headshot/{level}/{flag}']
            actor = Actor('RNG/ROG/CLR', 1000, level=level, actions=(
                Action('Qualified Headshot', 'damage', amount, recast_ms=3600000),))
            target = Actor('Matched humanoid', 1000, level=level)
            hit = simulate(actor, target, duration_ms=1000, seed=1729)['player']['damage']
            assert hit == amount
            shots.append(dict(profile=actor.name, level=level, rank=rank, spent=new_spend(218, rank),
                              target=flag, additional_damage_per_qualifying_proc=hit))
    return dict(seeds=[SEEDS.start, SEEDS.stop-1], seconds=24, paired_trials=len(results)*len(SEEDS),
                protected_boss='Lord Nagafen melee control, level 55', encounters=results, headshot=shots)


if __name__ == '__main__':
    (HERE / 'balance-results.json').write_text(json.dumps(run(), indent=2)+'\n', encoding='utf-8')
