"""Tests for sarvam.py. No live key needed: HTTP calls are mocked."""
import base64
import io
import json
import urllib.error
from unittest.mock import patch

import pytest

import sarvam


class FakeResponse:
    def __init__(self, payload):
        self._payload = json.dumps(payload).encode("utf-8")

    def read(self):
        return self._payload

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


def test_synthesize_returns_wav_bytes():
    wav = b"RIFFfake-wav-bytes"
    payload = {"request_id": "x", "audios": [base64.b64encode(wav).decode()]}
    with patch("sarvam.urllib.request.urlopen", return_value=FakeResponse(payload)) as m:
        out = sarvam.synthesize("নমস্কার", "dummy-key")
    assert out == wav
    req = m.call_args[0][0]
    assert req.full_url == "https://api.sarvam.ai/text-to-speech"
    assert req.get_header("Api-subscription-key") == "dummy-key"
    body = json.loads(req.data.decode("utf-8"))
    assert body["target_language_code"] == "bn-IN"
    assert body["model"] == "bulbul:v4-flash"
    assert body["speaker"] == "roopa_bn_conversational"  # female conversational, shuddho Kolkata default


def test_synthesize_explicit_v3_speaker():
    wav = b"RIFFfake-wav-bytes"
    payload = {"request_id": "x", "audios": [base64.b64encode(wav).decode()]}
    with patch("sarvam.urllib.request.urlopen", return_value=FakeResponse(payload)) as m:
        out = sarvam.synthesize("নমস্কার", "dummy-key", speaker="rehan", model="bulbul:v3")
    assert out == wav
    body = json.loads(m.call_args[0][0].data.decode("utf-8"))
    assert body["model"] == "bulbul:v3"
    assert body["speaker"] == "rehan"


def test_synthesize_wrong_model_speaker_raises():
    # v4 persona IDs are rejected on v3, and vice versa.
    with pytest.raises(ValueError):
        sarvam.synthesize("নমস্কার", "dummy-key", speaker="arnab_bn_conversation", model="bulbul:v3")
    with pytest.raises(ValueError):
        sarvam.synthesize("নমস্কার", "dummy-key", speaker="rehan", model="bulbul:v4-flash")
    with pytest.raises(ValueError):
        sarvam.synthesize("নমস্কার", "dummy-key", speaker="nope", model="bulbul:v3")


def test_voices_cover_both_models():
    assert "soham" in [s for s, _ in sarvam.VOICES["bulbul:v3"]]
    assert "arnab_bn_conversation" in [s for s, _ in sarvam.VOICES["bulbul:v4-flash"]]
    assert "roopa_bn_conversational" in [s for s, _ in sarvam.VOICES["bulbul:v4-flash"]]
    assert "rehan" in [s for s, _ in sarvam.VOICES["bulbul:v3"]]


def test_synthesize_empty_text_raises():
    with pytest.raises(ValueError):
        sarvam.synthesize("   ", "dummy-key")


def test_transcribe_returns_bengali_transcript():
    payload = {"transcript": "আমি ভালো আছি", "language_code": "bn-IN"}
    with patch("sarvam.urllib.request.urlopen", return_value=FakeResponse(payload)) as m:
        out = sarvam.transcribe(b"fake-audio", "test.wav", "dummy-key")
    assert out == "আমি ভালো আছি"
    req = m.call_args[0][0]
    assert req.full_url == "https://api.sarvam.ai/speech-to-text"
    assert "multipart/form-data" in req.get_header("Content-type")
    assert b"saaras:v4" in req.data
    assert b"bn-IN" in req.data


def test_transcribe_empty_audio_raises():
    with pytest.raises(ValueError):
        sarvam.transcribe(b"", "test.wav", "dummy-key")


def test_api_error_becomes_sarvam_error():
    err = urllib.error.HTTPError(
        "https://api.sarvam.ai/text-to-speech", 401, "Unauthorized", {}, io.BytesIO(b"bad key")
    )
    with patch("sarvam.urllib.request.urlopen", side_effect=err):
        with pytest.raises(sarvam.SarvamError, match="401"):
            sarvam.synthesize("নমস্কার", "bad-key")
