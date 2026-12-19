"""Stage Kunark dragon articles on a copy of the public wiki, without publishing."""
from pathlib import Path
import json
import sys

LINK = '<a href="kunark-raids.html#dragon-loot">Kunark dragon loot</a>'
HEART = ('<p>Defeat Zordakalicus Ragefire in Skyfire. Open the Impure Heart of Zordak Ragefire. '
         'Put one Pearlescent Seal and one Swirling Pearl inside. Leave all other slots empty. '
         'Use Experiment. The combine consumes the container. All four qualities work. '
         'Give the completed heart to Omat Vastsea.</p>')
def table(rows):
    body = ''.join(f'<tr><th scope="row"><a href="loot-finder.html?dragon={npc}&amp;sort=rate">{title}</a></th>'
                   f'<td>{loot}</td></tr>' for npc, title, loot in rows)
    return ('<table><thead><tr><th>Dragon</th><th>Items to look for</th></tr></thead>'
            '<tbody>' + body + '</tbody></table>')


RAIDS = """<h2 id="dragon-loot">Kunark dragon loot</h2>
<p>Select a dragon to open its full drop list in the Loot Finder. Each row there shows the chance per kill for one quality.</p>
<p>Severilous and Talendor can drop a Treasure Hunter’s Satchel. If you see only spells, check your saved rules in
<a href="advanced-loot.html">Advanced Loot</a>.</p>
<p>Each kill gives at most one copy of each dragon scale, torn book or White Dragon Hide. Ordinary gear and spells can repeat.</p>""" + table([
    (94009, 'Severilous', 'Green Dragon Scales, Shield of the Green Dragon, Treasure Hunter’s Satchel'),
    (86014, 'Gorenaire', 'White Dragon Scales, White Dragon Hide, Call of the Hero'),
    (91093, 'Talendor', 'Red Dragon Scales, Shield of the Red Dragon, Treasure Hunter’s Satchel'),
    (96089, 'Faydedar', 'One Pod of Seawater. Water Dragon Scales can also drop.'),
    (89154, 'Trakanon', 'One Trakanon’s Tooth and a 20% chance for Trakanon’s Heartscale'),
]) + """<p>Regular Trakanon gives the same drops in public and private Sebilis. The Tooth can have any of the four qualities.
An extra roll gives Spirit of Khati Sha (20%), Battlerage Axe (20%) or neither (60%). It cannot give both.</p>
<h3 id="peak-loot">Veeshan’s Peak</h3><p>All six dragons can drop Wind of Tashanian. Each has a separate 20% chance to drop its own <a href="#trophies">trophy</a>.</p>""" + table([
    (108509, 'Silverwing', 'Runestone Maul, Shissar Seance Staff, Sarnak Channeler Staff'),
    (108511, 'Xygoz', 'Robe of the Spring, Razor Sharp Short Sword, Ykeshan Broad Axe'),
    (108513, 'Nexona', 'Ykeshan Broad Axe, Nexona’s Twilight'),
    (108512, 'Druushk', 'Sarnak Channeler Staff, Druushk’s Fury'),
    (108517, 'Hoshkar', 'Shissar Elementalist’s Staff and one set of Green Dragon Scales'),
    (108510, 'Phara Dar', 'Phara Dar’s Aegis, Wind of Tashanian'),
]) + """<h3 id="quest-dragons">Quest encounters</h3>
<p>Use the quest encounter for these drops. The Bard and Druid quests summon different versions of Trakanon and Faydedar.</p>""" + table([
    (91090, 'Zordakalicus Ragefire', 'One <a href="kunark-clr.html#impure-heart">Impure Heart</a>. Red Dragon Scales, Gauntlets of Fiery Might and Kavruul’s Mystic Pouch can also drop.'),
    (89181, 'Trakanon (Undead Bard)', 'One set of Undead Dragongut Strings'),
    (96073, 'Faydedar (Dolgin Codslayer)', 'One Pod of Seawater'),
    (91097, 'Suled Dar’s Shade', 'One Worn and Ancient Book'),
    (91193, 'Rithnok the Tormented', 'One Rithnok’s Soulstone'),
    (83249, 'A swamp dragon', 'One Swamp Dragon Crystal'),
])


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
        'recent-changes': '<h2 id="dragon-rewards">December 19, 2026 · Kunark dragons</h2><p>' + LINK +
                          ' includes more equipment and spells. All Impure Heart qualities work for the Cleric epic. '
                          'Choose a dragon in the <a href="loot-finder.html">Loot Finder</a> to see its drops and rates.</p>',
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
        if slug == 'kunark-raids':
            data['summary'] = 'Find dragon drops and quest items, choose a trophy and open Phara Dar’s hall.'
        if slug == 'kunark-equipment':
            body = body.replace('Bring the note, a Diseased Tongue from Pit Fighter Dob, a Sapphire and an Opal to Prime Hierophant Vek in East Cabilis.',
                                'Get a Diseased Tongue from Pit Fighter Dob. Bring it, the note, a Sapphire and an Opal to Prime Hierophant Vek in East Cabilis.')
        data.update(body=body, updated='2026-12-19')
        staged[path] = json.dumps(data, ensure_ascii=False, indent=2) + '\n'
    for path, text in staged.items():
        path.write_bytes(text.encode())


if __name__ == '__main__':
    stage(Path(sys.argv[1]))
