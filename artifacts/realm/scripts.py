from pathlib import Path
p=Path('server-mods/quests/skyfire/player.pl')
s=p.read_text()
p.write_text(s[:s.index('    # The original')]+'''    # Normal zone checks still enforce personal era and minimum level.
    if (quest::get_rule("Expansion:CurrentExpansion") >= 1 || $status > 99) {
      quest::movepc(108,1682,41,25.9);
    } else {
      $client->Message(13, "The way to Veeshan's Peak is sealed.");
    }
  }
}
''')
p=Path('server-mods/quests/charasis/player.pl')
p.parent.mkdir(exist_ok=True)
s=Path('artifacts/realm/progression/charasis.pl').read_text()
p.write_text('# The six wing doors use their unlocked database defaults. No relock timers.\n'+s[s.index('sub EVENT_ENTERZONE'):])
p=Path('tools/tests/kunark_vp_door.t')
p.write_text(p.read_text().replace('[1,0,0,0]','[0,69311,0,0],[1,0,0,1]').replace('[2,20884,0,0]','[2,20884,0,1]').replace("'keyring on second click');","'second click');\n    is_deeply({%$client},{},'no key grants');"))
