from typing import List

# BaseSettings reads environment variables / .env automatically and validates types

from typing import ClassVar
from sqlalchemy.orm import declarative_base
from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path

# Creates the declarative base for traditional SQLAlchemy ORM models
from sqlalchemy.ext.declarative import declarative_base

ENV_PATH = Path(__file__).resolve().parent.parent / ".env"

class Settings(BaseSettings):

    # Default prefix for API v1 routes
    API_V1_STR: str = "/api/v1"

    # Database connection URL; can be overridden via the DB_URL environment variable
    DB_URL: str

    RESET_DB: bool = False

    # SQLAlchemy declarative base (useful if there are models outside SQLModel)
    DBBaseModel: ClassVar[type] = declarative_base()

    """
    JWT generated via:

    import secrets
    token: str = secrets.token_urlsafe(32)
    """

    JWT_SECRET: str

    # Symmetric algorithm (HMAC-SHA256): uses the same JWT_SECRET to sign and validate
    ALGORITHM: str = "HS256"

    # Token expiration time in minutes (60s/h * 24h * 7 days = 1 week)
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7

    model_config = SettingsConfigDict(
        env_file=ENV_PATH,
        env_file_encoding="utf-8",
        extra="ignore",
    )


# Singleton configuration instance imported by the rest of the project
settings: Settings = Settings()
