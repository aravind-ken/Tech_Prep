#!/usr/bin/env bash
set -euo pipefail

# Daily PostgreSQL backup script for TechPrep AI
# Restore with:
#   gunzip -c /home/deploy/backups/techprep_YYYY-MM-DD_HH-MM.sql.gz | sudo -u postgres psql -d techprep_ai

BACKUP_DIR="/home/deploy/backups"
ENV_FILE="/home/deploy/techprep-ai/techprep-ai/backend/.env"
RETENTION_DAYS=7

if [[ -f "$ENV_FILE" ]]; then
  set -a
  # shellcheck disable=SC1090
  source "$ENV_FILE"
  set +a
fi

DB_HOST="${POSTGRES_SERVER:-localhost}"
DB_PORT="${POSTGRES_PORT:-5432}"
DB_USER="${POSTGRES_USER:-techprep}"
DB_NAME="${POSTGRES_DB:-techprep_ai}"
export PGPASSWORD="${POSTGRES_PASSWORD:-}"

mkdir -p "$BACKUP_DIR"
FILE="$BACKUP_DIR/techprep_$(date +%F_%H-%M).sql.gz"

pg_dump -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" | gzip > "$FILE"
find "$BACKUP_DIR" -name "techprep_*.sql.gz" -mtime +"$RETENTION_DAYS" -delete

echo "Backup created: $FILE"
