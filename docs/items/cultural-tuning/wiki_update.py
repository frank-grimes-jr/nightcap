"""Update a copy of the deployed guide with its earlier staged cultural content."""
import json
import sys
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec


def write(f,data):
    f.write_bytes((json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode())


def update(wiki):
    link='<a href="tradeskills.html#kunark-stats">Kunark cultural armor stats</a>'
    changes={
        'tradeskills':"""<h3 id="kunark-stats">Choosing cultural armor in Kunark</h3>
<p>Compare Ascended pieces for your class and slot. Check your race and deity before gathering materials. Crafting difficulty determines the grade. The same quality can appear in more than one grade.</p>
<table><thead><tr><th>Grade</th><th>What to compare</th><th>Example</th></tr></thead><tbody>
<tr><th>Basic</th><td>Ordinary dungeon armor</td><td>Check the AC and HP on chain gloves, wrists and legs against Goblin Forged Chainmail.</td></tr>
<tr><th>Imbued</th><td>High-end dungeon armor</td><td>Mithaniel Marr’s Imbued Field Plate helm and vambraces each give 39 AC, 90 HP and 80 mana. At level 45 or higher the pair with its first bonus totals 78 AC, 230 HP and 210 mana.</td></tr>
<tr><th>Mastercrafted</th><td>Entry raid armor</td><td>Some plate pieces trade AC for more HP. A Luminant Heraldic Breastplate gives 86 AC, 155 HP and 105 mana before bonuses.</td></tr>
</tbody></table><p>Check click effects, focus effects, regeneration and resists before swapping a raid drop. Additional bonuses depend on your worn pieces, trophy and stones.</p>""",
        'index':'<p>Compare the three crafting grades in the guide to '+link+'.</p>',
        'equipment':'<p>Some Ascended cultural pieces have new AC, HP, mana or magic resistance. Existing copies use the same stats as fresh crafts. See '+link+'.</p>',
        'features':'<p>Three Mastercrafted caster robes get a larger bonus with a Peak trophy and matching Dragonstone. See '+link+'.</p>',
        'recent-changes':'<h2 id="cultural-tuning">December 21, 2026 · Cultural armor stats</h2><p>279 Ascended pieces have revised stats. Three Woven Platinum robes gain extra HP and mana with the required Peak gear. See '+link+'.</p>'}
    for slug,content in changes.items():
        f=wiki/'articles'/(slug+'.json')
        obj=json.loads(f.read_bytes())
        body=obj['body']
        if content in body:
            continue
        if slug=='tradeskills':
            marker='<h3 id="kunark-cultural">'
            old='Each qualifying position adds 25 HP and 2 AC, plus 20 mana if the piece has mana or 4 ATK otherwise.'
            new='Most qualifying positions add 25 HP and 2 AC, plus 20 mana if the piece has mana or 4 ATK otherwise. The Fulvous, Serene and Neriad’s Woven Platinum robes instead gain a total of 125 HP, 2 AC and 130 mana while both requirements are met. Removing the trophy or the fitted stone removes this bonus.'
            assert marker in body and old in body
            body=body.replace(old,new).replace(marker,content+marker)
        else:
            body=content+body
        obj['body']=body
        obj['sources'].append('docs/items/cultural-tuning/README.md')
        obj['keywords']+=['Kunark cultural armor stats','Woven Platinum robes']
        obj.update(updated='2026-12-21',reviewed_at='2026-12-21')
        write(f,obj)
    f=wiki/'changes/topics.json'
    text=f.read_text(encoding='utf-8')
    old='Use Sarnak Blood for cultural supplies. Mastercrafted chests accept a trophy, and Peak trophies unlock bonuses with Prismatic Dragonstones.'
    new='Use Sarnak Blood for cultural supplies. Compare updated Ascended stats and check the special Peak bonus on three Woven Platinum robes.'
    assert old in text or new in text
    f.write_bytes(text.replace(old,new).encode())
    spec=spec_from_file_location('article',wiki/'changes/article.py')
    mod=module_from_spec(spec)
    spec.loader.exec_module(mod)
    write(wiki/'articles/changes.json',mod.article())


if __name__=='__main__':
    for name in sys.argv[1:]:
        update(Path(name))
