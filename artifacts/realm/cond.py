from lib import *
for islocal in [False,True]:
 print(islocal,sql("select count(*) from spawn_conditions;select count(*) from spawn_condition_values;select count(*) from spawn2_disabled;select * from spawn_conditions where zone='veeshan';select * from spawn_condition_values where zone='veeshan' and instance_id=0;select count(*) from spawn2 s join zone z on z.short_name=s.zone and z.version=0 where z.expansion=1 and s._condition>0;show columns from spawn2_disabled;",islocal))
