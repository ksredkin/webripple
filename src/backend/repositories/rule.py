from sqlalchemy.ext.asyncio import AsyncSession

from src.backend.schemas.rule import RuleCreate
from src.common.db.models import Monitor, MonitorRule


class RuleRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create_many(
        self,
        monitor: Monitor,
        rules: list[RuleCreate],
    ) -> list[MonitorRule]:
        monitor_rules = [
            MonitorRule(
                monitor=monitor,
                condition={"type": rule.type.value, "config": rule.config},
                cooldown_seconds=rule.cooldown_seconds,
            )
            for rule in rules
        ]
        self.session.add_all(monitor_rules)
        await self.session.flush()
        return monitor_rules
