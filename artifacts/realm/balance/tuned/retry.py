from setup import *
o=a/'tuned'
s=go('cat','guards.py').decode().replace('366,353','366,352,353')
put(b,t+'/guards.py',s.encode());(o/'guards.py').write_text(s)
for n in ['disc','int']:
 s=go('cat','new'+n+'.py').decode().replace("src=root/(name+","src=root/('"+n+"_'+name+").replace("target=root/(name+","target=root/('"+n+"_'+name+").replace('if (out/(name+',"""if policy!='none' and (out/(name+""")
 s=s.replace('target.replace(out/target.name);src.replace(out/src.name)',"target.replace(out/(name+'.json'));src.replace(out/(name+'.in'))")
 if n=='disc':s=s.replace('for policy in rules:',"for policy in ['none']:")
 put(b,t+'/retry'+n+'.py',s.encode())
print(go('sh','-c','python3 guards.py >guards.log 2>&1;python3 retryint.py >retryint.log 2>&1;tail -4 guards.log;tail -2 retryint.log'))
