#!/usr/bin/env bash
set -euo pipefail
# Restore Postgres DB in docker-compose service `db` from a gzip SQL dump
# Usage (from versions/ver 3/domain_reseller):
#   ./tools/pg_restore.sh backups/db_YYYYmmdd_HHMMSS.sql.gz

if [ $# -lt 1 ]; then
  echo "Usage: $0 <dump.sql.gz>" >&2
  exit 2
fi

FILE="$1"
if [ ! -f "$FILE" ]; then
  echo "File not found: $FILE" >&2
  exit 2
fi

COMPOSE="docker compose -f docker-compose.yml"
echo "[*] Restoring $FILE (this will overwrite data in the target DB)"
gunzip -c "$FILE" | $COMPOSE exec -T db sh -lc 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"'
echo "[✓] Restore complete"

