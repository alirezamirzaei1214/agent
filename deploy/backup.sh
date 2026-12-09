#!/usr/bin/env bash
# Daily database backup — add to cron: 0 3 * * * /opt/clinic/deploy/backup.sh
set -euo pipefail
BACKUP_DIR="/var/backups/clinic-platform"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
mkdir -p "$BACKUP_DIR"

# Docker postgres
docker compose -f /opt/clinic-platform/docker-compose.yml exec -T db \
  pg_dump -U clinic clinic > "$BACKUP_DIR/clinic_$TIMESTAMP.sql"

# keep the last 14 days only
find "$BACKUP_DIR" -name "clinic_*.sql" -mtime +14 -delete
echo "backup done: clinic_$TIMESTAMP.sql"
