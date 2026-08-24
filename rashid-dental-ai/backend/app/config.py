"""
Centralized app configuration, loaded from environment variables / .env.
"""
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    GEMINI_API_KEY: str = ""
    GEMINI_CHAT_MODEL: str = "gemini-2.5-flash"
    GEMINI_EMBEDDING_MODEL: str = "gemini-embedding-001"

    DATABASE_URL: str = "sqlite:///./appointments.db"

    ADMIN_API_KEY: str = "change_this_to_a_long_random_string"

    CORS_ORIGINS: str = "http://localhost:5500"

    KB_DIR: str = "knowledge_base"
    INDEX_DIR: str = "index_store"

    SESSION_HISTORY_LIMIT: int = 12

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
