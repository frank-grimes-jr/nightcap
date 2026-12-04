"""Update reviewed guide source only; never publishes the wiki."""
import argparse
import json
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]

def main():
    p=argparse.ArgumentParser();p.add_argument('--deployed',action='store_true');a=p.parse_args()
    label='Live testing; player acceptance remains open.' if a.deployed else 'Candidate; not yet deployed.'
    sections={
        'combat': '<h2 id="classic-balance">Classic healing and melee progression</h2><p><strong>'+label+'</strong> Light Healing keeps at least 125% of effective Heal Amount as its item bonus on an original direct cast. Minor Healing keeps its 100% floor. Larger existing bonuses are preserved. Greater Healing retains its strength; healing procs, clicks and periodic heals keep their existing formulas.</p><p>Trained Kick recognizes qualifying held classes. Frenzy receives its existing extra-round chances when Berserker is a held class. Skill caps, cooldowns and the ordinary chance formulas remain.</p>',
        'equipment': '<h2 id="classic-balance">Rounded Classic stock stats</h2><p><strong>'+label+'</strong> Selected verified Classic drops, crafted armor, jewelry and class quest gear have stronger healing, spell damage and resource stats across their four qualities. Newly authored bonuses use multiples of five. Wisdom-bearing gear supports healing; Intelligence-bearing gear supports spell damage. Eligible stock items with at least 5 original Strength receive heroic Strength floors of 5, 5, 10 and 10 at Normal, Polished, Exalted and Ascended quality. Stronger existing values are kept.</p><p>The pass covers 702 item families. Custom rewards, existing effects, sockets, weapon damage and delay remain unchanged. Percentages and calculated character totals can still produce uneven numbers. Existing augments retain their definitions and normal stacking limits.</p>',
        'features': '<h2 id="classic-balance">Classic gear and healing progression</h2><p><strong>'+label+'</strong> Earned stock equipment supports healing, spell damage, resource pools and melee progression with rounded bonuses. Faster Light Healing scales with Heal Amount while Greater Healing retains its strength. See <a href="equipment.html#classic-balance">equipment progression</a> and <a href="combat.html#classic-balance">healing and combat skills</a>.</p>',
        'recent-changes': '<h2 id="classic-balance">December 4, 2026 · Classic balance</h2><p><strong>'+label+'</strong> Rounded stat improvements cover 702 verified stock item families. Light Healing gains a 125% Heal Amount floor; Greater Healing and healing procs retain their formulas. Held-class Kick and Frenzy selection are corrected. Custom definitions and AA ranks remain unchanged. See <a href="equipment.html#classic-balance">gear</a> and <a href="combat.html#classic-balance">combat</a>.</p>',
    }
    for slug,section in sections.items():
        path=ROOT/'wiki/articles'/(slug+'.json');d=json.loads(path.read_bytes())
        d['body']=re.sub(r'<h2 id="classic-balance">.*?(?=<h2|\Z)','',d['body'],count=1,flags=re.S)
        d['body']=section+d['body'];d['updated']='2026-12-04'
        source='docs/balance/classic-20261204/README.md and QA.md; '+label
        d['sources']=[s for s in d['sources'] if not s.startswith('docs/balance/classic-20261204/')]+[source]
        if slug=='combat' and a.deployed:
            old='Minor Healing and Light Healing gain at least one healing point per effective Heal Amount on an original cast.'
            new='Minor Healing gains at least 100% and Light Healing at least 125% of effective Heal Amount on an original direct cast.'
            assert old in d['body'] or new in d['body'];d['body']=d['body'].replace(old,new)
            d['body']=d['body'].replace('<p>Healing strength is unchanged. Damage-focus items',
                '<p>The equipment-focus pass preserved base healing strength. Damage-focus items')
        if slug=='equipment' and a.deployed:
            d['body']=d['body'].replace('Existing effects and stats stay unchanged.',
                'Effects retain their existing strength; see <a href="#classic-balance">rounded stock stats</a> for current progression.')
        path.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')

if __name__=='__main__':main()
