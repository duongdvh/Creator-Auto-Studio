"""SQLite persistence with a new connection per operation."""
import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone

from .config import DEFAULTS


def utcnow():
    return datetime.now(timezone.utc).timestamp()


class Store:
    def __init__(self, root):
        self.root = root
        self.root.mkdir(parents=True, exist_ok=True)
        for name in ("assets", "renders", "skills", "vault"):
            (root / name).mkdir(exist_ok=True)
        self.db_path = root / "studio.sqlite3"
        with self.transaction() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS jobs(
                    id TEXT PRIMARY KEY, idea TEXT NOT NULL, skill_snapshot TEXT NOT NULL,
                    prompt TEXT NOT NULL, script TEXT NOT NULL, caption TEXT NOT NULL,
                    hashtags TEXT NOT NULL, status TEXT NOT NULL, created REAL NOT NULL);
                CREATE TABLE IF NOT EXISTS schedule(
                    id INTEGER PRIMARY KEY, job_id TEXT NOT NULL REFERENCES jobs(id),
                    platform TEXT NOT NULL, mode TEXT NOT NULL, due REAL NOT NULL,
                    jitter INTEGER NOT NULL, state TEXT NOT NULL, note TEXT NOT NULL DEFAULT '',
                    UNIQUE(job_id, platform));
                CREATE INDEX IF NOT EXISTS idx_schedule_due ON schedule(state, due);
                CREATE INDEX IF NOT EXISTS idx_jobs_created ON jobs(created DESC);
                CREATE TABLE IF NOT EXISTS settings(id INTEGER PRIMARY KEY CHECK(id=1), value TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS logs(id INTEGER PRIMARY KEY, at REAL NOT NULL,
                    level TEXT NOT NULL, event TEXT NOT NULL, detail TEXT NOT NULL);
            """)
            # Migrate V1.1 in place; old schedule history remains intact.
            columns = {row["name"] for row in db.execute("PRAGMA table_info(schedule)")}
            for name in ("provider_id", "account_id"):
                if name not in columns:
                    db.execute("ALTER TABLE schedule ADD COLUMN " + name + " TEXT NOT NULL DEFAULT ''")
            db.execute("INSERT OR IGNORE INTO settings VALUES(1,?)", (json.dumps(DEFAULTS),))

    @contextmanager
    def transaction(self):
        db = sqlite3.connect(self.db_path, timeout=15)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        try:
            with db:
                yield db
        finally:
            db.close()

    def rows(self, sql, args=()):
        with self.transaction() as db:
            return [dict(r) for r in db.execute(sql, args)]

    def one(self, sql, args=()):
        result = self.rows(sql, args)
        return result[0] if result else None

    def execute(self, sql, args=()):
        with self.transaction() as db:
            return db.execute(sql, args).rowcount

    def settings(self):
        return json.loads(self.one("SELECT value FROM settings WHERE id=1")["value"])

    def save_settings(self, settings):
        self.execute("UPDATE settings SET value=? WHERE id=1", (json.dumps(settings, ensure_ascii=False),))

    def job(self, job_id):
        row = self.one("""SELECT jobs.*, EXISTS(SELECT 1 FROM schedule WHERE job_id=jobs.id) AS is_scheduled
                        FROM jobs WHERE id=?""", (job_id,))
        if row:
            row["skill_snapshot"] = json.loads(row["skill_snapshot"])
        return row

    def jobs(self):
        return self.rows("""SELECT id,idea,status,created,
                         EXISTS(SELECT 1 FROM schedule WHERE job_id=jobs.id) AS is_scheduled
                         FROM jobs ORDER BY is_scheduled ASC, created DESC LIMIT 200""")

    def schedule(self):
        return self.rows("""SELECT schedule.*, jobs.idea FROM schedule JOIN jobs
                          ON jobs.id=schedule.job_id
                          ORDER BY CASE state WHEN 'ready' THEN 0 WHEN 'uploading' THEN 0 WHEN 'unknown' THEN 0 WHEN 'processing' THEN 1 WHEN 'pending' THEN 1 WHEN 'missed' THEN 2 ELSE 3 END,
                                   CASE WHEN state IN ('pending','ready','missed') THEN due ELSE -due END LIMIT 300""")
