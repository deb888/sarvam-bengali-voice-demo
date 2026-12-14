# বাংলা ভয়েস ডেমো — Sarvam AI

A small demo web app to see (and hear) how Sarvam AI behaves in Bengali.

- **Text → Speech:** type Bengali text, Bulbul v3 (speaker `rehan` — Sarvam's recommended male voice for Bengali) speaks it back.
- **Speech → Text:** upload or record a short Bengali voice clip, Saaras v4 writes the transcript.
- **Voice echo:** speak in Bengali, see the transcript, then hear the same text spoken back.
- **West Bengal test:** a table of West Bengal vs Bangladeshi words (জল/পানি, স্নান/গোসল, নুন/লবণ, বাড়ি/বাসা, লঙ্কা/মরিচ, ভাত খেয়েছি/খাইছি…) — hear each West Bengal word, then record yourself saying it and hear it repeated back in Bengali.

Language is always `bn-IN` (Indian Bengali — West Bengal style). Sarvam has no separate West Bengal dialect switch; `bn-IN` is the Indian Bengali model, and the voice is set to `rehan` (change with the `TTS_SPEAKER` env var).

## How to run

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

export SARVAM_API_KEY=your-sarvam-api-key-here
.venv/bin/python app.py
```

Then open http://127.0.0.1:5000 in your browser.

Get a key at https://dashboard.sarvam.ai → Key Management → Create API Key.
New accounts get ₹100 free credit.

## Where the key goes

Only in the `SARVAM_API_KEY` environment variable. Never paste it into
any file, chat message or code. `.env.example` shows only the variable name.

## Files

- `app.py` — the Flask web server (routes `/`, `/api/tts`, `/api/stt`, `/api/echo`)
- `sarvam.py` — direct REST calls to `https://api.sarvam.ai` (no SDK)
- `templates/index.html` — the Bengali web page (type, upload, record, play)
- `test_sarvam.py` — tests with mocked HTTP calls, no live key needed

## Try it yourself

1. Type "আমি আজ মেলবোর্নে আছি" in the TTS box and listen.
2. Record yourself saying "নমস্কার, আমি ভালো আছি" and check the transcript.
3. Try the echo: record, read the transcript, then hear Bulbul say it back.

## Cost note

Sarvam is pay-as-you-go. A few short demo clips cost only a few paise
from your credits. The app sends at most 10 MB of audio per request.
