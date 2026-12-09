# Restore from backup

1. Stop the app: `docker compose stop app`
2. Restore:
```bash
docker compose start db
cat /var/backups/clinic-platform/clinic_YYYYMMDD_HHMMSS.sql | \
  docker compose exec -T db psql -U clinic -d clinic
```
3. Start the app: `docker compose start app`
4. Verify: open `/health` and check `/api/reports/today` returns data.

Test your restore procedure quarterly — a backup you never restored is not a backup.
