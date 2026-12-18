SELECT g.id AS grid_id,g.type,g.type2,e.number,e.x,e.y,e.z,e.pause
FROM grid g LEFT JOIN grid_entries e ON e.gridid=g.id AND e.zoneid=g.zoneid
WHERE g.zoneid=39 ORDER BY g.id,e.number;
