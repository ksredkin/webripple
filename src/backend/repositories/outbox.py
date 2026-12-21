from datetime import datetime, timezone
from typing import Any

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from src.common.db.models import Outbox
from src.common.enums import OutboxStatus

NOT_SET = object()


class OutboxRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(
        self,
        user_id: int,
        observation_id: int,
        event_type: str,
        payload: dict[str, Any] = {},
        status: OutboxStatus = OutboxStatus.PENDING,
        attempts: int = 1,
    ) -> Outbox:
        monitor_observation = Outbox(
            user_id=user_id,
            observation_id=observation_id,
            event_type=event_type,
            payload=payload,
            status=status,
            attempts=attempts,
        )
        self.session.add(monitor_observation)
        await self.session.flush()
        await self.session.refresh(monitor_observation)
        return monitor_observation

    async def update(
        self,
        outbox_id: int,
        new_observation_id: int | None | Any = NOT_SET,
        new_event_type: str | Any = NOT_SET,
        new_payload: dict[str, Any] | Any = NOT_SET,
        new_status: OutboxStatus | Any = NOT_SET,
        new_attempts: int | Any = NOT_SET,
        new_available_at: datetime | Any = NOT_SET,
        new_sent_at: datetime | None | Any = NOT_SET,
        new_last_error: str | None | Any = NOT_SET,
    ) -> Outbox | None:
        values: dict[str, Any] = {}

        if new_observation_id is not NOT_SET:
            values["observation_id"] = new_observation_id
        if new_event_type is not NOT_SET:
            values["event_type"] = new_event_type
        if new_payload is not NOT_SET:
            values["payload"] = new_payload
        if new_status is not NOT_SET:
            values["status"] = new_status
        if new_attempts is not NOT_SET:
            values["attempts"] = new_attempts
        if new_available_at is not NOT_SET:
            values["available_at"] = new_available_at
        if new_sent_at is not NOT_SET:
            values["sent_at"] = new_sent_at
        if new_last_error is not NOT_SET:
            values["last_error"] = new_last_error

        if not values:
            result = await self.session.execute(
                select(Outbox).where(Outbox.id == outbox_id)
            )
            return result.scalar_one_or_none()

        stmt = (
            update(Outbox)
            .where(Outbox.id == outbox_id)
            .values(**values)
            .returning(Outbox)
        )
        result = await self.session.execute(stmt)
        await self.session.flush()
        return result.scalar_one_or_none()

    async def get_pending(self) -> list[Outbox]:
        now = datetime.now(timezone.utc)
        result = await self.session.execute(
            select(Outbox).where(
                Outbox.status == OutboxStatus.PENDING, Outbox.available_at <= now
            )
        )
        return list(result.scalars())
