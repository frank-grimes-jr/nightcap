"""Explain fixed-controller outcomes from recorded native events and traces."""
import collections
import gzip
import json
from pathlib import Path
import sys

def inspect(path):
    data=json.loads(gzip.decompress(path.read_bytes()));e=data['encounter'];b=data['builds'][0]
    duration=e['elapsed_ms'];trace=e['trace'];cast=collections.Counter();controlled=0;out_of_melee=0
    for x,y in zip(trace,trace[1:]):
        dt=y['ms']-x['ms']
        if x['player_casting']:cast[x['player_casting']]+=dt
        if x['stunned'] or x['feared'] or x['player_ai']:controlled+=dt
        if not x['player_combat']['range']:out_of_melee+=dt
    events=e['damage_ledger'];physical=[x for x in events if x['spell']==65535 and x['depth']==0]
    # Native depth=0 includes any nested proc loss. Requested positive damage is
    # used for channel attribution, capped by observed loss for this event.
    amount=lambda x:max(0,min(x['requested'],x['hp_before']-x['hp_after']))
    skills=collections.defaultdict(lambda:dict(calls=0,hits=0,damage=0))
    for x in physical:
        r=skills[x['skill']];r['calls']+=1;r['hits']+=amount(x)>0;r['damage']+=amount(x)
    starts=collections.Counter(x['spell'] for x in e['attempts'] if x['accepted'])
    heals=[x for x in e['player_ledger']['healing'] if 0<=x['ms']<=duration]
    healing=collections.defaultdict(lambda:dict(events=0,effective=0))
    for x in heals:
        r=healing[x['requested']];r['events']+=1;r['effective']+=x['healed']
    return dict(id=path.stem.removesuffix('.json'),result=e['result'],seconds=duration/1000,
                boss_hp_start=trace[0]['npc_hp'],boss_hp_end=trace[-1]['npc_hp'],hp=b['hp'],mana=b['mana'],
                mana_end=trace[-1]['player_mana'],min_mana=min(x['player_mana'] for x in trace),
                heal_amount=b['heal_amount'],spell_damage=b['spell_damage'],aa_spent=b['aa_spent'],
                cast_seconds_by_spell={k:round(v/1000,2) for k,v in cast.items()},cast_fraction=round(sum(cast.values())/duration,3),
                controlled_seconds=controlled/1000,out_of_melee_seconds=out_of_melee/1000,
                cast_starts=dict(starts),physical_by_skill=dict(skills),
                skill_requests=dict(collections.Counter(x['skill'] for x in e.get('monk_actions',{}).get('requests',[]))),
                healing_by_requested_amount=dict(healing),
                note='Casting/control occupancy estimated from500ms native snapshots; healing source ID unavailable in this ledger, do not label all effective healing as on-hit.')

def main():
    root=Path(sys.argv[1]);result=[]
    for name in ('war-pal-mnk','war-pal-rog','war-clr-wiz','pal-war'):
        heal=9 if name=='war-clr-wiz' else 15
        for stage in ('before','after'):
            path=root/f'{name}-npc32040-heal{heal}-aa200-seed1-{stage}.json.gz'
            result.append(inspect(path))
    (root/'diagnosis.json').write_text(json.dumps(result,indent=2)+'\n')
    for r in result:print(json.dumps(r))

if __name__=='__main__':main()
