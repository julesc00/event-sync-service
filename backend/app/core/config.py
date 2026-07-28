from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings."""

    project_name: str = "Event Sync Service"
    api_v1_str: str = "/api/v1"
    database_url: str = "sqlite:///./events.db"
    redis_url: str = "redis://localhost:6379/0"
    cache_ttl: int = 300
    debug: bool = False

    class Config:
        env_file = ".env"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
