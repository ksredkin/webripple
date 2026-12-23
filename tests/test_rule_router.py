import os
from datetime import datetime
from pathlib import Path
from unittest.mock import AsyncMock

import pytest
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.testclient import TestClient

env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)
os.environ["DB_PORT"] = "5432"

from src.backend.__main__ import create_app  # noqa: E402
from src.backend.dependencies.auth import get_current_user  # noqa: E402
from src.backend.dependencies.service import get_rule_service  # noqa: E402
from src.common.core.exceptions import RuleNotFoundError  # noqa: E402
from src.common.db.models import MonitorRule, User  # noqa: E402


@pytest.fixture
def user() -> User:
    return User(id=1, max_id=1)


@pytest.fixture
def mock_rule_service() -> AsyncMock:
    return AsyncMock()


@pytest.fixture
def app(mock_rule_service: AsyncMock) -> FastAPI:
    application = create_app()
    application.dependency_overrides[get_rule_service] = lambda: mock_rule_service
    return application


@pytest.fixture
def test_client(app: FastAPI, user: User) -> TestClient:
    app.dependency_overrides[get_current_user] = lambda: user
    return TestClient(app)


@pytest.fixture
def unauth_client(app: FastAPI) -> TestClient:
    return TestClient(app)


def test_update_rule(
    test_client: TestClient,
    user: User,
    mock_rule_service: AsyncMock,
) -> None:
    rule = MonitorRule(
        id=1,
        enabled=True,
        condition={"type": "changed", "config": {"selector": ".price"}},
        cooldown_seconds=300,
        created_at=datetime(2026, 1, 1, 12, 0, 0),
    )
    mock_rule_service.update.return_value = rule

    response = test_client.put("/rules/1", json={"type": "changed"})

    assert response.status_code == 200
    assert response.json() == {
        "id": 1,
        "enabled": True,
        "condition": {"type": "changed", "config": {"selector": ".price"}},
        "cooldown_seconds": 300,
        "created_at": "2026-01-01T12:00:00",
    }
    mock_rule_service.update.assert_awaited_once()
    args = mock_rule_service.update.await_args.args
    assert args[:2] == (user.id, 1)
    assert args[2].type == "changed"


def test_update_rule_not_found(
    test_client: TestClient,
    mock_rule_service: AsyncMock,
) -> None:
    mock_rule_service.update.side_effect = RuleNotFoundError("Правило не найдено.")

    response = test_client.put("/rules/1", json={"type": "changed"})

    assert response.status_code == 404
    assert response.json() == {"error": "Правило не найдено."}


def test_update_rule_unauthorized(
    unauth_client: TestClient,
    mock_rule_service: AsyncMock,
) -> None:
    response = unauth_client.put("/rules/1", json={"type": "changed"})

    assert response.status_code == 401
    mock_rule_service.update.assert_not_awaited()


@pytest.mark.parametrize(
    "payload",
    [{"type": "unknown"}, {"cooldown_seconds": -1}, {"enabled": None}],
)
def test_update_rule_rejects_invalid_payload(
    test_client: TestClient,
    mock_rule_service: AsyncMock,
    payload: dict[str, object],
) -> None:
    response = test_client.put("/rules/1", json=payload)

    assert response.status_code == 422
    mock_rule_service.update.assert_not_awaited()
