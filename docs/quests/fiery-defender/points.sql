SELECT s.id AS point,s.spawngroupID AS grp,s.version,
       ROUND(s.y,3) AS loc_y,ROUND(s.x,3) AS loc_x,ROUND(s.z,3) AS loc_z,
       ROUND(s.heading,2) AS heading,s.pathgrid AS grid,s.respawntime AS seconds,s.variance,
       s._condition AS cond,s.min_expansion AS s_min,s.max_expansion AS s_max,
       se.min_expansion AS e_min,se.max_expansion AS e_max,se.chance,se.min_time,se.max_time,
       n.id AS npc,n.name,n.level,n.race,n.loottable_id AS loot,
       COALESCE(sd.disabled,0) AS disabled,
       IF(CONCAT_WS('',s.content_flags,s.content_flags_disabled,se.content_flags,se.content_flags_disabled)='',0,1) AS flags
FROM spawn2 s
LEFT JOIN spawnentry se ON s.spawngroupID=se.spawngroupID
LEFT JOIN npc_types n ON n.id=se.npcID
LEFT JOIN spawn2_disabled sd ON sd.spawn2_id=s.id AND sd.instance_id=0
WHERE s.zone='hole' ORDER BY s.id,n.id;
