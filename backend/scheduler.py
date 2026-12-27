"""Persistent schedules. No automated posting or account manipulation."""
import random
import threading
import webbrowser
from datetime import datetime
from .config import PLATFORMS
from .providers import publishing_adapter
from .storage import utcnow
from .video_pipeline import render_complete

GRACE_SECONDS = 120


def parse_local(value):
    if not isinstance(value, str) or len(value) != 16:
        raise ValueError("Use YYYY-MM-DDTHH:MM")
    dt = datetime.strptime(value, "%Y-%m-%dT%H:%M")
    return dt.astimezone().timestamp()


class Scheduler:
    def __init__(self, store, logger):
        self.store, self.logger = store, logger
        self.stop_event = threading.Event()
        self.thread = None

    def batch(self, job_id, local_time, platforms, jitter_max):
        base = parse_local(local_time)
        if base <= utcnow():
            raise ValueError("Choose a future date and time (server local time)")
        if not isinstance(platforms, list) or not 1 <= len(platforms) <= 3 or not all(isinstance(p, str) and p in PLATFORMS for p in platforms) or len(set(platforms)) != len(platforms):
            raise ValueError("Choose distinct supported platforms")
        if type(jitter_max) is not int or not 0 <= jitter_max <= 15:
            raise ValueError("Jitter must be 0–15 minutes")
        offsets = random.sample(range(jitter_max + 1), len(platforms)) if jitter_max + 1 >= len(platforms) else [random.randint(0, jitter_max) for _ in platforms]
        settings = self.store.settings()
        with self.store.transaction() as db:
            db.execute("BEGIN IMMEDIATE")
            job = db.execute("SELECT status FROM jobs WHERE id=?", (job_id,)).fetchone()
            if not job or job["status"] != "rendered":
                raise ValueError("Render the video first")
            if db.execute("SELECT 1 FROM schedule WHERE job_id=?", (job_id,)).fetchone():
                raise ValueError("This job already has a batch; create a new job or manage existing rows")
            for platform, jitter in zip(platforms, offsets):
                mode = settings["channels"][platform]["mode"]
                db.execute("INSERT INTO schedule(job_id,platform,mode,due,jitter,state) VALUES(?,?,?,?,?,'pending')",
                           (job_id, platform, mode, base + jitter * 60, jitter))
        self.logger.event("batch_scheduled", job_id)

    def recover_startup(self, now=None):
        now = utcnow() if now is None else now
        count = self.store.execute("UPDATE schedule SET state='missed',note='Máy chủ không chạy khi đến giờ.' WHERE state='pending' AND due<=?", (now,))
        if count:
            self.logger.event("schedule_missed", str(count), "WARN")
        self.store.execute("UPDATE jobs SET status='error' WHERE status='rendering'")

    def tick(self, now=None, allow_browser=True):
        now = utcnow() if now is None else now
        opened = []
        fallbacks = []
        missed = 0
        with self.store.transaction() as db:
            db.execute("BEGIN IMMEDIATE")
            rows = db.execute("SELECT * FROM schedule WHERE state='pending' AND due<=?", (now,)).fetchall()
            for row in rows:
                if not render_complete(self.store.root, row["job_id"]):
                    state, note = "missed", "Gói video không còn; kiểm tra thư mục dữ liệu."
                    missed += 1
                elif now - row["due"] > GRACE_SECONDS:
                    missed += 1
                    state, note = "missed", "Quá giờ khi ứng dụng tạm dừng; cần lên lịch lại."
                else:
                    state, note = "ready", "Gói đăng nhanh đã sẵn sàng; người dùng tự xác nhận đăng."
                    if row["mode"] == "api":
                        note = publishing_adapter(row["platform"], row["job_id"])["note"]
                        fallbacks.append(row["platform"])
                    opened.append(row["platform"])
                db.execute("UPDATE schedule SET state=?,note=? WHERE id=?", (state, note, row["id"]))
        for platform in fallbacks:
            self.logger.event("api_stub_fallback", platform, "WARN")
        if missed:
            self.logger.event("schedule_missed", str(missed), "WARN")
        if opened:
            self.logger.event("schedule_ready", str(len(opened)))
        if allow_browser and self.store.settings()["open_upload"]:
            for platform in set(opened):
                try:
                    if not webbrowser.open_new_tab(PLATFORMS[platform]):
                        self.logger.event("browser_open_failed", platform, "WARN")
                except Exception:
                    self.logger.event("browser_open_failed", platform, "WARN")

    def transition(self, item_id, action, local_time=None):
        with self.store.transaction() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT * FROM schedule WHERE id=?", (item_id,)).fetchone()
            if not row:
                raise ValueError("Schedule not found")
            state = row["state"]
            if action == "requeue" and state == "missed":
                if not render_complete(self.store.root, row["job_id"]):
                    raise ValueError("Restore the missing render files before requeueing")
                due = parse_local(local_time)
                if due <= utcnow():
                    raise ValueError("New time must be in the future")
                db.execute("UPDATE schedule SET state='pending',due=?,jitter=0,note='' WHERE id=?", (due, item_id))
            elif action == "confirm" and state == "ready":
                db.execute("UPDATE schedule SET state='posted',note='Người dùng xác nhận đã đăng (không xác minh API).' WHERE id=?", (item_id,))
            elif action == "cancel" and state in ("pending", "missed", "ready"):
                db.execute("UPDATE schedule SET state='cancelled',note='' WHERE id=?", (item_id,))
            else:
                raise ValueError("Action not allowed in this state")
        self.logger.event("schedule_" + action, str(item_id))

    def start(self):
        self.recover_startup()
        def loop():
            while not self.stop_event.wait(5):
                try:
                    self.tick()
                except Exception:
                    self.logger.event("scheduler_error", "Check database and restart.", "ERROR")
        self.thread = threading.Thread(target=loop, name="scheduler", daemon=True)
        self.thread.start()

    def stop(self):
        self.stop_event.set()
        if self.thread:
            self.thread.join(timeout=3)
