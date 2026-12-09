"""Reads settings from .env — the only place that touches the environment."""
from functools import lru_cache

from dotenv import load_dotenv

# export .env into real environment variables so every module
# that reads os.getenv (LLM client, connectors...) sees them too
load_dotenv()

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    ENV: str = "dev"
    SECRET_KEY: str = "change-me-in-production"
    DATABASE_URL: str = "sqlite:///./clinic.db"
    REDIS_URL: str = "redis://localhost:6379/0"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480
    RATE_LIMIT_PER_MINUTE: int = 120
    TEMP_BOOKING_EXPIRE_MINUTES: int = 15
    TZ: str = "Europe/London"

    model_config = {"env_file": ".env", "extra": "ignore"}

    @property
    def is_prod(self) -> bool:
        return self.ENV == "prod"


@lru_cache
def get_settings() -> Settings:
    return Settings()
