"""Read-only public spell/acquisition capture; never reads character records."""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]

def query(statement, environment):
    assert statement.startswith('SELECT ')
    if environment == 'local':
        command = ['docker', 'compose', 'exec', '-T', 'mariadb', 'mariadb',
                   '--defaults-extra-file=/run/local-secrets/client.cnf', '-BN', '--raw', 'peq']
        result = subprocess.run(command, cwd='E:/EQ_Local_Dev/akk-stack', input=statement.encode(),
                                capture_output=True, timeout=180, check=True)
    else:
        sys.path.insert(0, str(ROOT/'docs/releases/thj-aa-completion/ops'))
        from transport import SSH
        code = "import subprocess,sys\np=subprocess.run(['docker','compose','exec','-T','db','mariadb','--defaults-extra-file=/run/secrets/db_backup_config','-BN','--raw','peq'],cwd='/opt/nightcap/deploy/production',input="+repr(statement.encode())+",stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True,timeout=180)\nsys.stdout.buffer.write(p.stdout)\n"
        result = subprocess.run([*SSH, 'sudo -n python3 -B -'], input=code.encode(),
                                capture_output=True, timeout=200, check=True)
    return [json.loads(line) for line in result.stdout.decode().splitlines()]

def select(table, columns, where='1', order='id'):
    pairs = ','.join("'%s',%s" % (c,c) for c in columns)
    return f'SELECT JSON_OBJECT({pairs}) FROM {table} WHERE {where} ORDER BY {order};'

def capture(environment, output):
    assert not output.exists(), 'Use a fresh capture; retain earlier evidence'
    columns = ['id','name','cast_time','recovery_time','recast_time','mana',
               'buffduration','buffdurationformula','targettype','goodEffect','skill','IsDiscipline']
    columns += [f'{prefix}{n}' for prefix in ('effectid','effect_base_value','max','formula') for n in range(1,13)]
    datasets = {
        'spells': select('spells_new', columns),
        'scrolls': select('items',['id','Name','scrolleffect','scrolltype','classes','price','itemtype'], 'itemtype=20'),
        'merchants': select('merchantlist', ['merchantid','slot','item','faction_required','level_required','min_status','max_status','classes_required','probability','bucket_name','bucket_value','bucket_comparison','min_expansion','max_expansion','content_flags','content_flags_disabled'], 'item IN (SELECT id FROM items WHERE itemtype=20)', 'merchantid,slot'),
        'npcs': select('npc_types',['id','name','merchant_id','class'], 'merchant_id IN (SELECT DISTINCT merchantid FROM merchantlist WHERE item IN (SELECT id FROM items WHERE itemtype=20))'),
        'spawnentry': select('spawnentry',['spawngroupID','npcID','chance','condition_value_filter','min_time','max_time','min_expansion','max_expansion','content_flags','content_flags_disabled'], 'spawngroupID IN (SELECT spawngroupID FROM spawnentry WHERE npcID IN (SELECT id FROM npc_types WHERE merchant_id>0))', 'spawngroupID,npcID'),
        'spawn2': select('spawn2',['id','spawngroupID','zone','version','_condition','cond_value','min_expansion','max_expansion','content_flags','content_flags_disabled'], 'spawngroupID IN (SELECT spawngroupID FROM spawnentry WHERE npcID IN (SELECT id FROM npc_types WHERE merchant_id>0))'),
        'rules': select('rule_values',['ruleset_id','rule_name','rule_value'], "rule_name IN ('World:ExpansionSettings','World:Expansion','Character:MaxLevel')", 'ruleset_id,rule_name'),
    }
    captured = {name: query(sql,environment) for name,sql in datasets.items()}
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(dict(environment=environment,captured_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),capture_tool_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),spawnentry_scope='all_entries_in_merchant_groups',data=captured),separators=(',',':')),encoding='utf8')
    print(json.dumps(dict(path=str(output),sha256=hashlib.sha256(output.read_bytes()).hexdigest(),counts={k:len(v) for k,v in captured.items()})))

if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--environment',choices=['local','production'],required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    capture(args.environment,args.output)
