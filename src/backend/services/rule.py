from src.backend.repositories.rule import RuleRepository
from src.backend.schemas.rule import RuleUpdate
from src.common.core.exceptions import RuleNotFoundError
from src.common.db.models import MonitorRule
from src.common.utils.logger import Logger

logger = Logger(__name__)


class RuleService:
    def __init__(self, rule_repository: RuleRepository) -> None:
        self.rule_repository = rule_repository

    async def update(
        self,
        user_id: int,
        rule_id: int,
        rule: RuleUpdate,
    ) -> MonitorRule:
        updated_rule = await self.rule_repository.update(
            user_id=user_id,
            rule_id=rule_id,
            **{
                f"new_{field}": value
                for field, value in rule.model_dump(exclude_unset=True).items()
            },
        )
        if updated_rule is None:
            logger.info(f"Правило с id {rule_id} пользователя {user_id} не найдено")
            raise RuleNotFoundError("Правило не найдено.")
        return updated_rule
