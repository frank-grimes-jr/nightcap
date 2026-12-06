"""Prepare exact public stat projections; apply only after verified production.

This tool never publishes and never writes gameplay configuration. Candidate
outputs remain private until a successful production receipt binds their plan.
"""
import argparse
from copy import deepcopy
import gzip
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = 'docs/items/stat-rounding-scope-20261206/README.md; four-stat correction'
FIELDS = set(('ac hp mana healamt spelldmg astr asta aagi adex aint awis acha '
              'heroic_str heroic_sta heroic_agi heroic_dex heroic_int heroic_wis '
              'heroic_cha heroic_mr heroic_fr heroic_cr heroic_pr heroic_dr').split())


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def encode(data):
    return (json.dumps(data, ensure_ascii=False, indent=2) + '\n').encode('utf8')


def stat_field(label):
    label = ' '.join(label.casefold().split())
    names = {'armor class':'ac', 'ac':'ac', 'hp':'hp', 'mana':'mana',
             'healing amount':'healamt', 'heal amount':'healamt', 'spell damage':'spelldmg'}
    for short in ('str','sta','agi','dex','wis','int','cha'):
        names[short] = 'a'+short
        names['heroic '+short] = 'heroic_'+short
    for word, short in [('magic','mr'),('fire','fr'),('cold','cr'),('disease','dr'),('poison','pr')]:
        names['heroic '+short] = 'heroic_'+short
        for suffix in ('resist','resistance'):
            names['heroic '+word+' '+suffix] = 'heroic_'+short
    return names.get(label)


def corrected_rows(plan_path, current):
    raw = plan_path.read_bytes()
    plan = json.loads(gzip.decompress(raw))
    capture = read(current/'capture.json')
    rows_raw = (current/'items.jsonl.gz').read_bytes()
    assert plan['summary']['environment'] == 'production'
    assert sha(rows_raw) == capture['rows_sha256'] == plan['summary']['current_sha256']
    assert capture['records'] == plan['summary']['records']
    assert capture['before']['services']['game']['image'] == plan['summary']['image']
    rows = [json.loads(line) for line in gzip.decompress(rows_raw).splitlines()]
    result = {r['id']:r for r in rows}
    assert len(result) == len(rows) == capture['records']
    assert len({r['id'] for r in plan['items']}) == len(plan['items'])
    for correction in plan['items']:
        row = result[correction['id']]
        assert row['full_hash'] == correction['before_hash']
        assert set(correction['before']) == set(correction['after']) == FIELDS
        assert all(row[field] == value for field,value in correction['before'].items())
        row.update(correction['after'])
    return result, dict(plan_sha256=sha(raw), capture_sha256=sha((current/'capture.json').read_bytes()),
                        current_rows_sha256=sha(rows_raw), definitions=len(plan['items']))


def metadata(data):
    data['updated'] = '2026-12-06'
    if 'sources' in data:
        data['sources'] = [s for s in data['sources'] if not s.startswith('docs/items/stat-rounding-20261205/')]
        data['sources'] = list(dict.fromkeys(data['sources']+[SOURCE]))


def catalog(data, rows, native=False):
    result = deepcopy(data)
    groups = [result]
    if 'chapterhouse' in result:
        groups.append(result['chapterhouse'])
    for group in groups:
        assert len({r['id'] for r in group['items']}) == len(group['items'])
        for item in group['items']:
            row = rows[item['id']]
            if native:
                for field in FIELDS & item.keys():
                    item[field] = row[field]
            else:
                for label in item.get('stats', {}):
                    field = stat_field(label)
                    if field:
                        item['stats'][label] = row[field]
        metadata(group)
    return result


def ashen(data, rows, ident):
    result = deepcopy(data)
    seen = set()
    def replace(match):
        field = stat_field(match[2])
        if not field:
            return match[0]
        assert field not in seen
        seen.add(field)
        return match[1]+match[2]+match[3]+str(rows[ident][field])+match[5]
    result['body'] = re.sub(r'(<tr><th scope="row">)([^<]+)(</th><td>)(-?\d+)(</td></tr>)',replace,result['body'])
    assert seen == {'ac','hp','mana','heroic_sta','heroic_int'}
    metadata(result)
    return result


def articles(slug, data):
    result = deepcopy(data)
    label = '<strong>Live testing; player acceptance remains open.</strong> '
    sections = {
        'equipment': '<h2 id="rounded-existing-gear">Rounded bonuses on augments and upgraded gear</h2><p>'+label+'Only HP, mana, Healing Amount and Spell Damage round upward to multiples of five on augments and eligible upgraded equipment. Normal, unscaled equipment keeps its original stats, including earlier intentional Classic tuning. AC, ordinary attributes and heroic stats retain their original values at each quality; they need not end in five or zero.</p><p>The December 6 correction restores values unintentionally rounded by the December 5 pass. Existing equipped and stored copies use the corrected definitions after reconnecting; no replacement is needed. Weapon damage/delay, effects, sockets, percentages and item training stay unchanged. Buffs and recommended-level calculations can still produce uneven totals. Spell and healing formulas, including Greater Healing, are unchanged.</p>',
        'features': '<h2 id="rounded-existing-gear">Rounded equipment bonuses</h2><p>'+label+'HP, mana, Healing Amount and Spell Damage use friendly numbers on augments and eligible upgraded gear, including existing copies. AC, ordinary attributes and heroics retain their original tier values. See <a href="equipment.html#rounded-existing-gear">scope and exceptions</a>.</p>',
        'recent-changes': '<h2 id="rounded-existing-gear">December 6, 2026 · Corrected equipment rounding</h2><p>'+label+'Narrows the December 5 pass to HP, mana, Healing Amount and Spell Damage on augments and eligible upgraded gear. Restores AC, ordinary attributes, heroics and Normal equipment values from before that pass while preserving earlier intentional tuning. Existing copies receive the correction without replacement. Effects, sockets, weapon damage/delay and healing formulas stay unchanged. See <a href="equipment.html#rounded-existing-gear">the policy</a>.</p>'}
    pattern = r'<h2 id="rounded-existing-gear">.*?(?=<h2|\Z)'
    assert len(re.findall(pattern, result['body'], re.S)) == 1
    result['body'] = re.sub(pattern, lambda _:sections[slug],result['body'],count=1,flags=re.S)
    if slug == 'equipment':
        result['body'] = result['body'].replace('the later rounding extension above also covers their stats.', 'the corrected policy above rounds only their four eligible bonuses.')
        result['body'] = result['body'].replace('Augment stats follow the later rounding extension;', 'Augment stats follow the corrected four-bonus policy;')
    metadata(result)
    return result


def updates(rows):
    result = {}
    for name,native in [('catalog.json',False),('last-lantern-catalog.json',True)]:
        result['wiki/'+name] = catalog(read(ROOT/'wiki'/name),rows,native)
    raid_path = ROOT/'wiki/raid-augment-stats.json'
    raid = read(raid_path)
    assert sha((ROOT/'config/classic-raid-augments.json').read_bytes()) == raid['config_sha256']
    target = deepcopy(raid)
    for ident,stats in target['items'].items():
        assert set(stats) <= FIELDS
        for field in stats:
            stats[field] = rows[int(ident)][field]
    target['updated'] = '2026-12-06'; target['source'] = SOURCE
    result['wiki/raid-augment-stats.json'] = target
    for ident in range(961020,961024):
        path = f'wiki/articles/item-{ident}.json'
        result[path] = ashen(read(ROOT/path),rows,ident)
    for slug in ('equipment','features','recent-changes'):
        path = f'wiki/articles/{slug}.json'
        result[path] = articles(slug,read(ROOT/path))
    return result


def prepare(plan_path, current, destination):
    assert not destination.exists(), 'Fresh private candidate directory required'
    rows,binding = corrected_rows(plan_path,current)
    output = updates(rows)
    manifest = dict(status='PRIVATE_CANDIDATE_NOT_APPLIED',inputs=binding, files={})
    destination.mkdir(parents=True)
    for name,value in output.items():
        path = destination/name; path.parent.mkdir(parents=True,exist_ok=True)
        raw = encode(value); path.write_bytes(raw)
        manifest['files'][name] = dict(before=sha((ROOT/name).read_bytes()),after=sha(raw))
    (destination/'candidate.json').write_bytes(encode(manifest))
    print(json.dumps(dict(status=manifest['status'], files=len(output), manifest_sha256=sha(encode(manifest)))))


def authorize(candidate, candidate_pin, stage):
    assert sha((candidate/'candidate.json').read_bytes()) == candidate_pin
    draft = read(candidate/'candidate.json')
    manifest = read(stage/'manifest.json')
    manifest_pin = sha((stage/'manifest.json').read_bytes())
    prepared = read(stage/'prepared.json'); deployed = read(stage/'deployed.json')
    verified = read(stage/'independent-verified.json'); envelope = read(stage/'install-envelope.json')
    assert not any((stage/name).exists() for name in ('held.json','recovery-started.json','recovery-verified-closed.json'))
    assert (stage/'opening.json').exists() and (stage/'verified-closed.json').exists()
    assert manifest['kind'] == 'production-item-scope-correction' and manifest['environment'] == 'production'
    assert prepared['status'] == deployed['status'] == verified['status'] == 'PASS'
    assert prepared['manifest'] == verified['manifest'] == envelope['manifest_sha256'] == manifest_pin
    assert verified['prepared_sha256'] == envelope['prepared_sha256'] == sha((stage/'prepared.json').read_bytes())
    assert verified['deployed_sha256'] == sha((stage/'deployed.json').read_bytes())
    assert deployed['envelope'] == sha((stage/'install-envelope.json').read_bytes())
    assert deployed['image'] == verified['image'] == prepared['image']
    assert deployed['source'] == envelope['source']
    assert verified['workers'] == 12
    assert verified['started'] == read(stage/'verified-closed.json')['started']
    assert deployed['definitions'] == draft['inputs']['definitions']
    for name,key in [('correction.json.gz','plan_sha256'),('capture.json','capture_sha256')]:
        assert sha((stage/name).read_bytes()) == manifest['files'][name] == draft['inputs'][key]
    return draft, dict(manifest_sha256=manifest_pin,
                       verification_sha256=sha((stage/'independent-verified.json').read_bytes()),
                       image=verified['image'])


def apply(candidate, candidate_pin, stage):
    draft,proof = authorize(candidate,candidate_pin,stage)
    expected = {'wiki/catalog.json','wiki/last-lantern-catalog.json','wiki/raid-augment-stats.json'}
    expected |= {f'wiki/articles/{slug}.json' for slug in ['equipment','features','recent-changes']}
    expected |= {f'wiki/articles/item-{ident}.json' for ident in range(961020,961024)}
    assert set(draft['files']) == expected
    assert draft['status'] == 'PRIVATE_CANDIDATE_NOT_APPLIED'
    assert not (candidate/'applied.json').exists(), 'Never replay a source application'
    for name,pins in draft['files'].items():
        assert sha((ROOT/name).read_bytes()) == pins['before'], 'Wiki source drift: '+name
        assert sha((candidate/name).read_bytes()) == pins['after'], 'Candidate drift: '+name
        read(candidate/name)
    for name in draft['files']:
        (ROOT/name).write_bytes((candidate/name).read_bytes())
    (candidate/'applied.json').write_bytes(encode(dict(status='SOURCE_UPDATED_NOT_PUBLISHED',
        candidate_sha256=candidate_pin, production=proof, files=draft['files'])))
    print('Wiki source updated from verified production; public site unchanged.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); sub = parser.add_subparsers(dest='action',required=True)
    p = sub.add_parser('prepare')
    for name in ('plan','current','output'):p.add_argument('--'+name,type=Path,required=True)
    p = sub.add_parser('apply')
    for name in ('candidate','stage'):p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--candidate-sha256',required=True)
    args = parser.parse_args()
    if args.action == 'prepare': prepare(args.plan,args.current,args.output)
    else: apply(args.candidate,args.candidate_sha256,args.stage)
