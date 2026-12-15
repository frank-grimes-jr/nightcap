import csv
from collections import defaultdict
def rows(f):return csv.reader(open('../progression/'+f+'.tsv'),delimiter='\t')
classic={int(r[-1]) for r in rows('routes0')}
z=defaultdict(set)
for a,b,c,d,i in rows('routes1'):z[int(i)].add(a)
for zone in ['citymist','kaesora','droga','nurga','dalnir','chardok','frontiermtns']:
 print(zone,','.join(r[0]+':'+r[1] for r in rows('items1') if r[0].isdigit() and int(r[0])<200000 and zone in z[int(r[0])] and int(r[0]) not in classic and r[4] in ['10','29']))
for r in rows('routes1'):
 if r[-1] in ('1612','1614','1616'):print(r)
