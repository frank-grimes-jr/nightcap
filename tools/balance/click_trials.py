"""Evaluate the reserved 33 clicks with extracted zone timing and channeling code."""
import csv
import itertools
import json
import os
from pathlib import Path
from statistics import median
import subprocess
from tempfile import TemporaryDirectory

from verify_cpp import extract_function

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'docs/items/ascended-clicks'


def source():
    zone = ROOT / 'server-mods/code/zone'
    spells = (zone / 'spells.cpp').read_text(encoding='utf8')
    mob = (zone / 'mob.cpp').read_text(encoding='utf8')
    # The item path uses the player channel calculation, without the gem-only AA adjustment.
    begin = spells.index('channelchance = 30 + GetSkill(')
    end = spells.index('if (IsClient() && slot < CastingSlot::MaxGems', begin)
    cap = 'if(attacked_count > 15) attacked_count = 15;'
    assert cap in spells and 'spellend_timer.Start(10, true)' in spells
    return r"""
#include <algorithm>
#include <cstdint>
#include <iostream>
using uint16=uint16_t;
using int32=int32_t;
enum Focus {focusSpellHaste, focusFcCastTimeAmt, focusFcCastTimeMod2};
namespace EQ { namespace skills { enum {SkillChanneling}; } }
namespace Class { enum {Ranger=4,ShadowKnight=5,Paladin=3,Beastlord=15}; }
namespace SpellEffect { enum {CurrentHP=0,BardAEDot=334}; }
constexpr int EFFECT_COUNT=12;
struct Spell {
    int good_effect, buff_duration_formula, buff_duration, effect_id[12], base_value[12];
} spells[1];
struct Mob {
    int level, primary, haste, skill;
    bool IsClient() const { return true; }
    bool IsValidSpell(uint16 id) const { return id==0; }
    bool IsDetrimentalSpell(uint16 id) const { return !spells[id].good_effect; }
    int GetFocusEffect(Focus f, uint16) { return f==focusSpellHaste ? haste : 0; }
    int GetClass() const { return primary; }
    int GetLevel() const { return level; }
    int GetSkill(int) const { return skill; }
    bool IsInstantCastDot(uint16) const;
    int32 GetActSpellCasttime(uint16, int32);
    float channel(int attacked_count) {
        if (!attacked_count || primary==8) return 100;
        float channelchance=0, channelbonuses=0;
""" + cap + '\n' + spells[begin:end] + r"""
        return channelchance;
    }
};
""" + extract_function(spells, 'int CalcBuffDuration_formula(int level, int formula, int duration)\n{') + '\n' + \
        extract_function(spells, 'bool Mob::IsInstantCastDot(uint16 spell_id) const') + '\n' + \
        extract_function(mob, 'int32 Mob::GetActSpellCasttime(') + r"""
int main() {
    Mob m{};
    int base;
    auto &s=spells[0];
    while (std::cin >> m.level >> m.primary >> m.haste >> m.skill >> base
                    >> s.good_effect >> s.buff_duration_formula >> s.buff_duration) {
        for (int i=0;i<12;i++) std::cin >> s.effect_id[i] >> s.base_value[i];
        int ms=m.GetActSpellCasttime(0,base);
        std::cout << ms << " " << CalcBuffDuration_formula(m.level,s.buff_duration_formula,s.buff_duration);
        for(int i=0;i<=15;i++) std::cout << " " << m.channel(i);
        std::cout << "\n";
    }
}
"""


def native(requests):
    with TemporaryDirectory(prefix='nc-click-') as tmp:
        cpp = Path(tmp) / 'timing.cpp'
        cpp.write_text(source(), encoding='utf8')
        binary = Path(tmp) / 'timing.exe'
        subprocess.run([os.getenv('CXX', 'g++'), '-std=c++14', '-O2', str(cpp), '-o', str(binary)], check=True)
        rows = subprocess.check_output([str(binary)], text=True, input='\n'.join(requests)+'\n').splitlines()
    assert len(rows) == len(requests)
    for row in rows:
        ms, ticks, *chance = map(float, row.split())
        assert len(chance) == 16 and ms > 0
        yield int(ms), int(ticks), chance


def exposure(ms, chances):
    # Integrate all starting phases of a periodic landed melee hit every two seconds.
    n, tail = divmod(ms, 2000)
    return (chances[min(n, 15)] * (2000-tail) + chances[min(n+1, 15)] * tail) / 2000


def reference_rates():
    """Median gross incoming damage per ms as a percentage of starting HP."""
    with (DATA/'controls.csv').open(encoding='utf8', newline='') as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 60 and len({r['boss'] for r in rows}) == 10
    rates = {}
    for stage, aa in [('entry', 1800), ('progress', 3402)]:
        part = [r for r in rows if r['plan'] == 'arcane_'+stage]
        assert len(part) == 30 and all(r['classes']=='12/2/13' and int(r['spent_aa'])==aa for r in part)
        assert {(r['boss'], int(r['seed'])) for r in part} == {
            (r['boss'], seed) for r in rows for seed in (11, 12, 13)}
        rates[stage] = median(int(r['incoming']) / float(r['seconds']) / int(r['hp_start']) / 10
                              for r in part)
    return rates


def run():
    rates = reference_rates()
    inputs = [json.loads(line) for line in (DATA/'inputs.ndjson').read_text(encoding='utf8').splitlines()]
    caps = {(r[1], r[2]): r[3] for r in inputs if r[0]=='cap'}
    spells = {r[1]: r for r in inputs if r[0]=='spell'}
    with (DATA/'trials.csv').open(encoding='utf8', newline='') as f:
        trials = list(csv.DictReader(f))
    assert len(trials) == len({t['id'] for t in trials}) == 33
    requests, scenarios = [], []
    for item, level, haste in itertools.product(trials, (50, 60), (0, 15)):
        s = spells[int(item['spell_id'])]
        assert s[2] == item['effect'] and not s[3] and int(item['clicklevel']) == (46 if item['id']=='960405' else 0)
        assert max(int(item['reqlevel']), int(item['clicklevel2'])) <= level
        effects = [int(v) for pair in item['effects'].split() for v in pair.split('/')]
        effects += [254, 0] * (12-len(effects)//2)
        mask = int(item['classes'])
        primary = (mask & -mask).bit_length()
        # Pair the eligible primary with Cleric or Magician for a fully trained channel skill.
        skill = max(caps.get((level, primary), 0), caps[level, 2 if primary!=2 else 13])
        for field in ('old_ms', 'new_ms', 'recommend_ms'):
            args = [level, primary, haste, skill, item[field], s[4], item['duration_formula'], item['duration'], *effects]
            requests.append(' '.join(map(str, args)))
        scenarios.append((item, level, haste, primary, skill))
    output = iter(native(requests))
    for item, level, haste, primary, skill in scenarios:
        result = dict(id=item['id'], effect=item['effect'], level=level, primary=primary, haste_pct=haste, channel=skill)
        for label in ('old', 'trial', 'recommend'):
            ms, ticks, chances = next(output)
            p = exposure(ms, chances)
            # Success before the next forced move, uniform phase on a 12 s schedule.
            free = max(0, 12000-ms) / 12000
            result.update({label+'_ms':ms, label+'_ticks':ticks, label+'_melee_pct':round(p, 3),
                           label+'_move_and_melee_pct':round(free*p, 3)})
            for period in (8, 18):
                result[f'{label}_move_{period}s_pct'] = round(max(0, 1-ms/(period*1000))*p, 3)
            for stage, rate in rates.items():
                result[f'{label}_{stage}_gross_hp_pct'] = round(ms*rate, 3) if level == 60 else ''
            for pause in (800, 1200):
                # 300-second uninterrupted throughput ceiling, including the final completed cast.
                cycle = ms + max(int(item['recastdelay'])*1000, pause)
                count = 1 + (300000-ms)//cycle
                limit = int(item['maxcharges'])
                result[f'{label}_uses_{pause}'] = min(count, limit) if limit >= 0 else count
        assert result['old_ticks'] == result['trial_ticks'] == result['recommend_ticks']
        assert result['old_ms'] >= result['recommend_ms'] >= result['trial_ms']
        assert result['old_ms'] > result['trial_ms']
        yield result
    assert next(output, None) is None


if __name__ == '__main__':
    rows = list(run())
    with (DATA/'results.csv').open('w', encoding='utf8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    print(f'{len(rows)} matched timing comparisons')
