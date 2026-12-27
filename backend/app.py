"""Creator Auto Studio — loopback-only Flask application."""
import argparse
import hmac
import json
import os
import re
import secrets
import shutil
import threading
import uuid
import webbrowser
from datetime import datetime
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory, send_file
from werkzeug.exceptions import HTTPException

from .config import HOST, PORT, ROOT, DATA, PLATFORMS, SECRET_NAMES
from .storage import Store, utcnow
from .logger import Logger
from .vault import Vault, VaultError
from .skills_engine import Skills
from .providers import draft
from .scheduler import Scheduler
from .video_pipeline import available_assets, options, render, render_complete, RenderError

JOB_ID = re.compile(r"[a-f0-9]{32}\Z")


def create_app(data_dir=None, templates=None):
    store = Store(Path(data_dir) if data_dir else DATA)
    logger = Logger(store)
    vault = Vault(store.root / "vault")
    skills = Skills(store.root / "skills", templates or ROOT / "skills")
    scheduler = Scheduler(store, logger)
    app = Flask(__name__, static_folder=str(ROOT / "frontend"), static_url_path="/static")
    app.config.update(MAX_CONTENT_LENGTH=256 * 1024)
    app.extensions["studio"] = {"store": store, "scheduler": scheduler, "logger": logger, "vault": vault}
    csrf = secrets.token_urlsafe(32)
    render_lock = threading.Lock()
    allowed_hosts = {f"{HOST}:{PORT}", f"localhost:{PORT}"}
    allowed_origins = {"http://" + host for host in allowed_hosts}

    def failure(message, code=400):
        return jsonify(error=message), code

    def body():
        value = request.get_json()
        if not isinstance(value, dict):
            raise ValueError("Expected a JSON object")
        return value

    def job_required(job_id):
        if not JOB_ID.fullmatch(job_id):
            raise ValueError("Invalid job ID")
        job = store.job(job_id)
        if job is None:
            raise ValueError("Job not found")
        return job

    def editable(job):
        if job["status"] == "rendering" or store.one("SELECT 1 FROM schedule WHERE job_id=?", (job["id"],)):
            raise ValueError("Scheduled or rendering jobs are locked; create a new job if needed")

    def string(value, maximum, allow_empty=False):
        if not isinstance(value, str) or len(value) > maximum or (not allow_empty and not value.strip()):
            raise ValueError(f"Expected text up to {maximum} characters")
        return value.strip()

    def server_time():
        return datetime.now().astimezone().isoformat(timespec="seconds")

    @app.before_request
    def local_security():
        if request.host.lower() not in allowed_hosts:
            return failure("Invalid Host", 403)
        if request.headers.get("Sec-Fetch-Site") in ("cross-site", "same-site"):
            return failure("Cross-site request blocked", 403)
        origin = request.headers.get("Origin")
        if origin and origin not in allowed_origins:
            return failure("Invalid Origin", 403)
        if request.method not in ("GET", "HEAD", "OPTIONS"):
            if not hmac.compare_digest(request.headers.get("X-App-Token", "").encode("utf-8"), csrf.encode("ascii")):
                return failure("Invalid local request token", 403)
            if not request.is_json:
                return failure("JSON required", 415)

    @app.after_request
    def headers(response):
        response.headers.update({
            "Content-Security-Policy": "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; media-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'",
            "X-Frame-Options": "DENY", "X-Content-Type-Options": "nosniff",
            "Referrer-Policy": "no-referrer", "Cache-Control": "no-store",
            "Cross-Origin-Resource-Policy": "same-origin",
        })
        return response

    @app.errorhandler(ValueError)
    def invalid(err):
        return failure(str(err), 422)

    @app.errorhandler(VaultError)
    def vault_failure(_):
        logger.event("vault_error", "DPAPI unavailable or credential unreadable", "ERROR")
        return failure("Windows DPAPI unavailable; no plaintext fallback.", 503)

    @app.errorhandler(HTTPException)
    def http_failure(err):
        return failure(err.name, err.code)

    @app.errorhandler(Exception)
    def unexpected(_):
        try:
            logger.event("server_error", "See troubleshooting guide", "ERROR")
        except Exception:
            pass
        return failure("Local server error. Check Logs.", 500)

    @app.get("/")
    def index():
        return send_from_directory(ROOT / "frontend", "index.html")

    @app.get("/i18n/<language>.json")
    def i18n(language):
        if language not in ("vi", "en"):
            return failure("Language not supported", 404)
        return send_from_directory(ROOT / "i18n", language + ".json")

    @app.get("/api/bootstrap")
    def bootstrap():
        return jsonify(token=csrf, language=store.settings()["language"], server_time=server_time())

    @app.get("/api/overview")
    def overview():
        return jsonify(server_time=server_time(), ffmpeg=bool(shutil.which("ffmpeg")),
                       dpapi=os.name == "nt", jobs=store.jobs(), schedule=store.schedule())

    @app.get("/api/skills")
    def list_skills():
        return jsonify(skills.list())

    @app.post("/api/skills")
    def create_skill():
        value = skills.save(body(), create=True)
        logger.event("skill_created", value["id"])
        return jsonify(value), 201

    @app.put("/api/skills/<skill_id>")
    def update_skill(skill_id):
        value = skills.save({**body(), "id": skill_id})
        logger.event("skill_updated", skill_id)
        return jsonify(value)

    @app.post("/api/preview")
    def preview():
        p = body()
        return jsonify(skills.preview(p.get("idea"), p.get("skills")))

    @app.get("/api/jobs")
    def jobs():
        return jsonify(store.jobs())

    @app.post("/api/jobs")
    def create_job():
        p = body()
        idea = p.get("idea")
        result = skills.preview(idea, p.get("skills"))
        sample = draft(idea, result["skills"])
        job_id = uuid.uuid4().hex
        store.execute("INSERT INTO jobs VALUES(?,?,?,?,?,?,?,?,?)",
                      (job_id, idea.strip(), json.dumps(result["skills"], ensure_ascii=False),
                       result["prompt"], sample["script"], sample["caption"], sample["hashtags"],
                       "draft", utcnow()))
        logger.event("ai_draft_mock", job_id)
        return jsonify(store.job(job_id)), 201

    @app.get("/api/jobs/<job_id>")
    def get_job(job_id):
        return jsonify(job_required(job_id))

    @app.put("/api/jobs/<job_id>")
    def update_job(job_id):
        p = body()
        values = (string(p.get("script"), 12000), string(p.get("caption"), 2200, True),
                  string(p.get("hashtags"), 1000, True))
        with render_lock:
            job = job_required(job_id)
            editable(job)
            if values == (job["script"], job["caption"], job["hashtags"]):
                return jsonify(job)
            store.execute("UPDATE jobs SET script=?,caption=?,hashtags=?,status='draft' WHERE id=?",
                          (*values, job_id))
        logger.event("job_updated", job_id)
        return jsonify(store.job(job_id))

    @app.get("/api/assets")
    def assets():
        return jsonify(folder=str(store.root / "assets"), files=available_assets(store.root / "assets"))

    @app.post("/api/jobs/<job_id>/render")
    def start_render(job_id):
        opts = options(store.root / "assets", body())
        if not shutil.which("ffmpeg"):
            return failure("FFmpeg not found in PATH", 503)
        with render_lock:
            job = job_required(job_id)
            editable(job)
            if store.one("SELECT 1 FROM jobs WHERE status='rendering'"):
                return failure("Another render is running", 409)
            store.execute("UPDATE jobs SET status='rendering' WHERE id=?", (job_id,))

        def work():
            try:
                render(store.root, job, opts)
                store.execute("UPDATE jobs SET status='rendered' WHERE id=?", (job_id,))
                logger.event("render_complete", job_id)
            except (RenderError, OSError) as err:
                store.execute("UPDATE jobs SET status='error' WHERE id=?", (job_id,))
                reason = str(err) if isinstance(err, RenderError) else "filesystem_error"
                logger.event("render_failed", f"{job_id}: {reason}", "ERROR")
            except Exception:
                store.execute("UPDATE jobs SET status='error' WHERE id=?", (job_id,))
                logger.event("render_failed", f"{job_id}: internal_error", "ERROR")

        logger.event("render_started", job_id)
        threading.Thread(target=work, daemon=True, name="render").start()
        return jsonify(status="rendering"), 202

    @app.get("/api/jobs/<job_id>/video")
    def get_video(job_id):
        job = job_required(job_id)
        folder = store.root / "renders" / job_id
        if job["status"] != "rendered" or not (folder / "video.mp4").is_file():
            return failure("Render not available", 404)
        return send_file(folder / "video.mp4", mimetype="video/mp4", conditional=True)

    @app.get("/api/jobs/<job_id>/pack")
    def get_pack(job_id):
        with render_lock:
            job = job_required(job_id)
            if job["status"] != "rendered":
                return failure("Render first", 409)
            path = store.root / "renders" / job_id / "quick-post.zip"
            if not path.is_file():
                return failure("Render files missing", 404)
        return send_file(path, as_attachment=True, download_name="quick-post-" + job_id[:8] + ".zip")

    @app.get("/api/schedule")
    def schedule_rows():
        return jsonify(store.schedule())

    @app.post("/api/schedule")
    def create_schedule():
        p = body()
        job_id = p.get("job_id", "")
        if not isinstance(job_id, str):
            raise ValueError("Invalid job ID")
        with render_lock:
            job_required(job_id)
            if not render_complete(store.root, job_id):
                raise ValueError("Render file missing")
            scheduler.batch(job_id, p.get("time"), p.get("platforms"), p.get("jitter_max"))
        return jsonify(store.schedule()), 201

    @app.post("/api/schedule/<int:item_id>")
    def schedule_action(item_id):
        p = body()
        scheduler.transition(item_id, p.get("action"), p.get("time"))
        return jsonify(store.schedule())

    @app.get("/api/settings")
    def settings_get():
        return jsonify(settings=store.settings(), vault=vault.status(), platforms=PLATFORMS,
                       data_folder=str(store.root), secrets=list(SECRET_NAMES))

    def validate_settings(p, current, preset=False):
        allowed = {"language", "default_time", "jitter_max"}
        if not preset:
            allowed |= {"open_upload", "channels"}
        if set(p) - allowed:
            raise ValueError("Unknown settings fields")
        out = dict(current)
        if "language" in p:
            if p["language"] not in ("vi", "en"):
                raise ValueError("Unsupported language")
            out["language"] = p["language"]
        if "default_time" in p:
            time = p["default_time"]
            if not isinstance(time, str) or not re.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d", time):
                raise ValueError("Invalid default time")
            out["default_time"] = time
        if "jitter_max" in p:
            value = p["jitter_max"]
            if type(value) is not int or not 0 <= value <= 15:
                raise ValueError("Jitter must be 0–15")
            out["jitter_max"] = value
        if not preset:
            if "open_upload" in p:
                if type(p["open_upload"]) is not bool:
                    raise ValueError("Invalid browser preference")
                out["open_upload"] = p["open_upload"]
            if "channels" in p:
                channels = p["channels"]
                if not isinstance(channels, dict) or set(channels) != set(PLATFORMS):
                    raise ValueError("Invalid channel list")
                for name in PLATFORMS:
                    item = channels[name]
                    if not isinstance(item, dict) or item.get("mode") not in ("quick", "api"):
                        raise ValueError("Invalid channel mode")
                    out["channels"][name] = {"label": string(item.get("label"), 100, True), "mode": item["mode"]}
        return out

    @app.put("/api/settings")
    def settings_put():
        value = validate_settings(body(), store.settings())
        store.save_settings(value)
        logger.event("preferences_updated")
        return jsonify(value)

    @app.get("/api/preset")
    def preset_get():
        current = store.settings()
        return jsonify({key: current[key] for key in ("language", "default_time", "jitter_max")})

    @app.put("/api/preset")
    def preset_put():
        p = body()
        if set(p) - {"language", "default_time", "jitter_max"}:
            raise ValueError("Preset can only contain language, default_time, jitter_max")
        current = validate_settings(p, store.settings(), preset=True)
        store.save_settings(current)
        logger.event("preset_imported")
        return jsonify(current)

    @app.put("/api/vault/<name>")
    def save_secret(name):
        vault.set(name, string(body().get("value"), 8192))
        logger.event("credential_saved", name)
        return jsonify(vault.status())

    @app.delete("/api/vault/<name>")
    def delete_secret(name):
        vault.delete(name)
        logger.event("credential_deleted", name)
        return jsonify(vault.status())

    @app.get("/api/logs")
    def logs():
        return jsonify(logger.recent())

    return app


def main():
    parser = argparse.ArgumentParser(description="Creator Auto Studio local server")
    parser.add_argument("--no-browser", action="store_true", help="Do not open a browser at startup")
    args = parser.parse_args()
    from waitress import create_server
    app = create_app()
    scheduler = app.extensions["studio"]["scheduler"]
    try:
        server = create_server(app, host=HOST, port=PORT, threads=4,
                               max_request_body_size=256 * 1024, max_request_header_size=16 * 1024)
    except OSError:
        print(f"Port {PORT} is occupied or unavailable. Close the existing Creator Auto Studio instance.")
        raise SystemExit(1)
    scheduler.start()
    url = f"http://{HOST}:{PORT}"
    print("Creator Auto Studio:", url, "\nPress Ctrl+C to stop.")
    if not args.no_browser:
        opener = threading.Timer(1, lambda: webbrowser.open(url))
        opener.daemon = True
        opener.start()
    try:
        server.run()
    except KeyboardInterrupt:
        pass
    finally:
        scheduler.stop()
        server.close()


if __name__ == "__main__":
    main()
