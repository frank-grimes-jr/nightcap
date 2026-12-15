from collections import Counter,defaultdict
def read(n):
 return [r.split('\t') for r in open(n+'.tsv',encoding='utf8').read().splitlines()]
npcs=read('npcs')
print(Counter(map(len,npcs)))
for r in npcs:
 if r[23]=='1' or r[1] in ('103055','89154','102112','105153','108510'):print(r[1],r[2],r[3],r[7],r[12],r[23],r[26],r[30],r[31][:60])
