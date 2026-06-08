# Salem — Quran Voice Command API 🎙️

> **Intelligent Arabic & English Voice Command Parser for Quran Applications**

A production-ready FastAPI service that intelligently parses Arabic and English voice commands into structured Quran app actions using Google's **Gemini 2.5 Flash** LLM. Built for accuracy, security, and seamless Quran app integration.

---

## 📋 Table of Contents

- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Setup](#-setup)
- [Endpoints](#-endpoints)
- [Configuration](#-configuration)
- [Security & Validation](#-security--validation)
- [Development](#-development)
- [Deployment](#-deployment)
- [License](#-license)

---

## ⭐ Features

### Core Capabilities

- **🗣️ Bilingual Voice Command Processing**
  - Seamless Arabic and English command parsing
  - Automatic language detection
  - Fuzzy matching for Quranic terminology

- **🎯 Intelligent Intent Recognition**
  - 8 distinct action types for comprehensive Quran app control
  - Context-aware parameter extraction
  - Confidence scoring for each command

- **🔐 Production Security**
  - Prompt injection prevention via separated system prompts
  - Input validation with character encoding checks
  - Rate limiting per IP and globally
  - API key authentication (optional)
  - Configurable CORS policies

- **⚡ High Performance**
  - Async/await architecture for non-blocking I/O
  - Efficient error handling and fallback mechanisms
  - Response caching with TTL
  - JSON Schema validation with Pydantic v2

- **📊 Comprehensive Logging**
  - Structured JSON logging for production monitoring
  - Request tracking with unique Request IDs

### Supported Quran Commands

- **Audio Playback**: Play entire surahs, individual verses, or verse ranges
- **Navigation**: Jump to specific pages or surahs
- **Reciter Selection**: Switch between 5 professional Quran reciters
- **Theme Control**: Toggle light/dark mode
- **Bookmarking**: Save important verses
- **Playback Control**: Repeat verses with configurable count

---

## 🛠 Tech Stack

| Layer | Tool | Purpose |
|-------|------|---------|
| **Framework** | [FastAPI](https://fastapi.tiangolo.com/) | High-performance async web framework |
| **Server** | [Uvicorn](https://www.uvicorn.org/) | ASGI server for async operations |
| **LLM** | [Google Gemini 2.5 Flash](https://ai.google.dev/) | Advanced natural language understanding |
| **Validation** | [Pydantic v2](https://docs.pydantic.dev/) | Data validation & settings management |
| **Rate Limiting** | [slowapi](https://github.com/laurenceisla/slowapi) | Request rate limiting |
| **Caching** | [cachetools](https://github.com/tkem/cachetools) | In-memory response caching |
| **Logging** | [python-json-logger](https://github.com/madzak/python-json-logger) | Structured JSON logging |

---

## 📁 Project Structure

```
Salem/
├── app/
│   ├── __init__.py
│   ├── main.py                  # FastAPI app + routes + middleware
│   ├── config.py                # Centralized configuration from env vars
│   ├── dependencies.py          # FastAPI dependencies (auth, etc.)
│   ├── core/
│   │   ├── __init__.py
│   │   ├── cache.py             # In-memory command caching
│   │   ├── exceptions.py        # Domain exceptions
│   │   └── logging.py           # Structured JSON logging setup
│   ├── models/
│   │   ├── __init__.py
│   │   └── schemas.py           # Pydantic request/response models
│   ├── prompts/
│   │   └── v1.txt               # Externalized system prompt
│   └── services/
│       ├── __init__.py
│       ├── intent_parser.py     # Orchestrator: cache → parser → validation → log
│       ├── parser.py            # Abstract CommandParser + GeminiParser implementation
│       └── validator.py         # Quranic data validation (surah ranges, verse counts)
├── tests/
│   ├── __init__.py
│   ├── conftest.py              # Shared fixtures
│   ├── test_schemas.py          # Pydantic validation tests
│   ├── test_validator.py        # Quran data validation tests
│   ├── test_parser.py           # Parser abstraction tests
│   └── test_handlers.py         # HTTP endpoint tests (mocked)
├── .env.example
├── .gitignore
├── requirements.txt             # Production dependencies
├── requirements-dev.txt         # Development/test dependencies
├── Dockerfile
├── docker-compose.yml
└── README.md
```

---

## 🚀 Setup

### Local Development

```bash
# 1. Create a virtual environment
python3 -m venv .venv

# 2. Install dependencies
.venv/bin/pip install -r requirements.txt
.venv/bin/pip install -r requirements-dev.txt

# 3. Add your Gemini key to .env
cp .env.example .env
# Edit .env and replace your_gemini_api_key_here with your actual key

# 4. Run the dev server
.venv/bin/uvicorn app.main:app --reload --port 3000
```

Interactive Swagger UI → **http://localhost:3000/docs**

### Docker

```bash
# Build and run
docker compose up --build
```

---

## 📡 Endpoints

### `POST /api/command`

**Request:**
```json
{ "text": "play verses 1 to 7 from surah al fatiha" }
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
```json
{ "status": "ok", "version": "2.0.0" }
```

---

## 🎯 Supported Actions

| Action | Parameters |
|--------|-----------|
| `audio_surah` | `surah_number` |
| `audio_verse` | `surah_number`, `verse_number` |
| `audio_range` | `surah_number`, `start_verse`, `end_verse` |
| `navigation` | `page` OR `surah_number` |
| `switch_theme` | `mode` (`"light"` \| `"dark"`) |
| `switch_reciter` | `reciter_id` (1-5) |
| `repeat_verse` | `count` |
| `bookmark_verse` | `surah_number`, `verse_number` |

---

## ⚙️ Configuration

All configuration via environment variables (see `.env.example`):

| Variable | Default | Required |
|----------|---------|----------|
| `GEMINI_API_KEY` | — | Yes |
| `API_KEY` | (empty) | Optional auth key for requests |
| `MODEL_NAME` | `gemini-2.5-flash` | |
| `CORS_ORIGINS` | `*` | Comma-separated origins |
| `CACHE_TTL_SECONDS` | `300` | |
| `RATE_LIMIT_COMMAND` | `30/minute` | |
| `LOG_LEVEL` | `INFO` | |

---

## 🔐 Security & Validation

- **Input length**: `text` must be 1–500 characters.
- **Content check**: Rejects control characters and symbols-only input.
- **Authentication**: Optional `X-API-Key` header.
- **Rate limiting**: 30 req/min per IP on command endpoint.
- **Output validation**: `surah_number` 1–114; verse counts bounds-checked.
- **Retry with backoff**: Gemini failures retried up to 3 times.

---

## 🧪 Development

```bash
# Run tests
pytest tests/ -v

# Run with hot reload
uvicorn app.main:app --reload --port 3000
```

---

## 📄 License

This project is licensed under the **MIT License**.

---

**Built with ❤️ for Quran enthusiasts worldwide**
