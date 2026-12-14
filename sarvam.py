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

# West Bengal Bengali configuration — shuddho Kolkata (standard Kolkata) voice.
#
# Sarvam has no separate West Bengal dialect switch — bn-IN is the Indian
# Bengali model, and Sarvam publishes NO dialect/region label for any
# speaker. What changes the sound is the voice, chosen by speaker character:
#
# - Default is now FEMALE, per the user: "roopa_bn_conversational"
#   (Bulbul v4 Flash) — Sarvam's Bengali female conversational persona.
#   "Conversational" is the natural everyday-speech style, the closest to
#   how educated Kolkata people speak daily. v4 is also the current model
#   (v3 is end of life on Voice Agents).
# - The male v4 persona "arnab_bn_conversation" is Sarvam's default bn-IN
#   persona, but the user hears a Murshidabadi tone in it. Roopa is the
#   same v4 conversational family, so if the tone issue is in the v4
#   conversational style itself rather than the speaker, she may sound
#   similar — the v3 voices (roopa "Gentle & Soothing", suhani "pleasant",
#   soham "Natural Narrator") stay one tap away in the picker for
#   comparison. "rehan" is Sarvam's recommended Bengali male but a
#   youthful/energetic influencer voice.
#
# Note: Bulbul v3 reached end of life on Sarvam Voice Agents (30 Nov 2026),
# but the v3 REST text-to-speech endpoint still works — verified live
# 2026-12-14. If v3 REST ever stops, the v3 voices will fail and only the
# v4 personas will remain.
#
# Defaults are overridable with env vars; the web page also lets the user
# pick any voice below, so he can hear each one and choose.
DEFAULT_MODEL = os.environ.get("TTS_MODEL", "bulbul:v4-flash")
DEFAULT_SPEAKER = os.environ.get("TTS_SPEAKER", "roopa_bn_conversational")

# model -> [(speaker id, label shown on the page), ...]
VOICES = {
    "bulbul:v4-flash": [
        ("roopa_bn_conversational", "Roopa — Bengali kothabarta, shuddho Kolkata (female)"),
        ("arnab_bn_conversation", "Arnab — Bengali kothabarta (male)"),
    ],
    "bulbul:v3": [
        ("soham", "Soham — Natural Narrator, shuddho Kolkata (male, v3)"),
        ("rehan", "Rehan — Sarvam-er Bengali male (v3)"),
        ("roopa", "Roopa — gentle (female, v3)"),
        ("suhani", "Suhani — pleasant (female, v3)"),
        ("shubh", "Shubh — default (male, v3)"),
    ],
}


class SarvamError(RuntimeError):
    pass


def resolve_voice(speaker=None, model=None):
    """Return (model, speaker), validating the speaker for that model."""
    model = model or DEFAULT_MODEL
    speaker = speaker or DEFAULT_SPEAKER
    if model not in VOICES:
        raise ValueError(f"unknown TTS model: {model!r} (use: {', '.join(VOICES)})")
    valid = [s for s, _ in VOICES[model]]
    if speaker not in valid:
        raise ValueError(
            f"speaker {speaker!r} is not valid for {model} "
            f"(use one of: {', '.join(valid)})"
        )
    return model, speaker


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


def synthesize(text, api_key, speaker=None, model=None):
    """Bulbul text-to-speech. Returns WAV bytes."""
    if not text or not text.strip():
        raise ValueError("text is empty")
    model, speaker = resolve_voice(speaker, model)
    data = _post_json("/text-to-speech", {
        "text": text,
        "target_language_code": LANGUAGE,
        "model": model,
        "speaker": speaker,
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
