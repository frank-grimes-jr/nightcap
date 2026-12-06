"""Replace the scoped candidate knowledge with verified LocalDev status."""
import hashlib
import json
import subprocess
from pathlib import Path
from update_knowledge import ROOT, SKILL, TEXT

reference = SKILL/'references/items.md'
original = reference.read_text(encoding='utf8')
assert original.count(TEXT) == 1, 'Review concurrent knowledge before replacement'
updated = TEXT.replace('Narrow rounding correction candidate', 'Narrow rounding correction on LocalDev/test')
updated = updated.replace('Candidate source:', 'Source:')
start = updated.index('tests and ten synthetic')
end = updated.index('No client change')
updated = updated[:start] + '''tests and ten synthetic MariaDB atomicity cases pass. LocalDev installed and
independently verified December 6: 207,225 corrected definitions, 117,573
unchanged, current saved state and market preserved. The four retained bonuses
have zero losses on eligible upgrades/augments; all twenty excluded fields match
authenticated originals. Native positive/mutation guards and full cache tests pass.
See local-verified.json, local-preparation.json and stats-preservation-audit.json.
Source merged through dev/test PRs 553/554. Main PR 552 remains draft and this
correction is not on production. Owner in-game QA remains open. Installed image
fed6f7cce49004a8bf666570d0bbe594caaa699a2255aad24846dd1671898e3a
preserves its named LocalDev baseline, not every concurrent test-tree change.
Production releases have advanced concurrently: capture the then-current image,
source, client and data and repeat paired rehearsal before correction promotion.
''' + updated[end:]
updated = updated.replace('Runtime validation, test installation, owner gameplay acceptance and public wiki\npublication are separate gates.', 'LocalDev verification, owner gameplay acceptance, production promotion and public\nwiki publication are separate gates.')
updated = updated.replace('See the candidate README', 'See the correction README')
reference.write_text(original.replace(TEXT, updated), encoding='utf8', newline='\n')
source_path = SKILL/'references/sources.json'
sources = json.loads(source_path.read_text(encoding='utf8'))
revision = subprocess.check_output(['git','rev-parse','HEAD'], cwd=ROOT, text=True).strip()
entries = sources['topics']['item-stat-rounding-scope']
paths = [entry['path'] for entry in entries]
paths += ['docs/items/stat-rounding-scope-20261206/'+name for name in
          ['local-verified.json','local-preparation.json','stats-preservation-audit.json',
           'ops/install_local.py','ops/test_install_local.py','native/final-native-audit.json']]
sources['topics']['item-stat-rounding-scope'] = [dict(root=ROOT.as_posix(), path=p,
    revision=revision+' + reviewed LocalDev verification evidence',
    role='LocalDev independently verified; owner QA and main/production promotion open.',
    sha256=hashlib.sha256((ROOT/p).read_bytes()).hexdigest()) for p in dict.fromkeys(paths)]
sources['observed_revisions']['item_stat_rounding_scope_20261206'] = 'LocalDev verified December 6; dev/test merged; main/production correction and owner QA pending.'
source_path.write_text(json.dumps(sources, indent=2)+'\n', encoding='utf8', newline='\n')
print('Replaced scoped knowledge and reviewed fingerprints; concurrent topics preserved.')
