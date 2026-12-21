"""Offline evidence checks. Never updates pins, signs off gameplay or contacts a realm."""
import argparse
import csv
import hashlib
import json
import re
import subprocess
import sys
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'docs/qa/pipeline'
ROLES = ('inventory', 'progression', 'balance', 'tooling')
RESULTS = ('pass', 'fail', 'unverified')
KEY = re.compile(r'[A-Z]{2,10}-[0-9]{2,4}')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f'duplicate field {key}')
        result[key] = value
    return result


def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'), object_pairs_hook=unique)


def digest(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def today():
    return datetime.now(timezone.utc).date()


def check_date(value, opened):
    require(date.fromisoformat(opened) <= date.fromisoformat(value) <= today(), 'date outside evidence window')


def text(value, size=1600):
    return isinstance(value, str) and 0 < len(value.strip()) <= size and value.isprintable()


def path_in_repo(name):
    path = Path(name)
    require(not path.is_absolute() and '..' not in path.parts, 'unsafe input path')
    resolved = (ROOT / path).resolve()
    require(resolved.is_relative_to(ROOT), 'outside repository')
    return resolved


def fingerprint(locator):
    name, sep, selector = locator.partition('#')
    path = path_in_repo(name)
    if sep:
        value = load(path)
        for field in selector.split('.'):
            value = value[field]
        require(text(value), f'invalid identity {locator}')
        return value
    data = path.read_bytes()
    if path.suffix in {'.cpp', '.py', '.csv', '.json', '.md', '.h', '.toml', '.pl', '.txt'}:
        data = data.replace(b'\r\n', b'\n')
    return hashlib.sha256(data).hexdigest()


def pins(case):
    return {k: fingerprint(v) for k, v in {'test':case['test'], **case['inputs']}.items()}


def verify_trials(plans, trials):
    # Use the existing study's paired verifier for its six dragons, seeds and duration rules.
    sys.path.insert(0, str(ROOT / 'docs/qa/kunark'))
    try:
        import paired
    finally:
        sys.path.pop(0)
    def rows(path):
        with path.open(encoding='utf-8-sig', newline='') as handle:
            return list(csv.DictReader(handle))
    planned = rows(plans)
    results = rows(trials)
    groups = paired.group_trials(results)
    require(len(planned) == len(groups) == 47 and len(results) == 1410, 'step matrix coverage')
    require(set(groups) == {p['plan'] for p in planned}, 'missing or duplicate plan')
    for p in planned:
        choices = [tuple(map(int, pair.split('/'))) for pair in p['purchases'].split()]
        spend = sum(cost for _, cost in choices)
        require(len(set(rank for rank, _ in choices)) == len(choices) and
                all(cost >= 0 for _, cost in choices) and spend <= int(p['budget']), 'invalid purchase')
        require(len(p['gear'].split()) == 20 and int(p['pace']) in (800, 1200), 'gear or input pace')
        for row in groups[p['plan']]:
            require(not row['missing'] and row['classes'] == p['classes'] and
                    int(row['aa']) == spend and int(row['pace']) == int(p['pace']) and
                    int(row['min_gap']) >= int(p['pace']), 'class, cost or timing mismatch')
    return len(results)


def contracts(spec):
    require(spec['schema'] == 1 and spec['criteria'], 'empty or unsupported registry')
    keyed = {}
    for c in spec['criteria']:
        key = c['id']
        require(KEY.fullmatch(key) and key not in keyed, 'invalid or duplicate ID')
        for name in ('claim','feature','area','owner','actor','build','environment','setup','action',
                     'expect','control','test'):
            require(text(c[name]), f'{key} missing {name}')
        check_date(c['opened'], c['opened'])
        require(c['role'] in ROLES and type(c['player_check']) is bool, 'invalid role or player scope')
        require('source' in c['inputs'] and not {'test','contract'} & c['inputs'].keys(), 'invalid inputs')
        require(not c['player_check'] or 'release' in c['inputs'], 'missing release source')
        keyed[key] = c
    return keyed


def observe(report, events, event):
    required = {'id','subject','build','date','tester','outcome','note'}
    require(set(event) == required and all(text(event[k], 500) for k in required), 'observation fields')
    key = event['id']
    row = report['items'].get(key)
    require(row and row['player_check'] and row['integrity'] == 'matched', 'unknown, stale or offline case')
    require(event['subject'] == row['subject'] and event['build'] == row['build'], 'wrong build or subject')
    require(event['outcome'] in ('pass','fail','blocked'), 'invalid player result')
    check_date(event['date'], row['opened'])
    prior = [old for old in events if old['id'] == key and old['subject'] == row['subject']]
    require(event not in prior and (not prior or prior[-1]['date'] <= event['date']), 'replay or date order')
    events.append(event)


def audit(spec, receipts, reviews, events, target=None):
    registry = contracts(spec)
    require(not (set(receipts) | set(reviews)) - registry.keys(), 'orphan evidence or review')
    if target is not None:
        require(target and set(target) <= registry.keys(), 'unknown target ID')
    summary = {'schema':1, 'items':{}, 'issues':[], 'trials':0, 'archived_observations':0}
    for key, c in registry.items():
        problems = []
        actual = pins(c)
        subject = digest([c, actual])
        proof = receipts.get(key, {})
        recorded = proof.get('pins', {})
        if proof.get('contract') != digest(c):
            problems.append('missing receipt or changed contract')
        for k in sorted(actual.keys() | recorded.keys()):
            if actual.get(k) != recorded.get(k):
                problems.append('stale '+k)
        if target is not None:
            if key not in target:
                problems.append('target not supplied')
            elif target[key] != {'build':c['build'], 'pins':actual}:
                problems.append('target build or fingerprints differ')
        if key == 'VP-01':
            try:
                summary['trials'] = verify_trials(path_in_repo(c['inputs']['fixture']),
                                                   path_in_repo(c['inputs']['trials']))
            except (KeyError, ValueError, IndexError, TypeError) as err:
                problems.append('invalid trials: '+str(err))
        if key.startswith('DS-'):
            study = load(path_in_repo(c['inputs']['study']))
            if study['gameplay_revision'] != actual['revision'] or study['release_build']['outputs']['zone'] != actual['native']:
                problems.append('study and release disagree')
        integrity = 'stale' if problems else 'matched'
        release_drift = []
        release = c['inputs'].get('release', '')
        if release.endswith('.json'):
            manifest = load(path_in_repo(release)).get('source_sha256_lf', {})
            for label, file in c['inputs'].items():
                if file in manifest and manifest[file] != actual[label]:
                    release_drift.append(file)
        result = proof.get('result','unverified')
        require(result in (*RESULTS, 'skipped'), 'invalid machine result')
        if proof:
            require(text(proof['basis']), 'missing evidence explanation')
            check_date(proof['date'], c['opened'])
        if result != 'pass':
            problems.append('automation '+result)
        review = reviews.get(key)
        verdict = 'not required' if c['role']=='tooling' else 'unverified'
        if review:
            require(review['role'] == c['role'] and review['result'] in RESULTS and
                    text(review['basis']) and review['subject'] == subject, 'wrong role or stale review '+key)
            check_date(review['date'], c['opened'])
            verdict = review['result']
            if verdict == 'fail':
                problems.append('independent review failed')
        if integrity == 'stale':
            result, verdict = 'stale', 'stale'
        summary['items'][key] = {
            **c, 'pins':actual, 'subject':subject, 'issues':problems, 'integrity':integrity,
            'automation':result, 'basis':proof.get('basis','No evidence recorded.'),
            'review':verdict, 'assessment':review['basis'] if review else '',
            'player':'open' if c['player_check'] else 'not applicable', 'attempts':0, 'failures':0,
            'release_drift':release_drift,
            'age_days':(today()-date.fromisoformat(c['opened'])).days}
        summary['issues'].extend(f'{key}: {v}' for v in problems)
    accepted = []
    for event in events:
        row = summary['items'].get(event['id'])
        require(row is not None, 'unregistered player event')
        if event['subject'] != row['subject'] or row['integrity'] != 'matched':
            summary['archived_observations'] += 1
            continue
        observe(summary, accepted, event)
        row['player'] = event['outcome']
        row['observed'] = event['date']
        row['attempts'] += 1
        row['failures'] += int(event['outcome'] == 'fail')
    return summary


def read_report(events=None, target=None):
    return audit(load(DATA/'requirements.json'), load(DATA/'evidence.json'), load(DATA/'reviews.json'),
                 load(DATA/'observations.json') if events is None else events, target)


def export_snapshot(workspace):
    """Write a small, status-only artifact for the local plugin. No notes or credentials."""
    workspace = workspace.resolve()
    checkout = ROOT.relative_to(workspace).as_posix()
    controls = ['docs/qa/pipeline/'+f+'.json' for f in
                ('requirements','evidence','reviews','observations')] + ['tools/nightcap_qa/pipeline.py']
    cases = contracts(load(DATA/'requirements.json'))
    paths = {key:sorted(set(controls + [c['test']] +
                            [v.split('#')[0] for v in c['inputs'].values()])) for key,c in cases.items()}

    def files():
        return {f:hashlib.sha256(path_in_repo(f).read_bytes()).hexdigest()
                for f in sorted(set().union(*paths.values()))}

    before = files()
    report = read_report()
    require(before == files(), 'inputs changed during check')
    items = {k:{'paths':paths[k], **{field:r[field] for field in
             ('automation','review','player','integrity')}} for k,r in report['items'].items()}
    result = {'schema':1, 'checkout':checkout, 'captured':datetime.now(timezone.utc).isoformat(),
              'files':before, 'items':items}
    dest = (workspace/'artifacts/nightcap-qa/summary.json').resolve()
    require(dest.is_relative_to(workspace), 'snapshot escaped workspace')
    dest.parent.mkdir(parents=True, exist_ok=True)
    pending = dest.with_suffix('.pending')
    with pending.open('x', encoding='utf-8') as f:
        json.dump(result,f,indent=2)
    pending.replace(dest)
    return int(bool(report['issues']))


def brief(row):
    role = row['role']
    require(role != 'tooling', 'engineering-only criterion')
    sources = {k:v for k,v in {'test':row['test'], **row['inputs']}.items()
               if k not in ('record','summary') and not v.endswith('.md')}
    return {'id':row['id'], 'role':role, 'subject':row['subject'], 'claim':row['claim'],
            'control':row['control'], 'build':row['build'], 'inputs':sources,
            'fingerprints':{k:row['pins'][k] for k in sources},
            'profile':'tools/nightcap_qa/profiles/nightcap_'+role+'_auditor.toml',
            'checkout':str(ROOT), 'head':subprocess.check_output(
                ['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['check','report','brief','candidate','import','target','snapshot'])
    parser.add_argument('--workspace', type=Path, default=ROOT, help='Local MCP workspace containing this checkout')
    parser.add_argument('--id', action='append', default=[])
    parser.add_argument('--file', type=Path, help='JSON observations to validate and append')
    parser.add_argument('--current', type=Path, help='Independently observed target build and pins')
    parser.add_argument('--require-review', action='store_true')
    parser.add_argument('--require-player', action='store_true')
    parser.add_argument('--require-pairing', action='store_true', help='Reject known source drift and missing independent target capture')
    args = parser.parse_args()
    if args.action == 'snapshot':
        return export_snapshot(args.workspace)
    if args.action == 'candidate':
        # Never promote the current bytes to a passing result.
        cases = contracts(load(DATA/'requirements.json'))
        require(set(args.id) <= cases.keys(), 'unknown criterion')
        print(json.dumps({k:{'contract':digest(c),'pins':pins(c),'date':today().isoformat(),
                             'result':'unverified','basis':'Awaiting evidence review.'}
                          for k,c in cases.items() if not args.id or k in args.id}, indent=2))
        return 0
    if args.action == 'brief':
        cases = contracts(load(DATA/'requirements.json'))
        require(args.id and set(args.id) <= cases.keys(), 'select registered criteria with --id')
        briefs = []
        for key in args.id:
            c = cases[key]
            actual = pins(c)
            briefs.append(brief({**c,'pins':actual,'subject':digest([c,actual])}))
        print(json.dumps(briefs, indent=2))
        return 0
    report = read_report(target=load(args.current) if args.current else None)
    items = report['items']
    keys = args.id or list(items)
    require(set(keys) <= items.keys(), 'unknown criterion')
    if args.action == 'target':
        print(json.dumps({k:{'build':items[k]['build'],'pins':items[k]['pins']} for k in keys},indent=2))
        return 0
    if args.action == 'import':
        require(args.file and not args.current, 'select one reviewed file')
        path = DATA/'observations.json'
        original = path.read_bytes()
        events = load(path)
        batch = load(args.file)
        require(isinstance(batch,list) and batch, 'empty observation batch')
        for event in batch:
            observe(report, events, event)
        pending = path.with_suffix('.pending')
        with pending.open('x', encoding='utf-8') as stream:
            json.dump(events, stream, indent=2)
            stream.write('\n')
        try:
            require(path.read_bytes() == original, 'observation history changed')
            pending.replace(path)
        finally:
            pending.unlink(missing_ok=True)
        print(f'Appended {len(batch)} observations. No approval or promotion issued.')
        return 0
    if args.action == 'report':
        print(json.dumps(report, indent=2))
    else:
        for k in keys:
            item = items[k]
            print(k, *(item[n] for n in ('automation','integrity','review','player')), *item['issues'],
                  *('different release source: '+f for f in item['release_drift']))
        print('Saved trials:', report['trials'], '|', 'target supplied' if args.current else 'offline records only')
    return int(any(items[k]['issues'] or
                   (args.require_pairing and (not args.current or items[k]['release_drift'])) or
                   (args.require_review and items[k]['review'] not in ('pass','not required')) or
                   (args.require_player and items[k]['player'] not in ('pass','not applicable')) for k in keys))


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (ValueError, KeyError, OSError, TypeError, AttributeError, IndexError) as error:
        print('QA input rejected:', error, file=sys.stderr)
        sys.exit(2)
