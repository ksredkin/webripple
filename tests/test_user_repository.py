from pathlib import Path

from dotenv import load_dotenv

env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

import os  # noqa: E402

os.environ["DB_PORT"] = "5432"

from typing import Any  # noqa: E402

from sqlalchemy import insert, inspect, select  # noqa: E402
from sqlalchemy.ext.asyncio import (  # noqa: E402
    AsyncSession,
    async_sessionmaker,
)

from src.backend.repositories.user import UserRepository  # noqa: E402
from src.common.db.models import User  # noqa: E402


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


async def test_get_existing(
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
        user = await user_repo.get(real_user.id)
        assert user

    assert to_dict(real_user) == to_dict(user)


async def test_get_not_existing(
    db_session: async_sessionmaker[AsyncSession],
) -> None:
    async with db_session() as session:
        user_repo = UserRepository(session)
        user = await user_repo.get(999)
        assert user is None
