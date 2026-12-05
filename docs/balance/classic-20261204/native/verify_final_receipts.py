"""Verify final evidence hashes independently of execution and inspect fixture isolation."""
import hashlib
import json
from pathlib import Path
import subprocess

HERE=Path(__file__).resolve().parent
ART=HERE.parents[3]/'artifacts/classic-balance-20261204/native'


def load(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    build=load(ART/'combined-build-results.json');checked=[]
    for tag,modes in [('final-v3',('full','augment','controls')),('final-v3-headroom',('controls',))]:
        pins=load(ART/(tag+'-input-hashes.json'))
        for mode in modes:
            source=ART/(mode+'-'+tag+'-input.json')
            assert sha(source)==pins[source.name]
            data=load(source)
            count=sum(len(data.get(k,[])) for k in ('cases','defense_cases','offense_cases','healing_controls','melee_cases'))
            for code,arm in [('baseline','before'),('candidate','after')]:
                stem=mode+'-'+tag+'-'+code
                receipt=load(ART/(stem+'-receipt.json'))
                assert receipt['input_sha256']==sha(source)
                assert receipt['binary_sha256']==build['diagnostics'][arm]
                assert receipt['result_sha256']==sha(ART/(stem+'-results.json'))
                assert receipt['combined_code'] and receipt['fresh_process_per_pair']
                pairs=load(ART/(stem+'-pair-receipts.json'))
                assert len(pairs)==count and len({(p['kind'],p['id']) for p in pairs})==count
                checked.append({'mode':mode,'tag':tag,'code':code,'pairs':count,'receipt_sha256':sha(ART/(stem+'-receipt.json'))})
    tables=('account','character_data','character_alternate_abilities','timers')
    sql=''.join('SELECT COUNT(*) FROM '+table+';' for table in tables)
    rows=subprocess.check_output(['docker','exec','nightcap-classic-balance-db-20261204','mariadb','-uroot','-N','-B','nightcap_classic_balance_20261204','-e',sql],text=True).splitlines()
    assert rows==['0']*len(tables),'Unexpected persistent player or timer state in isolated fixture'
    result={'passed':True,'policy_sha256':'9671fe4ccc3829579d49609003ee9702e968183ba7962fa22422e40c23b7cd1a','verified':checked,'fixture_rows':dict(zip(tables,map(int,rows))),
            'deployment':'not performed by diagnostic workflow','owner_gameplay_acceptance':'open'}
    (ART/'final-evidence-verification.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
