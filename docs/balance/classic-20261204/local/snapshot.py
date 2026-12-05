"""Hash-only snapshot of current LocalDev files and mapped worker identities."""
import hashlib,json
from pathlib import Path
base=Path('/srv/nightcap');native=Path('/opt/nightcap/bin')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
binaries={n:sha(native/n) for n in ('world','zone','shared_memory','ucs','loginserver')}
runtime={p.relative_to(base).as_posix():sha(p) for name in ('quests','plugins','lua_modules') for p in (base/name).rglob('*') if p.is_file() and p.suffix in ('.lua','.pl','.json')}
workers=[];counts={}
for proc in Path('/proc').glob('[0-9]*'):
    try:
        executable=(proc/'exe').readlink()
        if executable.parent==native and executable.name in binaries:
            pin=sha(proc/'exe');assert pin==binaries[executable.name]
            counts[executable.name]=counts.get(executable.name,0)+1
            if executable.name=='zone':workers.append([int(proc.name),(proc/'stat').read_text().split()[21],pin])
    except (FileNotFoundError,ProcessLookupError):pass
assert counts=={'world':1,'zone':12,'ucs':1,'loginserver':1}
print(json.dumps(dict(binaries=binaries,runtime=runtime,cache={n:sha(base/'shared'/n) for n in ('items','spells')},workers=sorted(workers),config_sha256=sha(base/'eqemu_config.json'))))
