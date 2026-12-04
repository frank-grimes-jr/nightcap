"""Finish already staged, archived final matrices in the isolated fixture only."""
import json
from pathlib import Path
import subprocess
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
ART=ROOT/'artifacts/classic-balance-20261204/native'
BUILDER='nightcap-qa-build-20261127'
REMOTE='/tmp/nightcap-balance-classic-20261204'
TAG='final-v3'


def main():
    manifest=json.loads((ART/(TAG+'-input-hashes.json')).read_bytes())
    assert manifest['item-policy-'+TAG+'.json.gz']=='9671fe4ccc3829579d49609003ee9702e968183ba7962fa22422e40c23b7cd1a'
    # Baseline full run was started independently; require its finished receipt.
    subprocess.run(['docker','exec',BUILDER,'test','-f',REMOTE+'/full-'+TAG+'-baseline-receipt.json'],check=True)
    for mode in ('full','augment','controls'):
        for code in ('baseline','candidate'):
            stem=mode+'-'+TAG+'-'+code
            if not (mode=='full' and code=='baseline'):
                subprocess.run(['docker','exec','-u','root',BUILDER,'python3',REMOTE+'/measure.py',mode,code,
                                '--tag',TAG,'--fresh-pairs','--jobs','4','--combined'],check=True)
            for suffix in ('-results.json','-receipt.json','-pair-receipts.json'):
                subprocess.run(['docker','cp',BUILDER+':'+REMOTE+'/'+stem+suffix,str(ART/(stem+suffix))],check=True)
        analyzer='analyze_controls.py' if mode=='controls' else 'analyze.py'
        args=['--tag',TAG] if mode=='controls' else ['--mode',mode+'-'+TAG,'--input',str(ART/(mode+'-'+TAG+'-input.json'))]
        subprocess.run([sys.executable,str(HERE/analyzer),'--artifacts',str(ART),*args],check=True)
    print('PASS final combined-code matrices and controls',flush=True)


if __name__=='__main__':main()
