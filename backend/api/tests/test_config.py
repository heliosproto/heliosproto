from __future__ import annotations

import pytest
from pydantic import ValidationError

from config import Settings, get_settings


def test_settings_loads_from_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("STELLAR_RPC_URL", "https://soroban-testnet.stellar.org")
    monkeypatch.setenv("STELLAR_NETWORK", "testnet")
    monkeypatch.setenv("DATABASE_URL", "postgresql://helios:helios@localhost:5432/helios")
    monkeypatch.setenv("REDIS_URL", "redis://localhost:6379/0")
    monkeypatch.setenv("SENTRY_DSN", "https://example@sentry.io/1")

    settings = Settings(_env_file=None)  # type: ignore[call-arg]

    assert settings.stellar_rpc_url == "https://soroban-testnet.stellar.org"
    assert settings.stellar_network == "testnet"
    assert settings.database_url == "postgresql://helios:helios@localhost:5432/helios"
    assert settings.redis_url == "redis://localhost:6379/0"
    assert settings.sentry_dsn == "https://example@sentry.io/1"


def test_settings_missing_stellar_rpc_url_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("STELLAR_RPC_URL", raising=False)
    monkeypatch.setenv("DATABASE_URL", "postgresql://helios:helios@localhost:5432/helios")
    monkeypatch.setenv("REDIS_URL", "redis://localhost:6379/0")

    with pytest.raises(ValidationError):
        Settings(_env_file=None)  # type: ignore[call-arg]


def test_settings_invalid_network_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("STELLAR_RPC_URL", "https://soroban-testnet.stellar.org")
    monkeypatch.setenv("STELLAR_NETWORK", "invalidnet")
    monkeypatch.setenv("DATABASE_URL", "postgresql://helios:helios@localhost:5432/helios")
    monkeypatch.setenv("REDIS_URL", "redis://localhost:6379/0")

    with pytest.raises(ValidationError):
        Settings(_env_file=None)  # type: ignore[call-arg]


def test_settings_optional_sentry_dsn_defaults_to_none(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("STELLAR_RPC_URL", "https://soroban-testnet.stellar.org")
    monkeypatch.setenv("DATABASE_URL", "postgresql://helios:helios@localhost:5432/helios")
    monkeypatch.setenv("REDIS_URL", "redis://localhost:6379/0")
    monkeypatch.delenv("SENTRY_DSN", raising=False)

    settings = Settings(_env_file=None)  # type: ignore[call-arg]

    assert settings.sentry_dsn is None
    assert settings.stellar_network == "testnet"


def test_get_settings_lru_cache_returns_same_instance(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("STELLAR_RPC_URL", "https://soroban-testnet.stellar.org")
    monkeypatch.setenv("DATABASE_URL", "postgresql://helios:helios@localhost:5432/helios")
    monkeypatch.setenv("REDIS_URL", "redis://localhost:6379/0")
    get_settings.cache_clear()

    try:
        first = get_settings()
        second = get_settings()
        assert first is second
    finally:
        get_settings.cache_clear()
