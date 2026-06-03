import json
import logging
import os
import uuid
from datetime import datetime, timezone
from typing import Optional

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware

from app.models.schemas import CommandRequest, CommandResponse
from app.services.intent_parser import check_gemini_connectivity, parse_command


def _parse_bool(value: Optional[str], default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _parse_csv(value: Optional[str], default: list[str]) -> list[str]:
    if not value:
        return default
    items = [item.strip() for item in value.split(",")]
    return [item for item in items if item]


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        request_id = getattr(record, "request_id", None)
        if request_id:
            payload["request_id"] = request_id
        return json.dumps(payload, ensure_ascii=False)


# ── Logging ────────────────────────────────────────────────────────────────────
logging_handler = logging.StreamHandler()
if _parse_bool(os.getenv("JSON_LOGGING"), default=False):
    logging_handler.setFormatter(JsonFormatter())
else:
    logging_handler.setFormatter(
        logging.Formatter("%(asctime)s  %(levelname)-8s  %(name)s  %(message)s")
    )

root_logger = logging.getLogger()
root_logger.handlers.clear()
root_logger.addHandler(logging_handler)
root_logger.setLevel(logging.INFO)
logger = logging.getLogger(__name__)

# ── Rate limiter ───────────────────────────────────────────────────────────────
limiter = Limiter(key_func=get_remote_address, default_limits=["60/minute"])

ALLOWED_ORIGINS = _parse_csv(
    os.getenv("ALLOWED_ORIGINS"),
    default=["http://localhost:3000", "http://127.0.0.1:3000"],
)
ALLOWED_HOSTS = _parse_csv(
    os.getenv("ALLOWED_HOSTS"), default=["localhost", "127.0.0.1", "testserver"]
)
MAX_REQUEST_SIZE_BYTES = int(os.getenv("MAX_REQUEST_SIZE_MB", "50")) * 1024 * 1024
REQUIRE_API_KEY = _parse_bool(os.getenv("REQUIRE_API_KEY"), default=False)
EXPECTED_API_KEY = os.getenv("API_KEY", "")
ENABLE_GEMINI_HEALTHCHECK = _parse_bool(
    os.getenv("ENABLE_GEMINI_HEALTHCHECK"), default=True
)


class RequestIDMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
        request.state.request_id = request_id
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        return response


class RequestSizeLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, max_request_size: int):
        super().__init__(app)
        self.max_request_size = max_request_size

    async def dispatch(self, request: Request, call_next):
        content_length = request.headers.get("content-length")
        if content_length:
            try:
                size = int(content_length)
                if size > self.max_request_size:
                    return JSONResponse(
                        status_code=413, content={"detail": "Payload too large"}
                    )
            except ValueError:
                return JSONResponse(
                    status_code=400, content={"detail": "Invalid content-length header"}
                )
        return await call_next(request)


async def verify_api_key(
    x_api_key: Optional[str] = Header(default=None, alias="X-API-KEY"),
):
    if not REQUIRE_API_KEY:
        return
    if not EXPECTED_API_KEY:
        logger.error("API key authentication enabled but API_KEY is not configured")
        raise HTTPException(status_code=503, detail="API authentication misconfigured")
    if x_api_key != EXPECTED_API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")


# ── App ────────────────────────────────────────────────────────────────────────
app = FastAPI(
    title="Quran Voice Command API",
    description="Parses Arabic/English voice commands into structured Quran app actions using Gemini Flash.",
    version="1.0.0",
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=ALLOWED_HOSTS)
app.add_middleware(RequestIDMiddleware)
app.add_middleware(RequestSizeLimitMiddleware, max_request_size=MAX_REQUEST_SIZE_BYTES)

# ── CORS ───────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "X-API-KEY", "X-Request-ID"],
)


# ── Global error handler ───────────────────────────────────────────────────────
@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    request_id = getattr(request.state, "request_id", "unknown")
    logger.error(
        "Unhandled error on %s %s (%s)",
        request.method,
        request.url.path,
        type(exc).__name__,
        extra={"request_id": request_id},
    )
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


# ── Routes ─────────────────────────────────────────────────────────────────────
@app.post("/api/command", response_model=CommandResponse)
@limiter.limit("30/minute")
async def command(
    request: Request, req: CommandRequest, _api_key: None = Depends(verify_api_key)
):
    """Parse a voice command and return a structured Quran app action."""
    client_host = request.client.host if request.client else "unknown"
    request_id = getattr(request.state, "request_id", "unknown")
    logger.info(
        "Incoming command | ip=%s text=%r",
        client_host,
        req.text,
        extra={"request_id": request_id},
    )
    result = await parse_command(req.text)
    return result


@app.get("/health")
async def health():
    """Server health check."""
    if not ENABLE_GEMINI_HEALTHCHECK:
        return {"status": "ok", "gemini": "check_disabled"}

    gemini_ok = await check_gemini_connectivity()
    if gemini_ok:
        return {"status": "ok", "gemini": "connected"}
    return JSONResponse(status_code=503, content={"status": "degraded", "gemini": "disconnected"})
