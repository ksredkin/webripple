from datetime import datetime

from src.backend.repositories.monitor import MonitorRepository
from src.backend.repositories.rule import RuleRepository
from src.backend.schemas.monitor import MonitorCreate, MonitorUpdate
from src.common.core.exceptions import MonitorNotFoundError
from src.common.db.models import Monitor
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
        user_id: int,
        monitor_id: int,
        monitor: MonitorUpdate,
    ) -> Monitor:
        updated_monitor = await self.monitor_repository.update(
            monitor_id=monitor_id,
            user_id=user_id,
            **{
                f"new_{field}": value
                for field, value in monitor.model_dump(exclude_unset=True).items()
            },
        )
        if not updated_monitor:
            logger.info(f"Монитор с id {monitor_id} пользователя {user_id} не найден")
            raise MonitorNotFoundError("Монитор не найден.")

        return await self.monitor_repository.get_with_rules(monitor_id)

    async def update_check_times(
        self,
        monitor_id: int,
        next_check_at: datetime,
        last_check_at: datetime,
    ) -> Monitor | None:
        return await self.monitor_repository.update(
            monitor_id=monitor_id,
            new_next_check_at=next_check_at,
            new_last_check_at=last_check_at,
        )

    async def delete(self, user_id: int, monitor_id: int) -> Monitor:
        monitor = await self.monitor_repository.delete(user_id, monitor_id)

        if not monitor:
            logger.info(f"Монитор с id {monitor_id} пользователя {user_id} не найден")
            raise MonitorNotFoundError("Монитор не найден.")

        logger.info(f"Монитор с id {monitor_id} пользователя {user_id} успешно удалён")
        return monitor
