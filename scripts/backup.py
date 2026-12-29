"""Back up the database, then prove the backup can be restored."""
import datetime as dt
import os
import sqlite3
import sys
from contextlib import closing

DB_PATH = os.getenv("DB_PATH", "data/audit.db")
BACKUP_DIR = os.getenv("BACKUP_DIR", "backups")


def count(db):
    return db.execute("SELECT COUNT(*) FROM events").fetchone()[0]


def main():
    if not os.path.exists(DB_PATH):
        sys.exit(f"FAIL: no database at {DB_PATH}")
    os.makedirs(BACKUP_DIR, exist_ok=True)
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    target = os.path.join(BACKUP_DIR, f"audit-{stamp}.db")
    with closing(sqlite3.connect(DB_PATH)) as src, closing(sqlite3.connect(target)) as dst:
        src.backup(dst)
    # Restore into memory and check integrity, as a restore test.
    with closing(sqlite3.connect(target)) as copy, closing(sqlite3.connect(":memory:")) as restored:
        copy.backup(restored)
        ok = restored.execute("PRAGMA integrity_check").fetchone()[0]
        rows = count(restored)
    if ok != "ok":
        sys.exit(f"FAIL: integrity check returned {ok}")
    print(f"PASS {stamp} file={target} integrity=ok rows={rows}")


if __name__ == "__main__":
    main()
