from pathlib import Path

from dotenv import load_dotenv

env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

import os  # noqa: E402

os.environ["DB_PORT"] = "5432"

from datetime import datetime  # noqa: E402
from unittest.mock import AsyncMock  # noqa: E402

import pytest  # noqa: E402
from fastapi import FastAPI  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from src.backend.__main__ import create_app  # noqa: E402
from src.backend.dependencies.auth import get_current_user  # noqa: E402
from src.backend.dependencies.service import get_monitor_service  # noqa: E402
from src.backend.schemas.monitor import MonitorCreate, MonitorUpdate  # noqa: E402
from src.backend.schemas.rule import RuleCreate  # noqa: E402
from src.common.core.exceptions import MonitorNotFoundError  # noqa: E402
from src.common.db.models import Monitor, MonitorRule, User  # noqa: E402
from src.common.enums import RuleType  # noqa: E402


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
def mock_monitor_service() -> AsyncMock:
    return AsyncMock()


@pytest.fixture
def app(mock_monitor_service: AsyncMock) -> FastAPI:
    application = create_app()
    application.dependency_overrides[get_monitor_service] = lambda: mock_monitor_service
    return application


@pytest.fixture
def test_client(app: FastAPI, user: User) -> TestClient:
    app.dependency_overrides[get_current_user] = lambda: user
    return TestClient(app)


@pytest.fixture
def unauth_client(app: FastAPI) -> TestClient:
    return TestClient(app)


def test_get_monitors_empty(
    test_client: TestClient, user: User, mock_monitor_service: AsyncMock
) -> None:
    mock_monitor_service.get_user_monitors.return_value = []

    response = test_client.get("/monitors/")

    assert response.status_code == 200
    assert response.json() == []
    mock_monitor_service.get_user_monitors.assert_awaited_once_with(user.id)


def test_get_monitors_returns_list(
    test_client: TestClient,
    user: User,
    mock_monitor_service: AsyncMock,
    monitor: Monitor,
) -> None:
    created_at = datetime(2026, 1, 1, 12, 0, 0)

    monitor.created_at = created_at
    mock_monitor_service.get_user_monitors.return_value = [monitor]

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
    mock_monitor_service.get_user_monitors.assert_awaited_once_with(user.id)


def test_get_monitors_unauthorized(
    unauth_client: TestClient, mock_monitor_service: AsyncMock
) -> None:
    response = unauth_client.get("/monitors/")
    assert response.status_code == 401
    mock_monitor_service.get_user_monitors.assert_not_awaited()


def test_create_monitor_unauthorized(
    unauth_client: TestClient, mock_monitor_service: AsyncMock
) -> None:
    response = unauth_client.post("/monitors/")
    assert response.status_code == 401
    mock_monitor_service.create.assert_not_awaited()


def test_create_monitor_returns_monitor(
    test_client: TestClient,
    user: User,
    mock_monitor_service: AsyncMock,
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
    mock_monitor_service.create.return_value = monitor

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
    assert response.status_code == 201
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

    mock_monitor_service.create.assert_awaited_once_with(user.id, monitor_create)


def test_delete_monitor(
    test_client: TestClient,
    user: User,
    mock_monitor_service: AsyncMock,
    monitor: Monitor,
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

    mock_monitor_service.delete.return_value = monitor

    response = test_client.delete("/monitors/1")
    assert response.status_code == 200
    mock_monitor_service.delete.assert_called_once_with(user.id, 1)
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


def test_delete_monitor_not_found(
    test_client: TestClient,
    mock_monitor_service: AsyncMock,
    user: User,
) -> None:
    mock_monitor_service.delete.side_effect = MonitorNotFoundError("Монитор не найден.")

    response = test_client.delete("/monitors/1")
    assert response.status_code == 404
    mock_monitor_service.delete.assert_called_once_with(user.id, 1)
    assert response.json() == {"error": "Монитор не найден."}


def test_delete_monitor_unauthorized(
    unauth_client: TestClient,
    mock_monitor_service: AsyncMock,
) -> None:
    response = unauth_client.delete("/monitors/1")
    assert response.status_code == 401
    mock_monitor_service.delete.assert_not_awaited()


def test_update_monitor(
    test_client: TestClient,
    user: User,
    mock_monitor_service: AsyncMock,
    monitor: Monitor,
) -> None:
    monitor.created_at = datetime(2026, 1, 1, 12, 0, 0)
    monitor.enabled = False
    mock_monitor_service.update.return_value = monitor
    update = MonitorUpdate(enabled=False)

    response = test_client.put("/monitors/1", json={"enabled": False})

    assert response.status_code == 200
    assert response.json()["id"] == monitor.id
    assert response.json()["enabled"] is False
    mock_monitor_service.update.assert_awaited_once_with(user.id, 1, update)


def test_update_monitor_not_found(
    test_client: TestClient,
    mock_monitor_service: AsyncMock,
    user: User,
) -> None:
    mock_monitor_service.update.side_effect = MonitorNotFoundError("Монитор не найден.")

    response = test_client.put("/monitors/1", json={"enabled": False})

    assert response.status_code == 404
    assert response.json() == {"error": "Монитор не найден."}
    mock_monitor_service.update.assert_awaited_once_with(
        user.id, 1, MonitorUpdate(enabled=False)
    )


def test_update_monitor_unauthorized(
    unauth_client: TestClient,
    mock_monitor_service: AsyncMock,
) -> None:
    response = unauth_client.put("/monitors/1", json={"enabled": False})

    assert response.status_code == 401
    mock_monitor_service.update.assert_not_awaited()


def test_update_monitor_rejects_invalid_interval(
    test_client: TestClient,
    mock_monitor_service: AsyncMock,
) -> None:
    response = test_client.put("/monitors/1", json={"interval_seconds": 299})

    assert response.status_code == 422
    mock_monitor_service.update.assert_not_awaited()


def test_update_monitor_rejects_null_field(
    test_client: TestClient,
    mock_monitor_service: AsyncMock,
) -> None:
    response = test_client.put("/monitors/1", json={"enabled": None})

    assert response.status_code == 422
    mock_monitor_service.update.assert_not_awaited()
