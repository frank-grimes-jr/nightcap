from setup import *
base=Path('server-mods/code')
for fn in ['zone/client_mods.cpp','zone/spells.cpp','zone/effects.cpp','common/kunark_sustain.h']:
 put(b,w+'/source/'+fn,(base/fn).read_bytes())
print(run(b,'sh','-c',f'cd {w}; ninja -C build -j3 zone >sustain.log 2>&1; grep -m5 "error:" sustain.log; tail -2 sustain.log;sha256sum build/bin/zone').decode())
