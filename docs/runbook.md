# Runbook: Audit Log Service

## ServiceDown
1. `docker compose ps` to see the container state.
2. `docker compose logs --tail=100 app` to find the error.
3. `docker compose up -d app` to bring it back.
4. Confirm `curl localhost:8000/health` returns ok.
5. Record the cause below.

## HighErrorRate
1. Check the logs for 5xx errors.
2. Check `/health` (database) and disk space with `df -h`.
3. If a deployment caused it, check out the previous commit and run `docker compose up -d --build`.

## Backup verification (audit evidence)
`docker compose exec app python scripts/backup.py`
Keep the PASS line with the date and who ran it.

## Disaster recovery drill (run it, then fill in)
1. Add a few events, run the backup, note the file name.
2. `docker compose exec app rm data/audit.db`
3. `docker compose exec app cp backups/<file> data/audit.db`
4. Check `GET /events`.

| Date | Time to recover | Events lost | Notes |
|---|---|---|---|
|  |  |  |  |

## Incident record
| Date | What happened | Root cause | Fix | Prevention |
|---|---|---|---|---|
|  |  |  |  |  |
