from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from config import get_settings
from main import app


def test_health_endpoint_returns_ok(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("STELLAR_RPC_URL", "https://soroban-testnet.stellar.org")
    monkeypatch.setenv("STELLAR_NETWORK", "futurenet")
    monkeypatch.setenv("DATABASE_URL", "postgresql://helios:helios@localhost:5432/helios")
    monkeypatch.setenv("REDIS_URL", "redis://localhost:6379/0")
    get_settings.cache_clear()

    try:
        client = TestClient(app)
        response = client.get("/health")

        assert response.status_code == 200
        payload = response.json()
        assert payload["status"] == "ok"
        assert payload["service"] == "heliosproto-api"
        assert payload["version"] == "0.1.0"
        assert payload["network"] == "futurenet"
    finally:
        get_settings.cache_clear()
