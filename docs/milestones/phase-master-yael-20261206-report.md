# Master Yael restoration milestone

Built a public-instance-only restoration of the existing level56 NPC and retained
loot. Fixed missing acquisition through three guarded spawn records; no loot
recreation or custom dungeon change. Native exclusion protects managed and legacy
instances, including saved-spawn paths. Ground/headroom/navigation and both-server
SQL roundtrip/drift/state rehearsals passed. Independent review corrected FLOAT
storage normalization before final SQL generation.

Pending: paired test installation, ordinary-player encounter/loot acceptance,
main/production approval and separate public wiki publication. The quest-window
expansion unlock is not implemented here. Its later-era legacy objective access
must be designed before making Yael mandatory.

See [full scope and evidence](../quests/master-yael/README.md).
