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
from . import remote, oauth, publishing, ffmpeg_setup
from .video_pipeline import asset, AUDIO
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
    remote_lock = threading.Lock()
    install_lock = threading.Lock()
    install_state = {"state": "idle"}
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

    @app.errorhandler(remote.RemoteError)
    def provider_failure(err):
        logger.event("provider_error", "See provider permissions and quota", "WARN")
        return failure(str(err), 502)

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
        return jsonify(server_time=server_time(), ffmpeg=bool(ffmpeg_setup.ffmpeg_path(store.root)),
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
        provider = p.get("provider", "mock")
        if provider == "mock":
            sample = draft(idea, result["skills"])
        else:
            if p.get("consent") is not True:
                raise ValueError("Explicit consent required before any paid AI request.")
            if not remote_lock.acquire(blocking=False):
                return failure("Another external request is running", 409)
            try:
                sample = remote.generate(vault, provider, p.get("model"), result["prompt"])
            finally:
                remote_lock.release()
        job_id = uuid.uuid4().hex
        store.execute("INSERT INTO jobs VALUES(?,?,?,?,?,?,?,?,?)",
                      (job_id, idea.strip(), json.dumps(result["skills"], ensure_ascii=False),
                       result["prompt"], sample["script"], sample["caption"], sample["hashtags"],
                       "draft", utcnow()))
        logger.event("ai_draft_" + provider, job_id)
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

    @app.post("/api/voice")
    def create_voice():
        p = body()
        if p.get("consent") is not True:
            raise ValueError("Explicit consent required to synthesize narration.")
        script = string(p.get("text"), 4000)
        if not remote_lock.acquire(blocking=False):
            return failure("Another external request is running", 409)
        try:
            wav = remote.speech(vault, script, p.get("model"), p.get("voice"))
            name = "ai-voice-" + uuid.uuid4().hex[:12] + ".wav"
            (store.root / "assets" / name).write_bytes(wav)
            logger.event("ai_voice_created", name)
            return jsonify(file=name), 201
        finally:
            remote_lock.release()

    @app.post("/api/transcribe")
    def transcribe_audio():
        p = body()
        if p.get("consent") is not True:
            raise ValueError("Explicit consent required to upload a recording.")
        path = asset(store.root / "assets", p.get("file"), AUDIO)
        if not path:
            raise ValueError("Select a local recording first.")
        if not remote_lock.acquire(blocking=False):
            return failure("Another external request is running", 409)
        try:
            transcript = remote.transcribe(vault, path, p.get("model"))
            logger.event("audio_transcribed")
            return jsonify(text=transcript)
        finally:
            remote_lock.release()

    @app.get("/api/ffmpeg")
    def ffmpeg_status():
        return jsonify(**install_state, available=bool(ffmpeg_setup.ffmpeg_path(store.root)), source=ffmpeg_setup.ffmpeg_source(store.root))

    @app.post("/api/ffmpeg")
    def setup_ffmpeg():
        if body().get("consent") is not True:
            raise ValueError("Explicit consent required to download FFmpeg.")
        if os.name != "nt":
            raise ValueError("Automatic setup is Windows-only.")
        if ffmpeg_setup.ffmpeg_path(store.root):
            return jsonify(state="done", available=True, source=ffmpeg_setup.ffmpeg_source(store.root))
        if ffmpeg_setup.bundled_mode():
            return failure("Bundled FFmpeg missing. Re-download the official EXE.", 503)
        if not install_lock.acquire(blocking=False):
            return jsonify(state="installing"), 202
        install_state.update(state="installing")
        def work():
            try:
                ffmpeg_setup.install(store.root)
                install_state.update(state="done")
                logger.event("ffmpeg_installed")
            except Exception:
                install_state.update(state="error")
                logger.event("ffmpeg_setup_failed", "Download/checksum/extraction failed", "ERROR")
            finally:
                install_lock.release()
        threading.Thread(target=work, daemon=True, name="ffmpeg-setup").start()
        return jsonify(state="installing"), 202

    @app.get("/api/assets")
    def assets():
        return jsonify(folder=str(store.root / "assets"), files=available_assets(store.root / "assets"))

    @app.post("/api/jobs/<job_id>/render")
    def start_render(job_id):
        opts = options(store.root / "assets", body())
        if not ffmpeg_setup.ffmpeg_path(store.root):
            return failure("FFmpeg unavailable; re-download the EXE or install FFmpeg in source mode.", 503)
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

    def platform_token(platform):
        if platform == "youtube":
            return oauth.get_token(vault)
        return remote.credential(vault, platform)

    @app.post("/api/oauth/youtube")
    def authorize_youtube():
        p = body()
        if p.get("consent") is not True:
            raise ValueError("Explicit consent required for Google OAuth.")
        if not remote_lock.acquire(blocking=False):
            return failure("Another external request is running", 409)
        try:
            oauth.connect(vault, p.get("client"))
            logger.event("youtube_oauth_connected")
            return jsonify(vault.status())
        finally:
            remote_lock.release()

    @app.post("/api/account/<platform>")
    def account(platform):
        if platform not in PLATFORMS or body().get("consent") is not True:
            raise ValueError("Choose a platform and confirm account verification.")
        if not remote_lock.acquire(blocking=False):
            return failure("Another external request is running",409)
        try:
            return jsonify(publishing.account(platform, platform_token(platform)))
        finally:
            remote_lock.release()

    @app.post("/api/schedule/<int:item_id>/upload")
    def publish_upload(item_id):
        p = body()
        if p.get("consent") is not True:
            raise ValueError("Explicit confirmation required to upload.")
        item = store.one("SELECT * FROM schedule WHERE id=?", (item_id,))
        if not item or item["state"] != "ready" or item["mode"] != "api":
            return failure("Only a ready API schedule can upload", 409)
        platform = item["platform"]
        if platform == "youtube" and type(p.get("made_for_kids")) is not bool:
            raise ValueError("Select the YouTube audience explicitly.")
        if not render_complete(store.root, item["job_id"]):
            raise ValueError("Render artifacts missing.")
        path = store.root / "renders" / item["job_id"] / "video.mp4"
        if not 1 <= path.stat().st_size <= publishing.MAX_UPLOAD:
            raise ValueError("Use Quick Kit for videos over 64 MB.")
        if not remote_lock.acquire(blocking=False):
            return failure("Another external request is running", 409)
        try:
            credential = platform_token(platform)
            destination = publishing.account(platform, credential)
            if destination["id"] != p.get("account_id"):
                return failure("Account changed; verify the destination again.", 409)
            claimed = store.execute("UPDATE schedule SET state='uploading',account_id=?,note='Upload started; do not retry.' WHERE id=? AND state='ready' AND mode='api'",
                                    (destination["id"], item_id))
            if not claimed:
                return failure("Upload already started or schedule changed", 409)
            def remember(ref):
                store.execute("UPDATE schedule SET provider_id=? WHERE id=?", (ref,item_id))
            try:
                state,note = publishing.upload(platform, credential, path, job_required(item["job_id"]), remember, p.get("made_for_kids",False))
            except Exception:
                state,note="unknown","Upload outcome uncertain. Reconcile in the official platform; never blindly retry."
            store.execute("UPDATE schedule SET state=?,note=? WHERE id=?", (state,note,item_id))
            logger.event("api_upload_"+state, str(item_id))
            return jsonify(store.schedule())
        finally:
            remote_lock.release()

    @app.post("/api/schedule/<int:item_id>/status")
    def publish_status(item_id):
        if body().get("consent") is not True:
            raise ValueError("Confirm provider status check.")
        item = store.one("SELECT * FROM schedule WHERE id=?", (item_id,))
        if not item or item["state"] not in ("processing","uploaded","unknown") or not item["provider_id"]:
            raise ValueError("No provider ID to check; reconcile in the platform dashboard.")
        if not remote_lock.acquire(blocking=False):
            return failure("Another external request is running",409)
        try:
            credential = platform_token(item["platform"])
            if publishing.account(item["platform"],credential)["id"] != item["account_id"]:
                raise ValueError("Use the same authorized account as the upload.")
            state,note=publishing.status(item["platform"],credential,item["provider_id"])
            store.execute("UPDATE schedule SET state=?,note=? WHERE id=?", (state,note,item_id))
            return jsonify(store.schedule())
        finally:
            remote_lock.release()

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
