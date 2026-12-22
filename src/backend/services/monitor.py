from datetime import datetime
from typing import Any

from src.backend.repositories.monitor import NOT_SET, MonitorRepository
from src.backend.repositories.rule import RuleRepository
from src.backend.schemas.monitor import MonitorCreate
from src.common.core.exceptions import MonitorNotFoundError
from src.common.db.models import Monitor
from src.common.enums import ProviderType
from src.common.utils.logger import Logger

logger = Logger(__name__)


class MonitorService:
    def __init__(
        self,
        monitor_repository: MonitorRepository,
        rule_repository: RuleRepository,
    ) -> None:
        self.monitor_repository = monitor_repository
        self.rule_repository = rule_repository

    async def get_user_monitors(self, user_id: int) -> list[Monitor]:
        return await self.monitor_repository.get_user_monitors(user_id)

    async def create(self, user_id: int, monitor: MonitorCreate) -> Monitor:
        created_monitor = await self.monitor_repository.create(
            user_id,
            monitor.provider,
            monitor.source_url,
            monitor.interval_seconds,
            monitor.name,
            monitor.enabled,
            monitor.config,
        )
        await self.rule_repository.create_many(created_monitor, monitor.rules)
        return await self.monitor_repository.get_with_rules(created_monitor.id)

    async def get_pending(self) -> list[Monitor]:
        return await self.monitor_repository.get_pending()

    async def update(
        self,
        monitor_id: int,
        new_name: str | object | None = NOT_SET,
        new_provider: ProviderType | object = NOT_SET,
        new_source_url: str | object = NOT_SET,
        new_config: dict[str, Any] | object = NOT_SET,
        new_interval_seconds: int | object = NOT_SET,
        new_enabled: bool | object = NOT_SET,
        new_next_check_at: datetime | object | None = NOT_SET,
        new_last_check_at: datetime | object | None = NOT_SET,
    ) -> Monitor | None:
        return await self.monitor_repository.update(
            monitor_id=monitor_id,
            new_name=new_name,
            new_provider=new_provider,
            new_source_url=new_source_url,
            new_config=new_config,
            new_interval_seconds=new_interval_seconds,
            new_enabled=new_enabled,
            new_next_check_at=new_next_check_at,
            new_last_check_at=new_last_check_at,
        )

    async def delete(self, user_id: int, monitor_id: int) -> Monitor:
        monitor = await self.monitor_repository.delete(user_id, monitor_id)

        if not monitor:
            logger.info(f"Монитор с id {monitor_id} пользователя {user_id} не найден")
            raise MonitorNotFoundError("Монитор не найден.")

        logger.info(f"Монитор с id {monitor_id} пользователя {user_id} успешно удалён")
        return monitor
