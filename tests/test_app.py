import subprocess
import sys

from fastapi.testclient import TestClient

from app import main


def test_health_events_and_metrics(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "DB_PATH", str(tmp_path / "a.db"))
    client = TestClient(main.app)
    assert client.get("/health").status_code == 200
    assert client.post("/events", json={"actor": "sam", "action": "login"}).status_code == 201
    assert client.get("/events").json()[0]["actor"] == "sam"
    assert "http_requests_total" in client.get("/metrics").text


def test_backup_is_restorable(tmp_path, monkeypatch):
    db = tmp_path / "a.db"
    monkeypatch.setattr(main, "DB_PATH", str(db))
    TestClient(main.app).post("/events", json={"actor": "sam", "action": "login"})
    out = subprocess.run(
        [sys.executable, "scripts/backup.py"],
        env={"DB_PATH": str(db), "BACKUP_DIR": str(tmp_path / "b")},
        capture_output=True, text=True, check=True,
    )
    assert "integrity=ok rows=1" in out.stdout
