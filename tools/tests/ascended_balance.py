"""Replay matched mechanic windows with purchased AAs. No server connections."""
import csv
import gzip
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from verify_triple_backstab_native import STUBS, method

ROOT = Path(__file__).resolve().parents[2]
CODE = ROOT / 'server-mods/code'
DATA = ROOT / 'docs/items/ascended-abilities'
sys.path.insert(0, str(ROOT/'tools'))
import aa_tbs_policy


def builds():
    policy = json.loads((ROOT/'config/aa-policy.json').read_bytes())
    tables = json.loads(gzip.decompress((ROOT/policy['catalog']).read_bytes()))
    legal = {r['rank_id']: r for r in aa_tbs_policy.compile_policy(tables, policy)}
    costs = {r['id']: r['cost'] for r in tables['aa_ranks']}
    assert policy['native_ranks'][0]['rank_id'] == 49998
    for plan in json.loads((DATA/'plans.json').read_bytes()):
        classes = list(map(int, plan['classes'].split('/')))
        mask = sum(1 << (c-1) for c in classes)
        spent, seen, ranks, last = 0, set(), {}, {}
        for pair in plan['purchases'].split():
            rank, cost = map(int, pair.split('/'))
            assert rank not in seen
            seen.add(rank)
            if rank == 49998:
                assert cost == 0
                continue
            row = legal[rank]
            aid = row['ability_id']
            assert costs[rank] == cost and row['level'] <= 60 and row['classes'] & mask, (plan['plan'], row)
            assert row['ordinal'] == ranks.get(aid, 0)+1, (plan['plan'], row)
            for dep, need in row['prereqs'].items():
                # The native Veteran's Wrath check accepts all three Combat Fury families.
                have = max(ranks.get(k, 0) for k in (30, 310, 311)) if aid == 341 and dep == 30 else ranks.get(dep, 0)
                assert have >= need, (plan['plan'], rank, dep, have, need)
            ranks[aid], last[aid] = row['ordinal'], rank
            spent += cost
        effects = [e for e in tables['aa_rank_effects'] if e['rank_id'] in set(last.values())]

        def value(spa):
            return max([0]+[e['base1'] for e in effects if e['effect_id'] == spa])

        assert all(0 <= value(spa) <= 100 for spa in (252, 258, 181))
        yield [plan['plan'], plan['classes'], spent, len(seen), mask, value(252), value(258),
               int(value(253)>0), value(181), sum(e['base1'] for e in effects if e['effect_id']==271),
               value(260), int(any(e['effect_id']==85 and e['base1']==11623 for e in effects))]


def source():
    zone = CODE/'zone'
    step = (zone/'special_attacks.cpp').read_text(encoding='utf8')
    spell = (zone/'spell_effects.cpp').read_text(encoding='utf8')
    casts = (zone/'spells.cpp').read_text(encoding='utf8')
    attack = (zone/'attack.cpp').read_text(encoding='utf8')
    # Call the same production bodies with deterministic rolls, equipment and health boundaries.
    stub = STUBS.replace('enum { Shadowstep=44401 }; ', '').replace('step', 'armed').replace(
        'return pass;', 'return chance == 65 ? frontal : extra;').replace(
        'bool pass=true;', 'bool frontal=false,extra=false;').replace(
        'LiveSlot(Mob* m,int)', 'LiveSlot(Mob* m,Effect)')
    body = (Path(__file__).with_suffix('.cpp')).read_text(encoding='utf8')
    parts = {
        'ROGUE': stub + method(step, 'const EQ::ItemInstance* BackstabWeaponInHand(') +
                 '\n' + method(step, 'void Mob::TryBackstab('),
        'WARD': method(casts, 'if (spell_effectiveness == 100 && spelltar->IsClient()'),
        'ENCORE': method(spell, 'if (spell_id == Ascended::Encore)'),
        'BLIND': method(spell, 'case SpellEffect::Blind:'),
        'POISON': method(spell, 'case SpellEffect::PoisonCounter:'),
        'DISEASE': method(spell, 'case SpellEffect::DiseaseCounter:'),
        'SNARE': method(spell, 'if (spell_id == Ascended::Escape)'),
        'PIERCE': method(attack, 'if (IsClient() && weapon && !IsFromSpell && my_hit.damage_done > 0'),
        'TAP': method(attack, 'if (attacker->IsClient() && !iBuffTic && !IsBuffSpell(spell_id) && origin'),
    }
    for tag, code in parts.items():
        assert body.count('/*'+tag+'*/') == 1
        body = body.replace('/*'+tag+'*/', code)
    return body


def run():
    rows = list(builds())
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        cpp, exe = tmp/'fixture.cpp', tmp/'fixture.exe'
        cpp.write_text(source(), encoding='utf8')
        if sys.platform == 'win32':
            (tmp/'build.cmd').write_text(
                '@echo off\ncall "C:\\BuildTools\\VC\\Auxiliary\\Build\\vcvars64.bat" >nul\n'
                f'cl /nologo /EHsc /W4 /std:c++17 /I"{CODE}" fixture.cpp /Fe:fixture.exe\n')
            cmd = ['cmd', '/d', '/c', str(tmp/'build.cmd')]
        else:
            cmd = ['g++','-std=c++17','-Wall','-Wextra','-Werror','-I',str(CODE),str(cpp),'-o',str(exe)]
        subprocess.run(cmd, cwd=tmp, check=True)
        raw = subprocess.check_output([str(exe)], input=''.join(' '.join(map(str,row))+'\n' for row in rows), text=True)
        results = list(csv.DictReader(io.StringIO(raw)))
        assert len(results) == len(rows)
        for build, result in zip(rows, results):
            assert result['plan'] == build[0] and int(result['spent']) == build[2]
        return raw


if __name__ == '__main__':
    raw = run()
    if sys.argv[1:] == ['--write']:
        (DATA/'balance.csv').write_text(raw, newline='\n')
    else:
        assert raw == (DATA/'balance.csv').read_text()
    print(raw)
