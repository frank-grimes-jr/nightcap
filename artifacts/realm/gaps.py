from lib import *
from collections import Counter
import csv
rows=list(csv.DictReader(open(q/'gear.csv',encoding='utf8')))
ids=[x['id'] for x in rows if x['review']]
print('missing',len(ids))
print(sql("select id,name,itemtype,slots,classes,damage,ac,hp,mana from items where id in ("+','.join(ids)+") order by id").replace('\t',' ')[:1800])
print(sql("select count(*) from zone where version=0 and expansion=0;show columns from items like 'no%';select count(*) from spawn2 where version=-1"))
