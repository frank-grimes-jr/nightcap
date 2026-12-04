"""Export reviewed candidate targets to durable config; never read/write a DB."""
import hashlib,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'tools'))
import thj_stock_scaling as model
import classic_stock_stats as authored


def main():
    source=HERE/'item-policy.json';raw=source.read_bytes();policy=json.loads(raw)
    families={}
    for key,fields in policy['policy'].items():
        ident=int(key);base_id=ident%200000;tier=ident//200000
        base=model.stock()[base_id]
        if base_id in model.EPICS or base_id in model.starter_retune.APPROVED_IDS:raise ValueError('Protected stock family')
        expected=dict((f,int(base[f])) for f in model.FIELDS) if tier==0 else model.tier_target(base,tier)
        before,after=policy['before'][key],policy['after'][key]
        name=base['Name']+('',' (Polished)',' (Exalted)',' (Ascended)')[tier]
        if before['Name']!=name or before['id']!=ident or after['id']!=ident:raise ValueError('Candidate identity mismatch')
        if any(int(before[f])!=v for f,v in expected.items()):raise ValueError('Candidate baseline drift')
        if not set(fields)<=authored.FIELDS or after!=dict(before,**fields):raise ValueError('Unexpected candidate changes')
        if any(v<before[f] for f,v in fields.items()):raise ValueError('Candidate reduction')
        if str(base_id) not in families:
            legacy=[{f:int(base[f]) for f in model.FIELDS}]+[model.tier_target(base,t) for t in (1,2,3)]
            families[str(base_id)]={'name':base['Name'],'legacy_sha256':{str(t):authored.fingerprint(v) for t,v in enumerate(legacy)},'targets':{str(t):{} for t in range(4)}}
        families[str(base_id)]['targets'][str(tier)]=fields
    output={'schema_version':1,'policy':'Classic stock balance; explicit IDs remain authored as later eras unlock; unlisted families are unchanged.',
            'source_policy_sha256':hashlib.sha256(raw).hexdigest(),'families':families}
    authored.PATH.write_text(json.dumps(output,sort_keys=True,indent=2)+'\n',encoding='utf8')
    authored.load()
    print('Exported',len(families),'authored families')


if __name__=='__main__':main()
