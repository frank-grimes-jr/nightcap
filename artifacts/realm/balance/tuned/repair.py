from setup import *
s=go('cat','retrydisc.py').decode().replace("for policy in ['none']:","for policy in rules:").replace('with cf.ThreadPoolExecutor(2) as ex:list(ex.map(batch,[7,12]))','batch(12);batch(7)')
s=s.replace("if policy!='none' and","if policy!='none' and i!=12 and")
put(b,t+'/repairdisc.py',s.encode())
print(go('sh','-c','python3 repairdisc.py >repairdisc.log 2>&1;tail -2 repairdisc.log;wc -l new*.log'))
