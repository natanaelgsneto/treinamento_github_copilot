from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from fastapi import FastAPI
from starlette.requests import Request

from app.presentation.api.v1 import health
from app.presentation.schemas import HealthStatus


def make_request(**state_values):
    app = FastAPI()
    for name, value in state_values.items():
        setattr(app.state, name, value)
    scope = {
        "type": "http",
        "app": app,
        "method": "GET",
        "path": "/health",
        "headers": [],
        "query_string": b"",
        "server": ("test", 80),
        "client": ("test", 1),
        "scheme": "http",
    }
    return Request(scope)


@pytest.mark.asyncio
async def test_get_metrics_uses_collected_request_statistics():
    request = make_request(
        request_metrics={
            "total_requests": 4,
            "total_processing_time": 0.8,
            "total_errors": 1,
        }
    )

    result = await health.get_metrics(request)

    assert result.requests_total == 4
    assert result.average_response_time_ms == 200
    assert result.error_rate_percent == 25
    assert result.memory_usage_mb >= 0


@pytest.mark.asyncio
async def test_get_metrics_returns_zero_rates_without_requests():
    result = await health.get_metrics(make_request())

    assert result.requests_total == 0
    assert result.average_response_time_ms == 0
    assert result.error_rate_percent == 0


@pytest.mark.asyncio
async def test_get_version_reads_app_settings_and_build_environment(monkeypatch):
    monkeypatch.setenv("BUILD_DATE", "2026-12-21")
    monkeypatch.setenv("GIT_COMMIT", "abc123")
    request = make_request(settings=SimpleNamespace(ENVIRONMENT="test"))

    result = await health.get_version(request)

    assert result["environment"] == "test"
    assert result["build_date"] == "2026-12-21"
    assert result["git_commit"] == "abc123"


@pytest.mark.asyncio
async def test_database_health_reports_missing_mongo_as_unhealthy():
    result = await health._check_database_health(make_request())

    assert result.status == HealthStatus.UNHEALTHY
    assert "não foi inicializado" in result.message


@pytest.mark.asyncio
async def test_database_health_reports_manager_status():
    manager = SimpleNamespace(
        health_check=AsyncMock(
            return_value={"status": "healthy", "host": "mongo", "error": None}
        )
    )
    request = make_request(
        mongo=SimpleNamespace(get_database_manager=lambda: manager)
    )

    result = await health._check_database_health(request)

    assert result.status == HealthStatus.HEALTHY
    assert result.details == {"host": "mongo"}
    manager.health_check.assert_awaited_once()


@pytest.mark.asyncio
async def test_database_readiness_handles_missing_and_available_mongo():
    assert await health._is_database_ready(make_request()) is False

    database = SimpleNamespace(command=AsyncMock(return_value={"ok": 1}))
    manager = SimpleNamespace(database=database)
    request = make_request(
        mongo=SimpleNamespace(get_database_manager=lambda: manager)
    )

    assert await health._is_database_ready(request) is True
    database.command.assert_awaited_once_with("ping")
