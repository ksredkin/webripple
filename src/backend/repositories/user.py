from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from src.common.db.models import User


class UserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_or_create(self, max_id: int) -> User:
        result = await self.session.execute(
            (pg_insert(User).values(max_id=max_id))
            .on_conflict_do_nothing()
            .returning(User)
        )
        user = result.scalar_one_or_none()

        if not user:
            result = await self.session.execute(
                select(User).where(User.max_id == max_id)
            )
            user = result.scalar_one()

        return user

    async def get(self, user_id: int) -> User | None:
        result = await self.session.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()
