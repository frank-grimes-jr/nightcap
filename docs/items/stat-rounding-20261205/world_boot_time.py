"""Read one exact native world process's Linux start time and binary identity."""
import datetime,hashlib,json,os
from pathlib import Path
matches=[]
for proc in Path('/proc').glob('[0-9]*'):
 try:
  if (proc/'exe').readlink()==Path('/opt/nightcap/bin/world'):matches.append(proc)
 except (FileNotFoundError,ProcessLookupError):pass
assert len(matches)==1
proc=matches[0];raw=(proc/'stat').read_text();ticks=int(raw.rsplit(') ',1)[1].split()[19])
boot=int(next(s.split()[1] for s in Path('/proc/stat').read_text().splitlines() if s.startswith('btime ')))
stamp=boot+ticks/os.sysconf('SC_CLK_TCK')
with (proc/'exe').open('rb') as f:pin=hashlib.file_digest(f,'sha256').hexdigest()
assert (proc/'stat').read_text().rsplit(') ',1)[1].split()[19]==str(ticks)
print(json.dumps(dict(pid=int(proc.name),start_ticks=ticks,started=datetime.datetime.fromtimestamp(stamp,datetime.timezone.utc).isoformat().replace('+00:00','Z'),sha256=pin)))
