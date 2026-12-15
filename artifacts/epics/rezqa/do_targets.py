from clone import *
s=run('cat','targets.py').decode()
for pos in range(3):
 sql(f'replace into character_multiclass(character_id,class2,class3) select 937399,class2,class3 from character_multiclass where character_id={937396+pos}')
 print(run('python3','-',data=s.replace('for pos in range(3):',f'for pos in [{pos}]:').encode()).decode()[-65:])
