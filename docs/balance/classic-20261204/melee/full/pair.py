"""Link the validated production-shaped candidate into the full diagnostic adapter."""
import argparse
import importlib.util
import json
from pathlib import Path
R=Path('/tmp/nightcap-balance-classic-20261204');HERE=R/'melee-full'
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--candidate-manifest',type=Path,default=R/'healing-build-results.json');args=ap.parse_args()
    spec=importlib.util.spec_from_file_location('shipping','/work/build.py');b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
    b.stage=Path('/tmp/bag-sort-native-20261130/stage')
    current=json.loads((HERE/'build-results.json').read_bytes());candidate=json.loads(args.candidate_manifest.read_bytes())
    assert current['shipping_zone']==candidate['baseline']
    inputs=candidate['candidate_link_inputs']
    for p,h in inputs.items():assert b.pin(p)==h,p
    for name,h in current['extra_objects'].items():assert b.pin(HERE/(name+'.o'))==h,name
    extra={Path(p).name.removesuffix('.cpp.o').removesuffix('.o'):p for p in inputs if p.endswith('.o')}
    extra.update({name:str(HERE/(name+'.o')) for name in ('main','client')})
    old=b.flags
    def flags(target):
        result=old(target)
        if target=='bin/zone':result[3:3]=[str(HERE/'native_harness.o'),str(HERE/'native_runtime.o'),
            '-Wl,--wrap=_ZNSt13random_device9_M_getvalEv,--wrap=gettimeofday,--wrap=time,--wrap=_ZN11WorldServer10SendPacketEP12ServerPacket']
        return result
    b.flags=flags;out=HERE/'candidate';out.mkdir(exist_ok=True);linked=b.link(extra,out)
    result=dict(shipping_zone=current['shipping_zone'],diagnostic_zone=b.pin(out/'zone'),
                candidate_manifest_sha256=b.pin(args.candidate_manifest),link_inputs=linked,adapter_objects=current['extra_objects'],
                scope='Production-shaped candidate with identical current full diagnostic adapters; never deploy this executable')
    (HERE/'candidate-build-results.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'diagnostic_zone':result['diagnostic_zone']}))
if __name__=='__main__':main()
