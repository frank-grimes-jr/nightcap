"""Pair verified production-shaped code arms with the latest validated probe."""
import importlib.util
import json
import argparse
from pathlib import Path

R=Path('/tmp/nightcap-balance-classic-20261204')


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--combined',action='store_true');parser.add_argument('--probe-variant',action='store_true');args=parser.parse_args()
    spec=importlib.util.spec_from_file_location('shipping_builder','/work/build.py')
    b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
    b.stage=Path('/tmp/bag-sort-native-20261130/stage')
    current=json.loads((R/('build-results-melee.json' if args.probe_variant else 'build-results.json')).read_bytes())
    receipt_name='combined-build-results.json' if args.combined else 'healing-build-results.json'
    folder='combined' if args.combined else 'healing'
    healing=json.loads((R/receipt_name).read_bytes())
    assert current['shipping_zone']==healing['baseline']
    assert b.pin(R/'probe.o')==current['probe_object']
    original=b.flags
    def flags(target):
        opts=original(target)
        if target=='bin/zone':opts[3:3]=[str(R/'probe.o'),'-Wl,--wrap=_ZNSt13random_device9_M_getvalEv','-Wl,--wrap=gettimeofday','-Wl,--wrap=time']
        return opts
    b.flags=flags
    for arm,key in [('before','baseline_link_inputs'),('after','candidate_link_inputs')]:
        inputs=healing[key]
        for path,digest in inputs.items():assert b.pin(path)==digest,'Code-arm input drift: '+path
        extra={Path(p).name.removesuffix('.cpp.o').removesuffix('.o'):p for p in inputs if p.endswith('.o')}
        for name in ('main','client'):
            path=str(R/(name+'.o'));assert b.pin(path)==current['diagnostic_inputs'][path]
            extra[name]=path
        out=R/folder/('diagnostic-'+arm);out.mkdir(exist_ok=True)
        b.link(extra,out)
        healing['diagnostics'][arm]=b.pin(out/'zone')
    healing['diagnostic_probe_object']=current['probe_object']
    healing['diagnostic_sources']=current['sources']
    (R/receipt_name).write_text(json.dumps(healing,indent=2)+'\n')
    print('PASS paired diagnostics refreshed with verified current probe')


if __name__=='__main__':main()
