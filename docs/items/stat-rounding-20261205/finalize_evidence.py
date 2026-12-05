"""Record actual release boundaries; never performs runtime or wiki publication."""
import json,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]

def main():
 local=json.loads((HERE/'local-verified.json').read_bytes())
 prod=json.loads((HERE/'ops/production-verified.json').read_bytes())
 assert local['result']==prod['result']=='PASS'
 assert local['workers']==prod['workers']==12
 assert local['admission_open'] and prod['gateway_open']
 assert local['source']==prod['source']
 boundary='Deployed to LocalDev and production after 420 native cases, compiled reward-contract tests, isolated forward/replay/rollback rehearsals, full typed-cache and content checks, and independent post-open verification. Both runtimes have 12 stable workers and zero checked native/quest/database errors. The paired zone preserves existing gameplay implementations, other binaries, client and character data. Player acceptance and public wiki publication remain open.'
 status=json.loads((HERE/'release-status.json').read_bytes())
 rev=lambda ref:subprocess.check_output(['git','rev-parse',ref],cwd=ROOT,text=True).strip()
 status.update(boundary=boundary,feature=prod['source'],dev=rev('origin/dev'),test=rev('origin/test'),main=prod['main'],local_runtime='verified PASS; 12 workers; admission open',production_runtime='verified PASS; 12 workers; gateway open')
 (HERE/'release-status.json').write_text(json.dumps(status,indent=2)+'\n',encoding='utf8')
 path=HERE/'README.md';s=path.read_text(encoding='utf8');s=s.replace('Candidate; not deployed.','Installed and independently verified on LocalDev and production. Player acceptance remains open.')
 s+='\n## Completed release evidence\n\n'+boundary+'\n\nSee `local-verified.json`, `ops/production-verified.json`, `production-paired-v4-prepare-status.json` and `balance/RESULTS.md`. The 216,965 changed definitions and 107,833 unchanged cache records were verified separately in each environment. Native tests document remaining build/encounter limitations; this is not a universal balance or in-game acceptance claim.\n'
 path.write_text(s,encoding='utf8')
 path=ROOT/'CHANGES.md';s=path.read_text(encoding='utf8').replace('December 5, 2026 · Existing gear rounding candidate','December 5, 2026 · Existing gear rounding deployed',1)
 s=s.replace('A paired zone/data release and full consumer rehearsal are required; the data-only attempt must not be replayed. Production is unchanged pending validation.','The corrected paired zone/data release passed the full consumer rehearsal and was deployed. The original data-only attempt remains retained and must not be replayed.',1)
 s=s.replace('Complete-row guarded migrations and native/cache validation are required before deployment.','Complete-row guarded migrations, 420 native cases, compiled reward checks and both environment cache/content/replay/rollback rehearsals passed. Installed on LocalDev and production with 12 verified workers each. The paired zone preserves current gameplay implementations and the client. Player acceptance and wiki publication remain open.',1);path.write_text(s,encoding='utf8')
 path=ROOT/'docs/status.md';s=path.read_text(encoding='utf8');end=s.find('\n## ',1);assert end>0
 s='## December 5, 2026 · Existing gear rounding deployed\n\n'+boundary+' [Scope and player checks](items/stat-rounding-20261205/README.md).\n'+s[end:];path.write_text(s,encoding='utf8')
 path=ROOT/'docs/milestones/phase-20261205-item-stat-rounding-report.md';s=path.read_text(encoding='utf8').replace('The candidate changes216965of269661','The release changes 216,965 of 269,661').replace('Runtime verification is a separate gate. Source is on dev/test;\nmain and runtime deployment status live in the release-status record.','Independent runtime verification passed. Source moved through dev/test to main;\nexact main and runtime receipts are in the release-status record.');s+='\n'+boundary+'\n';path.write_text(s,encoding='utf8')
 print('Recorded verified deployment; player QA and public wiki publication remain open')

if __name__=='__main__':main()
