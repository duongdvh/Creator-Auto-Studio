"""Run with .venv\Scripts\python.exe -m unittest discover -s tests -v.
All data is confined to a temporary directory. No real network or keys."""
import json
import struct
import subprocess
import wave
import zlib
import os
import shutil
import sys
import tempfile
import unittest
import zipfile
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import patch

from backend.app import create_app
from backend.config import HOST, PORT
from backend.storage import utcnow
from backend.video_pipeline import options, render, asset, subtitles, VISUAL
from backend.vault import Vault, VaultError

BASE = f"http://{HOST}:{PORT}"
EXAMPLE = {"idea": "Chú mèo thử học một kỹ năng", "skills": ["hoat-hinh-ke-chuyen"]}


class StudioTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.app = create_app(self.root)
        self.app.testing = True
        self.client = self.app.test_client()
        self.studio = self.app.extensions["studio"]
        self.store = self.studio["store"]
        self.scheduler = self.studio["scheduler"]
        self.token = self.get("/bootstrap").json["token"]

    def tearDown(self):
        self.tmp.cleanup()

    def get(self, path):
        return self.client.get("/api" + path, base_url=BASE)

    def write(self, path, payload, method="POST"):
        return self.client.open("/api" + path, method=method, json=payload, base_url=BASE,
                                headers={"X-App-Token": self.token, "Origin": BASE})

    def new_job(self):
        response = self.write("/jobs", EXAMPLE)
        self.assertEqual(response.status_code, 201, response.json)
        return response.json

    def fake_rendered(self):
        job = self.new_job()
        dest = self.root / "renders" / job["id"]
        dest.mkdir()
        (dest / "video.mp4").write_bytes(b"test fixture, not real video")
        (dest / "quick-post.zip").write_bytes(b"test fixture")
        self.store.execute("UPDATE jobs SET status='rendered' WHERE id=?", (job["id"],))
        return job["id"]

    def future(self):
        return (datetime.now() + timedelta(minutes=30)).strftime("%Y-%m-%dT%H:%M")

    def test_local_security_and_frontend(self):
        page = self.client.get("/", base_url=BASE)
        self.assertEqual(page.status_code, 200)
        page.close()
        r = self.get("/overview")
        self.assertIn("frame-ancestors 'none'", r.headers["Content-Security-Policy"])
        self.assertEqual(self.client.get("/api/bootstrap", base_url="http://evil.test").status_code, 403)
        self.assertEqual(self.client.get("/api/bootstrap", base_url=BASE, headers={"Origin":"https://evil.test"}).status_code, 403)
        self.assertEqual(self.client.post("/api/jobs", json=EXAMPLE, base_url=BASE).status_code, 403)
        self.assertEqual(self.client.post("/api/jobs", json=EXAMPLE, base_url=BASE,
            headers={"X-App-Token": self.token, "Sec-Fetch-Site":"cross-site"}).status_code, 403)
        self.assertEqual(self.client.post("/api/jobs", json=EXAMPLE, base_url=BASE,
            headers={"X-App-Token": "é", "Origin":BASE}).status_code, 403)
        vi = self.client.get("/i18n/vi.json", base_url=BASE)
        en = self.client.get("/i18n/en.json", base_url=BASE)
        self.assertEqual(set(vi.json), set(en.json))
        vi.close()
        en.close()

    def test_skill_crud_and_snapshot(self):
        self.assertEqual(len(self.get("/skills").json), 2)
        preview = self.write("/preview", EXAMPLE)
        self.assertGreater(preview.json["estimated_tokens"], 0)
        original = self.new_job()
        payload = {"id":"my-skill","title":"My skill","description":"test","enabled":True,"markdown":"# Test"}
        self.assertEqual(self.write("/skills", payload).status_code, 201)
        self.assertEqual(self.write("/skills", payload).status_code, 422)
        self.assertEqual(self.write("/skills", {**payload,"id":"../vault"}).status_code, 422)
        self.assertEqual(self.write("/skills/my-skill", {**payload,"enabled":False}, "PUT").status_code, 200)
        self.assertEqual(self.write("/preview", {"idea":"test","skills":["my-skill"]}).status_code, 422)
        self.assertEqual(self.write("/preview", {"idea":"test","skills":["my-skill","my-skill"]}).status_code, 422)
        self.assertIn("hoat-hinh-ke-chuyen", self.get("/jobs/"+original["id"]).json["prompt"])
        self.assertEqual(self.get("/jobs/"+original["id"]).json["skill_snapshot"][0]["title"], "Hoạt hình kể chuyện")

    def test_job_edit_and_render_missing(self):
        job = self.new_job()
        p = {"script":"Mở đầu\nKết thúc","caption":"test","hashtags":"#test"}
        r = self.write("/jobs/"+job["id"], p, "PUT")
        self.assertEqual(r.json["script"], p["script"])
        self.assertEqual(self.write("/jobs/"+job["id"], {**p,"script":""}, "PUT").status_code, 422)
        with patch("backend.app.shutil.which", return_value=None):
            self.assertEqual(self.write("/jobs/"+job["id"]+"/render", {"duration":5}).status_code, 503)

    def test_unchanged_edit_preserves_render_and_schedule_lock(self):
        job_id = self.fake_rendered()
        job = self.get("/jobs/"+job_id).json
        payload = {k: job[k] for k in ("script","caption","hashtags")}
        unchanged = self.write("/jobs/"+job_id, payload, "PUT")
        self.assertEqual(unchanged.json["status"], "rendered")
        self.assertFalse(unchanged.json["is_scheduled"])
        self.write("/schedule", {"job_id":job_id,"time":self.future(),"platforms":["youtube"],"jitter_max":0})
        self.assertTrue(self.get("/jobs/"+job_id).json["is_scheduled"])
        self.assertTrue(self.get("/jobs").json[0]["is_scheduled"])
        self.assertEqual(self.write("/jobs/"+job_id, {**payload,"caption":"changed"}, "PUT").status_code, 422)

    def test_missing_or_empty_render_not_schedulable(self):
        job_id = self.fake_rendered()
        pack = self.root / "renders" / job_id / "quick-post.zip"
        initial = {"job_id":job_id,"time":self.future(),"platforms":["youtube"],"jitter_max":0}
        pack.write_bytes(b"")
        self.assertEqual(self.write("/schedule", initial).status_code, 422)
        pack.write_bytes(b"test fixture")
        item = self.write("/schedule", initial).json[0]
        pack.unlink()
        self.scheduler.tick(item["due"]+1, allow_browser=False)
        self.assertEqual(self.get("/schedule").json[0]["state"], "missed")
        self.assertEqual(self.write("/schedule/"+str(item["id"]), {"action":"requeue","time":self.future()}).status_code, 422)
        pack.write_bytes(b"restored fixture")
        self.assertEqual(self.write("/schedule/"+str(item["id"]), {"action":"requeue","time":self.future()}).status_code, 200)

    def test_schedule_jitter_fallback_and_confirm(self):
        job_id = self.fake_rendered()
        settings = self.store.settings()
        settings["channels"]["youtube"]["mode"] = "api"
        self.store.save_settings(settings)
        p = {"job_id":job_id,"time":self.future(),"platforms":["youtube","tiktok","facebook"],"jitter_max":15}
        r = self.write("/schedule", p)
        self.assertEqual(r.status_code, 201, r.json)
        items = r.json
        self.assertEqual(len(items), 3)
        self.assertEqual(len({item["jitter"] for item in items}), 3)
        self.assertTrue(all(0 <= r["jitter"] <= 15 and r["state"]=="pending" for r in items))
        self.assertEqual(self.write("/schedule", p).status_code, 422)
        youtube = next(i for i in items if i["platform"] == "youtube")
        self.assertEqual(self.write("/schedule/"+str(youtube["id"]), {"action":"confirm"}).status_code, 422)
        for item in sorted(items,key=lambda i:i["due"]):
            self.scheduler.tick(item["due"]+1, allow_browser=False)
        ready = self.get("/schedule").json
        self.assertTrue(all(i["state"]=="ready" for i in ready))
        self.assertIn("API", next(i for i in ready if i["platform"]=="youtube")["note"])
        self.assertEqual(self.write("/schedule/"+str(youtube["id"]), {"action":"confirm"}).status_code, 200)
        self.assertEqual(self.write("/schedule/"+str(youtube["id"]), {"action":"confirm"}).status_code, 422)

    def test_bundled_ffmpeg_priority_and_missing_fail_closed(self):
        from backend import ffmpeg_setup
        private = self.root / "frozen"
        target = private / "ffmpeg" / "ffmpeg.exe"
        target.parent.mkdir(parents=True)
        external = self.root / "tools" / "ffmpeg.exe"
        external.parent.mkdir()
        external.write_bytes(b"external fixture")
        with patch.object(sys, "frozen", True, create=True), patch.object(sys, "_MEIPASS", str(private), create=True):
            with patch("backend.ffmpeg_setup.shutil.which", return_value=str(external)):
                self.assertIsNone(ffmpeg_setup.ffmpeg_path(self.root))
                self.assertEqual(self.get("/ffmpeg").json["source"], "bundled_missing")
                with self.assertRaises(ValueError):
                    ffmpeg_setup.install(self.root)
                target.write_bytes(b"bundled fixture")
                self.assertEqual(ffmpeg_setup.ffmpeg_path(self.root), str(target))
                status = self.get("/ffmpeg").json
                self.assertTrue(status["available"])
                self.assertEqual(status["source"], "bundled")

    def test_missed_persists_and_requeue(self):
        job_id = self.fake_rendered()
        p = {"job_id":job_id,"time":self.future(),"platforms":["youtube"],"jitter_max":0}
        item = self.write("/schedule", p).json[0]
        self.scheduler.recover_startup(item["due"]+1)
        self.assertEqual(self.get("/schedule").json[0]["state"], "missed")
        restored = create_app(self.root).extensions["studio"]["store"]
        self.assertEqual(restored.schedule()[0]["state"], "missed")
        response = self.write("/schedule/"+str(item["id"]), {"action":"requeue","time":self.future()})
        self.assertEqual(response.json[0]["state"], "pending")
        self.assertEqual(self.write("/schedule/"+str(item["id"]), {"action":"cancel"}).json[0]["state"], "cancelled")

    def test_preset_and_no_secret_exposure(self):
        preset = self.get("/preset").json
        self.assertEqual(set(preset), {"language","default_time","jitter_max"})
        self.assertEqual(self.write("/preset", {"secret":"test"}, "PUT").status_code, 422)
        self.assertEqual(self.write("/settings", {"secret":"test"}, "PUT").status_code, 422)
        self.assertEqual(self.write("/preset", {"jitter_max":16}, "PUT").status_code, 422)
        self.assertEqual(self.write("/preset", {"language":"en","jitter_max":1}, "PUT").status_code, 200)
        self.assertEqual(self.get("/preset").json["language"], "en")
        self.assertEqual(self.get("/vault/openai").status_code, 405)

    @unittest.skipUnless(os.name=="nt", "Windows DPAPI required")
    def test_dpapi_roundtrip_no_plaintext(self):
        fake = "dummy-test-credential-not-real"
        self.assertEqual(self.write("/vault/openai", {"value":fake}, "PUT").status_code, 200)
        vault = self.studio["vault"]
        self.assertEqual(vault.get("openai"), fake)
        self.assertNotIn(fake.encode(), (self.root/"vault"/"openai.dpapi").read_bytes())
        for path in ("/settings", "/preset", "/logs"):
            self.assertNotIn(fake, self.get(path).get_data(as_text=True))
        self.assertEqual(self.write("/vault/openai", {}, "DELETE").status_code, 200)
        self.assertIsNone(vault.get("openai"))

    @unittest.skipIf(os.name=="nt", "Only non-Windows")
    def test_non_windows_vault_fails_closed(self):
        with self.assertRaises(VaultError):
            self.studio["vault"].set("openai","dummy")
        self.assertFalse((self.root/"vault"/"openai.dpapi").exists())

    def test_asset_paths_and_subtitles(self):
        with self.assertRaises(ValueError):
            asset(self.root/"assets", "../studio.sqlite3", VISUAL)
        with self.assertRaises(ValueError):
            options(self.root/"assets", {"duration":121})
        with self.assertRaises(ValueError):
            options(self.root/"assets", {"font_name":"Arial:unsafe"})
        self.assertIn("00:00:02,000", subtitles("Chào bạn",5,2))

    @unittest.skipUnless(shutil.which("ffmpeg"), "FFmpeg not available on PATH")
    def test_real_ffmpeg_and_zip(self):
        job = self.new_job()
        result = render(self.root,job,options(self.root/"assets",{"duration":5}))
        self.assertGreater(result.stat().st_size,1000)
        with zipfile.ZipFile(result.parent/"quick-post.zip") as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(set(z.namelist()),{"video.mp4","captions.srt","caption.txt","hashtags.txt","script.txt","UPLOAD_LINKS.txt","README.txt"})


    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg and ffprobe required")
    def test_real_ffmpeg_asset_mix(self):
        # In-memory original test image and silent audio; no third-party assets.
        root = self.root / "assets"
        def chunk(kind, data):
            body = kind + data
            return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xffffffff)
        image = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">2I5B", 64,64,8,2,0,0,0))
        image += chunk(b"IDAT", zlib.compress((b"\0" + b"\x14\x80\x90"*64)*64)) + chunk(b"IEND", b"")
        (root / "test.png").write_bytes(image)
        with wave.open(str(root / "silence.wav"), "wb") as f:
            f.setnchannels(1)
            f.setsampwidth(2)
            f.setframerate(16000)
            f.writeframes(b"\x00\x00"*16000)
        job = self.new_job()
        opts = options(root, {"duration":5,"visual":"test.png","intro":"test.png","outro":"test.png",
                             "voice":"silence.wav","music":"silence.wav","border":True})
        result = render(self.root, job, opts)
        probe = subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(result)],
                                        text=True, timeout=30)
        data = json.loads(probe)
        video = next(s for s in data["streams"] if s["codec_type"]=="video")
        self.assertEqual((video["width"], video["height"]), (720,1280))
        self.assertTrue(any(s["codec_type"]=="audio" for s in data["streams"]))
        self.assertAlmostEqual(float(data["format"]["duration"]), 9, delta=0.25)


if __name__=="__main__":
    unittest.main()
