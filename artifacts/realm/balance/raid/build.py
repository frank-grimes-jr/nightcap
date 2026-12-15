from setup import *
base=Path('server-mods/code')
for file in ['common/kunark_sustain.h','zone/client_mods.cpp','zone/attack.cpp','zone/spell_effects.cpp','zone/spells.cpp']:
 put(b,w+'/source/'+file,(base/file).read_bytes())
print(run(b,'sh','-c',f'cd {w};ninja -C build -j3 zone >raid.log 2>&1;grep -m4 "error:" raid.log;tail -2 raid.log;sha256sum build/bin/zone').decode())
