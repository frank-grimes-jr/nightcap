SELECT c.class,c.race,c.deity,a.base_str+a.alloc_str,a.base_sta+a.alloc_sta,a.base_dex+a.alloc_dex,a.base_agi+a.alloc_agi,a.base_int+a.alloc_int,a.base_wis+a.alloc_wis,a.base_cha+a.alloc_cha
FROM char_create_combinations c JOIN char_create_point_allocations a ON a.id=c.allocation_id
WHERE c.race=1 AND c.class IN (1,2,3,4,6,9,12) AND c.expansions_req=0 ORDER BY c.class,c.deity;
