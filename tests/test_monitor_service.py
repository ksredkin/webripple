from unittest.mock import AsyncMock

import pytest

from src.backend.schemas.monitor import MonitorCreate
from src.backend.schemas.rule import RuleCreate
from src.backend.services.monitor import MonitorService
from src.common.db.models import Monitor, User
from src.common.enums import RuleType


@pytest.fixture
def user() -> User:
    return User(id=1, max_id=123)


@pytest.fixture
def monitor(user: User) -> Monitor:
    return Monitor(
        user_id=user.id,
        name="123",
        provider="generic_html",
        source_url="https://example.com",
        config={"data": 123},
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
def mock_monitor_repository() -> AsyncMock:
    return AsyncMock()


@pytest.fixture
def mock_rule_repository() -> AsyncMock:
    return AsyncMock()


@pytest.fixture
def monitor_service(
    mock_monitor_repository: AsyncMock, mock_rule_repository: AsyncMock
) -> MonitorService:
    return MonitorService(mock_monitor_repository, mock_rule_repository)


async def test_get_user_monitors(
    monitor_service: MonitorService,
    mock_monitor_repository: AsyncMock,
    monitor: Monitor,
    user: User,
) -> None:
    mock_monitor_repository.get_user_monitors.return_value = [monitor]

    result = await monitor_service.get_user_monitors(user.id)
    assert result == [monitor]
    mock_monitor_repository.get_user_monitors.assert_awaited_once_with(user.id)


async def test_create(
    monitor_service: MonitorService,
    mock_monitor_repository: AsyncMock,
    mock_rule_repository: AsyncMock,
    monitor: Monitor,
    user: User,
    monitor_create: MonitorCreate,
) -> None:
    mock_monitor_repository.create.return_value = monitor
    mock_monitor_repository.get_with_rules.return_value = monitor

    result = await monitor_service.create(user.id, monitor_create)
    assert result == monitor
    mock_rule_repository.create_many.assert_awaited_once_with(
        monitor, monitor_create.rules
    )
    mock_monitor_repository.get_with_rules.assert_awaited_once_with(monitor.id)

    mock_monitor_repository.create.assert_awaited_once_with(
        user.id,
        monitor_create.provider,
        monitor_create.source_url,
        monitor_create.interval_seconds,
        monitor_create.name,
        monitor_create.enabled,
        monitor_create.config,
    )
