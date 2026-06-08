from fastapi import Header, HTTPException, Request
from fastapi.security import APIKeyHeader

from app.config import settings
from app.core.exceptions import AuthenticationError

API_KEY_HEADER = APIKeyHeader(name="X-API-Key", auto_error=False)


async def verify_api_key(x_api_key: str | None = Header(default=None)) -> None:
    if not settings.api_key:
        return
    if not x_api_key or x_api_key != settings.api_key:
        raise AuthenticationError("Invalid or missing API key")


async def api_key_dependency(request: Request) -> None:
    if not settings.api_key:
        return
    api_key = request.headers.get("X-API-Key")
    if not api_key or api_key != settings.api_key:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")
