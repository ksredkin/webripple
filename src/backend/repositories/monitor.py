from datetime import datetime, timezone
from typing import Any

from sqlalchemy import delete, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.common.db.models import Monitor
from src.common.enums import ProviderType

NOT_SET = object()


class MonitorRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_user_monitors(self, user_id: int) -> list[Monitor]:
        result = await self.session.execute(
            select(Monitor)
            .where(Monitor.user_id == user_id)
            .options(selectinload(Monitor.rules))
        )
        return list(result.scalars())

    async def get_with_rules(self, monitor_id: int) -> Monitor:
        result = await self.session.execute(
            select(Monitor)
            .where(Monitor.id == monitor_id)
            .options(selectinload(Monitor.rules))
        )
        return result.scalar_one()

    async def create(
        self,
        user_id: int,
        provider: ProviderType,
        source_url: str,
        interval_seconds: int,
        name: str | None = None,
        enabled: bool = True,
        config: dict[str, Any] = {},
    ) -> Monitor:
        monitor = Monitor(
            user_id=user_id,
            provider=provider,
            source_url=source_url,
            interval_seconds=interval_seconds,
            enabled=enabled,
            config=config,
            name=name if name else source_url,
        )
        self.session.add(monitor)
        await self.session.flush()
        await self.session.refresh(monitor)
        return monitor

    async def get_pending(self) -> list[Monitor]:
        result = await self.session.execute(
            select(Monitor)
            .where(
                Monitor.enabled.is_(True),
                Monitor.next_check_at <= datetime.now(timezone.utc),
            )
            .options(selectinload(Monitor.rules), selectinload(Monitor.observations))
        )
        return list(result.scalars())

    async def update(
        self,
        monitor_id: int,
        new_name: str | None | object = NOT_SET,
        new_provider: ProviderType | object = NOT_SET,
        new_source_url: str | object = NOT_SET,
        new_config: dict[str, Any] | object = NOT_SET,
        new_interval_seconds: int | object = NOT_SET,
        new_enabled: bool | object = NOT_SET,
        new_next_check_at: datetime | None | object = NOT_SET,
        new_last_check_at: datetime | None | object = NOT_SET,
        user_id: int | None = None,
    ) -> Monitor | None:
        values: dict[str, Any] = {}
        conditions = [Monitor.id == monitor_id]

        if user_id is not None:
            conditions.append(Monitor.user_id == user_id)

        if new_name is not NOT_SET:
            values["name"] = new_name
        if new_provider is not NOT_SET:
            values["provider"] = new_provider
        if new_source_url is not NOT_SET:
            values["source_url"] = new_source_url
        if new_config is not NOT_SET:
            values["config"] = new_config
        if new_interval_seconds is not NOT_SET:
            values["interval_seconds"] = new_interval_seconds
        if new_enabled is not NOT_SET:
            values["enabled"] = new_enabled
        if new_next_check_at is not NOT_SET:
            values["next_check_at"] = new_next_check_at
        if new_last_check_at is not NOT_SET:
            values["last_check_at"] = new_last_check_at

        if not values:
            result = await self.session.execute(select(Monitor).where(*conditions))
            return result.scalar_one_or_none()

        stmt = update(Monitor).where(*conditions).values(**values).returning(Monitor)
        result = await self.session.execute(stmt)
        await self.session.flush()
        return result.scalar_one_or_none()

    async def delete(self, user_id: int, monitor_id: int) -> Monitor | None:
        result = await self.session.execute(
            delete(Monitor)
            .where(Monitor.id == monitor_id, Monitor.user_id == user_id)
            .options(selectinload(Monitor.rules))
            .returning(Monitor)
        )
        return result.scalar_one_or_none()
