#!/usr/bin/env bash
# Daily backup of the database and the uploaded files (NFR-012).
# Run it from the repo root on the server. Cron example (02:30 every day):
#   30 2 * * * cd /opt/printing-order-chatbot && ./scripts/backup.sh >> backups/backup.log 2>&1
# Backups hold customer data. Keep them on the server and copy them only to company storage.
set -euo pipefail

KEEP_DAYS="${KEEP_DAYS:-14}"
STAMP="$(date +%Y-%m-%d_%H%M)"
DIR="backups"
mkdir -p "$DIR"

# shellcheck disable=SC1091
source .env
docker compose exec -T db pg_dump -U "${POSTGRES_USER:-printing}" -d "${POSTGRES_DB:-printing}" | gzip > "$DIR/db_$STAMP.sql.gz"
docker compose exec -T api tar -czf - -C /data uploads > "$DIR/uploads_$STAMP.tar.gz"

# Keep the last KEEP_DAYS days only.
find "$DIR" -name "db_*.sql.gz" -mtime +"$KEEP_DAYS" -delete
find "$DIR" -name "uploads_*.tar.gz" -mtime +"$KEEP_DAYS" -delete
echo "$(date) backup done: db_$STAMP.sql.gz uploads_$STAMP.tar.gz"
