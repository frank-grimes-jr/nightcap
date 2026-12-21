"""Recreate the private October 24 to December 20 source review from git objects."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import subprocess

BASE = '01fd04b93e01df092c2569b342455a655c08002f'
END = '4e59d81a6051accec755d62b152956f233985f36'
ROOT = Path(__file__).resolve().parents[2]
SCOPES = ['server-mods/', 'eq-client-dll/', 'eq-launcher/', 'eq-solo-gm/', 'era.json',
          'tools/', 'docs/', 'config/', 'sql/', 'index.html', 'wiki/loot_*.py',
          'wiki/*loot*.conf', 'wiki/nightcap-wiki-loot.*', 'wiki/assets/loot-finder*',
          'wiki/articles/loot-finder.json']

# Match the owning system before classifying shared implementation and evidence.
# The right column identifies Changes rows or the reason for excluding a group.
GROUPS = [
    ('Operations', r'boost_xp|zone.capacity|docker.stale|elf.runtime|player.website|^deploy/|^artifacts/|^\.git', []),
    ('Guide and release records', r'^wiki/|nightcap.wiki|wiki.changes|^index.html|^AGENTS|^CHANGES|docs/(README|status)\.md|october.24.coordinated|^tools/skills/', ['Loot finder', 'Build Lab']),
    ('Keeper and expedition checks', r'kunark.(?:expedition|keeper)|reset.legacy|dungeon.readiness|dungeon.service|raid.native', ['Private runs','Raid','Grind','Keeper recovery']),
    ('Kunark research', r'archaeolog', ['Kunark Archaeologist']),
    ('Dragon rewards', r'kunark.(?:dragon|single.roll)|ragefire', ['Dragon loot','Kunark trophies']),
    ('Hate and the Hole', r'yael|hate[._-]|(?:^|[._/-])hole[._-]|kunark.hole|hateplaneb', ['Public zones','Fiery Defender','Master Yael','Planes']),
    ('Class epics', r'epic|paladin|fiery.defender|paladin.*grip|grip.*paladin|avatar.of.water|irak.altil|kirak.vil|master.of.elements|peasant.woman|jark|winged.helmet.blender', ['Class epics','Fiery Defender','Paladin grips']),
    ('Camil and Ashen', r'vigil|chapterhouse|dawn|winged|whitewings|warhelm|ashen|helmet', ['Custom helms','The Vigil of the Dawn','The Ashen Compact']),
    ('Campaign', r'last.lantern|lantern|adventure.journal|task.client|task.manager|docs/lore', ['The Last Lantern','Oath paths','Campaign armor']),
    ('Titles', r'title', ['Earned titles','Relic Hunts']),
    ('Faction', r'faction[._-]', ['Faction standings']),
    ('Expansion and travel', r'personal.era|(?:^|[/._-])era[._-]|progression|keyless|recall|waypoint|kunark.(?:travel|destination|tunnel)|tunnel.(?:travel|spire)|zone.archives|zone.save|zoning', ['Classic to Kunark','Four objectives','Ports','Doors','Waypoints','Nightcap Recall']),
    ('Cairnwright', r'cairnwright|hailstone|4438[12]', ['Cairnwright']),
    ('Kunark spells and encounters', r'kunark|spell.acquisition|spell.availab|spells/|spell.class|class.catalog|thj.spell|^docs/qa/kunark', ['Kunark bosses','Kunark sets','Class merchants','Veeshan’s Peak']),
    ('Bags and sales', r'packwell|satchel|reliquary|sort.bag|bag.sort|bag.auto|sell.all|item.notes|worn.*compar', ['Sale Satchel','Packwell’s Reliquary','Bag sorting','Item comparison']),
    ('Bazaar', r'phase-7[67]-report|bazaar|parcels|free_trade|trading.cpp|living.economy|tunnel.market|tunnel.chat|tunnel.resident', ['Player Bazaar','City shops','Tunnel traders','Free trade']),
    ('Tunnels and crafting', r'restora|tradeskill|chronicle|merchant|tunnel.refresh|ecommons|pok.hub|pok.class', ['Workshop','Services','Free blessings']),
    ('Gear training', r'item.(?:attunement|xp|experience)|power.source|consume.item', ['Training','Item Attunement','Consume Item']),
    ('Raid and Hunt', r'classic.socket|augment|raid.focus|prismatic|distiller|zone.hunt|hunt.rate|spell.dmg|spelldmg|zone.forge', ['Raid trophies','Prismatic scales','Hunt specialties','Zone Hunt','Zone forging']),
    ('Old and new equipment', r'remove.item.lore|ornament|stock|classic.(?:equipment|defense|focus)|item.(?:instance|bonus|scaling|stat|tier|name|trad)|stat.round|ascended|ghoul|guise|heroic.stats|equipment.scope|tiered.loot|item.migration|item.scal|wpm.migration|equipment.path|gukbottom', ['Item stats','Gear bonuses','Name colors','Special drops','Appearance']),
    ('Dungeons', r'highkeep|legacy.keeper|zone.state.home|dungeon|cazic|high.keep|osargen|npc.placeholder|spawn2', ['High Keep','Raid','Dungeon rewards','Private runs','Saved zones']),
    ('Loot', r'loot|corpse\.', ['Advanced loot','Filters and rolls','Ordinary drops']),
    ('Twin Grip', r'twin.?grip|backstab', ['Twin Grip','Backstab']),
    ('Difficulty and healing', r'balance|heal|combat|throw.stone|immediate.rest|buff.restore|cooldown.duration|gameplay.policies|heroic|nightcap.rest|death.touch|nightcap.melee|dot[._-]|imitate.death|quick.buff|thj.behavio|sympathetic|archery|bow|classic.20261204|classic.qa|damage|attack|special.attacks|regen|kick|frenzy|nightcap.fixed|spell.effect|spells.cpp|bonuses|beacon|mob\.', ['NPC Death Touch','Melee casting','Direct healing','Weapon damage','Defense','Quick Buff','Damage over time']),
    ('Abilities and multiclass', r'(^|[/_.-])aa[._/-]|safe.fall|early.spell|starter.provisions|tome.learning|glyph|situational|awareness|multiclass|armory|skill.cap|class.status|ssf|solo.self|trainer|ability|class.access|tbs|skill.progr|exp.cpp|spell.access|skill.train|nightcap.aa|ptimer', ['Early AA','Available ranks','Situational Awareness','Solo self-found','Changing classes']),
    ('Pets', r'pet|armory|doppelgang', ['Pet armor','Pet power','Pet roster','Dimensional Armory']),
    ('Interface and launcher', r'^eq-client-dll|spell.capture.scope|^eq-launcher|desktop|character.stats|inventory|equipped.stats|cast.bar|spell.cast.times|native.client|target|patch.catalog|client.(?:ui|gameplay)|ui.hook|nightcapui|patcher|native.target|item.window|runtime.identity', ['Launcher','Windows','Stats and caps','Casting bar']),
    ('Quest routes', r'^server-mods/quests/|quest.handins|quest.*plugin', ['Class epics','Quest ingredients','Class merchants']),
    ('Shared server integration', r'^server-mods/code/|^tools/(?:build.october24|.*integration|.*release.support)', ['Three classes','Commands','Bag sorting','Private runs']),
]


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def classify(path):
    # File names under a release directory often describe a test artifact.
    owner = '/'.join(path.split('/')[:3]) if path.startswith('docs/') else path
    for name, pattern, _ in GROUPS:
        if re.search(pattern, owner, re.I):
            return name
    return 'REVIEW'


def git_files():
    changed = set(git('diff','--name-only',BASE,END,'--',*SCOPES).decode().splitlines())
    all_paths = set(git('diff','--name-only',BASE,END).decode().splitlines())
    touched = set(git('log','--format=','--name-only',BASE+'..'+END).decode().splitlines()) - {''}
    trees = {}
    for line in git('ls-tree','-r',END).decode().splitlines():
        entry, path = line.split('\t',1)
        if path in all_paths:
            trees[path] = entry.split()[-1]
    if set(trees) != all_paths:
        raise ValueError('Review deleted paths before continuing')
    return changed, trees, sorted(touched-all_paths)


def review(folder):
    changed, trees, transient = git_files()
    digest = hashlib.sha256()
    totals = Counter()
    records = []
    features = defaultdict(list)
    proc = subprocess.Popen(['git','cat-file','--batch'], cwd=ROOT, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    for path, obj in sorted(trees.items()):
        proc.stdin.write((obj+'\n').encode())
        proc.stdin.flush()
        name, kind, size = proc.stdout.readline().split()
        body = proc.stdout.read(int(size))
        if kind != b'blob' or name.decode() != obj or len(body) != int(size) or proc.stdout.read(1) != b'\n':
            raise ValueError(path)
        group = classify(path)
        totals[group] += 1
        records.append((path, group, 'ledger' if path in changed else 'extra', obj, len(body)))
        digest.update((path+'\0'+group+'\0'+obj+'\n').encode())
        # Collect active command declarations, SQL and release evidence for human review.
        if b'\0' not in body[:512] and path.endswith(('.cpp','.pl','.md','.h','.sql','.lua','.inc')):
            for line in body.decode('utf8','replace').splitlines():
                if re.search(r'command_add\(".+AccountStatus::Player|^#{1,3} |^-- |^sub EVENT_SAY|^function event_say',line):
                    features[group].append((path,line[:210]))
    proc.stdin.close()
    if proc.wait():
        raise ValueError('Cannot read review objects')
    folder.mkdir(exist_ok=True, parents=True)
    (folder/'paths.tsv').write_text(''.join('\t'.join(map(str,r))+'\n' for r in records),encoding='utf8')
    (folder/'evidence.json').write_text(json.dumps(features, indent=2,ensure_ascii=False),encoding='utf8')
    result = dict(start=BASE, through=END, ledger_paths=len(changed), additional_paths=len(trees)-len(changed),
                  reverted_paths=transient, paths_sha256=digest.hexdigest(), groups=dict(sorted(totals.items())))
    print(json.dumps(result,indent=2))
    if totals['REVIEW']:
        raise ValueError([p for p,g,*_ in records if g=='REVIEW'])
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    result = review(args.output)
    receipt = ROOT / 'docs/ops/wiki-history.json'
    if receipt.exists() and result != json.loads(receipt.read_bytes())['historical_review']:
        raise ValueError('Source inventory differs from the reviewed release')
