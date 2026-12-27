"""Bounded local event log. Never pass secrets, prompts, raw exceptions or provider responses."""
from .storage import utcnow


class Logger:
    def __init__(self, store):
        self.store = store

    def event(self, event, detail="", level="INFO"):
        with self.store.transaction() as db:
            db.execute("INSERT INTO logs(at,level,event,detail) VALUES(?,?,?,?)",
                       (utcnow(), level, event, detail[:160]))
            db.execute("DELETE FROM logs WHERE id NOT IN (SELECT id FROM logs ORDER BY id DESC LIMIT 1000)")

    def recent(self):
        return self.store.rows("SELECT * FROM logs ORDER BY id DESC LIMIT 200")

