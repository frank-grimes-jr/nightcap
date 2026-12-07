"""Read-only public expansion/zone evidence supplement for spell acquisition."""
import argparse
import datetime
import hashlib
import json
from pathlib import Path

from audit_spell_availability import query, select


def capture(environment, output):
    if output.exists():
        raise ValueError('Retain previous evidence; choose a fresh path')
    datasets = {
        'rules': select('rule_values', ['ruleset_id', 'rule_name', 'rule_value'],
                        "rule_name IN ('Expansion:CurrentExpansion','World:ExpansionSettings','Character:MaxLevel')",
                        'ruleset_id,rule_name'),
        'zones': select('zone', ['id','short_name','version','ruleset','min_status','min_level','max_level',
                                'expansion','min_expansion','max_expansion','content_flags',
                                'content_flags_disabled','flag_needed','bypass_expansion_check'],
                        "short_name IN (SELECT DISTINCT zone FROM spawn2 WHERE spawngroupID IN "
                        "(SELECT spawngroupID FROM spawnentry WHERE npcID IN "
                        "(SELECT id FROM npc_types WHERE merchant_id>0)))"),
        'content_flags': select('content_flags', ['id','flag_name','enabled']),
    }
    result = dict(environment=environment,
                  captured_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                  scope='Public zone/era metadata only; separate SELECT reads, not a locked snapshot',
                  data={name:query(sql, environment) for name,sql in datasets.items()})
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    print(json.dumps(dict(path=str(output),sha256=hashlib.sha256(output.read_bytes()).hexdigest(),
                          counts={k:len(v) for k,v in result['data'].items()})))


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--environment',choices=['local','production'],required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    capture(args.environment,args.output)
