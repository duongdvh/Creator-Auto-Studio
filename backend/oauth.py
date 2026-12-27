"""Google desktop OAuth with PKCE/state and a short-lived loopback listener.
Client ID/secret come from the user's own Desktop OAuth client JSON.
https://developers.google.com/identity/protocols/oauth2/native-app
"""
import base64
import hashlib
import hmac
import json
import re
import secrets
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlencode, urlsplit, parse_qs
from threading import Lock
from .remote import call, data, RemoteError

TOKEN_URL="https://oauth2.googleapis.com/token"
SCOPES="https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly"
REFRESH_LOCK=Lock()


def client_fields(doc):
    client=doc.get("installed") if isinstance(doc,dict) else None
    if not isinstance(client,dict):
        raise ValueError("Choose the Google Cloud Desktop OAuth client JSON, not a web client.")
    cid=client.get("client_id")
    secret=client.get("client_secret","")
    if not isinstance(cid,str) or not re.fullmatch(r"[a-zA-Z0-9_-]+\.apps\.googleusercontent\.com",cid) or not isinstance(secret,str) or len(secret)>300:
        raise ValueError("Invalid desktop OAuth client.")
    return cid,secret


def connect(vault, doc):
    cid, client_secret=client_fields(doc)
    verifier=secrets.token_urlsafe(64)
    state=secrets.token_urlsafe(32)
    challenge=base64.urlsafe_b64encode(hashlib.sha256(verifier.encode("ascii")).digest()).rstrip(b"=").decode("ascii")
    outcome={}
    class Handler(BaseHTTPRequestHandler):
        def setup(self):
            self.request.settimeout(5)
            super().setup()
        def log_message(self,*_):
            pass
        def do_GET(self):
            parsed=urlsplit(self.path)
            q=parse_qs(parsed.query)
            match=(self.headers.get("Host")==f"127.0.0.1:{server.server_port}" and parsed.path=="/" and
                   hmac.compare_digest(q.get("state",[""])[0].encode("utf-8"),state.encode("ascii")))
            if match:
                outcome["code"]=q.get("code",[""])[0]
            self.send_response(200 if match else 400)
            self.send_header("Content-Type","text/plain; charset=utf-8")
            self.send_header("Cache-Control","no-store")
            self.end_headers()
            self.wfile.write(b"Return to Creator Auto Studio. You can close this tab." if match else b"Invalid OAuth callback.")
    with HTTPServer(("127.0.0.1",0),Handler) as server:
        server.timeout=1
        redirect=f"http://127.0.0.1:{server.server_port}/"
        url="https://accounts.google.com/o/oauth2/v2/auth?"+urlencode({
            "client_id":cid,"redirect_uri":redirect,"response_type":"code","scope":SCOPES,
            "code_challenge":challenge,"code_challenge_method":"S256","state":state,
            "access_type":"offline","prompt":"consent select_account"})
        if not webbrowser.open(url):
            raise RemoteError("Could not open Google authorization in your browser.")
        deadline=time.monotonic()+180
        while "code" not in outcome and time.monotonic()<deadline:
            server.handle_request()
    if not outcome.get("code"):
        raise RemoteError("Google authorization expired or was denied.")
    result=data(call("POST",TOKEN_URL,data={"client_id":cid,"client_secret":client_secret,
            "code":outcome["code"],"code_verifier":verifier,"redirect_uri":redirect,"grant_type":"authorization_code"}))
    save(vault,result,{"client_id":cid,"client_secret":client_secret})


def save(vault,result,previous):
    token=result.get("access_token")
    expiry=result.get("expires_in")
    refresh=result.get("refresh_token") or previous.get("refresh_token")
    if not isinstance(token,str) or not token or type(expiry) is not int or expiry<=0 or not isinstance(refresh,str) or not refresh:
        raise RemoteError("Google did not return renewable credentials; authorize again.")
    saved={**previous,"access_token":token,"refresh_token":refresh,"expires":time.time()+expiry}
    vault.set("youtube",json.dumps(saved))
    return token


def get_token(vault):
    with REFRESH_LOCK:
        value=vault.get("youtube")
        if not value:
            raise ValueError("Connect YouTube OAuth or save an approved access token first.")
        if not value.startswith("{"):
            return value
        try:
            saved=json.loads(value)
            if time.time()+60<saved["expires"]:
                return saved["access_token"]
            result=data(call("POST",TOKEN_URL,data={"client_id":saved["client_id"],"client_secret":saved["client_secret"],
                "refresh_token":saved["refresh_token"],"grant_type":"refresh_token"}))
            return save(vault,result,saved)
        except (ValueError,KeyError,TypeError):
            raise RemoteError("Invalid saved YouTube OAuth credentials; reconnect.") from None

