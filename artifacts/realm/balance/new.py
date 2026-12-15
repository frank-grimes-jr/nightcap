from setup import *
s=(a/'buildprobe.py').read_text(encoding='utf-8-sig').split('exec(s)')[0]
exec(s)
exec(s.split("run('sh','-ec',f'sed")[0].replace('633,443,442','1677,1678,633,443,442'))
go('sh','-ec','mkdir pilot; mv evidence pilot/; mkdir evidence; cp zone pilot/; cp native_*.cpp pilot/')
put(b,t+'/current.py',(a/'current.py').read_bytes())
print(go('sh','-c','python3 current.py > current.log 2>&1;tail -6 current.log'))
