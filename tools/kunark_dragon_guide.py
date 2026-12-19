"""Stage the private Kunark dragon guide on the current wiki, without publication."""
from pathlib import Path
import json
import sys

LINK = '<a href="kunark-raids.html#dragon-loot">Kunark dragon loot</a>'
HEART = ('<p>Defeat Zordakalicus Ragefire in Skyfire. Open the Impure Heart of Zordak Ragefire. '
         'Put one Pearlescent Seal and one Swirling Pearl inside. Leave all other slots empty. '
         'Use Experiment. The combine consumes the container. All four qualities work. '
         'Give the completed heart to Omat Vastsea.</p>')
RAIDS = """<h2 id="dragon-loot">Kunark dragon loot</h2>
<p>Severilous and Talendor can drop a Treasure Hunter’s Satchel. Check your saved rules in
<a href="advanced-loot.html">Advanced Loot</a> if you see only spells.</p>
<table><thead><tr><th>Dragon</th><th>Items to look for</th></tr></thead><tbody>
<tr><td>Severilous</td><td>Green Dragon Scales, Shield of the Green Dragon</td></tr>
<tr><td>Gorenaire</td><td>White Dragon Scales, Call of the Hero</td></tr>
<tr><td>Talendor</td><td>Red Dragon Scales, Shield of the Red Dragon</td></tr>
<tr><td>Faydedar</td><td>One Pod of Seawater on either quest or regular kills</td></tr>
<tr><td>Trakanon</td><td>One Tooth, a 20% chance for Heartscale and a separate spell or tome roll</td></tr>
<tr><td>Silverwing</td><td>Runestone Maul, Shissar Seance Staff, Sarnak Channeler Staff</td></tr>
<tr><td>Xygoz</td><td>Robe of the Spring, Razor Sharp Short Sword, Ykeshan Broad Axe</td></tr>
<tr><td>Nexona</td><td>Ykeshan Broad Axe</td></tr>
<tr><td>Druushk</td><td>Sarnak Channeler Staff</td></tr>
<tr><td>Hoshkar</td><td>Shissar Elementalist’s Staff and one set of Green Dragon Scales</td></tr>
<tr><td>Zordakalicus Ragefire</td><td>One Impure Heart, possible red scales, Gauntlets of Fiery Might and Kavruul’s Mystic Pouch</td></tr>
</tbody></table>
<p>The regular Trakanon has the same dragon drops in public and private Sebilis.
The extra roll gives Spirit of Khati Sha at 20% or Battlerage Axe at 20%. It cannot give both.
The bard quest summons a different Trakanon for the Undead Dragongut Strings.</p>
<p>Each kill gives at most one copy of each dragon scale or torn book. Ordinary gear and spells can repeat.
The six Peak dragons share a spell list that includes Wind of Tashanian.</p>"""


def stage(wiki):
    changes = {
        'kunark-raids': RAIDS,
        'kunark-clr': '<h2 id="impure-heart">Ragefire’s heart</h2>' + HEART,
        'kunark-brd': '<p>Use the Undead Bard encounter for one set of Undead Dragongut Strings.</p>',
        'kunark-dru': '<p>Both versions of Faydedar drop one Pod of Seawater.</p>',
        'kunark-war': '<p>Get green scales from Severilous or Hoshkar. Get red scales from Talendor or Zordakalicus Ragefire.</p>',
        'kunark-epics': '<p>See <a href="kunark-clr.html#impure-heart">Ragefire’s heart</a> for the Cleric combine.</p>',
        'dungeon-modes': '<p>Trakanon has the same dragon drops in private and public Sebilis. See ' + LINK + '.</p>',
        'kunark-equipment': '<p>See ' + LINK + ' for weapons, bags and scales.</p>',
        'kunark': '<p>Check ' + LINK + ' for equipment and epic items.</p>',
        'index': '<p>Find equipment and epic items in ' + LINK + '.</p>',
        'features': '<p>' + LINK + ' includes one Tooth on each regular Trakanon kill in public or private Sebilis.</p>',
        'recent-changes': '<h2 id="dragon-rewards">December 19, 2026 - Kunark dragons</h2><p>' + LINK +
                          ' includes more equipment and spells. All Impure Heart qualities work for the Cleric epic.</p>',
    }
    staged = {}
    for slug, fragment in changes.items():
        path = wiki / 'articles' / (slug + '.json')
        data = json.loads(path.read_bytes())
        body = data['body']
        if fragment in body:
            continue
        if slug == 'recent-changes':
            body = fragment + body
        elif slug == 'kunark-raids':
            anchor = '<h2 id="trophies">'
            if body.count(anchor) != 1 or 'id="dragon-loot"' in body:
                raise ValueError('Review the current dragon guide')
            body = body.replace(anchor, fragment + anchor)
        else:
            if '</p>' not in body:
                raise ValueError(slug)
            body = body.replace('</p>', '</p>' + fragment, 1)
        data.update(body=body, updated='2026-12-19')
        staged[path] = json.dumps(data, ensure_ascii=False, indent=2) + '\n'
    for path, text in staged.items():
        path.write_bytes(text.encode())


if __name__ == '__main__':
    stage(Path(sys.argv[1]))
