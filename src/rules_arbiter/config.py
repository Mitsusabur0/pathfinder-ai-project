"""Typed application configuration and deployment-safety validation.

Settings arrive from ``RULES_ARBITER_`` environment variables or explicit test construction. Safe
local/private behavior is the default. Exposed binding, release-channel use, raw-content retention,
and remote model calls require explicit configuration so an omitted variable cannot disclose data.
"""

from __future__ import annotations

from functools import lru_cache
from ipaddress import ip_address
from typing import Literal

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Validate runtime settings before the application accepts traffic."""

    model_config = SettingsConfigDict(
        env_prefix="RULES_ARBITER_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="forbid",
    )

    environment: Literal["development", "test", "production"] = "development"
    bind_host: str = "127.0.0.1"
    bind_port: int = Field(default=8000, ge=1, le=65535)
    trusted_local_container_network: bool = False
    database_url: str = "sqlite:///./private/rules_arbiter.sqlite3"
    sqlite_busy_timeout_ms: int = Field(default=5_000, ge=100, le=60_000)
    chroma_host: str = "chroma"
    chroma_port: int = Field(default=8000, ge=1, le=65535)
    channel: Literal["development", "release"] = "development"
    release_mode: Literal["private", "public"] = "private"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    retain_raw_content: bool = False
    remote_model_enabled: bool = False
    openai_api_key: SecretStr | None = None
    service_api_key: SecretStr | None = None

    @model_validator(mode="after")
    def validate_security_boundaries(self) -> Settings:
        """Reject combinations that could accidentally expose private development state."""

        try:
            is_loopback = ip_address(self.bind_host).is_loopback
        except ValueError:
            # Hostnames are treated as exposed unless they are the conventional local hostname.
            is_loopback = self.bind_host.casefold() == "localhost"

        local_container = self.trusted_local_container_network and self.environment == "development"
        if not is_loopback and not local_container and self.service_api_key is None:
            raise ValueError("non-loopback binding requires RULES_ARBITER_SERVICE_API_KEY")
        if (
            not is_loopback
            and not local_container
            and (self.channel != "release" or self.release_mode != "public")
        ):
            raise ValueError("non-loopback binding may use only the public release channel")
        if self.trusted_local_container_network and self.environment != "development":
            raise ValueError("trusted local container networking is development-only")
        if self.remote_model_enabled and self.openai_api_key is None:
            raise ValueError("remote model use requires RULES_ARBITER_OPENAI_API_KEY")
        if self.release_mode == "public" and self.channel != "release":
            raise ValueError("public release mode may not use the development channel")
        return self


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Create one immutable settings object per process."""

    return Settings()
