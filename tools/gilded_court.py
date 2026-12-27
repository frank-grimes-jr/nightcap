"""Original EC release coordinates for migration checks and current versioned Court quests."""
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CENTER = (-53, -1798)
# Name, title, X/Y offset, race, gender, armor material, color, greeting.
PEOPLE = [
    ("Tessa_Farcoin", "Treasure Hunter", -29, 10, 7, 1, 2, "be7437",
     "I followed a map into a flooded ruin once. Came out with a crown and one boot."),
    ("Orik_Brightmail", "Quartermaster", -29, -5, 8, 0, 3, "e8b54f",
     "I keep the inventory of the great expeditions. For now, the Keeper who enrolled you still holds your spoils."),
    ("Neris_Lapis", "Jeweler", -29, -20, 5, 1, 2, "238981",
     "Hold a gem to the light. The finest ones carry the color of the place you found them. Della sells distillers in the workshop."),
    ("Vael_Orris", "Artificer", -21, -34, 3, 0, 1, "9f3948",
     "Steel remembers every blow. Place a piece in your Power Source slot and use #itemxp to see how much it has learned."),
    ("Sabine_Orvel", "Collector", -7, -34, 1, 1, 3, "f6cb67",
     "That crown has changed hands seven times. Each owner swore it was worth more than the last. I intend to keep it."),
    ("Ithiel_Vellum", "Court Chronicler", 7, -34, 5, 0, 2, "49788c",
     "I keep a ledger of paths taken and forsaken. The Ancient Chronicler still handles class choices by the buffers."),
    ("Pim_Fineprint", "Archivist", 21, -34, 12, 1, 1, "cd9040",
     "I found three portraits of the same traveler under three names. All paid in full. That is all the proof I require."),
    ("Marro_Keystone", "Guildmaster", 29, -20, 2, 0, 3, "ac4143",
     "Every great hall starts with a good door and a sound lock. I have plans for both, but no deeds to sell yet."),
    ("Brynn_Silkrein", "Stablemaster", 29, -5, 4, 1, 2, "308170",
     "My fastest mare once outran a griffin. You can see why I keep the horses outside the tunnel."),
    ("Hob_Saffron", "Provisioner", 29, 10, 11, 0, 1, "df9935",
     "A pinch of saffron costs more than the pot. When the kitchens open, come early for the first bowl."),
]
# Low gold spills flank the path. All decorations face north at zero rotation.
DECOR = [
    ("NCGSEAL", 0, -41), ("NCGRUG", 0, -3),
    ("NCGHOARD", -22, -42), ("NCGHOARD", 22, -42),
    ("NCGBARS", -11, -41), ("NCGBARS", 11, -41),
] + [(model, side * x, y) for side in (-1, 1) for model, x, y in (
    ("NCGHOARD", 36, -22), ("NCGBARS", 36, -6), ("NCGHOARD", 36, 10),
    ("NCGFLAG", 21, 22), ("NCGBARS", 15, 22), ("NCGHOARD", 15, -17),
)]
FIRST = 999840
DOOR = 220


def roster():
    for i, (name, title, dx, dy, race, gender, armor, color, greeting) in enumerate(PEOPLE):
        yield dict(id=FIRST+i, name=name, lastname=title, x=CENTER[0]+dx, y=CENTER[1]+dy,
                   heading=round(math.atan2(-dx, -dy)*256/math.pi) % 512,
                   race=race, gender=gender, texture=armor, rgb=bytes.fromhex(color),
                   greeting=greeting, size={8: 4, 11: 4, 12: 3, 2: 7}.get(race, 6))


def quests():
    for p in roster():
        if p['id']==FIRST:
            yield ROOT / f"server-mods/quests/somnium/v71/{FIRST}.pl", '''# Generated from tools/gilded_court.py. Tessa's map ledger is server-owned.
sub EVENT_SAY {
    if ($text =~ /^(?:hail.*|weathered|gilded|royal|maps?|hint|claim|court)$/i) {
        $client->TreasureMap($npc->GetID(), lc($text) eq "court" ? "maps" : $text);
    }
}

sub EVENT_ITEM {
    $npc->ReturnHandinItems($client);
}

1;
'''
            continue
        yield ROOT / f"server-mods/quests/somnium/v71/{p['id']}.pl", f'''# Generated from tools/gilded_court.py. Display and directions only.
sub EVENT_SAY {{
    if ($text =~ /\\bhail\\b/i) {{
        my $guide = quest::saylink("court", 1, "Gilded Court");
        $client->Message(15, "{p['name'].replace('_', ' ')} says, '{p['greeting']} Ask about the $guide.'");
    }} elsif ($text =~ /^court$/i) {{
        $client->Message(15, "Hail Tessa Farcoin for treasure maps. Hand over no payment or deposits. She stands on the left as you enter. Click the emerald chest by the entrance to return to the East Commonlands tunnel.");
    }}
}}

sub EVENT_ITEM {{
    $npc->ReturnHandinItems($client);
}}

1;
'''


if __name__ == "__main__":
    for path, script in quests():
        path.parent.mkdir(parents=True,exist_ok=True)
        if path.exists() and not path.read_text().startswith("# Generated from tools/gilded_court.py."):
            raise ValueError(f"Quest collision at {path}")
        path.write_text(script, encoding="ascii", newline="\n")
