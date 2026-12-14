"""Bengali voice demo: Sarvam Saaras STT + Bulbul TTS, bn-IN.

Run:
    export SARVAM_API_KEY=your-key-here
    python app.py
Then open http://127.0.0.1:5000

The key is read ONLY from the SARVAM_API_KEY environment variable.
It is never written to any file, log or repo by this app.
"""
import base64
import os

from flask import Flask, jsonify, render_template, request, Response

from sarvam import (
    DEFAULT_MODEL,
    DEFAULT_SPEAKER,
    VOICES,
    SarvamError,
    synthesize,
    transcribe,
)

app = Flask(__name__)
MAX_AUDIO_BYTES = 10 * 1024 * 1024


def _api_key():
    key = os.environ.get("SARVAM_API_KEY", "").strip()
    if not key:
        raise SarvamError("SARVAM_API_KEY is not set. Export it before starting the server.")
    return key


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


@app.route("/api/voices")
def api_voices():
    """Voices the page can offer, with the West Bengal default first."""
    return jsonify({
        "language": "bn-IN",
        "default_model": DEFAULT_MODEL,
        "default_speaker": DEFAULT_SPEAKER,
        "voices": [
            {"model": model, "speaker": speaker, "label": label}
            for model, speakers in VOICES.items()
            for speaker, label in speakers
        ],
    })


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/tts", methods=["POST"])
def api_tts():
    body = request.get_json(silent=True) or {}
    text = body.get("text", "")
    try:
        audio = synthesize(
            text, _api_key(),
            speaker=body.get("speaker") or None,
            model=body.get("model") or None,
        )
    except (ValueError, SarvamError) as exc:
        return jsonify({"error": str(exc)}), 400
    return Response(audio, mimetype="audio/wav")


@app.route("/api/stt", methods=["POST"])
def api_stt():
    if "audio" not in request.files:
        return jsonify({"error": "no audio file uploaded (field name: audio)"}), 400
    f = request.files["audio"]
    data = f.read(MAX_AUDIO_BYTES + 1)
    if len(data) > MAX_AUDIO_BYTES:
        return jsonify({"error": "audio file is too big (max 10 MB)"}), 400
    try:
        transcript = transcribe(data, f.filename or "audio.wav", _api_key())
    except (ValueError, SarvamError) as exc:
        return jsonify({"error": str(exc)}), 400
    return jsonify({"transcript": transcript})


@app.route("/api/echo", methods=["POST"])
def api_echo():
    """STT first, then speak the same text back with Bulbul."""
    if "audio" not in request.files:
        return jsonify({"error": "no audio file uploaded (field name: audio)"}), 400
    f = request.files["audio"]
    data = f.read(MAX_AUDIO_BYTES + 1)
    if len(data) > MAX_AUDIO_BYTES:
        return jsonify({"error": "audio file is too big (max 10 MB)"}), 400
    try:
        key = _api_key()
        transcript = transcribe(data, f.filename or "audio.wav", key)
        audio = synthesize(
            transcript, key,
            speaker=request.form.get("speaker") or None,
            model=request.form.get("model") or None,
        )
    except (ValueError, SarvamError) as exc:
        return jsonify({"error": str(exc)}), 400
    return jsonify({
        "transcript": transcript,
        "audio_base64": base64.b64encode(audio).decode("ascii"),
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")), debug=False)
