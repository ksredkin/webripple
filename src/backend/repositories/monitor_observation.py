from datetime import datetime
from typing import Any

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from src.common.db.models import MonitorObservation
from src.common.enums import MonitorObservationStatus

NOT_SET = object()


class MonitorObservationRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(
        self,
        monitor_id: int,
        status: MonitorObservationStatus,
        value: str | None = None,
        error_message: str | None = None,
        checked_at: datetime | None = None,
    ) -> MonitorObservation:
        monitor_observation = MonitorObservation(
            monitor_id=monitor_id,
            status=status,
            value=value,
            error_message=error_message,
            checked_at=checked_at,
        )
        self.session.add(monitor_observation)
        await self.session.flush()
        await self.session.refresh(monitor_observation)
        return monitor_observation

    async def update(
        self,
        observation_id: int,
        new_status: MonitorObservationStatus | object = NOT_SET,
        new_value: str | None | object = NOT_SET,
        new_error_message: str | None | object = NOT_SET,
        new_checked_at: datetime | None | object = NOT_SET,
    ) -> MonitorObservation | None:
        values: dict[str, Any] = {}

        if new_status is not NOT_SET:
            values["status"] = new_status
        if new_value is not NOT_SET:
            values["value"] = new_value
        if new_error_message is not NOT_SET:
            values["error_message"] = new_error_message
        if new_checked_at is not NOT_SET:
            values["checked_at"] = new_checked_at

        if not values:
            result = await self.session.execute(
                select(MonitorObservation).where(
                    MonitorObservation.id == observation_id
                )
            )
            return result.scalar_one_or_none()

        stmt = (
            update(MonitorObservation)
            .where(MonitorObservation.id == observation_id)
            .values(**values)
            .returning(MonitorObservation)
        )
        result = await self.session.execute(stmt)
        await self.session.flush()
        return result.scalar_one_or_none()

    async def get_last_successful_observation(
        self, monitor_id: int
    ) -> MonitorObservation | None:
        result = await self.session.execute(
            select(MonitorObservation)
            .where(
                MonitorObservation.monitor_id == monitor_id,
                MonitorObservation.status == MonitorObservationStatus.SUCCESS,
            )
            .order_by(MonitorObservation.checked_at.desc())
            .limit(1)
        )
        return result.scalar_one_or_none()
