"""Sarvam AI calls for the Bengali voice demo.

Uses direct REST calls only, no Sarvam SDK.
Key comes from the caller, never from a file.
"""
import base64
import json
import mimetypes
import os
import urllib.error
import urllib.request
import uuid

API_BASE = os.environ.get("SARVAM_API_BASE", "https://api.sarvam.ai")
LANGUAGE = "bn-IN"
# West Bengal Bengali: Sarvam has no separate West Bengal dialect setting —
# bn-IN is the Indian Bengali model. For Bengali, Sarvam's own docs recommend
# speaker "rehan" (male) / "roopa", "suhani" (female). Configurable via env.
SPEAKER = os.environ.get("TTS_SPEAKER", "rehan")


class SarvamError(RuntimeError):
    pass


def _post_json(path, payload, api_key):
    req = urllib.request.Request(
        API_BASE + path,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "api-subscription-key": api_key,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:500]
        raise SarvamError(f"Sarvam {path} failed ({exc.code}): {detail}") from exc


def synthesize(text, api_key):
    """Bulbul v3 text-to-speech. Returns WAV bytes."""
    if not text or not text.strip():
        raise ValueError("text is empty")
    data = _post_json("/text-to-speech", {
        "text": text,
        "target_language_code": LANGUAGE,
        "model": "bulbul:v3",
        "speaker": SPEAKER,
    }, api_key)
    audios = data.get("audios") or []
    if not audios:
        raise SarvamError(f"no audio in TTS response: {str(data)[:300]}")
    return base64.b64decode(audios[0])


def _multipart_body(file_bytes, filename):
    boundary = uuid.uuid4().hex
    ctype = mimetypes.guess_type(filename)[0] or "application/octet-stream"
    parts = []
    for name, value in (("model", "saaras:v4"), ("language_code", LANGUAGE)):
        parts.append(
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="{name}"\r\n\r\n'
            f"{value}\r\n"
        )
    parts.append(
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'
        f"Content-Type: {ctype}\r\n\r\n"
    )
    head = "".join(parts).encode("utf-8")
    tail = f"\r\n--{boundary}--\r\n".encode("utf-8")
    return head + file_bytes + tail, f"multipart/form-data; boundary={boundary}"


def transcribe(file_bytes, filename, api_key):
    """Saaras v4 speech-to-text. Returns the Bengali transcript string."""
    if not file_bytes:
        raise ValueError("audio file is empty")
    body, content_type = _multipart_body(file_bytes, filename)
    req = urllib.request.Request(
        API_BASE + "/speech-to-text",
        data=body,
        headers={
            "Content-Type": content_type,
            "api-subscription-key": api_key,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:500]
        raise SarvamError(f"Sarvam /speech-to-text failed ({exc.code}): {detail}") from exc
    transcript = (data.get("transcript") or "").strip()
    if not transcript:
        raise SarvamError(f"no transcript in STT response: {str(data)[:300]}")
    return transcript
