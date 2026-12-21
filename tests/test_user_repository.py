from pathlib import Path

from dotenv import load_dotenv

env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

import os

os.environ["DB_PORT"] = "5432"

from collections.abc import AsyncGenerator, Generator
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

from src.backend.repositories.user import UserRepository
from src.common.db.models import Base, User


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


async def test_get_or_create_not_existing(
    db_session: async_sessionmaker[AsyncSession],
) -> None:
    max_id = 1
    async with db_session() as session:
        user_repo = UserRepository(session)
        user = await user_repo.get_or_create(max_id)
        assert user
        await session.commit()

    async with db_session() as session:
        result = await session.execute(select(User).where(User.max_id == max_id))
        real_user = result.scalar_one_or_none()

    assert to_dict(user) == to_dict(real_user)


async def test_get_or_create_existing(
    db_session: async_sessionmaker[AsyncSession],
) -> None:
    max_id = 1
    async with db_session() as session:
        result = await session.execute(
            insert(User).values(max_id=max_id).returning(User)
        )
        real_user = result.scalar_one_or_none()
        assert real_user
        await session.commit()

    async with db_session() as session:
        user_repo = UserRepository(session)
        user = await user_repo.get_or_create(max_id)
        assert user

    assert to_dict(real_user) == to_dict(user)

    async with db_session() as session:
        result = await session.execute(select(User).where(User.max_id == max_id))
        db_user = result.scalar_one_or_none()

    assert to_dict(db_user) == to_dict(real_user)
