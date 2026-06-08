import json
import logging
import os
from datetime import datetime, timezone

from app.config import settings
from app.core.cache import get_cached, set_cached
from app.core.exceptions import AIServiceError
from app.services.parser import GeminiParser, CommandParser
from app.services.validator import validate_parameters

logger = logging.getLogger(__name__)

_parser: CommandParser | None = None
_prediction_log_fp = None


def _get_parser() -> CommandParser:
    global _parser
    if _parser is None:
        _parser = GeminiParser()
    return _parser


def _log_prediction(text: str, result: dict, latency_ms: float) -> None:
    global _prediction_log_fp
    try:
        if _prediction_log_fp is None:
            log_dir = os.path.dirname(settings.prediction_log_path)
            os.makedirs(log_dir, exist_ok=True)
            _prediction_log_fp = open(settings.prediction_log_path, "a")

        record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "input": text,
            "output": result,
            "latency_ms": round(latency_ms, 1),
            "cached": False,
        }
        _prediction_log_fp.write(json.dumps(record, ensure_ascii=False) + "\n")
        _prediction_log_fp.flush()
    except Exception as e:
        logger.warning("Failed to write prediction log: %s", e)


async def parse_command(text: str) -> dict:
    import time

    start = time.monotonic()

    cached = get_cached(text)
    if cached is not None:
        return cached

    parser = _get_parser()
    try:
        result = await parser.parse(text)
    except AIServiceError as e:
        logger.error("AI service error: %s", e.message)
        raise

    latency_ms = (time.monotonic() - start) * 1000

    if result.get("action"):
        action = result.get("action")
        params = result.get("parameters", {})
        valid, cleaned_params, errors = validate_parameters(action, params)
        if not valid:
            logger.warning(
                "Validation errors for action=%s params=%s errors=%s",
                action, params, errors,
            )
            result["parameters"] = cleaned_params
            if errors:
                result["_validation_warnings"] = errors

    _log_prediction(text, result, latency_ms)

    set_cached(text, result)
    return result
