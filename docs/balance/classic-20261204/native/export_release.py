"""Export exact retained source contracts and source-paired zone candidates."""
import hashlib
import json
from pathlib import Path
import re
import subprocess

HERE=Path(__file__).resolve().parent
ART=HERE.parents[3]/'artifacts/classic-balance-20261204/native'
BUILDER='nightcap-qa-build-20261127'
R='/tmp/nightcap-balance-classic-20261204'


def sha(raw):return hashlib.sha256(raw).hexdigest()


def main():
    for target,suffix in [('production',''),('local','-local')]:
        receipt=ART/('combined-build'+suffix+'-results.json')
        build=json.loads(receipt.read_bytes())
        shipping=json.loads((HERE/('shipping-build'+suffix+'.json')).read_bytes())
        folder=ART/target;folder.mkdir(exist_ok=True)
        evidence=HERE/target;evidence.mkdir(exist_ok=True)
        remote=R+'/combined'+suffix+'/after'
        vfs=json.loads(subprocess.check_output(['docker','exec',BUILDER,'cat',remote+'/vfs.json']))
        entry=[r for r in vfs['roots'] if r['name'].endswith('/common/dungeon_contract.h')]
        assert len(entry)==1
        header=subprocess.check_output(['docker','exec',BUILDER,'cat',entry[0]['external-contents']])
        assert sha(header)==shipping['effective_source']['common/dungeon_contract.h']
        (folder/'compiled-dungeon-contract.h').write_bytes(header)
        contract={}
        for family,section in [('schema','SchemaChecks'),('content','ContentChecks')]:
            block=header.decode().split('inline constexpr ContractCheck '+section+'[] = {',1)[1].split('\n};',1)[0]
            contract[family]=[dict(label=m[0],sql=m[1],expected=m[2]) for m in re.findall(r'\{"([^"]+)",R"NC\((.*?)\)NC","([^"]+)"\}',block)]
            assert contract[family]
        raw=(json.dumps(contract,indent=2)+'\n').encode()
        (evidence/'runtime-contract.json').write_bytes(raw)
        summary=dict(baseline={'zone':build['baseline']},binaries={'zone':build['candidate']},
                     runtime_contract_sha256=sha(raw),compiled_contract_header_sha256=sha(header),
                     full_build_receipt_sha256=sha(receipt.read_bytes()),units=build['units'],approved_patch=build['patch'],
                     target=target,baseline_reproduction='exact',deployment='not performed')
        (evidence/'build.json').write_text(json.dumps(summary,indent=2)+'\n')
        subprocess.run(['docker','cp',BUILDER+':'+remote+'/zone',str(folder/'zone')],check=True)
        assert sha((folder/'zone').read_bytes())==build['candidate']
        print(target+': '+build['candidate']+' contract '+sha(raw),flush=True)


if __name__=='__main__':main()
