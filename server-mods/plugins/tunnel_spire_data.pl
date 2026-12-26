use strict;
use warnings;

# Classic world X,Y,Z. Do not substitute PEQ's revamped zones/portal coordinates.
# Reviewed against native maps; sources and exact travel QA accompany the release.
sub tunnel_spire_catalog { return [
    {zone=>'tox',zone_id=>38,label=>'Toxxulia Forest',era=>0,min_level=>0,x=>-916,y=>-1510,z=>-33,heading=>0},
    {zone=>'northkarana',zone_id=>13,label=>'North Karana',era=>0,min_level=>0,x=>1209,y=>-3685,z=>-5,heading=>256},
    {zone=>'gfaydark',zone_id=>54,label=>'Greater Faydark',era=>0,min_level=>0,x=>-441,y=>-2023,z=>4,heading=>478},
    {zone=>'nektulos',zone_id=>25,label=>'Nektulos Forest',era=>0,min_level=>0,x=>-772,y=>432,z=>35,heading=>35},
    {zone=>'cazicthule',zone_id=>48,label=>'Cazic Thule (dangerous)',era=>0,min_level=>0,x=>-466,y=>253,z=>23,heading=>102},
    {zone=>'commons',zone_id=>21,label=>'West Commonlands',era=>0,min_level=>0,x=>1841,y=>1,z=>-13,heading=>256},
    {zone=>'nro',zone_id=>34,label=>'North Ro',era=>0,min_level=>0,x=>823,y=>1377,z=>14,heading=>384},
    {zone=>'qey2hh1',zone_id=>12,label=>'West Karana',era=>0,min_level=>0,x=>-14815,y=>-3569,z=>36,heading=>0},
    # Zone safe point; min_level mirrors zone.min_level 46 so the port never bounces.
    {zone=>'airplane',zone_id=>71,label=>'Plane of Sky',era=>0,min_level=>46,x=>614,y=>1415,z=>-650,heading=>0},
    {zone=>'fearplane',zone_id=>72,label=>'Plane of Fear (dangerous)',era=>0,min_level=>46,x=>1282,y=>-1139,z=>5,heading=>0},
    # Combine Portal, Tishan's Relocation and Markar's Relocation (1516, 1738, 1739).
    {zone=>'dreadlands',zone_id=>86,label=>'Dreadlands',era=>1,min_level=>0,x=>9658,y=>3047,z=>1052,heading=>249},
    {zone=>'skyfire',zone_id=>91,label=>'Skyfire Mountains',era=>1,min_level=>0,x=>787,y=>-3097,z=>-158,heading=>372},
    {zone=>'emeraldjungle',zone_id=>94,label=>'Emerald Jungle',era=>1,min_level=>0,x=>3504,y=>-1259,z=>-341,heading=>431},
    # Portal spells 1418, 1423, 1399, 1425 and 3793. The last landing uses
    # terrain height plus 4.44 to avoid the original fourteen-unit drop.
    {zone=>'iceclad',zone_id=>110,label=>'Iceclad Ocean',era=>2,min_level=>0,x=>4925,y=>-630,z=>113,heading=>425},
    {zone=>'greatdivide',zone_id=>118,label=>'Great Divide',era=>2,min_level=>0,x=>3651,y=>-3766,z=>-237,heading=>255},
    {zone=>'wakening',zone_id=>119,label=>'Wakening Lands',era=>2,min_level=>0,x=>-3032,y=>-3040,z=>28,heading=>85},
    {zone=>'cobaltscar',zone_id=>117,label=>'Cobalt Scar',era=>2,min_level=>0,x=>-1634,y=>-1065,z=>299,heading=>116},
    {zone=>'stonebrunt',zone_id=>100,label=>'Stonebrunt Mountains',era=>2,min_level=>0,x=>673,y=>-4531,z=>-10,heading=>47},
]; }
1;
