"""Record verified LocalDev evidence without promoting production."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DOC = Path(__file__).resolve().parent
STAGE = ROOT / 'artifacts/item-stat-rounding-scope-20261206/install-local-v1'

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    deployed = json.loads((STAGE / 'deployed.json').read_text())
    verified = json.loads((STAGE / 'independent-verified.json').read_text())
    backup = json.loads((STAGE / 'backup.json').read_text())
    assert deployed['status'] == verified['status'] == 'PASS'
    assert verified['deployed_sha256'] == digest(STAGE / 'deployed.json')
    assert verified['envelope'] == deployed['envelope']
    assert verified['image'] == deployed['image']
    assert deployed['backup'] == backup['sha256'] and backup['gzip_integrity']
    receipt = dict(status='PASS', environment='LocalDev', date='2026-12-06',
        source=deployed['source'], image=deployed['image'], definitions_corrected=207225,
        definitions_unchanged=117573, total_definitions=324798,
        envelope_sha256=deployed['envelope'], backup_sha256=backup['sha256'],
        receipts={name: digest(STAGE / name) for name in
            ['deployed.json', 'independent-verified.json', 'backup.json', 'verified-closed.json']},
        player_qa='open', main_promotion=False, production_deployed=False,
        note='Current production must be freshly captured and rehearsed before promotion; concurrent releases can supersede the retained candidate baseline.')
    (DOC / 'local-verified.json').write_text(json.dumps(receipt, indent=2)+'\n', encoding='utf8')
    readme = DOC / 'README.md'
    text = readme.read_text(encoding='utf8')
    start = text.index('Candidate only.')
    end = text.index('The owner clarified')
    text = text[:start] + '''Installed and independently verified on LocalDev on December 6. Source is merged
through dev and test (PRs 553 and 554). Main PR 552 remains draft; this correction
is not on main or production. Owner in-game QA below remains open.

The full content/cache rehearsal, guarded forward/replay/inverse checks and
post-open verification passed: 207,225 corrected definitions and 117,573
unchanged definitions. Saved player state, AA catalogs and market checks passed.
Both native candidates passed 569 positive and 60,407 protected-field mutation
checks. The separate stats audit found no approved bonus losses on eligible
augments/upgrades. See [LocalDev verification](local-verified.json),
[preparation](local-preparation.json), [native evidence](native/README.md),
[stats audit](stats-preservation-audit.json) and [SQL tests](correction-sql-validation.json).

Relog to refresh existing copies; this correction requires no client download.
The installed binary preserves its named LocalDev baseline; it does not certify
every concurrent change on test. Before production promotion, capture the actual
current production successor and repeat its paired native/content rehearsal.

''' + text[end:]
    readme.write_text(text, encoding='utf8')
    for path, next_header, link in [
        (ROOT/'CHANGES.md', '## December 6, 2026 · Twin Grip', 'docs/items/'),
        (ROOT/'docs/status.md', '## December 6, 2026 · Twin Grip', 'items/')]:
        text = path.read_text(encoding='utf8')
        text = '''## December 6, 2026 · Narrow rounding correction verified on LocalDev/test

Only HP, mana, Healing Amount and Spell Damage round on augments and verified
upgraded gear. AC, ordinary attributes and heroics restore exact pre-rounding
values; Normal equipment restores all original values, preserving earlier tuning.
LocalDev installation and independent post-open verification passed for 207,225
corrections with 117,573 definitions unchanged. Existing equipped/stored copies
use these definitions without inventory replacement. Source merged through dev
and test; owner gameplay QA remains open. Main and production are not promoted
by this correction. Never replay the blanket migration.
''' + f'[Evidence and exact player checks]({link}stat-rounding-scope-20261206/README.md).\n\n' + text[text.index(next_header):]
        path.write_text(text, encoding='utf8')
    path = DOC/'wiki-impact.md'
    text = path.read_text(encoding='utf8').replace('Candidate only; neither gameplay nor public wiki is deployed by this document.', 'LocalDev/test is installed and independently verified (local-verified.json).\nThis correction is not promoted to main/production; public wiki and production\nnumeric projections remain unchanged. Publication remains a separate gate.')
    path.write_text(text, encoding='utf8')
    print('LocalDev receipt and documentation updated.')

if __name__ == '__main__':
    main()
