from pathlib import Path

from dotenv import load_dotenv

env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

import os

os.environ["DB_PORT"] = "5432"

from datetime import datetime
from unittest.mock import AsyncMock

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from src.backend.__main__ import create_app
from src.backend.dependencies.auth import get_current_user
from src.backend.dependencies.service import get_monitor_service
from src.backend.schemas.monitor import MonitorCreate
from src.backend.schemas.rule import RuleCreate
from src.common.db.models import Monitor, MonitorRule, User
from src.common.enums import RuleType


@pytest.fixture
def user() -> User:
    return User(id=1, max_id=1)


@pytest.fixture
def monitor() -> Monitor:
    return Monitor(
        id=1,
        user_id=1,
        name="prices",
        provider="generic_html",
        source_url="https://example.com",
        config={},
        interval_seconds=600,
        enabled=True,
    )


@pytest.fixture
def monitor_create(monitor: Monitor) -> MonitorCreate:
    return MonitorCreate(
        name=monitor.name,
        provider=monitor.provider,
        source_url=monitor.source_url,
        interval_seconds=monitor.interval_seconds,
        enabled=monitor.enabled,
        config=monitor.config,
        rules=[RuleCreate(type=RuleType.CHANGED)],
    )


@pytest.fixture
def mock_user_service() -> AsyncMock:
    return AsyncMock()


@pytest.fixture
def app(mock_user_service: AsyncMock) -> FastAPI:
    application = create_app()
    application.dependency_overrides[get_monitor_service] = lambda: mock_user_service
    return application


@pytest.fixture
def test_client(app: FastAPI, user: User) -> TestClient:
    app.dependency_overrides[get_current_user] = lambda: user
    return TestClient(app)


@pytest.fixture
def unauth_client(app: FastAPI) -> TestClient:
    return TestClient(app)


def test_get_monitors_empty(
    test_client: TestClient, user: User, mock_user_service: AsyncMock
) -> None:
    mock_user_service.get_user_monitors.return_value = []

    response = test_client.get("/monitors/")

    assert response.status_code == 200
    assert response.json() == []
    mock_user_service.get_user_monitors.assert_awaited_once_with(user.id)


def test_get_monitors_returns_list(
    test_client: TestClient, user: User, mock_user_service: AsyncMock, monitor: Monitor
) -> None:
    created_at = datetime(2026, 1, 1, 12, 0, 0)

    monitor.created_at = created_at
    mock_user_service.get_user_monitors.return_value = [monitor]

    response = test_client.get("/monitors/")
    assert response.status_code == 200
    assert response.json() == [
        {
            "id": monitor.id,
            "name": monitor.name,
            "provider": monitor.provider,
            "source_url": monitor.source_url,
            "config": monitor.config,
            "interval_seconds": monitor.interval_seconds,
            "enabled": monitor.enabled,
            "created_at": "2026-01-01T12:00:00",
            "rules": [],
        }
    ]
    mock_user_service.get_user_monitors.assert_awaited_once_with(user.id)


def test_get_monitors_unauthorized(
    unauth_client: TestClient, mock_user_service: AsyncMock
) -> None:
    response = unauth_client.get("/monitors/")
    assert response.status_code == 401
    mock_user_service.get_user_monitors.assert_not_awaited()


def test_create_monitor_unauthorized(
    unauth_client: TestClient, mock_user_service: AsyncMock
) -> None:
    response = unauth_client.post("/monitors/")
    assert response.status_code == 401
    mock_user_service.create.assert_not_awaited()


def test_create_monitor_returns_monitor(
    test_client: TestClient,
    user: User,
    mock_user_service: AsyncMock,
    monitor: Monitor,
    monitor_create: MonitorCreate,
) -> None:
    created_at = datetime(2026, 1, 1, 12, 0, 0)

    monitor.created_at = created_at
    monitor.rules = [
        MonitorRule(
            id=1,
            enabled=True,
            condition={"type": "changed"},
            cooldown_seconds=300,
            created_at=created_at,
        )
    ]
    mock_user_service.create.return_value = monitor

    response = test_client.post(
        "/monitors/",
        json={
            "name": monitor.name,
            "provider": monitor.provider,
            "source_url": monitor.source_url,
            "config": monitor.config,
            "interval_seconds": monitor.interval_seconds,
            "enabled": monitor.enabled,
            "rules": [{"type": "changed"}],
        },
    )
    assert response.status_code == 200
    assert response.json() == {
        "id": monitor.id,
        "name": monitor.name,
        "provider": monitor.provider,
        "source_url": monitor.source_url,
        "config": monitor.config,
        "interval_seconds": monitor.interval_seconds,
        "enabled": monitor.enabled,
        "created_at": "2026-01-01T12:00:00",
        "rules": [
            {
                "id": 1,
                "enabled": True,
                "condition": {"type": "changed"},
                "cooldown_seconds": 300,
                "created_at": "2026-01-01T12:00:00",
            }
        ],
    }

    mock_user_service.create.assert_awaited_once_with(user.id, monitor_create)
