import uuid

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address
from starlette.middleware.base import BaseHTTPMiddleware

from app.config import settings
from app.core.exceptions import AIServiceError, AuthenticationError
from app.core.logging import setup_logging
from app.dependencies import api_key_dependency
from app.models.schemas import CommandRequest, CommandResponse
from app.services.intent_parser import parse_command

setup_logging()
logger = __import__("logging").getLogger(__name__)

limiter = Limiter(key_func=get_remote_address, default_limits=[settings.rate_limit_default])

app = FastAPI(
    title="Quran Voice Command API (Salem)",
    description="Parses Arabic/English voice commands into structured Quran app actions using Gemini.",
    version="2.0.0",
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


class RequestIDMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
        request.state.request_id = request_id
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        return response


app.add_middleware(RequestIDMiddleware)

cors_origins = settings.cors_origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "X-API-Key", "X-Request-ID"],
)


@app.exception_handler(AuthenticationError)
async def auth_error_handler(request: Request, exc: AuthenticationError):
    return JSONResponse(status_code=401, content={"detail": exc.message})


@app.exception_handler(AIServiceError)
async def ai_service_error_handler(request: Request, exc: AIServiceError):
    request_id = getattr(request.state, "request_id", "unknown")
    logger.error("AI service error request_id=%s error=%s", request_id, exc.message)
    return JSONResponse(
        status_code=503,
        content={"detail": "AI service temporarily unavailable. Please try again.", "request_id": request_id},
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    request_id = getattr(request.state, "request_id", "unknown")
    logger.error(
        "Unhandled error request_id=%s method=%s url=%s error=%s",
        request_id, request.method, request.url, exc,
    )
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "request_id": request_id},
    )


@app.post("/api/command", response_model=CommandResponse)
@limiter.limit(settings.rate_limit_command)
async def command(request: Request, req: CommandRequest):
    await api_key_dependency(request)
    request_id = getattr(request.state, "request_id", "unknown")
    logger.info(
        "Incoming command request_id=%s ip=%s text=%r",
        request_id, request.client.host, req.text,
    )
    result = await parse_command(req.text)
    return result


@app.get("/health")
async def health(request: Request):
    return {
        "status": "ok",
        "version": "2.0.0",
    }
