"""Stage only reviewed gameplay inputs. Client publication is coordinated separately."""
import argparse
import hashlib
import json
import tempfile
from pathlib import Path
import transport

def stage(feature,content):
    ops=Path(__file__).resolve().parent
    quest=feature/'artifacts/thj-aa-completion/production-quests'
    assets={name:ops/name for name in ('native_image.py','world_start.py','cache_verify.py')}
    assets['coordinator-v2.py']=ops/'coordinator.py'
    for name in ('content_operator.py','content-manifest.json','content-rehearsal.json',
                 'content-rollback-before-open.sql','custom-forward.sql','pool-forward.sql',
                 '2026-12-05-dimensional-armory.sql','pool-rollback-after-play.sql'):
        assets[name]=content/name
    assets['quest-manifest.json']=quest/'manifest.json'
    for name in ('global_player.lua','multiclass.pl'):
        assets['quests/'+name]=quest/'after'/name
    manifest={k:hashlib.sha256(v.read_bytes()).hexdigest() for k,v in assets.items()}
    with tempfile.TemporaryDirectory() as folder:
        index=Path(folder)/'inputs.json'
        index.write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
        for name,file in assets.items():transport.send(file,name,manifest[name])
        transport.send(index,'inputs-v2.json')
    return manifest

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('feature',type=Path);parser.add_argument('content',type=Path)
    args=parser.parse_args();stage(args.feature,args.content)
