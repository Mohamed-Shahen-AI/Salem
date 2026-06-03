# Salem: Quran Voice Command API 🎙️

> **Intelligent Arabic & English Voice Command Parser for Quran Applications**

A production-ready FastAPI service that intelligently parses Arabic and English voice commands into structured Quran app actions using Google's **Gemini 2.5 Flash** LLM. Built for accuracy, security, and seamless Quran app integration.

---

## 📋 Table of Contents

- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Installation](#-installation)
- [Configuration](#-configuration)
- [API Documentation](#-api-documentation)
- [Supported Actions](#-supported-actions)
- [Examples](#-examples)
- [Security & Validation](#-security--validation)
- [Development](#-development)
- [Deployment](#-deployment)
- [Contributing](#-contributing)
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
  - API key authentication (optional but recommended)
  - Configurable CORS policies
  - Request size limiting

- **⚡ High Performance**
  - Async/await architecture for non-blocking I/O
  - Efficient error handling and fallback mechanisms
  - Response caching and optimization
  - JSON Schema validation with Pydantic v2

- **📊 Comprehensive Logging**
  - Structured logging with timestamps
  - Request tracking with IP addresses
  - Error monitoring and debugging
  - JSON-formatted logs for integration

### Supported Quran Commands

- **Audio Playback**: Play entire surahs, individual verses, or verse ranges
- **Navigation**: Jump to specific pages or surahs
- **Reciter Selection**: Switch between 5 professional Quran reciters
- **Theme Control**: Toggle light/dark mode
- **Bookmarking**: Save important verses
- **Playback Control**: Repeat verses with configurable count

---

## 🛠 Tech Stack

| Layer | Technology | Version | Purpose |
|-------|-----------|---------|---------|
| **Framework** | [FastAPI](https://fastapi.tiangolo.com/) | 0.109.2+ | High-performance async web framework |
| **Server** | [Uvicorn](https://www.uvicorn.org/) | 0.27.1+ | ASGI server for async operations |
| **LLM** | [Google Gemini 2.5 Flash](https://ai.google.dev/gemini-2-5/api/rest) | Latest | Advanced natural language understanding |
| **Validation** | [Pydantic v2](https://docs.pydantic.dev/latest/) | 2.5.0+ | Data validation & settings management |
| **Rate Limiting** | [slowapi](https://github.com/laurenceisla/slowapi) | 0.1.9+ | Request rate limiting |
| **Environment** | [python-dotenv](https://github.com/theskumar/python-dotenv) | 1.0.1+ | Environment variable management |
| **Logging** | Built-in Python logging | N/A | Structured logging & monitoring |

---

## 📁 Project Structure

```
Salem/
├── app/
│   ├── __init__.py
│   ├── main.py                      # FastAPI application, routes, middleware
│   ├── services/
│   │   ├── __init__.py
│   │   └── intent_parser.py         # Gemini API integration & command parsing
│   └── models/
│       ├── __init__.py
│       └── schemas.py               # Pydantic request/response models
├── .env.example                     # Example environment variables
├── .gitignore                       # Git ignore rules
├── requirements.txt                 # Python dependencies (pinned versions)
├── requirements-dev.txt             # Development & testing dependencies
├── .pre-commit-config.yaml          # Pre-commit security hooks
├── README.md                        # This file
└── LICENSE                          # License file
```

---

## 🚀 Installation

### Prerequisites

- **Python 3.9+** (3.11+ recommended)
- **pip** package manager
- **Google Gemini API Key** from [Google AI Studio](https://aistudio.google.com/app/apikey)

### Step 1: Clone Repository

```bash
git clone https://github.com/Mohamed-Shahen-AI/Salem.git
cd Salem
```

### Step 2: Create Virtual Environment

```bash
# Using venv (recommended)
python3 -m venv .venv

# Activate virtual environment
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
# Upgrade pip
pip install --upgrade pip

# Install production dependencies
pip install -r requirements.txt

# Install development dependencies (optional)
pip install -r requirements-dev.txt
```

### Step 4: Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your credentials
nano .env  # or use your preferred editor
```

See [Configuration](#-configuration) section for all available options.

### Step 5: Run Development Server

```bash
# Start the application
uvicorn app.main:app --reload --port 3000

# Or use Python module syntax
python -m uvicorn app.main:app --reload --port 3000
```

**Output:**
```
INFO:     Uvicorn running on http://127.0.0.1:3000
INFO:     Application startup complete
```

Access interactive API documentation:
- **Swagger UI**: http://localhost:3000/docs
- **ReDoc**: http://localhost:3000/redoc

---

## ⚙️ Configuration

### Environment Variables

Create a `.env` file in the root directory with the following variables:

```env
# ============================================
# REQUIRED
# ============================================

# Google Gemini API Key (get from https://aistudio.google.com/app/apikey)
GEMINI_API_KEY=your_gemini_api_key_here

# ============================================
# OPTIONAL - API SECURITY
# ============================================

# Enable/disable API key authentication (default: false)
REQUIRE_API_KEY=false

# Your custom API key (if REQUIRE_API_KEY=true)
API_KEY=your_custom_api_key_here

# ============================================
# OPTIONAL - CORS & SECURITY
# ============================================

# Allowed frontend origins (comma-separated)
# Default: http://localhost:3000,http://localhost:5173
ALLOWED_ORIGINS=http://localhost:3000,https://yourapp.com

# Allowed hosts (comma-separated)
ALLOWED_HOSTS=localhost,127.0.0.1,yourapp.com

# ============================================
# OPTIONAL - SERVER SETTINGS
# ============================================

# Server port (default: 3000)
PORT=3000

# Server host (default: 127.0.0.1)
HOST=127.0.0.1

# Enable debug mode (default: False - set to True only in development)
DEBUG=False

# Max request size in bytes (default: 52428800 = 50MB)
MAX_REQUEST_SIZE=52428800

# ============================================
# OPTIONAL - RATE LIMITING
# ============================================

# Rate limit per IP for POST /api/command (default: 30/minute)
RATE_LIMIT_PER_IP=30

# Global rate limit (default: 60/minute)
RATE_LIMIT_GLOBAL=60

# ============================================
# OPTIONAL - LOGGING
# ============================================

# Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
LOG_LEVEL=INFO

# Log format (json or text)
LOG_FORMAT=text
```

### Configuration Precedence

1. Environment variables (`.env` file)
2. Default values in code
3. System environment variables

---

## 📡 API Documentation

### Overview

All endpoints require valid input and return standardized JSON responses. The API automatically detects command language and extracts parameters.

### Authentication (Optional)

If `REQUIRE_API_KEY=true`, include the API key in request headers:

```
X-API-KEY: your_api_key_here
```

### Request/Response Format

**Success Response (200):**
```json
{
  "status": true,
  "action": "audio_range",
  "parameters": {
    "surah_number": 1,
    "start_verse": 1,
    "end_verse": 7
  },
  "confidence": 0.95,
  "detected_language": "en",
  "original_text": "play verses 1 to 7 from surah al fatiha"
}
```

**Error Response (400/500):**
```json
{
  "detail": "Error message describing what went wrong"
}
```

### Endpoints

#### 1. **POST /api/command** - Parse Voice Command

Parse a natural language voice command and get structured action.

**Request:**
```bash
curl -X POST "http://localhost:3000/api/command" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "play verses 1 to 7 from surah al fatiha"
  }'
```

**Request Body:**
```json
{
  "text": "play verses 1 to 7 from surah al fatiha"
}
```

**Parameters:**
- `text` (required): Voice command in Arabic or English
  - Min length: 1 character
  - Max length: 500 characters
  - Must contain at least one alphabetic letter
  - No non-printable characters allowed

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

**Response Fields:**
- `status` (boolean): Whether command was successfully parsed
- `action` (string|null): Type of action to perform (see Supported Actions)
- `parameters` (object): Action-specific parameters
- `confidence` (float): Confidence score 0.0-1.0
- `detected_language` (string): `"ar"` or `"en"`
- `original_text` (string): Original command text

**HTTP Status Codes:**
- `200 OK`: Command parsed (regardless of success/status field)
- `400 Bad Request`: Invalid input format
- `401 Unauthorized`: Missing/invalid API key (if required)
- `413 Payload Too Large`: Request exceeds size limit
- `429 Too Many Requests`: Rate limit exceeded
- `500 Internal Server Error`: Unexpected server error
- `503 Service Unavailable`: Gemini API error

---

#### 2. **GET /health** - Health Check

Simple health check endpoint for monitoring and load balancing.

**Request:**
```bash
curl "http://localhost:3000/health"
```

**Response (200):**
```json
{
  "status": "ok"
}
```

---

## 🎯 Supported Actions

| Action | Parameters | Description |
|--------|-----------|-------------|
| `audio_surah` | `surah_number: int` | Play entire surah (1-114) |
| `audio_verse` | `surah_number: int`<br>`verse_number: int` | Play specific verse |
| `audio_range` | `surah_number: int`<br>`start_verse: int`<br>`end_verse: int` | Play verse range |
| `navigation` | `page: int` OR<br>`surah_number: int` | Navigate to page or surah |
| `switch_theme` | `mode: "light" \| "dark"` | Switch display theme |
| `switch_reciter` | `reciter_id: int` (1-5) | Change Quran reciter |
| `repeat_verse` | `count: int` | Repeat current verse |
| `bookmark_verse` | `surah_number: int`<br>`verse_number: int` | Bookmark a verse |

### Supported Reciters

| ID | Name | Region |
|----|------|--------|
| 1 | AbdelBaset AbdelSamad | Egypt |
| 2 | Mishary Alafasy | Kuwait |
| 3 | Maher Al Muaiqly | Saudi Arabia |
| 4 | Abdur-Rahman As-Sudais | Saudi Arabia |
| 5 | Hussary (Muhammad Hussary) | Egypt |

---

## 📚 Examples

### English Examples

**Example 1: Play a specific surah**
```bash
curl -X POST "http://localhost:3000/api/command" \
  -H "Content-Type: application/json" \
  -d '{"text": "play surah al-fatiha"}'
```

Response:
```json
{
  "status": true,
  "action": "audio_surah",
  "parameters": {"surah_number": 1},
  "confidence": 1.0,
  "detected_language": "en",
  "original_text": "play surah al-fatiha"
}
```

**Example 2: Play a single verse**
```bash
curl -X POST "http://localhost:3000/api/command" \
  -H "Content-Type: application/json" \
  -d '{"text": "play verse 255 of al-baqara"}'
```

Response:
```json
{
  "status": true,
  "action": "audio_verse",
  "parameters": {
    "surah_number": 2,
    "verse_number": 255
  },
  "confidence": 1.0,
  "detected_language": "en",
  "original_text": "play verse 255 of al-baqara"
}
```

**Example 3: Switch reciter**
```bash
curl -X POST "http://localhost:3000/api/command" \
  -H "Content-Type: application/json" \
  -d '{"text": "change reciter to mishary"}'
```

Response:
```json
{
  "status": true,
  "action": "switch_reciter",
  "parameters": {"reciter_id": 2},
  "confidence": 0.95,
  "detected_language": "en",
  "original_text": "change reciter to mishary"
}
```

### Arabic Examples

| Command | Expected Action | Parameters |
|---------|-----------------|-----------|
| `اقرأ سورة البقرة` | `audio_surah` | `{"surah_number": 2}` |
| `انتقل إلى صفحة 50` | `navigation` | `{"page": 50}` |
| `غيّر القارئ إلى مشاري` | `switch_reciter` | `{"reciter_id": 2}` |
| `الوضع الداكن` | `switch_theme` | `{"mode": "dark"}` |
| `من الآية 1 إلى الآية 7` | `audio_range` | `{"surah_number": 1, "start_verse": 1, "end_verse": 7}` |
| `كرر الآية` | `repeat_verse` | `{"count": 1}` |
| `ضع علامة على هذه الآية` | `bookmark_verse` | `{"surah_number": 1, "verse_number": 1}` |

---

## 🔐 Security & Validation

### Input Validation

| Layer | Enforcement | Details |
|-------|------------|---------|
| **Text Length** | 1–500 characters | Prevents buffer overflow & excessive processing |
| **Character Encoding** | Unicode validation | Rejects non-printable & control characters |
| **Alphabetic Check** | At least one letter | Rejects digits-only, symbols-only, and empty strings |
| **Input Sanitization** | Whitespace trimming | Removes leading/trailing spaces |

### Security Measures

| Feature | Implementation |
|---------|-----------------|
| **Prompt Injection Prevention** | User content passed separately from system prompt via `system_instruction` |
| **Rate Limiting** | 30 req/min per IP on `/api/command`; 60 req/min globally |
| **Request Size Limit** | 50MB maximum payload size (configurable) |
| **CORS Protection** | Configurable allowed origins (default: localhost only) |
| **API Key Authentication** | Optional X-API-KEY header validation |
| **Error Handling** | No stack traces in responses; generic error messages to clients |
| **Startup Validation** | Server refuses to start without valid `GEMINI_API_KEY` |
| **Logging Security** | All requests logged with IP, timestamp, action; errors logged server-side only |
| **Output Validation** | All response fields constrained to known types/values |

### Security Best Practices

1. **Never commit `.env` files** - Always use `.env.example` as template
2. **Rotate API Keys regularly** - Especially if exposed
3. **Use HTTPS in production** - Always encrypt traffic
4. **Enable API key authentication** - Set `REQUIRE_API_KEY=true` in production
5. **Restrict CORS origins** - Whitelist only your frontend domains
6. **Monitor rate limits** - Alert on unusual patterns
7. **Keep dependencies updated** - Run `pip-audit` regularly
8. **Use environment-specific configs** - Different settings for dev/staging/prod

---

## 🧪 Development

### Running Tests

```bash
# Install development dependencies
pip install -r requirements-dev.txt

# Run tests
pytest tests/ -v

# Run tests with coverage
pytest tests/ --cov=app
```

### Code Quality Checks

```bash
# Security audit of dependencies
pip-audit -r requirements.txt

# Security linting
bandit -r app/

# Run pre-commit hooks
pre-commit install
pre-commit run --all-files
```

### Development Workflow

1. Create feature branch: `git checkout -b feature/my-feature`
2. Make changes and test: `pytest tests/`
3. Run security checks: `pip-audit && bandit -r app/`
4. Commit changes: `git commit -am "Add my feature"`
5. Push branch: `git push origin feature/my-feature`
6. Open Pull Request on GitHub

---

## 🚀 Deployment

### Docker Deployment

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ app/
COPY .env .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "3000"]
```

### Running with Docker Compose

```yaml
version: '3.9'

services:
  salem:
    build: .
    container_name: salem-api
    ports:
      - "3000:3000"
    env_file:
      - .env
    environment:
      - ALLOWED_ORIGINS=https://yourapp.com
    restart: always
```

### Production Checklist

- [ ] Set `DEBUG=False` in `.env`
- [ ] Set `REQUIRE_API_KEY=true` and generate strong API key
- [ ] Configure `ALLOWED_ORIGINS` to your frontend domain
- [ ] Set `ALLOWED_HOSTS` appropriately
- [ ] Use HTTPS (configure reverse proxy/load balancer)
- [ ] Set appropriate rate limits
- [ ] Enable structured JSON logging
- [ ] Set up monitoring and alerting
- [ ] Regular security audits: `pip-audit -r requirements.txt`
- [ ] Keep dependencies updated
- [ ] Use environment-specific `.env` files
- [ ] Enable database/cache if using persistent storage

---

## 🤝 Contributing

We welcome contributions! Please follow these guidelines:

### Process

1. **Fork** the repository
2. **Create** a feature branch: `git checkout -b feature/amazing-feature`
3. **Make** your changes
4. **Test** thoroughly: `pytest tests/`
5. **Commit** with clear messages: `git commit -m "Add amazing feature"`
6. **Push** to branch: `git push origin feature/amazing-feature`
7. **Open** a Pull Request

### Code Standards

- Follow PEP 8 style guide
- Add type hints to all functions
- Write docstrings for all functions/classes
- Add tests for new features
- Run security checks before committing
- Keep commits atomic and well-documented

---

## 📄 License

This project is licensed under the **MIT License** - see the LICENSE file for details.

---

## 📞 Support & Resources

- **Documentation**: Full API docs at `http://localhost:3000/docs`
- **Issues**: [GitHub Issues](https://github.com/Mohamed-Shahen-AI/Salem/issues)
- **Discussions**: [GitHub Discussions](https://github.com/Mohamed-Shahen-AI/Salem/discussions)

---

**Built with ❤️ for Quran enthusiasts worldwide**
