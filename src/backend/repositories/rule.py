from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.backend.schemas.rule import RuleCreate
from src.common.db.models import Monitor, MonitorRule
from src.common.enums import RuleType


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

    async def update(
        self,
        user_id: int,
        rule_id: int,
        *,
        new_type: RuleType | None = None,
        new_config: dict[str, Any] | None = None,
        new_enabled: bool | None = None,
        new_cooldown_seconds: int | None = None,
    ) -> MonitorRule | None:
        result = await self.session.execute(
            select(MonitorRule)
            .join(Monitor)
            .where(
                MonitorRule.id == rule_id,
                Monitor.user_id == user_id,
            )
        )
        rule = result.scalar_one_or_none()
        if rule is None:
            return None

        if new_type is not None or new_config is not None:
            condition = dict(rule.condition)
            if new_type is not None:
                condition["type"] = new_type.value
            if new_config is not None:
                condition["config"] = new_config
            rule.condition = condition
        if new_enabled is not None:
            rule.enabled = new_enabled
        if new_cooldown_seconds is not None:
            rule.cooldown_seconds = new_cooldown_seconds

        await self.session.flush()
        return rule
