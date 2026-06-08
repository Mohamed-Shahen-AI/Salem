import os
from pathlib import Path

from dotenv import load_dotenv


env_path = Path(__file__).parent.parent / ".env"
load_dotenv(dotenv_path=env_path)


class Settings:
    gemini_api_key: str = os.getenv("GEMINI_API_KEY", "")
    api_key: str = os.getenv("API_KEY", "")
    model_name: str = os.getenv("MODEL_NAME", "gemini-2.5-flash")
    host: str = os.getenv("HOST", "0.0.0.0")
    port: int = int(os.getenv("PORT", "3000"))
    rate_limit_default: str = os.getenv("RATE_LIMIT_DEFAULT", "60/minute")
    rate_limit_command: str = os.getenv("RATE_LIMIT_COMMAND", "30/minute")
    cache_ttl_seconds: int = int(os.getenv("CACHE_TTL_SECONDS", "300"))
    cache_max_size: int = int(os.getenv("CACHE_MAX_SIZE", "256"))
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    gemini_timeout_seconds: int = int(os.getenv("GEMINI_TIMEOUT_SECONDS", "30"))
    gemini_max_retries: int = int(os.getenv("GEMINI_MAX_RETRIES", "3"))
    cors_origins: list[str] = os.getenv("CORS_ORIGINS", "").split(",") if os.getenv("CORS_ORIGINS") else ["*"]
    prediction_log_path: str = os.getenv("PREDICTION_LOG_PATH", "/tmp/salem_predictions.jsonl")

    def validate(self) -> None:
        if not self.gemini_api_key:
            raise RuntimeError(
                "GEMINI_API_KEY is not set. Copy .env.example → .env and add your key."
            )


settings = Settings()
