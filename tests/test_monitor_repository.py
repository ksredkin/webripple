from pathlib import Path

from dotenv import load_dotenv

env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

import os

os.environ["DB_PORT"] = "5432"

from collections.abc import AsyncGenerator, Generator
from datetime import datetime
from typing import Any

import pytest
import pytest_asyncio
from sqlalchemy import insert, inspect, select
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.pool import NullPool
from testcontainers.community.postgres import PostgresContainer

from src.backend.repositories.monitor import MonitorRepository
from src.backend.repositories.rule import RuleRepository
from src.backend.schemas.monitor import MonitorResponse
from src.backend.schemas.rule import RuleCreate
from src.common.db.models import Base, Monitor, User
from src.common.enums import ProviderType, RuleType


@pytest.fixture(scope="session")
def postgres_url() -> Generator[str, None, None]:
    with PostgresContainer("postgres:19.0", driver="asyncpg") as postgres:
        yield postgres.get_connection_url()


@pytest_asyncio.fixture(scope="session")
async def async_engine(postgres_url: str) -> AsyncGenerator[AsyncEngine, None]:
    engine = create_async_engine(postgres_url, poolclass=NullPool)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield engine

    await engine.dispose()


@pytest_asyncio.fixture
async def db_session(
    async_engine: AsyncEngine,
) -> AsyncGenerator[async_sessionmaker[AsyncSession], None]:
    async with async_engine.connect() as conn:
        trans = await conn.begin()

        session_factory = async_sessionmaker(
            bind=conn,
            expire_on_commit=False,
            join_transaction_mode="create_savepoint",
        )

        yield session_factory

        await trans.rollback()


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
