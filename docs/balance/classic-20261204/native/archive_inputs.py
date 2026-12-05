"""Preserve exact versioned inputs; refuse a differing existing archive."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--tag',required=True)
    p.add_argument('--modes',nargs='+',required=True)
    p.add_argument('--artifacts',type=Path,required=True)
    a=p.parse_args();here=Path(__file__).resolve().parent;pins={}
    pairs=[(here/('input.json' if mode=='full' else mode+'-input.json'),mode+'-'+a.tag+'-input.json') for mode in a.modes]
    pairs.append((here.parent/'item-policy.json','item-policy-'+a.tag+'.json.gz'))
    for source,name in pairs:
        raw=source.read_bytes();data=gzip.compress(raw,mtime=0) if name.endswith('.gz') else raw
        destination=a.artifacts/name
        assert not destination.exists() or destination.read_bytes()==data,'Archive collision: '+name
        destination.write_bytes(data);pins[name]=hashlib.sha256(raw).hexdigest()
    destination=a.artifacts/(a.tag+'-input-hashes.json')
    if destination.exists():
        old=json.loads(destination.read_bytes())
        for name,digest in pins.items():assert name not in old or old[name]==digest,'Hash archive collision'
        pins=old|pins
    destination.write_text(json.dumps(pins,indent=2)+'\n')
    print(json.dumps(pins,indent=2))


if __name__=='__main__':main()
