"""Pin the typed layout to the newly deployed AA compiler and loader."""
import hashlib,json,subprocess
from pathlib import Path
N=Path('/tmp/nightcap-stat-rounding-aa-20261205');S=Path('/tmp/thj-aa-completion-20261205')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
pins=json.loads((N/'baseline-inputs.json').read_bytes());cmd=pins['commands']['compile'];cmd=cmd[:cmd.index('-MD')]
for flag in ('-include-pch','-include'):
    i=cmd.index(flag);assert cmd[i-1]=='-Xclang';del cmd[i-1:i+3]
cmd+=['-O0','-g0','-I'+str(S/'source'),str(N/'item_layout.cpp'),'-o',str(N/'aa-layout-probe')]
subprocess.run(cmd,cwd=S/'build',check=True)
layout=json.loads(subprocess.check_output([N/'aa-layout-probe']))
assert layout['size']==1332 and layout['ID']==440 and len(layout['fields'])==24
assert all(v['signed'] for v in layout['fields'].values())
def write(name,v):(N/name).write_text(json.dumps(v,indent=2)+'\n')
write('aa-item-layout.json',layout)
write('aa-item-layout-receipt.json',dict(layout_sha256=sha(N/'aa-item-layout.json'),
    source_sha256=sha(N/'item_layout.cpp'),helper_sha256=sha(N/'layout.py'),binary_sha256=sha(N/'aa-layout-probe'),
    header_path=str(S/'source/common/item_data.h'),header_sha256=sha(S/'source/common/item_data.h'),
    shared_memory_sha256=sha(S/'build/bin/shared_memory'),zone_sha256=sha(S/'build/bin/zone'),
    paired_zone_sha256=sha(S/'build/bin/zone'),
    compiler_command=cmd,baseline_inputs_sha256=sha(N/'baseline-inputs.json'),
    scope='Typed compiler/layout proof for actual AA source and new loader; actual cache byte verification remains a separate gate'))
print(json.dumps(dict(size=layout['size'],ID=layout['ID'],shared_memory_sha256=sha(S/'build/bin/shared_memory'))))
