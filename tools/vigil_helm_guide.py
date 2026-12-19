"""Stage on a private copy of the verified Kunark dragon wiki source."""
import hashlib
import json
from pathlib import Path
import sys


def stage(wiki):
    def read(path):
        return json.loads(path.read_bytes())

    def write(path, data):
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf8', newline='\n')

    def replace(text, old, new):
        if text.count(old) != 1:
            raise ValueError('Review changed guide text: '+old)
        return text.replace(old, new)

    cat = wiki/'catalog.json'
    pin = wiki.parent/'docs/releases/wiki-simple-ste-20261113/public-contract.json'
    contract = read(pin)
    old_hash = '3f7c83d9f5839d4aca0df696037db48cd2db46f26e255226235da5bef5ee7ed2'
    if hashlib.sha256(cat.read_bytes()).hexdigest() != old_hash or contract['inputs']['catalog.json'] != old_hash:
        raise ValueError('Expected reviewed catalog and its original fingerprint')
    data = read(cat)
    helm, = (row for row in data['chapterhouse']['items'] if row['id'] == 990500)
    title = 'Winged Helm of the Dawn (Ascended)'
    helm.update(name=title, stats={
        'AC':36, 'HP':50, 'Mana':50, 'STA':10, 'WIS':14, 'Cold resist':10, 'Fire resist':10,
        'Magic resist':20, 'Heroic STA':3, 'Heroic WIS':4, 'Heroic cold resist':3,
        'Heroic fire resist':3, 'Heroic magic resist':5, 'Socket types':'7, 21, 22',
        'Equipped effect':'Superior Healing', 'Click level':50, 'Cast time':'1 second',
        'Reuse':'5 minutes', 'Charges':'Unlimited'})
    link = f'<a href="item-990500.html">{title}</a>'
    click = ('Equip the helm and right-click it to cast Superior Healing. '
             'The cast takes one second. You can use it again after five minutes.')
    reward = f'Camil gives you the {link} once. {click}'
    changes = {
        'camil-vigil': [('<h2 id="rewards">Rewards</h2>',
                         f'<h2 id="rewards">Rewards</h2><p>{reward}</p>'
                         '<p>Existing helms have the same upgrade. You do not need to claim another helm.</p>')],
        'equipment': [('A custom Paladin helmet with an installed appearance for visual Play. '
                       '<strong class="inline">Earn this helmet through Camil’s Vigil of the Dawn, now in.</strong>', reward),
                      ('Its existing stats and sockets remain unchanged.', 'The Ascended helm has type 7, 21 and 22 sockets.'),
                      ('The Warhelm of the Ashen Compact uses the Paladin helm budget with INT replacing WIS.',
                       'The Warhelm of the Ashen Compact has its own stats and grants INT.')],
        'item-upgrades': [('Camil’s helmet receives no new socket.',
                           'Camil gives you the Ascended helm directly. Its type 22 socket accepts the Ember of the First Dawn.')],
        'features': [('Earn a Paladin helmet through Camil’s Vigil', 'Earn an Ascended Paladin helmet through Camil’s Vigil')],
        'tunnel': [('He starts the personal story and delivers the earned helmet.',
                    'He starts the personal story and gives you the Ascended helm when you finish it.')],
        'recent-changes': [('<h2 id="dragon-rewards">',
                            '<h2 id="vigil-helm">December 19, 2026 · The Vigil of the Dawn</h2>'
                            f'<p>Camil’s {link} now casts Superior Healing. Existing helms have the same stats and sockets.</p>'
                            '<h2 id="dragon-rewards">')]
    }
    pending = {}
    for slug, edits in changes.items():
        path = wiki/'articles'/(slug+'.json')
        page = read(path)
        for old,new in edits:
            page['body'] = replace(page['body'],old,new)
        page['updated'] = '2026-12-19'
        page['sources'].append('docs/quests/camil-chapterhouse/ascended.md')
        pending[path] = page
    generator = wiki/'chapterhouse_catalog.py'
    source = replace(generator.read_text(encoding='utf8'),
                     'The existing helmet appearance, stats and sockets are unchanged.',
                     'You need Paladin in any class slot and level 50 or higher to use the effect. '+click)
    # Advance only this catalog pin after validating the one-row change.
    old_data = read(cat)
    old_helm, = (row for row in old_data['chapterhouse']['items'] if row['id'] == 990500)
    old_helm.update(name=title, stats=helm['stats'])
    assert old_data == data
    newline = '\r\n' if b'\r\n' in cat.read_bytes() else '\n'
    cat.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf8', newline=newline)
    assert read(cat) == old_data
    contract['inputs']['catalog.json'] = hashlib.sha256(cat.read_bytes()).hexdigest()
    write(pin, contract)
    generator.write_text(source, encoding='utf8')
    for path, page in pending.items():
        write(path, page)


if __name__ == '__main__':
    stage(Path(sys.argv[1]))
