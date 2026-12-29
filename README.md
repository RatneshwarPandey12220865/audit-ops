# Audit Log Service: a DevOps practice project

A small API that records audit events, with the operations work around it.

## Run
    docker compose up --build

API docs: http://localhost:8000/docs  
Prometheus: http://localhost:9090 (see Alerts)

## Test without Docker
    pip install -r requirements-dev.txt
    python -m pytest -q

## What it covers
| Area | Where |
|---|---|
| Monitoring, availability | `/health`, `/metrics`, `monitoring/` |
| Change and deployment | `.github/workflows/ci.yml`, `Dockerfile` |
| Backup verification, DR testing, audit evidence | `scripts/backup.py`, `docs/runbook.md` |
| Incident response, runbooks | `docs/runbook.md` |

## Not covered
Cloud infrastructure, cost optimisation, infrastructure as code.
This runs on one machine with SQLite.

## Try breaking it
`docker compose stop app`, wait two minutes, open Prometheus Alerts,
then follow the runbook.
