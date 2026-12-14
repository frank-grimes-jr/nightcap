"""Build private QA quest overlays from pinned, unmodified PEQ files."""
from pathlib import Path
import hashlib
import json
import re

ROOT = Path(__file__).parent
ARMOR = ['cabeast/' + n + '.pl' for n in (
    'Sarth_Scarscale', 'Sirtha_Scarscale', 'Shezlie_Furscale', 'Zazlan_Furscale'
)] + ['overthere/Drixiv_Arcut.pl', 'overthere/Xlixinar_Arcut.pl']
FILES = ARMOR + [
    'lakeofillomen/Klok_Foob.pl', 'cabeast/Prime_Hierophant_Vek.pl',
    'chardok/Herald_Telcha.pl', 'chardok/Queen_Velazul_Di-zok.pl',
    'dreadlands/Veltar.pl', 'charasis/Gandan_Tailfist.pl', 'cabwest/Marthor.pl',
    'charasis/the_spirit_of_Rile.lua'
]


def change(src, old, new, count=1):
    if src.count(old) != count:
        raise ValueError(old)
    return src.replace(old, new)


def preserve_return(s, item):
    # Match the submitted quality explicitly before requesting the hand-in.
    find = ('my ($returned) = grep { ($itemcount{$_} || 0) > 0 } (' +
            ', '.join(str(item + t * 200000) for t in range(4)) + ');')
    s = re.sub(r'sub EVENT_ITEM\s*\{', lambda m: m[0] + '\n  ' + find, s)
    pattern = r'(plugin::check_handin\(\\%itemcount,[^)]*?)\b' + str(item) + r'(?=\s*=>)'
    s, count = re.subn(pattern, r'defined($returned) && \g<1>$returned', s)
    if count != 1:
        raise ValueError(item)
    first, last = s.rsplit(f'quest::summonitem({item});', 1)
    return first + 'quest::summonitem($returned);' + last


def build(source):
    pins = json.loads((ROOT / 'earned_sources.json').read_text())
    result = {}
    for path in FILES:
        raw = (source / path).read_bytes().replace(b'\r\n', b'\n')
        if hashlib.sha256(raw).hexdigest() != pins[path]:
            raise ValueError('Source drift ' + path)
        s = raw.decode('latin1')
        if path in ARMOR:
            s = re.sub(r'quest::summonitem\((49\d\d)\);',
                       lambda m: f'quest::summonitem({600000 + int(m[1])});', s)
        if path.endswith('Xlixinar_Arcut.pl'):
            s = change(s, 'sub EVENT_SAY {', '''sub EVENT_SAY {
  if ($text =~ /pauldron/i) {
    quest::say("Take this note to Prime Hierophant Vek in East Cabilis. Bring me his pauldron reference and a Banded Mantle.");
    quest::summonitem(14795);
  }''')
            s = change(s, 'sub EVENT_ITEM {', r'''sub EVENT_ITEM {
  if (plugin::check_handin(\%itemcount, 14787 => 1, 3057 => 1)) {
    quest::summonitem(604978);
    quest::ding();
    quest::exp(10000);
  }''')
        elif path.endswith('Prime_Hierophant_Vek.pl'):
            s = change(s, 'sub EVENT_ITEM {', r'''sub EVENT_ITEM {
    if (plugin::check_handin(\%itemcount, 14795 => 1, 14785 => 1, 10034 => 1, 10030 => 1)) {
        quest::summonitem(14787);
        quest::say("Return this reference and a Banded Mantle to Xlixinar Arcut.");
        plugin::return_items(\%itemcount);
        return;
    }
    if (($itemcount{14795} || 0) > 0) {
        quest::say("Bring the note back with a Diseased Tongue from Pit Fighter Dob, a Sapphire and an Opal.");
        plugin::return_items(\%itemcount);
        return;
    }''')
        elif path.endswith('Klok_Foob.pl'):
            s = change(s, 'quest:summonitem(12448)', 'quest::summonitem(12448)')
        elif path.endswith('Herald_Telcha.pl'):
            for faction in (451, 307):
                s = change(s, f'faction({faction},3)', f'faction({faction},15)', 2)
            s = preserve_return(s, 5727)
            s = change(s, 'summonitem(5727)', 'summonitem(605727)')
        elif path.endswith('Queen_Velazul_Di-zok.pl'):
            s = preserve_return(s, 5727)
            s = change(s, 'summonitem(5723)', 'summonitem(605723)')
        elif path.endswith('Veltar.pl'):
            s = change(s, 'summonitem(4199)', 'summonitem(604199)')
        elif path.endswith('.lua'):
            s = change(s, ',5149);', ',605149);')
        elif path not in ARMOR:
            s = preserve_return(s, 4199)
        result[path] = s.encode('latin1')
    return result
