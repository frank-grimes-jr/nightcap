#!/bin/bash
set -euo pipefail
umask 077
cd /mnt/archive/nightcap-single
mountpoint -q /mnt/archive
exec 9>backup.lock
flock -n 9
# Check the independent project and exact data path before reading any tables.
db=nightcap-single-db-single-1
test "$(docker inspect -f '{{range .Mounts}}{{if eq .Destination "/var/lib/mysql"}}{{.Source}}{{end}}{{end}}' "$db")" = "$PWD/mysql"
test "$(docker inspect -f '{{.State.Health.Status}}' "$db")" = healthy
test "$(df -Pm . | awk 'END {print $4}')" -gt 1300
mkdir -p backups
name="$(date -u +%Y%m%dT%H%M%SZ)"
stage="backups/.$name"
mkdir "$stage"
docker exec "$db" mariadb-dump --defaults-extra-file=/run/secrets/single_backup \
  --single-transaction --quick --routines --events --hex-blob --skip-lock-tables peq | gzip -1 > "$stage/peq.sql.gz"
gzip -t "$stage/peq.sql.gz"
gzip -dc "$stage/peq.sql.gz" | tail -n 3 | grep -q -- '-- Dump completed'
tar -czf "$stage/config.tar.gz" private compose.json server/plugins server/quests server/lua_modules server/assets
tar -tzf "$stage/config.tar.gz" >/dev/null
(cd "$stage" && sha256sum peq.sql.gz config.tar.gz > sha256 && sha256sum -c sha256)
mv -T "$stage" "backups/$name"
# Rotate only complete daily backups created here. The initial restore proof is retained separately.
python3 - <<'PY'
from pathlib import Path
import re, shutil
root=Path('backups').resolve()
assert root==Path('/mnt/archive/nightcap-single/backups')
sets=sorted(p for p in root.iterdir() if re.fullmatch(r'\d{8}T\d{6}Z',p.name) and p.is_dir() and not p.is_symlink())
for p in sets[:-14]:
    assert p.resolve().parent==root and {f.name for f in p.iterdir()}=={'peq.sql.gz','config.tar.gz','sha256'}
    shutil.rmtree(p)
PY
echo "$name"
