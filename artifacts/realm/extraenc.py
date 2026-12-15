from lib import *
o=q/'encounters'
for path in ['zone/mob_ai.cpp','common/emu_constants.h','common/emu_constants.cpp','common/eq_constants.h','common/eq_constants.cpp','zone/zonedb.cpp','zone/attack.cpp','zone/zone.cpp','common/kunark_rewards.h']:
 (o/path.split('/')[-1]).write_bytes(run(b,'sh','-c',f'cat {w}/source/{path} 2>/dev/null || true').replace(b'\r',b''))
print(sql("""show tables like '%spawn%';show tables like '%scaling%';show tables like '%global_loot%';select name from items where id in (963220,963228);
select group_concat(column_name) from information_schema.columns where table_schema='peq' and table_name='respawn_times';"""))
