# বাংলা ভয়েস ডেমো — Sarvam AI

A small demo web app to see (and hear) how Sarvam AI behaves in Bengali.

- **Text → Speech:** type Bengali text, Bulbul v4 Flash (voice `roopa_bn_conversational` — Sarvam's Bengali female conversational persona, chosen for shuddho Kolkata Bengali) speaks it back. A voice picker on the page lets you try every Bengali voice: v4 `roopa_bn_conversational` (default) / `arnab_bn_conversation`, and v3 `soham` (Natural Narrator), `rehan` (Sarvam's recommended Bengali male), `roopa`, `suhani`, `shubh`.
- **Speech → Text:** upload or record a short Bengali voice clip, Saaras v4 writes the transcript.
- **Voice echo:** speak in Bengali, see the transcript, then hear the same text spoken back.
- **West Bengal test:** a table of West Bengal vs Bangladeshi words (জল/পানি, স্নান/গোসল, নুন/লবণ, বাড়ি/বাসা, লঙ্কা/মরিচ, ভাত খেয়েছি/খাইছি…) — hear each West Bengal word, then record yourself saying it and hear it repeated back in Bengali.

Language is always `bn-IN` (Indian Bengali — West Bengal style). Sarvam has no separate West Bengal dialect switch; `bn-IN` is the Indian Bengali model, and Sarvam publishes no dialect/region label for any speaker. The default voice is Bulbul v4 Flash `roopa_bn_conversational` (Sarvam's Bengali female conversational persona, chosen for shuddho Kolkata Bengali — the user finds a female voice best). Earlier defaults: Bulbul v3 `soham` ("Natural Narrator", the most neutral male voice) and Bulbul v4 Flash `arnab_bn_conversation` (Sarvam's default Bengali persona, but the user hears a Murshidabadi tone in it), and Bulbul v3 `rehan` (Sarvam's recommended Bengali male, but a youthful/energetic "influencer" voice). Change the server default with the `TTS_MODEL` / `TTS_SPEAKER` env vars, or pick a voice on the page.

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
