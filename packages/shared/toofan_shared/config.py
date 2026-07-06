"""Centralised configuration via pydantic-settings.

Each service loads its own `.env` (or env vars) but inherits common
defaults (database, redis, s3) from `Settings` here. Service-specific
settings subclass `Settings` to add their own fields.
"""
from __future__ import annotations

from functools import lru_cache
from typing import Any

from pydantic import Field, PostgresDsn, RedisDsn, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="TOOFAN_",
        extra="ignore",
        case_sensitive=False,
    )

    # --- Core service ---
    service_name: str = Field(default="toofan-service")
    environment: str = Field(default="development")  # development | staging | production
    debug: bool = Field(default=False)
    log_level: str = Field(default="INFO")

    # --- Database ---
    database_url: str = Field(
        default="postgresql+psycopg://toofan:toofan_dev@localhost:5432/toofan"
    )
    db_pool_size: int = Field(default=10)
    db_max_overflow: int = Field(default=20)
    db_echo: bool = Field(default=False)

    # --- Redis ---
    redis_url: str = Field(default="redis://localhost:6379/0")

    # --- S3 / MinIO ---
    s3_endpoint: str | None = Field(default=None)
    s3_access_key: str = Field(default="toofan")
    s3_secret_key: str = Field(default="toofan_dev")
    s3_bucket: str = Field(default="toofan-media")
    s3_region: str = Field(default="ap-south-1")

    # --- Kafka ---
    kafka_brokers: str = Field(default="localhost:9092")
    kafka_consumer_group: str = Field(default="toofan")

    # --- Auth ---
    jwt_secret: str = Field(default="dev-secret-change-me")
    jwt_algorithm: str = Field(default="HS256")
    jwt_ttl_minutes: int = Field(default=60)

    # --- CORS ---
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:3000"])

    @computed_field
    @property
    def is_production(self) -> bool:
        return self.environment == "production"

    @computed_field
    @property
    def is_development(self) -> bool:
        return self.environment == "development"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Singleton settings instance. Override in tests with `get_settings.cache_clear()`."""
    return Settings()
