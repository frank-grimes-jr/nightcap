"""Read one sanitized offline status. Requests never select an input path or command."""
import hashlib
import json
import re
from datetime import datetime
from pathlib import Path


def lookup_status(root, criterion):
    unavailable = {'available':False, 'status':'unavailable', 'runtime_verified':False}
    if not isinstance(criterion, str) or not re.fullmatch(r'[A-Z]{2,10}-[0-9]{2,4}', criterion):
        return unavailable
    try:
        root = Path(root).resolve()
        snapshot = (root/'artifacts/nightcap-qa/summary.json').resolve()
        if not snapshot.is_relative_to(root) or snapshot.stat().st_size > 1_000_000:
            return unavailable
        data = json.loads(snapshot.read_bytes())
        checkout = (root/data['checkout']).resolve()
        if data['schema'] != 1 or not checkout.is_relative_to(root):
            return unavailable
        stamp = datetime.fromisoformat(data['captured']).isoformat()
        result = {'available':True, 'criterion':criterion, 'captured':stamp,
                  'runtime_verified':False, 'scope':'Offline file check only. No promotion or acceptance authority.'}
        if criterion not in data['items']:
            return {**result, 'status':'unknown'}
        item = data['items'][criterion]
        if not 1 <= len(item['paths']) <= 40:
            return unavailable
        for file in item['paths']:
            if not file.startswith(('docs/', 'tools/', 'server-mods/', 'plugins/nightcap-eqemu/', 'config/')):
                return unavailable
            path = (checkout/file).resolve()
            if not path.is_relative_to(checkout) or '..' in Path(file).parts or path.stat().st_size > 32_000_000:
                return unavailable
            if hashlib.sha256(path.read_bytes()).hexdigest() != data['files'][file]:
                return {**result, 'status':'stale'}
        values = {}
        for key, options in {
            'automation':('pass','fail','skipped','unverified','stale'),
            'integrity':('matched','stale'),
            'review':('pass','fail','unverified','not required','stale'),
            'player':('open','pass','fail','blocked','not applicable'),
        }.items():
            if item[key] not in options:
                return unavailable
            values[key] = item[key]
        return {**result, 'status':'recorded', **values}
    except (ValueError, KeyError, OSError, TypeError, AttributeError, RuntimeError):
        return unavailable
