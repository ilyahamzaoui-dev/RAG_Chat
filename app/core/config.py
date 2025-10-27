import os
from typing import ClassVar, Tuple

from dotenv import load_dotenv
from pydantic import PostgresDsn
from pydantic_settings import BaseSettings

load_dotenv()


class Settings(BaseSettings):
    # --- API Key for authentication ---
    API_KEY: str = os.getenv("API_KEY", "changeme")

    # --- PostgreSQL ---
    POSTGRES_USER: str = os.getenv("POSTGRES_USER", "user")
    POSTGRES_PASSWORD: str = os.getenv("POSTGRES_PASSWORD", "password")
    POSTGRES_HOST: str = os.getenv("POSTGRES_HOST", "localhost")
    POSTGRES_PORT: int = int(os.getenv("POSTGRES_PORT", 5432))
    POSTGRES_DB: str = os.getenv("POSTGRES_DB", "chatdb")
    SQLALCHEMY_DATABASE_URL: PostgresDsn | None = None

    # --- Redis ---
    REDIS_HOST: str = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT: int = int(os.getenv("REDIS_PORT", 6379))
    REDIS_DB: int = int(os.getenv("REDIS_DB", 0))
    REDIS_PASSWORD: str | None = os.getenv("REDIS_PASSWORD", None)

    # --- Rate limiting ---
    GLOBAL_RATE_LIMIT: ClassVar[Tuple[int, int]] = tuple(
        map(int, os.getenv("GLOBAL_RATE_LIMIT", "100,60").split(","))
    )

    # --- Timezone / datetime ---
    TIMEZONE: str = os.getenv("TIMEZONE", "UTC")

    class Config:
        env_file = ".env"
        extra = "ignore"

    def get_database_url(self) -> str:
        return (
            f"postgresql+asyncpg://{self.POSTGRES_USER}:"
            f"{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:"
            f"{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    def get_redis_url(self) -> str:
        pwd = f":{self.REDIS_PASSWORD}@" if self.REDIS_PASSWORD else ""
        return f"redis://{pwd}{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"


settings = Settings()
