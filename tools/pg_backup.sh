#!/usr/bin/env bash
set -euo pipefail
# Backup Postgres DB from docker-compose service `db` into ./backups
# Usage (from versions/ver 3/domain_reseller):
#   ./tools/pg_backup.sh

COMPOSE="docker compose -f docker-compose.yml"
BACKUPS_DIR="backups"
mkdir -p "$BACKUPS_DIR"

TS=$(date +%Y%m%d_%H%M%S)
OUT="$BACKUPS_DIR/db_$TS.sql.gz"

echo "[*] Dumping database to $OUT"
$COMPOSE exec -T db sh -lc 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB"' | gzip > "$OUT"
echo "[✓] Backup complete: $OUT"

