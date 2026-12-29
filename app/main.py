"""Small audit-log service used to practise operations work."""
import os
import sqlite3
import time
from contextlib import closing

from fastapi import FastAPI, HTTPException, Request, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest
from pydantic import BaseModel

DB_PATH = os.getenv("DB_PATH", "data/audit.db")
REQUESTS = Counter("http_requests_total", "HTTP requests", ["path", "status"])
LATENCY = Histogram("http_request_seconds", "Request duration", ["path"])

app = FastAPI(title="Audit Log Service")


def connect():
    os.makedirs(os.path.dirname(DB_PATH) or ".", exist_ok=True)
    db = sqlite3.connect(DB_PATH)
    db.execute(
        "CREATE TABLE IF NOT EXISTS events ("
        "id INTEGER PRIMARY KEY, actor TEXT, action TEXT, "
        "created_at TEXT DEFAULT CURRENT_TIMESTAMP)"
    )
    return db


class Event(BaseModel):
    actor: str
    action: str


@app.middleware("http")
async def record_metrics(request: Request, call_next):
    start = time.perf_counter()
    status = 500
    try:
        response = await call_next(request)
        status = response.status_code
        return response
    finally:
        route = request.scope.get("route")
        path = route.path if route else "unmatched"
        REQUESTS.labels(path, str(status)).inc()
        LATENCY.labels(path).observe(time.perf_counter() - start)


@app.get("/health")
def health():
    try:
        with closing(connect()) as db:
            db.execute("SELECT 1 FROM events LIMIT 1")
    except (sqlite3.Error, OSError):
        raise HTTPException(503, "database unavailable")
    return {"status": "ok"}


@app.post("/events", status_code=201)
def create_event(event: Event):
    with closing(connect()) as db, db:
        cur = db.execute(
            "INSERT INTO events (actor, action) VALUES (?, ?)",
            (event.actor, event.action),
        )
    return {"id": cur.lastrowid}


@app.get("/events")
def list_events():
    with closing(connect()) as db:
        rows = db.execute(
            "SELECT id, actor, action, created_at FROM events ORDER BY id DESC LIMIT 100"
        ).fetchall()
    return [dict(zip(("id", "actor", "action", "created_at"), r)) for r in rows]


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
