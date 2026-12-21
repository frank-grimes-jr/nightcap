"""Generate a machine-local stdio manifest. No credentials or server connections."""
from pathlib import Path
import json,sys
here=Path(__file__).resolve().parent
target=here/'.mcp.json'
spec={'mcpServers':{here.name:{'command':sys.executable,'args':[str(here/'server.py')]}}}
with target.open('x',encoding='utf8') as f:
    json.dump(spec,f,indent=2)
print('Created local .mcp.json. Keep this file private.')
