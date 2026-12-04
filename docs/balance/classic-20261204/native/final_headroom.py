"""Run separately archived unchanged Hunt augment controls after main controls finish."""
import hashlib
from pathlib import Path
import subprocess
import sys
from final_validation import ART,BUILDER,HERE,REMOTE


def main():
    assert (ART/'controls-final-v3-analysis.json').exists(),'Main controls must finish before input replacement'
    tag='final-v3-headroom'
    source=ART/('controls-'+tag+'-input.json')
    assert hashlib.sha256(source.read_bytes()).hexdigest()=='ff7549f400e6eef0b061e796a17ef24ae94dbc5cb650dbe42354c0a8696ed357'
    subprocess.run(['docker','cp',str(source),BUILDER+':'+REMOTE+'/controls-input.json'],check=True)
    for code in ('baseline','candidate'):
        subprocess.run(['docker','exec','-u','root',BUILDER,'python3',REMOTE+'/measure.py','controls',code,'--tag',tag,'--fresh-pairs','--jobs','4','--combined'],check=True)
        for suffix in ('-results.json','-receipt.json','-pair-receipts.json'):
            name='controls-'+tag+'-'+code+suffix
            subprocess.run(['docker','cp',BUILDER+':'+REMOTE+'/'+name,str(ART/name)],check=True)
    subprocess.run([sys.executable,str(HERE/'analyze_controls.py'),'--artifacts',str(ART),'--tag',tag],check=True)
    subprocess.run([sys.executable,str(HERE/'verify_final_receipts.py')],check=True)


if __name__=='__main__':main()
