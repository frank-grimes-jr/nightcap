from setup import *
s=go('cat','defense.py').decode().replace('  other=json.load',"""  for item in b['equipment']:
   if item['id']==609206:item['id']=611585
  other=json.load""").replace('[3,7,12]','[3]')
put(b,t+'/knight.py',s.encode())
print(go('sh','-c','python3 knight.py delayed >knight.log 2>&1;head -4 knight.log;tail -2 knight.log'))
