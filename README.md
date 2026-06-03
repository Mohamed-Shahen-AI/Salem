# Quran Voice Command API (Salem)

A FastAPI service that parses Arabic and English voice commands into structured Quran app actions using **Gemini 2.5 Flash**.

---

## Stack

| Layer | Tool |
|-------|------|
| Framework | FastAPI |
| LLM | Google `gemini-2.5-flash` |
| Server | Uvicorn (ASGI) |
| Env vars | python-dotenv |
| Validation | Pydantic v2 |
| Rate limiting | slowapi |

---

## Project Structure

```
Salem/
├── app/
│   ├── __init__.py
│   ├── main.py                  # FastAPI app + routes + middleware
│   ├── services/
│   │   ├── __init__.py
│   │   └── intent_parser.py     # Gemini call + system prompt
│   └── models/
│       ├── __init__.py
│       └── schemas.py           # Pydantic request/response models
├── .env                         # Environment variables (create from .env.example)
├── .env.example                 # Example environment variables file
├── requirements.txt
└── README.md
```

---

## Setup

```bash
# 1. Create a virtual environment
python3 -m venv .venv

# 2. Install dependencies
.venv/bin/pip install -r requirements.txt

# 3. Add your Gemini key to .env
cp .env.example .env
# Edit .env and replace values for your environment

# 4. Run the dev server
.venv/bin/uvicorn app.main:app --reload --port 3000
```

Interactive Swagger UI → **http://localhost:3000/docs**

---

## Endpoint

### `POST /api/command`

**Request:**
```json
{ "text": "play verses 1 to 7 from surah al fatiha" }
```

**Optional header (when `REQUIRE_API_KEY=true`):**
```http
X-API-KEY: your-api-key
```

**Response:**
```json
{
  "status": true,
  "action": "audio_range",
  "parameters": {
    "surah_number": 1,
    "start_verse": 1,
    "end_verse": 7
  },
  "confidence": 1.0,
  "detected_language": "en",
  "original_text": "play verses 1 to 7 from surah al fatiha"
}
```

### `GET /health`
Returns Gemini connectivity status:

- `{ "status": "ok", "gemini": "connected" }`
- `{ "status": "degraded", "gemini": "disconnected" }` (HTTP 503)
- `{ "status": "ok", "gemini": "check_disabled" }` when `ENABLE_GEMINI_HEALTHCHECK=false`

---

## Supported Actions

| Action | Parameters |
|--------|-----------|
| `audio_surah` | `surah_number` |
| `audio_verse` | `surah_number`, `verse_number` |
| `audio_range` | `surah_number`, `start_verse`, `end_verse` |
| `navigation` | `page` OR `surah_number` |
| `switch_theme` | `mode` (`"light"` \| `"dark"`) |
| `switch_reciter` | `reciter_id` |
| `repeat_verse` | `count` |
| `bookmark_verse` | `surah_number`, `verse_number` |

---

## Supported Reciters

| ID | Name |
|----|------|
| 1 | AbdelBaset |
| 2 | Mishary |
| 3 | Maher |
| 4 | Sudais |
| 5 | Husary |

---

## Arabic Command Examples

| Input | Resolved action |
|-------|----------------|
| `اقرأ سورة البقرة` | `audio_surah` → surah 2 |
| `انتقل إلى صفحة 50` | `navigation` → page 50 |
| `غيّر القارئ إلى مشاري` | `switch_reciter` → reciter_id 2 |
| `الوضع الداكن` | `switch_theme` → dark |

---

## Security & Validation

| Layer | What is enforced |
|-------|-----------------|
| **Input length** | `text` must be 1–500 characters |
| **Text content check** | Input must contain at least one letter (Latin, Arabic, or any Unicode script). Rejects digits-only, symbols-only, and binary/non-printable characters |
| **Rate limiting** | 30 requests/min per IP on `POST /api/command`; 60 requests/min globally |
| **CORS** | Browser access is restricted by `ALLOWED_ORIGINS` (no wildcard origin by default) |
| **Trusted hosts** | `ALLOWED_HOSTS` is enforced via `TrustedHostMiddleware` |
| **Request size limit** | `MAX_REQUEST_SIZE_MB` (default 50MB); oversized requests return HTTP `413` |
| **Optional API auth** | Enable `REQUIRE_API_KEY=true` to require `X-API-KEY` for protected endpoints |
| **Output validation** | `action` is constrained to known values; `confidence` must be 0.0–1.0; `detected_language` must be `"ar"` or `"en"` |
| **Prompt injection mitigation** | User content is passed separately from the system prompt in the Gemini API call |
| **Error handling** | Gemini failures return generic `503` messages to clients; exception details stay server-side |
| **Startup guard** | Server refuses to start if `GEMINI_API_KEY` is missing or empty |
| **Logging** | `JSON_LOGGING=true` enables structured JSON logs; all responses include `X-Request-ID` |

### Security environment variables

```env
GEMINI_API_KEY=your_gemini_api_key_here
REQUIRE_API_KEY=false
API_KEY=change-me
ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
ALLOWED_HOSTS=localhost,127.0.0.1,testserver
MAX_REQUEST_SIZE_MB=50
ENABLE_GEMINI_HEALTHCHECK=true
JSON_LOGGING=false
```
