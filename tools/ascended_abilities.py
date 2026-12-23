"""Build the guarded Ascended self-click migration and paired RoF2 overlay."""
import argparse
import json
from pathlib import Path

import sympathetic_content as content
from wpm_migration import insert

RELEASE = 2026121906
MANIFEST = "2b1341c1a65eeea93702c94e3fc6cb6a6ab481cbc785a0ed638acdce73d0fc89"
# Item, old effect, class/race masks, slot, level, reuse seconds, timer, window seconds.
ITEMS = {
    44400: (604522, 'Blood Ember Helm (Ascended)', 352, 16, 52005, 2, 45, 90, -1, 18),
    44401: (604555, "Mrylokar's Greaves (Ascended)", 276, 256, 61439, 18, 45, 45, -1, 12),
    44402: (604550, "Mrylokar's Helm (Ascended)", 46, 256, 61439, 2, 45, 60, -1, 18),
    44403: (604559, 'Singing Steel Vambraces (Ascended)', 276, 128, 41033, 7, 45, 120, -1, 0),
    44404: (605712, 'Stained Cloth Mask (Ascended)', 46, 65535, 65535, 3, 45, 180, -1, 0),
    44405: (604542, "Tolan's Darkwood Boots (Ascended)", 276, 8, 36863, 19, 45, 120, -1, 12),
    44406: (960399, 'Ascended Visage of Unbroken Will', 80, 65535, 65535, 3, 46, 300, 91, 18),
}
SPELLS = {
    44400: ('Blood Covenant', 'For 18 seconds, your next direct lifetap cast from a spell gem shields you for half the health actually restored, up to 300 damage. The shield ends with the covenant.'),
    44401: ('Shadowstep', 'Your next Backstab within 12 seconds can strike from any angle. If you would fail the position check, make one full Backstab instead.'),
    44402: ('Expose Weakness', 'Your next three successful piercing weapon swings within 18 seconds deal 20% more damage. Excludes special attacks and spells.'),
    44403: ('Encore', 'Extend your own beneficial songs currently affecting you by two ticks without interrupting your melody.'),
    44404: ('Purifying Breath', 'Remove blindness and up to four poison and four disease counters. A blind tied to a root or remaining counters stays.'),
    44405: ("Windrunner's Escape", 'Remove standalone snares and gain 60% movement speed for 12 seconds. Roots and combined afflictions remain. Stronger speed buffs take precedence.'),
    44406: ('Indomitable Will', 'Gain 25 magic resistance for 18 seconds and block the next resistible fear that would land during that time. Shares reuse with the Polished Visage.'),
}


def spell_rows():
    template = content.spell_rows()[0]
    rows = []
    for sid, (name, _) in SPELLS.items():
        ticks = ITEMS[sid][-1] // 6
        row = dict(template, id=sid, name=name, spellgroup=sid, descnum=sid, cast_time=0,
                   cast_on_you=f'You invoke {name}.', spell_fades=f'{name} fades.' if ticks else '',
                   buffdurationformula=int(bool(ticks)), buffduration=ticks, suspendable=0)
        if sid == 44404:
            row.update(effectid1=20, effect_base_value1=1, effectid2=36, effect_base_value2=-4,
                       effectid3=35, effect_base_value3=-4)
        if sid in (44405, 44406):
            # Avoid occupying the usual first/second slots of long-duration speed and MR buffs.
            row.update(effectid11=3 if sid == 44405 else 50, effect_base_value11=60 if sid == 44405 else 25,
                       formula11=100)
        if len(row) != 237:
            raise ValueError('Unexpected RoF2 schema')
        rows.append(row)
    return rows


def item_rows():
    for sid, (item, name, old, classes, races, slot, level, reuse, group, _) in ITEMS.items():
        planar = item == 960399
        before = dict(id=item, Name=name, clickname='See Invisible' if planar else '', casttime=0,
                      casttime_=0, clickeffect=old, clicktype=4 if planar else 5, clicklevel=46 if planar else 0,
                      clicklevel2=0 if item == 605712 else level, reqlevel=46 if planar else 0,
                      reclevel=50 if planar else 0, classes=classes, races=races, slots=1 << slot,
                      maxcharges=10 if item == 605712 else -1, recasttype=91 if planar else 0,
                      recastdelay=300 if planar else 0)
        yield before, dict(before, clickname=SPELLS[sid][0], clickeffect=sid, clicktype=4,
                           clicklevel2=level, maxcharges=-1, recasttype=group, recastdelay=reuse)


def migration(action):
    """One complete preimage, afterimage or disabled set. Never delete saved buff definitions."""
    if action not in ('apply', 'disable'):
        raise ValueError(action)
    before, after = zip(*item_rows())
    definitions = dict(spells_new=spell_rows(),
                       db_str=[dict(id=i, type=6, value=v[1]) for i, v in SPELLS.items()])
    stage = dict(old=before, new=after, **definitions)
    keys = ','.join(map(str, SPELLS))
    lines = ['-- Run in a new MariaDB connection with abort-on-error.']
    for label, rows in stage.items():
        table = 'items' if label in ('old', 'new') else label
        fields = ','.join(f'`{field}`' for field in rows[0])
        lines.append(f'CREATE TEMPORARY TABLE nc_{label} AS SELECT {fields} FROM {table} WHERE FALSE;')
        lines.extend(insert('nc_'+label, r) for r in rows)
    lines += ['DELIMITER //', 'BEGIN NOT ATOMIC', ' DECLARE installed, original, active BOOL DEFAULT FALSE;',
              ' DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;',
              ' SET TRANSACTION ISOLATION LEVEL SERIALIZABLE;', ' START TRANSACTION;']

    def require(condition, error):
        lines.append(f" IF NOT ({condition}) THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Ascended {error}'; END IF;")

    def matches(label):
        table = 'items' if label in ('old', 'new') else label
        comparisons = []
        for field, value in stage[label][0].items():
            prefix = 'BINARY ' if isinstance(value, str) else ''
            comparisons.append(f'{prefix}x.`{field}` <=> {prefix}y.`{field}`')
        return f"(SELECT COUNT(*) FROM {table} x JOIN nc_{label} y ON " + ' AND '.join(comparisons) + ')=7'

    for table in ('items', *definitions):
        require(f"(SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='{table}' AND ENGINE='InnoDB')=1 AND NOT EXISTS (SELECT 1 FROM information_schema.TRIGGERS WHERE TRIGGER_SCHEMA=DATABASE() AND EVENT_OBJECT_TABLE='{table}')", table+' storage')
    for table, columns in {**content.REFERENCE_FIELDS, **content.SAVED_SPELL_FIELDS}.items():
        terms = []
        for col in columns:
            condition = f'`{col}` IN ({keys})'
            if table == 'items' and col == 'clickeffect':
                condition += ' AND (id,clickeffect) NOT IN (' + ','.join(
                    f'({row[0]},{sid})' for sid, row in ITEMS.items()) + ')'
            terms.append('('+condition+')')
        where = '('+' OR '.join(terms)+')'
        if table == 'spells_new':
            where += f' AND id NOT IN ({keys})'
        if table == 'character_buffs':
            where += (' AND (spell_id IN (44403,44404) OR NOT EXISTS '
                      '(SELECT 1 FROM spells_new s WHERE s.id=character_buffs.spell_id))')
        require(f'NOT EXISTS (SELECT 1 FROM {table} WHERE {where})', table+' reference collision')
    lines.append(' SET original = '+matches('old')+', active = '+matches('new')+';')
    lines.append(' SET installed = '+matches('spells_new')+' AND '+matches('db_str')+';')
    require('original OR active', 'item drift or mixed set')
    if action == 'apply':
        require(f"installed OR (original AND NOT EXISTS (SELECT 1 FROM spells_new WHERE id IN ({keys})) AND NOT EXISTS (SELECT 1 FROM db_str WHERE id IN ({keys}) AND type=6))", 'spell or text drift')
        lines.append(' IF NOT installed THEN')
        for table, rows in definitions.items():
            columns = ','.join(f'`{field}`' for field in rows[0])
            lines.append(f'  INSERT INTO {table} ({columns}) SELECT {columns} FROM nc_{table};')
        lines.append(' END IF;')
    else:
        require('installed', 'spell or text drift')
    label = 'new' if action == 'apply' else 'old'
    fields = [k for k in before[0] if any(a[k] != b[k] for a, b in zip(before, after))]
    assignments = ','.join(f'i.{k}=s.{k}' for k in fields)
    lines.append(f' UPDATE items i JOIN nc_{label} s ON i.id=s.id SET {assignments};')
    for key in (label, *definitions):
        require(matches(key), key+' verification')
    lines += [' COMMIT;', 'END//', 'DELIMITER ;']
    lines.extend(f'DROP TEMPORARY TABLE nc_{label};' for label in stage)
    return '\n'.join(lines)+'\n'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('apply', 'disable', 'stage-client'))
    parser.add_argument('output', type=Path)
    parser.add_argument('--source', type=Path)
    args = parser.parse_args()
    if args.command == 'stage-client':
        if args.source is None:
            parser.error('Supply --source pointing to the installed launcher client')
        print(json.dumps(content.stage(args.source, args.output, release=RELEASE, manifest_hash=MANIFEST,
                                       rows=spell_rows(), spells_by_id=SPELLS), indent=2))
    else:
        with args.output.open('x', encoding='utf-8', newline='\n') as handle:
            handle.write(migration(args.command))
