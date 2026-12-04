"""Add unchanged legal six-Hunt controls, separate from raid-augment cohorts."""
import copy
import json
from pathlib import Path
import subprocess


def main():
    here=Path(__file__).resolve().parent
    data=json.loads((here/'controls-input.json').read_bytes())
    original=next(c for c in data['healing_controls'] if c['id'].startswith('aug-plain-'))
    ids=[int(row[1]) for row in original['slots'] if row[0] in (2,7,12,17,18,19)]
    query='SELECT id,augslot1type,augslot2type,augslot3type,augslot4type,augslot5type,augslot6type FROM items WHERE id IN ('+','.join(map(str,ids))+');'
    raw=subprocess.check_output(['docker','exec','nightcap-classic-balance-db-20261204','mariadb','-uroot','-N','-B','nightcap_classic_balance_20261204','-e',query],text=True)
    sockets={r[0]:r[1:] for r in (list(map(int,line.split('\t'))) for line in raw.splitlines())}
    data['healing_controls']=[]
    for label,augment in [('healing_headroom',940483),('spell_headroom',940563)]:
        case=copy.deepcopy(original);case['id']='hunt-'+label;equipped=[]
        for row in case['slots']:
            if row[0] not in (2,7,12,17,18,19):continue
            assert 22 in sockets[row[1]],('Missing legal Hunt socket',row[0],row[1])
            socket=sockets[row[1]].index(22);row[2]=[0]*6;row[2][socket]=augment;equipped.append([row[0],row[1],socket,augment])
        assert len(equipped)==6
        case['headroom_control']={'unchanged_augment':augment,'equipped':equipped,'expected_headroom':30,'line':label}
        data['healing_controls'].append(case)
    (here/'controls-input.json').write_text(json.dumps(data,indent=2)+'\n')
    print(json.dumps([c['headroom_control'] for c in data['healing_controls']],indent=2))


if __name__=='__main__':main()
