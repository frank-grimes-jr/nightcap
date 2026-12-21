"""Bounded read-only lookup engine: fixed PEQ content queries and local evidence."""
from __future__ import annotations
import json
import hashlib
import os
import re
import sqlite3
import subprocess
from contextlib import closing
from datetime import datetime, timezone
from threading import Timer
from pathlib import Path


class InputError(ValueError):
    """Safe, fixed validation messages suitable for tool output."""


def now():
    return datetime.now(timezone.utc).isoformat()


def validate_query(query):
    if not isinstance(query, str) or not query.strip() or len(query) > 120 or any(ord(c) < 32 for c in query):
        raise InputError('Query must contain 1-120 printable characters')
    return query.strip()


def validate_limit(limit):
    if type(limit) is not int or not 1 <= limit <= 20:
        raise InputError('Limit must be between 1 and 20')
    return limit


TABLES = {'spells_new', 'items', 'npc_types', 'aa_ability', 'aa_ranks', 'aa_rank_effects',
          'aa_rank_prereqs', 'merchantlist', 'spawn2', 'spawnentry', 'loottable_entries', 'lootdrop_entries'}
PRIMARY = {'spell': 'spells_new', 'item': 'items', 'npc': 'npc_types', 'aa': 'aa_ability'}
COMPACT = {
    'spell': ['id', 'name', 'targettype', 'mana', 'cast_time', 'recast_time', 'recovery_time', 'range', 'aoerange', 'goodEffect', 'RecourseLink', 'buffduration', 'buffdurationformula']
             + [f'classes{i}' for i in range(1, 17)]
             + [f'{p}{i}' for i in range(1, 13) for p in ('effectid', 'effect_base_value', 'effect_limit_value', 'max', 'formula')]
             + [f'{p}{i}' for i in range(1, 5) for p in ('components', 'component_counts', 'NoexpendReagent')],
    'item': ['id', 'Name', 'itemtype', 'slots', 'classes', 'races', 'deity', 'reqlevel', 'reclevel', 'ac', 'hp', 'mana', 'damage', 'delay', 'spelldmg', 'healamt', 'price', 'nodrop', 'lore', 'clickeffect', 'worneffect', 'proceffect', 'focuseffect', 'scrolleffect', 'bardeffect'],
    'npc': ['id', 'name', 'level', 'class', 'race', 'gender', 'texture', 'helmtexture', 'size', 'hp', 'mana', 'merchant_id', 'loottable_id', 'npc_spells_id', 'special_abilities'],
    'aa': ['id', 'name', 'classes', 'races', 'deities', 'first_rank_id', 'type', 'enabled', 'charges', 'grant_only'],
}


def compact(row, kind):
    allowed = {f.casefold() for f in COMPACT[kind]}
    result = {k: v for k, v in row.items() if k.casefold() in allowed}
    if kind == 'spell':
        result['classes'] = {i: result.pop(f'classes{i}') for i in range(1, 17) if f'classes{i}' in result}
        result['effects'] = []
        for i in range(1, 13):
            slot = {p: result.pop(f'{p}{i}') for p in ('effectid', 'effect_base_value', 'effect_limit_value', 'max', 'formula') if f'{p}{i}' in result}
            if slot.get('effectid') not in (None, 254):
                result['effects'].append({'slot': i, **slot})
        result['components'] = []
        for i in range(1, 5):
            slot = {p: result.pop(f'{p}{i}') for p in ('components', 'component_counts', 'NoexpendReagent') if f'{p}{i}' in result}
            if slot.get('components', -1) > 0 or slot.get('NoexpendReagent', 0) > 0:
                result['components'].append({'slot': i, **slot})
    return result


class Database:
    def __init__(self, profile, config=None):
        if profile not in ('local', 'production'):
            raise InputError('Environment must be local or production')
        path = Path(os.environ.get('NIGHTCAP_DB_CONFIG', Path(__file__).with_name('config.local.json')))
        profiles = config if config is not None else json.loads(path.read_text(encoding='utf-8'))
        self.config = profiles[profile]
        self.profile = profile

    def __enter__(self):
        import pymysql
        c = self.config
        password = c.get('password') or os.environ.get(c.get('password_env', ''))
        if not password:
            raise InputError('Database password is not configured')
        tls = {}
        if c['host'] not in ('localhost', '127.0.0.1', '::1'):
            if not c.get('ssl_ca'):
                raise InputError('Remote database requires verified TLS or a loopback SSH tunnel')
            tls = dict(ssl_ca=c['ssl_ca'], ssl_verify_cert=True, ssl_verify_identity=True)
        self.connection = pymysql.connect(host=c['host'], port=int(c['port']), user=c['user'],
            password=password, database=c.get('database', 'peq'), charset='utf8mb4', autocommit=False,
            connect_timeout=5, read_timeout=10, write_timeout=10, cursorclass=pymysql.cursors.DictCursor, **tls)
        try:
            with self.connection.cursor() as cursor:
                cursor.execute('SET SESSION max_statement_time=5')
                cursor.execute('START TRANSACTION READ ONLY, WITH CONSISTENT SNAPSHOT')
        except Exception:
            self.connection.close()
            raise
        return self

    def __exit__(self, *args):
        try:
            self.connection.rollback()
        finally:
            self.connection.close()

    def select(self, table, where, params=(), fields=None, limit=21):
        if table not in TABLES:
            raise InputError('Unsupported content table')
        columns = '*'
        if fields:
            if any(not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*', f) for f in fields):
                raise InputError('Invalid column')
            columns = ','.join(f'`{f}`' for f in fields)
        with self.connection.cursor() as cursor:
            cursor.execute(f'SELECT {columns} FROM `{table}` WHERE {where} LIMIT %s', (*params, limit))
            return list(cursor.fetchall())


class Lookup:
    def __init__(self, root, database_factory=Database):
        self.root = Path(root).resolve()
        self.database_factory = database_factory
        self.docs = sqlite3.connect(':memory:', check_same_thread=False)
        self.docs.execute('CREATE VIRTUAL TABLE snippets USING fts5(path UNINDEXED, line UNINDEXED, text)')
        self.doc_versions = {}

    def source(self, path):
        resolved = path.resolve()
        if not resolved.is_relative_to(self.root):
            raise InputError('Source leaves workspace')
        return {'path': str(resolved), 'modified_at': datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).isoformat()}

    def doc_files(self):
        for base in (self.root / 'docs', self.root / '.agents/skills/eqemu'):
            if base.is_dir():
                for path in base.rglob('*.md'):
                    if path.resolve().is_relative_to(base.resolve()) and path.stat().st_size < 1_000_000:
                        yield path
        for name in ('AGENTS.md', 'CHANGES.md', 'era.json'):
            path = self.root / name
            if path.is_file():
                yield path

    def refresh_docs(self):
        files = {str(p): p for p in self.doc_files()}
        for key in self.doc_versions.keys() - files.keys():
            self.docs.execute('DELETE FROM snippets WHERE path=?', (key,))
            del self.doc_versions[key]
        for key, path in files.items():
            stat = path.stat()
            signature = (stat.st_mtime_ns, stat.st_size)
            if self.doc_versions.get(key) == signature:
                continue
            self.source(path)
            self.docs.execute('DELETE FROM snippets WHERE path=?', (key,))
            lines = path.read_text(encoding='utf-8', errors='replace').splitlines()
            rows = [(key, start + 1, '\n'.join(lines[start:start + 6])) for start in range(0, len(lines), 6)]
            self.docs.executemany('INSERT INTO snippets VALUES (?,?,?)', rows)
            self.doc_versions[key] = signature
        self.docs.commit()

    def search(self, query, scope='docs', limit=5):
        query, limit = validate_query(query), validate_limit(limit)
        if scope not in ('docs', 'source', 'quests'):
            raise InputError('Scope must be docs, source or quests')
        if scope == 'docs':
            self.refresh_docs()
            terms = re.findall(r'\w+', query)
            if not terms:
                raise InputError('Documentation search needs a word')
            expression = ' AND '.join('"' + term + '"' for term in terms)
            rows = self.docs.execute('SELECT path,line,text FROM snippets WHERE snippets MATCH ? ORDER BY bm25(snippets) LIMIT ?', (expression, limit + 1)).fetchall()
            matches = [{**self.source(Path(p)), 'line': int(line), 'excerpt': text[:1200]} for p, line, text in rows[:limit]]
            return {'observed_at': now(), 'scope': scope, 'matches': matches, 'truncated': len(rows) > limit, 'indexed_files': len(self.doc_versions)}
        roots = ('akk-stack/code/zone', 'akk-stack/code/common', 'akk-stack/code/world', 'server-mods/code') if scope == 'source' else ('akk-stack/server/quests', 'server-mods/quests')
        paths = [str(self.root / p) for p in roots if (self.root / p).is_dir()]
        if not paths:
            return {'observed_at': now(), 'scope': scope, 'matches': [], 'unavailable': 'Search roots missing'}
        command = ['rg', '--json', '--fixed-strings', '--ignore-case', '--max-count', str(limit + 1)]
        for pattern in ('*.cpp', '*.h', '*.pl', '*.lua'):
            command.extend(['--glob', pattern])
        command.extend(['--', query, *paths])
        matches = []
        process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding='utf-8', errors='replace')
        timer = Timer(15, process.kill)
        timer.start()
        try:
            for line in process.stdout:
                event = json.loads(line)
                if event['type'] != 'match':
                    continue
                data = event['data']
                matches.append({**self.source(Path(data['path']['text'])), 'line': data['line_number'], 'excerpt': data['lines']['text'].strip()[:1000]})
                if len(matches) > limit:
                    process.terminate()
                    break
            process.wait(timeout=10)
            if process.returncode not in (0, 1) and len(matches) <= limit:
                raise RuntimeError('Source search failed')
        finally:
            timer.cancel()
            if process.poll() is None:
                process.kill()
                process.wait()
            process.stdout.close()
        return {'observed_at': now(), 'scope': scope, 'matches': matches[:limit], 'truncated': len(matches) > limit, 'deployment_verified': False}

    def quest_api(self, method, language='perl', limit=5):
        method, limit = validate_query(method), validate_limit(limit)
        if not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', method) or language not in ('perl', 'lua'):
            raise InputError('Use an exported method identifier and perl or lua')
        matches = []
        for path in sorted((self.root / 'akk-stack/code/zone').glob(language + '_*.cpp')):
            evidence = self.source(path)
            lines = path.read_text(encoding='utf-8', errors='replace').splitlines()
            for number, line in enumerate(lines, 1):
                if re.search(r'"' + re.escape(method) + r'"', line):
                    entry = {**evidence, 'line': number, 'binding': line.strip()[:1000]}
                    target = re.search(r'&([A-Za-z_][\w:]*)', line)
                    if target:
                        token = target.group(1)
                        for index, candidate in enumerate(lines, 1):
                            if re.search(r'\b' + re.escape(token) + r'\s*\(', candidate) and not candidate.lstrip().startswith(('//', '*')):
                                entry['signature'] = candidate.strip()[:1000]
                                entry['signature_line'] = index
                                break
                    matches.append(entry)
        return {'observed_at': now(), 'language': language, 'method': method, 'bindings': matches[:limit], 'truncated': len(matches) > limit, 'deployment_verified': False}

    def reload(self, changed, environment):
        changed = validate_query(changed).casefold()
        if environment not in ('local', 'production'):
            raise InputError('Environment must be local or production')
        policy_path = Path(__file__).with_name('reload_policy.json')
        policy = json.loads(policy_path.read_text(encoding='utf-8'))
        matches = [
            {'changed': changed, 'cached_in': group['cached_in'],
             'apply': policy['targets'][environment] + ' ' + group['apply'],
             'path': policy_path.name, 'source': policy['source'], 'reviewed': policy['reviewed']}
            for group in policy['groups'] if changed in group['names']
        ]
        if len(matches) > 1:
            raise InputError('Ambiguous reload policy. Review the catalog.')
        result = {'observed_at': now(), 'environment': environment, 'guidance': matches, 'executed': False,
                  'status': 'known' if matches else 'unknown',
                  'runtime_verified': False, 'notes': ['Saved zone-state can override NPC changes; preserve unrelated and corpse states.', 'Era changes use era.json and the supported environment apply workflow.']}
        if not matches:
            result['notes'].insert(0, 'No reviewed mapping. Check the loader and current runbook before choosing any action.')
        if environment == 'production':
            result['notes'].insert(0, 'OVH start.py may restart the WHOLE runtime on any native child exit. Do not apply local kill/restart recipes. Inspect active supervision and use supported unload/release workflow.')
            result['production_evidence'] = self.search('supervisor', 'docs', 3)['matches']
        return result

    def content(self, kind, query, environment, detail=False, limit=5, refresh_sources=False):
        query, limit = validate_query(query), validate_limit(limit)
        if kind not in PRIMARY or environment not in ('local', 'production') or type(detail) is not bool or type(refresh_sources) is not bool:
            raise InputError('Invalid lookup options')
        with self.database_factory(environment) as db:
            name = 'Name' if kind == 'item' else 'name'
            if query.isascii() and query.isdecimal():
                rows = db.select(PRIMARY[kind], 'id=%s', (int(query),), limit=limit + 1)
            else:
                rows = db.select(PRIMARY[kind], f'`{name}`=%s', (query,), limit=limit + 1)
                if not rows:
                    escaped = query.replace('!', '!!').replace('%', '!%').replace('_', '!_')
                    rows = db.select(PRIMARY[kind], f"`{name}` LIKE %s ESCAPE '!'", ('%' + escaped + '%',), limit=limit + 1)
            result = {'observed_at': now(), 'environment': environment, 'table': PRIMARY[kind], 'records': [r if detail else compact(r, kind) for r in rows[:limit]],
                      'truncated': len(rows) > limit, 'runtime_verified': False, 'notes': ['Content references are candidates; runtime caches, era/loot/spawn gates and quest sources require verification.']}
            if len(rows) == 1:
                row = rows[0]
                result['related'] = self.related(db, kind, row, limit, refresh_sources)
        if len(rows) == 1:
            result['implementation'] = self.search({'spell': 'SpellEffect', 'item': 'GetItem', 'npc': 'LoadNPC', 'aa': 'LoadAlternateAdvancement'}[kind], 'source', 2)
            result['reload'] = self.reload(PRIMARY[kind], environment)
            if kind == 'npc':
                result['quest_candidates'] = self.npc_quests(row)
            if kind == 'aa':
                result['notes'].append('Rank graph/classes do not establish legal AA pool, rank caps or character ownership.')
            if kind == 'spell':
                result['notes'].append('classes1-16 describe client gates; verify multiclass server authorization separately.')
        return result

    def spell_items(self, db, spell_id, environment, limit, refresh=False):
        """Snapshot reverse effects in PK batches; recheck candidate records live."""
        effects = ('scrolleffect', 'clickeffect', 'worneffect', 'proceffect', 'focuseffect', 'bardeffect')
        config = getattr(db, 'config', {})
        identity = json.dumps([environment, config.get('host'), config.get('port'), config.get('database')])
        directory = self.root / 'artifacts/nightcap-eqemu-index'
        directory.mkdir(parents=True, exist_ok=True)
        path = directory / (hashlib.sha256(identity.encode()).hexdigest()[:16] + '.sqlite')
        with closing(sqlite3.connect(path)) as index, index:
            index.execute('CREATE TABLE IF NOT EXISTS meta (captured_at TEXT)')
            index.execute('CREATE TABLE IF NOT EXISTS effects (spell_id INTEGER, item_id INTEGER)')
            index.execute('CREATE INDEX IF NOT EXISTS spell_sources ON effects(spell_id)')
            meta = index.execute('SELECT captured_at FROM meta').fetchone()
            if not meta or refresh:
                index.execute('DELETE FROM effects')
                index.execute('DELETE FROM meta')
                last_id = 0
                for _ in range(500):
                    rows = db.select('items', 'id>%s ORDER BY id', (last_id,), fields=('id', 'Name', *effects), limit=5000)
                    if not rows:
                        break
                    values = [(int(r[f]), r['id']) for r in rows for f in effects if r.get(f) and 0 < r[f] < 65535]
                    index.executemany('INSERT INTO effects VALUES (?,?)', values)
                    last_id = max(r['id'] for r in rows)
                    if len(rows) < 5000:
                        break
                else:
                    raise InputError('Content index batch bound exceeded; snapshot not committed')
                captured = now()
                index.execute('INSERT INTO meta VALUES (?)', (captured,))
            else:
                captured = meta[0]
            ids = [r[0] for r in index.execute('SELECT DISTINCT item_id FROM effects WHERE spell_id=? ORDER BY item_id LIMIT ?', (spell_id, limit + 1))]
        records = []
        if ids:
            rows = db.select('items', 'id IN (' + ','.join('%s' for _ in ids) + ')', tuple(ids), fields=('id', 'Name', *effects), limit=limit + 1)
            records = [r for r in rows if any(r.get(f) == spell_id for f in effects)]
        return {'table': 'items', 'records': records[:limit], 'truncated': len(ids) > limit,
                'candidate_index_captured_at': captured, 'candidates_rechecked_live': True,
                'new_sources_require_refresh': True}

    def related(self, db, kind, row, limit, refresh_sources=False):
        result = {}
        def select(key, table, where, params, fields=None):
            rows = db.select(table, where, params, fields=fields, limit=limit + 1)
            result[key] = {'table': table, 'records': rows[:limit], 'truncated': len(rows) > limit}
            return rows[:limit]
        def linked(key, table, column, ids, fields=None):
            if ids:
                return select(key, table, column + ' IN (' + ','.join('%s' for _ in ids) + ')', tuple(ids), fields)
            return []
        if kind == 'spell':
            result['items'] = self.spell_items(db, row['id'], getattr(db, 'profile', 'test'), limit, refresh_sources)
            items = result['items']['records']
            ids = [i['id'] for i in items]
            merchants = linked('merchants', 'merchantlist', 'item', ids)
            linked('vendors', 'npc_types', 'merchant_id', {m['merchantid'] for m in merchants}, COMPACT['npc'])
            linked('drops', 'lootdrop_entries', 'item_id', ids)
            if row.get('RecourseLink') and row['RecourseLink'] != 65535:
                select('recourse', 'spells_new', 'id=%s', (row['RecourseLink'],), ('id', 'name', 'targettype'))
        elif kind == 'item':
            merchants = select('merchants', 'merchantlist', 'item=%s', (row['id'],))
            drops = select('drops', 'lootdrop_entries', 'item_id=%s', (row['id'],))
            linked('vendors', 'npc_types', 'merchant_id', {m['merchantid'] for m in merchants}, COMPACT['npc'])
            tables = linked('loottables', 'loottable_entries', 'lootdrop_id', {d['lootdrop_id'] for d in drops})
            linked('drop_npcs', 'npc_types', 'loottable_id', {d['loottable_id'] for d in tables}, COMPACT['npc'])
            spell_ids = {row.get(f) for f in ('scrolleffect', 'clickeffect', 'worneffect', 'proceffect', 'focuseffect', 'bardeffect') if row.get(f, 0) and 0 < row[f] < 65535}
            linked('spells', 'spells_new', 'id', spell_ids, ('id', 'name', 'targettype'))
        elif kind == 'npc':
            entries = select('spawn_groups', 'spawnentry', 'npcID=%s', (row['id'],))
            linked('spawns', 'spawn2', 'spawngroupID', {s['spawngroupID'] for s in entries})
            if row.get('merchant_id'):
                stock = select('merchant_inventory', 'merchantlist', 'merchantid=%s', (row['merchant_id'],))
                linked('merchant_items', 'items', 'id', {r['item'] for r in stock}, COMPACT['item'])
            if row.get('loottable_id'):
                loot = select('loot', 'loottable_entries', 'loottable_id=%s', (row['loottable_id'],))
                drops = linked('drops', 'lootdrop_entries', 'lootdrop_id', {r['lootdrop_id'] for r in loot})
                linked('loot_items', 'items', 'id', {r['item_id'] for r in drops}, COMPACT['item'])
        else:
            rank, seen, ranks, missing = row['first_rank_id'], set(), [], None
            while rank and rank not in seen and len(ranks) < limit:
                found = db.select('aa_ranks', 'id=%s', (rank,), limit=1)
                if not found:
                    missing = rank
                    break
                seen.add(rank)
                ranks.append(found[0])
                rank = found[0]['next_id']
            result['ranks'] = {'table': 'aa_ranks', 'records': ranks, 'truncated': bool(rank), 'cycle': rank in seen, 'missing_rank_id': missing}
            linked('effects', 'aa_rank_effects', 'rank_id', seen)
            linked('prerequisites', 'aa_rank_prereqs', 'rank_id', seen)
        return result

    def npc_quests(self, row):
        names = {str(row['id']), row['name'], row['name'].lstrip('#')}
        matches = []
        for base in (self.root / 'akk-stack/server/quests', self.root / 'server-mods/quests'):
            if base.is_dir():
                for path in base.rglob('*'):
                    if path.suffix in ('.pl', '.lua') and path.stem in names:
                        matches.append(self.source(path))
        return {'files': matches[:10], 'truncated': len(matches) > 10, 'notes': 'Filename candidates; global/plugin hooks and active quest precedence require verification.'}
