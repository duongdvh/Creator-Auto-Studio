"""Official HTTPS adapters: never log credentials, raw responses or upload URLs."""
import json
import re
import base64
import requests
from urllib.parse import urlsplit


class RemoteError(Exception):
    pass


def credential(vault, provider):
    value = vault.get(provider)
    if not value:
        raise ValueError("Store an authorized credential for " + provider + " in Settings first.")
    if not value.isascii() or any(ord(c) < 33 for c in value):
        raise ValueError("Invalid credential format.")
    return value


def bearer(token):
    return {"Authorization": "Bearer " + token}


def call(method, url, *, expected=(200,), **kwargs):
    """No redirects or retries; ambiguous writes require manual reconciliation."""
    try:
        with requests.Session() as session:
            session.trust_env = False
            response = session.request(method, url, timeout=(10, 120), allow_redirects=False, **kwargs)
        if response.status_code not in expected:
            raise RemoteError("Provider HTTP " + str(response.status_code) + "; check credentials, quota and permissions.")
        return response
    except requests.RequestException:
        raise RemoteError("Provider connection failed or timed out; check result before retrying.") from None


def data(response):
    try:
        result = response.json()
        if not isinstance(result, dict):
            raise TypeError()
        return result
    except (ValueError, TypeError):
        raise RemoteError("Provider returned an invalid response.") from None


def upload_url(value, host):
    try:
        parsed = urlsplit(value)
        if parsed.scheme != "https" or parsed.hostname != host or parsed.port not in (None, 443) or parsed.username or parsed.password or parsed.fragment:
            raise ValueError()
        return value
    except (TypeError, ValueError, AttributeError):
        raise RemoteError("Invalid provider upload URL.") from None


def model_name(value):
    if not isinstance(value, str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]{0,99}", value):
        raise ValueError("Enter a supported model ID, without URL or slash.")
    return value


def generate(vault, provider, model, prompt):
    """JSON output is strictly validated before the draft is persisted."""
    if provider not in ("openai", "gemini", "anthropic"):
        raise ValueError("Unknown AI provider.")
    model = model_name(model)
    key = credential(vault, provider)
    instruction = "Return only JSON with string keys script, caption, hashtags. Script must be nonempty. Do not include Markdown fences."
    try:
        if provider == "openai":
            # https://developers.openai.com/api/docs/guides/structured-outputs
            p = {"model":model, "messages":[{"role":"system","content":instruction},{"role":"user","content":prompt}],
                 "response_format":{"type":"json_object"}, "max_completion_tokens":3000}
            result = data(call("POST", "https://api.openai.com/v1/chat/completions", headers=bearer(key), json=p))
            text = result["choices"][0]["message"]["content"]
        elif provider == "gemini":
            # https://ai.google.dev/api/generate-content
            p = {"contents":[{"parts":[{"text":instruction + "\n" + prompt}]}],
                 "generationConfig":{"responseMimeType":"application/json","maxOutputTokens":3000}}
            result = data(call("POST", "https://generativelanguage.googleapis.com/v1beta/models/" + model + ":generateContent",
                               headers={"x-goog-api-key":key}, json=p))
            text = "".join(x["text"] for x in result["candidates"][0]["content"]["parts"] if "text" in x and not x.get("thought"))
        else:
            # https://platform.claude.com/docs/en/api/messages
            p = {"model":model, "system":instruction, "max_tokens":3000, "messages":[{"role":"user","content":prompt}]}
            result = data(call("POST", "https://api.anthropic.com/v1/messages",
                               headers={"x-api-key":key,"anthropic-version":"2026-10-21"}, json=p))
            text = "".join(x["text"] for x in result["content"] if x["type"] == "text")
        result = json.loads(text)
        for name, limit in (("script",12000),("caption",2200),("hashtags",1000)):
            value = result[name]
            if not isinstance(value,str) or len(value)>limit or (name=="script" and not value.strip()):
                raise ValueError()
        return {k:result[k].strip() for k in ("script","caption","hashtags")}
    except (TypeError, ValueError, KeyError, IndexError):
        raise RemoteError("AI response was incomplete or not valid draft JSON; no draft saved.") from None


def speech(vault, text, model, voice):
    # Current Gemini TTS REST Interactions workflow: https://ai.google.dev/gemini-api/docs/speech-generation
    if not 1 <= len(text.strip()) <= 4000:
        raise ValueError("Narration must be 1–4000 characters.")
    if voice not in ("Kore", "Aoede", "Puck", "Charon", "Zephyr"):
        raise ValueError("Select a supported preset voice.")
    model = model_name(model)
    result = data(call("POST", "https://generativelanguage.googleapis.com/v1beta/interactions",
        headers={"x-goog-api-key":credential(vault,"gemini")},
        json={"model":model,"input":[{"type":"user_input","content":[{"type":"text","text":text}]}],
              "response_format":{"type":"audio"},"generation_config":{"speech_config":[{"voice":voice}]}}))
    try:
        audio = [x for s in result["steps"] if s["type"]=="model_output"
                 for x in s["content"] if x["type"]=="audio"][-1]
        raw = base64.b64decode(audio["data"],validate=True)
        if not 44 < len(raw) <= 25*1024*1024 or raw[:4]!=b"RIFF" or raw[8:12]!=b"WAVE":
            raise ValueError()
        return raw
    except (KeyError, TypeError, ValueError, IndexError):
        raise RemoteError("TTS did not return a valid WAV file.") from None


def transcribe(vault, path, model):
    # https://developers.openai.com/api/docs/guides/speech-to-text
    if path.stat().st_size > 25_000_000 or path.suffix.lower() not in (".wav",".mp3",".m4a",".flac",".ogg"):
        raise ValueError("Select a supported recording no larger than 25 MB.")
    model = model_name(model)
    with path.open("rb") as source:
        result = data(call("POST", "https://api.openai.com/v1/audio/transcriptions",
            headers=bearer(credential(vault,"openai")), data={"model":model}, files={"file":(path.name,source)}))
    text=result.get("text")
    if not isinstance(text,str) or not 1<=len(text.strip())<=12000:
        raise RemoteError("Transcription returned invalid or oversized text.")
    return text.strip()

