"""Write production claims only from the collected, independently verified chain."""
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
DOC=Path(__file__).resolve().parent
STAGE=ROOT/'artifacts/item-stat-rounding-scope-20261206/release-production-v2'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(name):return json.loads((STAGE/name).read_bytes())

def wiki_receipt():
    candidate=ROOT/'artifacts/item-stat-rounding-scope-20261206/wiki-candidate-v1'
    pin='4965f8c04fd0d4c8f902b1847e2277f6d0f7eafb3fea47e1a268436b77daffb6'
    assert sha(candidate/'candidate.json')==pin
    draft=json.loads((candidate/'candidate.json').read_bytes())
    applied=json.loads((candidate/'applied.json').read_bytes())
    assert applied['status']=='SOURCE_UPDATED_NOT_PUBLISHED' and applied['candidate_sha256']==pin
    assert applied['files']==draft['files'] and len(applied['files'])==10
    assert applied['production']['manifest_sha256']==sha(STAGE/'manifest.json')
    assert applied['production']['verification_sha256']==sha(STAGE/'independent-verified.json')
    assert applied['production']['image']==read('independent-verified.json')['image']
    for name,pins in applied['files'].items():assert sha(ROOT/name)==pins['after'],name
    return applied

def main():
    m,p,d,v,e,b=(read(n) for n in ('manifest.json','prepared.json','deployed.json','independent-verified.json','install-envelope.json','backup.json'))
    assert p['status']==d['status']==v['status']=='PASS'
    assert p['manifest']==v['manifest']==e['manifest_sha256']==sha(STAGE/'manifest.json')
    assert v['prepared_sha256']==e['prepared_sha256']==sha(STAGE/'prepared.json')
    assert v['deployed_sha256']==sha(STAGE/'deployed.json')
    assert d['envelope']==sha(STAGE/'install-envelope.json')
    assert d['image']==v['image']==p['image']
    assert d['source']==e['source']==m['source']
    assert v['workers']==12 and v['started']==read('verified-closed.json')['started']
    assert (STAGE/'opening.json').exists()
    assert not any((STAGE/n).exists() for n in ('held.json','recovery-started.json','recovery-verified-closed.json'))
    assert b['gzip_integrity'] and d['backup']==b['sha256']
    assert p['items']['records']==324799 and p['items']['changed']==d['definitions']==207225
    assert p['items']['outside_records']==117574
    wiki=wiki_receipt()
    (DOC/'wiki-source-updated.json').write_text(json.dumps(wiki,indent=2)+'\n',encoding='utf8')
    receipt=dict(status='PASS',environment='production',date='2026-12-06',main_merge='08915e6ac541ed7b80f50a017be54cc379680b86',
        source=m['source'],image=v['image'],binaries=dict(p['baseline']['binaries'],**m['binaries']),
        items=p['items'],rehearsal=p['rehearsal'],workers=v['workers'],started=v['started'],native_postprocessing=m['native_postprocessing'],
        backup_sha256=b['sha256'],historical_guard=v['historical_guard'],
        receipts={n:sha(STAGE/n) for n in ('manifest.json','prepared.json','install-envelope.json','deployed.json','independent-verified.json','backup.json','verified-closed.json','opening.json')},
        client_release=m['capture_identity']['release'],client_channel_sha256=m['capture_identity']['channel_sha256'],
        player_qa='open; owner authorized promotion, not a report of manual acceptance',public_wiki='not published')
    (DOC/'production-verified.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf8')
    text='''## December 6, 2026 · Four-stat rounding correction deployed

Main PR 552 and production deployment are complete. Independently verified all
12 zone workers, 207,225 corrected definitions and 117,574 untouched definitions.
Only HP, mana, Healing Amount and Spell Damage remain rounded on augments and
verified upgraded gear. AC, ordinary attributes and heroics restore exact saved
pre-rounding values; Normal items restore their original values. Earlier tuning,
item identities, player state, AA catalogs and Greater Healing remain preserved.
The deployed build retains Twin Grip Dual Wield/animations and signed client
2026120602. Existing worn/stored items use corrected definitions after relog;
this correction requires no client download. Gameplay acceptance and public wiki
publication remain open.
'''
    for name,link in [('CHANGES.md','docs/items/'),('docs/status.md','items/')]:
        path=ROOT/name;old=path.read_text(encoding='utf8')
        end=old.index('## December 6, 2026 · Narrow rounding correction verified')
        # Replace only this release's temporary authorization entry, retain history.
        assert old.startswith('## December 6, 2026 · Production rounding correction authorized')
        path.write_text(text+f'[Verification and player checks]({link}stat-rounding-scope-20261206/README.md).\n\n'+old[end:],encoding='utf8')
    path=DOC/'README.md';old=path.read_text(encoding='utf8');end=old.index('The owner clarified')
    path.write_text(old[:old.index('Installed and independently')]+'''Installed and independently verified on both LocalDev and production on
December 6. Main PR 552 is merged. Production corrected 207,225 definitions and
preserved 117,574 others; all twelve workers passed post-open verification.
The new build preserves the later Twin Grip Dual Wield/animation release.

Full content/cache rehearsal, guarded forward/replay/inverse tests, stopped backup,
saved-state, AA catalog, market and independent runtime checks passed. The audit
found no approved bonus losses on eligible augments/upgrades. See
[production verification](production-verified.json), [LocalDev verification](local-verified.json),
[native successor](native/successor-native-audit.json) and [stats audit](stats-preservation-audit.json).

Relog to refresh existing copies; this correction requires no client download.
Owner authorization allowed promotion; manual gameplay acceptance remains open.
The source wiki is updated separately from the unpublished public website.

'''+old[end:],encoding='utf8')
    path=DOC/'wiki-impact.md';old=path.read_text(encoding='utf8')
    start=old.index('LocalDev/test is installed');end=old.index('\n\nEquipment,')
    updated=old[:start]+'''LocalDev and production are independently verified; main PR 552 is merged.
Repository source projections apply only through the verified receipt gate.
Public wiki publication remains pending. The candidate's 624-page build, search,
equipment, links/anchors/assets and Build Lab JavaScript checks passed. One old
Build Lab effects.cpp ledger mismatch also reproduces on unchanged source;
the historical source-review backlog remains open and was not silently advanced.'''+old[end:]
    updated=updated.replace("Equipment, Features and Change Log need to replace the broad 24-stat policy with\nthe owner's four-stat scope when activation is verified.","Equipment, Features and Change Log replace the broad 24-stat policy with\nthe owner's four-stat scope.")
    updated=updated.replace('Numeric public projections requiring review:', 'Reviewed numeric source projections:')
    path.write_text(updated,encoding='utf8')
    print('Verified production chain recorded; no public publication claimed.')

if __name__=='__main__':main()
