"""Configuration tests proving unsafe deployment combinations fail at startup.

These tests focus on negative cases because secure defaults are valuable only if accidental exposed
configuration cannot bypass them. Secret values are synthetic and are never logged.
"""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from rules_arbiter.config import Settings


def test_defaults_are_local_private_and_offline() -> None:
    """Omitted settings must keep every disclosure-sensitive capability disabled."""

    settings = Settings(_env_file=None)
    assert settings.bind_host == "127.0.0.1"
    assert settings.channel == "development"
    assert settings.release_mode == "private"
    assert settings.remote_model_enabled is False
    assert settings.retain_raw_content is False


def test_exposed_bind_requires_authentication_and_release_tuple() -> None:
    """A wildcard bind cannot serve private development state."""

    with pytest.raises(ValidationError, match="SERVICE_API_KEY"):
        Settings(bind_host="0.0.0.0", _env_file=None)

    with pytest.raises(ValidationError, match="public release channel"):
        Settings(bind_host="0.0.0.0", service_api_key="synthetic", _env_file=None)


def test_remote_model_requires_api_key() -> None:
    """Enabling a provider without its secret is an invalid configuration."""

    with pytest.raises(ValidationError, match="OPENAI_API_KEY"):
        Settings(remote_model_enabled=True, _env_file=None)
