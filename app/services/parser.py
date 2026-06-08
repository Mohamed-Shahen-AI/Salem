import json
import logging
from abc import ABC, abstractmethod

from tenacity import retry, stop_after_attempt, wait_exponential_jitter, retry_if_exception_type

from app.config import settings
from app.core.exceptions import AIServiceError

logger = logging.getLogger(__name__)

_FALLBACK = {
    "status": False,
    "action": None,
    "parameters": {},
    "confidence": 0.0,
    "detected_language": "en",
}


def load_prompt(version: str = "v1") -> str:
    prompt_path = __file__.rsplit("/", 2)[0] + f"/prompts/{version}.txt"
    try:
        with open(prompt_path) as f:
            return f.read()
    except FileNotFoundError:
        raise RuntimeError(f"Prompt file not found: {prompt_path}") from None


class CommandParser(ABC):
    @abstractmethod
    async def parse(self, text: str) -> dict:
        ...


class GeminiParser(CommandParser):
    def __init__(self, prompt_version: str = "v1") -> None:
        from google import genai
        from google.genai import types

        self._client = genai.Client(
            api_key=settings.gemini_api_key,
            http_options=types.HttpOptions(timeout=settings.gemini_timeout_seconds * 1000),
        )
        self._model = settings.model_name
        system_prompt = load_prompt(prompt_version)
        self._config = types.GenerateContentConfig(
            system_instruction=system_prompt,
            response_mime_type="application/json",
        )
        logger.info("GeminiParser initialized with model=%s prompt=%s", self._model, prompt_version)

    @retry(
        stop=stop_after_attempt(settings.gemini_max_retries),
        wait=wait_exponential_jitter(initial=1, max=10, jitter=2),
        retry=retry_if_exception_type(
            (AIServiceError, ConnectionError, TimeoutError, OSError)
        ),
        before_sleep=lambda retry_state: logger.warning(
            "Gemini API retry %d/%d after error: %s",
            retry_state.attempt_number,
            settings.gemini_max_retries,
            retry_state.outcome.exception(),
        ),
    )
    async def _call_gemini(self, text: str) -> str:
        try:
            response = await self._client.aio.models.generate_content(
                model=self._model,
                contents=f"User command: {text}",
                config=self._config,
            )
            return response.text.strip()
        except Exception as e:
            raise AIServiceError(
                message=f"Gemini API error: {type(e).__name__}: {e}",
                original_exception=e,
            ) from e

    async def parse(self, text: str) -> dict:
        raw_response = await self._call_gemini(text)
        try:
            result = json.loads(raw_response)
            result["original_text"] = text
            return result
        except json.JSONDecodeError:
            logger.warning("Gemini returned non-JSON response: %r", raw_response[:200])
            return {**_FALLBACK, "original_text": text}
