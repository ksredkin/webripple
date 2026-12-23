from pathlib import Path

from dotenv import load_dotenv

env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

import os  # noqa: E402

os.environ["DB_PORT"] = "5432"

from datetime import datetime, timedelta, timezone  # noqa: E402
from typing import Any  # noqa: E402

from sqlalchemy import insert, inspect, select  # noqa: E402
from sqlalchemy.ext.asyncio import (  # noqa: E402
    AsyncSession,
    async_sessionmaker,
)

from src.backend.repositories.monitor import MonitorRepository  # noqa: E402
from src.backend.repositories.rule import RuleRepository  # noqa: E402
from src.backend.schemas.monitor import MonitorResponse  # noqa: E402
from src.backend.schemas.rule import RuleCreate  # noqa: E402
from src.common.db.models import Monitor, User  # noqa: E402
from src.common.enums import ProviderType, RuleType  # noqa: E402


def to_dict(obj: Any) -> dict[str, Any]:
    return {c.key: getattr(obj, c.key) for c in inspect(obj).mapper.column_attrs}


async def test_get_user_monitors_empty(
    db_session: async_sessionmaker[AsyncSession],
) -> None:
    async with db_session() as session:
        monitor_repo = MonitorRepository(session)
        monitors = await monitor_repo.get_user_monitors(1)
        assert monitors == []


async def test_get_user_monitors(db_session: async_sessionmaker[AsyncSession]) -> None:
    created_at = datetime.now()
    async with db_session() as session:
        result = await session.execute(insert(User).values(max_id=123).returning(User))
        user = result.scalar_one_or_none()
        assert user

        result = await session.execute(
            insert(Monitor)
            .values(
                user_id=user.id,
                name="123",
                provider="generic_html",
                source_url="https://example.com",
                config={"data": 123},
                interval_seconds=600,
                enabled=True,
                created_at=created_at,
            )
            .returning(Monitor)
        )
        monitor = result.scalar_one_or_none()
        assert monitor

        await session.commit()

    async with db_session() as session:
        monitor_repo = MonitorRepository(session)
        monitors = await monitor_repo.get_user_monitors(user.id)

        assert len(monitors) == 1
        assert to_dict(monitors[0]) == to_dict(monitor)


async def test_create_monitor(db_session: async_sessionmaker[AsyncSession]) -> None:
    async with db_session() as session:
        result = await session.execute(insert(User).values(max_id=123).returning(User))
        user = result.scalar_one_or_none()
        await session.commit()
        assert user

    async with db_session() as session:
        monitor_repo = MonitorRepository(session)
        monitor = await monitor_repo.create(
            user.id,
            ProviderType.GENERIC_HTML,
            "https://example.com",
            interval_seconds=2400,
            name="example",
            enabled=False,
            config={"class": "prices"},
        )
        await session.commit()
        assert monitor.user_id == user.id
        assert monitor.provider == ProviderType.GENERIC_HTML
        assert monitor.source_url == "https://example.com"
        assert monitor.interval_seconds == 2400
        assert monitor.name == "example"
        assert monitor.enabled is False
        assert monitor.config == {"class": "prices"}

    async with db_session() as session:
        result = await session.execute(select(Monitor).where(Monitor.id == monitor.id))
        real_monitor = result.scalar_one_or_none()
        assert real_monitor

    assert to_dict(monitor) == to_dict(real_monitor)


async def test_get_pending(
    db_session: async_sessionmaker[AsyncSession],
) -> None:
    async with db_session() as session:
        user = User(max_id=123)
        session.add(user)
        await session.flush()

        monitor_repository = MonitorRepository(session)
        now = datetime.now(timezone.utc)
        pending = await monitor_repository.create(
            user.id,
            ProviderType.GENERIC_HTML,
            "https://example.com/pending",
            interval_seconds=600,
            enabled=True,
        )
        disabled = await monitor_repository.create(
            user.id,
            ProviderType.GENERIC_HTML,
            "https://example.com/disabled",
            interval_seconds=600,
            enabled=False,
        )
        future = await monitor_repository.create(
            user.id,
            ProviderType.GENERIC_HTML,
            "https://example.com/future",
            interval_seconds=600,
            enabled=True,
        )

        await monitor_repository.update(
            pending.id,
            new_next_check_at=now - timedelta(minutes=1),
        )
        await monitor_repository.update(
            disabled.id,
            new_next_check_at=now - timedelta(minutes=1),
        )
        await monitor_repository.update(
            future.id,
            new_next_check_at=now + timedelta(minutes=1),
        )

        monitors = await monitor_repository.get_pending()

        assert [monitor.id for monitor in monitors] == [pending.id]


async def test_get_with_rules_returns_serializable_monitor(
    db_session: async_sessionmaker[AsyncSession],
) -> None:
    async with db_session() as session:
        user = User(max_id=123)
        session.add(user)
        await session.flush()

        monitor_repository = MonitorRepository(session)
        rule_repository = RuleRepository(session)
        monitor = await monitor_repository.create(
            user.id,
            ProviderType.GENERIC_HTML,
            "https://example.com",
            interval_seconds=600,
        )
        await rule_repository.create_many(
            monitor,
            [RuleCreate(type=RuleType.CHANGED)],
        )

        monitor_with_rules = await monitor_repository.get_with_rules(monitor.id)

    response = MonitorResponse.model_validate(monitor_with_rules)
    assert len(response.rules) == 1
    assert response.rules[0].condition == {"type": "changed", "config": {}}


async def test_update_monitor(
    db_session: async_sessionmaker[AsyncSession],
) -> None:
    async with db_session() as session:
        user = User(max_id=123)
        session.add(user)
        await session.flush()

        monitor_repository = MonitorRepository(session)
        monitor = await monitor_repository.create(
            user.id,
            ProviderType.GENERIC_HTML,
            "https://example.com",
            interval_seconds=600,
        )

        next_check_at = datetime(2026, 1, 1, 12, 0, 0)
        updated = await monitor_repository.update(
            monitor.id,
            new_name="Updated monitor",
            new_provider=ProviderType.GENERIC_HTML,
            new_source_url="https://example.org/feed",
            new_config={"class": "updated"},
            new_interval_seconds=300,
            new_enabled=False,
            new_next_check_at=next_check_at,
            new_last_check_at=next_check_at,
            user_id=user.id,
        )

        assert updated is not None
        assert updated.name == "Updated monitor"
        assert updated.provider == ProviderType.GENERIC_HTML
        assert updated.source_url == "https://example.org/feed"
        assert updated.config == {"class": "updated"}
        assert updated.interval_seconds == 300
        assert updated.enabled is False
        assert updated.next_check_at == next_check_at
        assert updated.last_check_at == next_check_at
        assert (
            await monitor_repository.update(
                monitor.id,
                new_name="Unauthorized update",
                user_id=999,
            )
            is None
        )
        unchanged = await monitor_repository.get_with_rules(monitor.id)
        assert unchanged.name == "Updated monitor"


async def test_update_monitor_without_values_returns_monitor(
    db_session: async_sessionmaker[AsyncSession],
) -> None:
    async with db_session() as session:
        user = User(max_id=123)
        session.add(user)
        await session.flush()

        monitor_repository = MonitorRepository(session)
        monitor = await monitor_repository.create(
            user.id,
            ProviderType.GENERIC_HTML,
            "https://example.com",
            interval_seconds=600,
        )

        unchanged = await monitor_repository.update(monitor.id)

        assert unchanged is not None
        assert unchanged.id == monitor.id
        assert await monitor_repository.update(999999) is None


async def test_delete_monitor(
    db_session: async_sessionmaker[AsyncSession],
) -> None:
    async with db_session() as session:
        owner = User(max_id=123)
        other_user = User(max_id=456)
        session.add_all([owner, other_user])
        await session.flush()

        monitor_repository = MonitorRepository(session)
        monitor = await monitor_repository.create(
            owner.id,
            ProviderType.GENERIC_HTML,
            "https://example.com",
            interval_seconds=600,
        )

        assert await monitor_repository.delete(other_user.id, monitor.id) is None
        assert await session.get(Monitor, monitor.id) is not None

        deleted = await monitor_repository.delete(owner.id, monitor.id)

        assert deleted is not None
        assert deleted.id == monitor.id
        remaining = await session.execute(
            select(Monitor).where(Monitor.id == monitor.id)
        )
        assert remaining.scalar_one_or_none() is None
        assert await monitor_repository.delete(owner.id, monitor.id) is None
