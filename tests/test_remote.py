"""Contract tests use fake responses, not billed or publishing credentials."""
import base64
import hashlib
import io
import json
import tempfile
import time
import unittest
import urllib.request
import wave
import zipfile
from pathlib import Path
from unittest.mock import Mock, patch
from urllib.parse import urlsplit, parse_qs, urlencode
from threading import Thread

from backend import remote, publishing, oauth, ffmpeg_setup
from backend.app import create_app
from backend.storage import utcnow


def response(payload=None, headers=None):
    r=Mock()
    r.json.return_value=payload
    r.headers=headers or {}
    return r


class RemoteContracts(unittest.TestCase):
    def setUp(self):
        self.vault=Mock()
        self.vault.get.return_value="fake-test-token"
        self.draft={"script":"Test original script","caption":"Test caption","hashtags":"#test"}
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.video=self.root/"video.mp4"
        self.video.write_bytes(b"dummy-video")

    def test_all_draft_providers_and_validation(self):
        output=json.dumps(self.draft)
        payloads={
            "openai":{"choices":[{"message":{"content":output}}]},
            "gemini":{"candidates":[{"content":{"parts":[{"text":output}]}}]},
            "anthropic":{"content":[{"type":"text","text":output}]}
        }
        for provider, payload in payloads.items():
            with self.subTest(provider=provider), patch("backend.remote.call",return_value=response(payload)) as request:
                self.assertEqual(remote.generate(self.vault,provider,"test-model","Test prompt"),self.draft)
                self.assertNotIn("fake-test-token",json.dumps(request.call_args.kwargs["json"]))
                self.assertTrue(request.call_args.args[1].startswith("https://"))
        with patch("backend.remote.call",return_value=response({"choices":[{"message":{"content":"not JSON"}}]})):
            with self.assertRaises(remote.RemoteError):
                remote.generate(self.vault,"openai","test-model","Test")
        with self.assertRaises(ValueError):
            remote.generate(self.vault,"gemini","../../bad","Test")

    def test_remote_http_no_redirect_and_sanitized_error(self):
        session=Mock()
        session.__enter__=Mock(return_value=session)
        session.__exit__=Mock(return_value=False)
        session.request.return_value.status_code=401
        with patch("backend.remote.requests.Session",return_value=session):
            with self.assertRaisesRegex(remote.RemoteError,"401"):
                remote.call("POST","https://api.openai.com/v1/chat/completions")
            self.assertFalse(session.request.call_args.kwargs["allow_redirects"])
            self.assertFalse(session.trust_env)
        for url in ("http://www.googleapis.com/upload","https://www.googleapis.com.evil.local/x","https://user@www.googleapis.com/x"):
            with self.assertRaises(remote.RemoteError):
                remote.upload_url(url,"www.googleapis.com")

    def test_tts_and_asr(self):
        buf=io.BytesIO()
        with wave.open(buf,"wb") as f:
            f.setnchannels(1)
            f.setsampwidth(2)
            f.setframerate(24000)
            f.writeframes(b"\0\0"*100)
        wav=buf.getvalue()
        with patch("backend.remote.call",return_value=response({"steps":[{"type":"model_output","content":[{"type":"audio","data":base64.b64encode(wav).decode()}]}]})):
            self.assertEqual(remote.speech(self.vault,"Test narration","gemini-3.8-flash-tts","Kore"),wav)
        path=self.root/"test.wav"
        path.write_bytes(wav)
        with patch("backend.remote.call",return_value=response({"text":"A test transcript"})):
            self.assertEqual(remote.transcribe(self.vault,path,"gpt-transcribe"),"A test transcript")

    def test_youtube_private_upload_and_account(self):
        with patch("backend.publishing.call",side_effect=[
            response({"items":[{"id":"UCtest","snippet":{"title":"Test channel"}}]}),
            response(headers={"Location":"https://www.googleapis.com/upload/test"}),
            response({"id":"YouTube-test"}),
            response({"items":[{"status":{"uploadStatus":"processed"}}]})
        ]) as call:
            self.assertEqual(publishing.account("youtube","fake-token")["id"],"UCtest")
            remember=Mock()
            self.assertEqual(publishing.upload("youtube","fake-token",self.video,{"idea":"Example",**self.draft},remember,True)[0],"uploaded")
            remember.assert_called_once_with("YouTube-test")
            self.assertEqual(call.call_args_list[1].kwargs["json"]["status"],{"privacyStatus":"private","selfDeclaredMadeForKids":True})
            self.assertEqual(publishing.status("youtube","fake-token","YouTube-test")[0],"uploaded")

    def test_facebook_page_reel(self):
        with patch("backend.publishing.call",side_effect=[
            response({"id":"123","name":"Test Page","category":"Creator"}),
            response({"video_id":"321","upload_url":"https://rupload.facebook.com/video-upload/v27.0/321"}),
            response({"success":True}),response({"success":True}),
            response({"status":{"video_status":"ready","publishing_phase":{"status":"complete"}}})
        ]) as call:
            self.assertEqual(publishing.account("facebook","test-token")["id"],"123")
            remember=Mock()
            self.assertEqual(publishing.upload("facebook","test-token",self.video,{"idea":"Example",**self.draft},remember)[0],"processing")
            remember.assert_called_once_with("321")
            self.assertEqual(call.call_args_list[3].kwargs["data"]["video_state"],"PUBLISHED")
            self.assertEqual(publishing.status("facebook","test-token","321")[0],"posted")

    def test_tiktok_inbox(self):
        def tik(data):return response({"data":data,"error":{"code":"ok"}})
        with patch("backend.publishing.call",side_effect=[
            tik({"user":{"open_id":"open-test","display_name":"Test creator"}}),
            tik({"publish_id":"v_inbox_file~test","upload_url":"https://open-upload.tiktokapis.com/video/?upload_token=fake"}),
            response(),
            tik({"status":"SEND_TO_USER_INBOX"}),
            tik({"status":"PUBLISH_COMPLETE"})
        ]) as call:
            self.assertEqual(publishing.account("tiktok","fake-token")["id"],"open-test")
            remember=Mock()
            self.assertEqual(publishing.upload("tiktok","fake-token",self.video,{"idea":"Example",**self.draft},remember)[0],"processing")
            self.assertNotIn("Authorization",call.call_args_list[2].kwargs["headers"])
            self.assertEqual(publishing.status("tiktok","fake-token","v_inbox_file~test")[0],"uploaded")
            self.assertEqual(publishing.status("tiktok","fake-token","v_inbox_file~test")[0],"posted")

    def test_oauth_local_state_pkce_and_refresh(self):
        client={"installed":{"client_id":"fake.apps.googleusercontent.com","client_secret":"test-secret"}}
        captured={}
        def browser(url):
            q=parse_qs(urlsplit(url).query)
            captured.update(q)
            def callback():
                with urllib.request.urlopen(q["redirect_uri"][0]+"?"+urlencode({"state":q["state"][0],"code":"fake-code"}),timeout=5) as result:
                    self.assertEqual(result.status,200)
            Thread(target=callback,daemon=True).start()
            return True
        result={"access_token":"fake-access","refresh_token":"fake-refresh","expires_in":3600}
        with patch("backend.oauth.webbrowser.open",side_effect=browser), patch("backend.oauth.call",return_value=response(result)) as request:
            oauth.connect(self.vault,client)
            verifier=request.call_args.kwargs["data"]["code_verifier"]
            challenge=base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
            self.assertEqual(captured["code_challenge"][0],challenge)
            self.assertEqual(captured["code_challenge_method"][0],"S256")
            self.assertEqual(request.call_args.kwargs["data"]["code"],"fake-code")
        saved=json.loads(self.vault.set.call_args.args[1])
        saved["expires"]=time.time()-1
        self.vault.get.return_value=json.dumps(saved)
        with patch("backend.oauth.call",return_value=response({"access_token":"new-fake","expires_in":3600})):
            self.assertEqual(oauth.get_token(self.vault),"new-fake")
            self.assertEqual(json.loads(self.vault.set.call_args.args[1])["refresh_token"],"fake-refresh")

    def test_ffmpeg_pinned_download_integrity(self):
        from unittest import mock
        archive=io.BytesIO()
        with zipfile.ZipFile(archive,"w") as z:z.writestr(ffmpeg_setup.MEMBER,b"fake executable fixture")
        raw=archive.getvalue()
        with mock.patch("backend.ffmpeg_setup.os.name","nt"), mock.patch("backend.ffmpeg_setup.urllib.request.urlopen",side_effect=lambda *a,**k:io.BytesIO(raw)):
            # Do not spoof pathlib's OS flavor on non-Windows.
            if __import__("sys").platform!="win32":
                return
            with mock.patch("backend.ffmpeg_setup.SHA256","0"*64):
                with self.assertRaisesRegex(ValueError,"checksum"):
                    ffmpeg_setup.install(self.root)
            self.assertFalse((self.root/"tools"/"ffmpeg.exe").exists())
            with mock.patch("backend.ffmpeg_setup.SHA256",hashlib.sha256(raw).hexdigest()):
                self.assertEqual(ffmpeg_setup.install(self.root).read_bytes(),b"fake executable fixture")


class RemoteRoutes(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.app=create_app(self.root)
        self.client=self.app.test_client()
        self.url="http://127.0.0.1:8765"
        self.token=self.client.get("/api/bootstrap",base_url=self.url).json["token"]
        self.store=self.app.extensions["studio"]["store"]
        self.payload={"idea":"An original test idea","skills":["hoat-hinh-ke-chuyen"]}

    def post(self,path,payload):
        return self.client.post("/api"+path,base_url=self.url,json=payload,headers={"X-App-Token":self.token})

    def test_ai_consent_and_error_no_fake_draft(self):
        p={**self.payload,"provider":"openai","model":"test"}
        with patch("backend.app.remote.generate") as gen:
            self.assertEqual(self.post("/jobs",p).status_code,422)
            gen.assert_not_called()
            gen.side_effect=remote.RemoteError("Provider HTTP 429")
            self.assertEqual(self.post("/jobs",{**p,"consent":True}).status_code,502)
            self.assertEqual(self.store.jobs(),[])
            gen.side_effect=None
            gen.return_value={"script":"Original test","caption":"Test","hashtags":"#test"}
            self.assertEqual(self.post("/jobs",{**p,"consent":True}).status_code,201)

    def test_upload_claim_account_dedupe_and_recovery(self):
        job=self.post("/jobs",self.payload).json
        dest=self.root/"renders"/job["id"]
        dest.mkdir()
        (dest/"video.mp4").write_bytes(b"fake")
        (dest/"quick-post.zip").write_bytes(b"fake")
        self.store.execute("UPDATE jobs SET status='rendered' WHERE id=?",(job["id"],))
        self.store.execute("INSERT INTO schedule(job_id,platform,mode,due,jitter,state) VALUES(?,?,?,?,?,'ready')",(job["id"],"youtube","api",utcnow(),0))
        row=self.store.schedule()[0]
        endpoint="/schedule/"+str(row["id"])+"/upload"
        p={"consent":True,"account_id":"UCtest","made_for_kids":False}
        with patch("backend.app.oauth.get_token",return_value="fake"),patch("backend.app.publishing.account",return_value={"id":"UCtest","name":"fake"}) as account, patch("backend.app.publishing.upload") as upload:
            self.assertEqual(self.post(endpoint,{**p,"consent":False}).status_code,422)
            self.assertEqual(self.post(endpoint,{**p,"account_id":"different"}).status_code,409)
            upload.assert_not_called()
            def uncertain(platform,token,path,job,remember,_):
                remember("fake-id")
                raise remote.RemoteError("timeout")
            upload.side_effect=uncertain
            self.assertEqual(self.post(endpoint,p).status_code,200)
            self.assertEqual(self.store.schedule()[0]["state"],"unknown")
            self.assertEqual(self.store.schedule()[0]["provider_id"],"fake-id")
            self.assertEqual(self.post(endpoint,p).status_code,409)
            upload.assert_called_once()
            with patch("backend.app.publishing.status",return_value=("uploaded","Verified")):
                self.assertEqual(self.post("/schedule/"+str(row["id"])+"/status",{"consent":True}).status_code,200)
                self.assertEqual(self.store.schedule()[0]["state"],"uploaded")
        self.store.execute("UPDATE schedule SET state='uploading'")
        self.app.extensions["studio"]["scheduler"].recover_startup()
        self.assertEqual(self.store.schedule()[0]["state"],"unknown")

    def test_audio_and_download_require_consent(self):
        for endpoint in ("/voice","/transcribe","/ffmpeg","/oauth/youtube","/account/youtube"):
            self.assertEqual(self.post(endpoint,{}).status_code,422)

