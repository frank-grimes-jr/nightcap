from clone import *
s=run('cat','matrix_clicks.py').decode().split('for p in click:')[0]
s=s.replace("b['level']=60","b['level']=int(name.split('-')[3])").replace(" enc=data['encounter']"," b['equipment']=[e for e in b['equipment'] if e['slot']==13]\n enc=data['encounter']")
s+="""
for pos in range(3):
 for a in (0,1):
  for level in [50,59,60]:
   action=dict(item(14),control=True,zero=True)
   action['id']-=800000*(1-a)
   assert call(f'self-{pos}-{a}-{level}',14,a,1,102112,[action])
"""
print(run('python3','-',data=s.encode()).decode()[-60:])
