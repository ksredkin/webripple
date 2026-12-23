from fastapi import APIRouter, Depends

from src.backend.dependencies.auth import get_current_user
from src.backend.dependencies.service import get_rule_service
from src.backend.schemas.rule import RuleResponse, RuleUpdate
from src.backend.services.rule import RuleService
from src.common.db.models import MonitorRule, User
from src.common.utils.logger import Logger

rule_router = APIRouter(prefix="/rules")
logger = Logger(__name__)


@rule_router.put("/{rule_id}", response_model=RuleResponse)
async def update_rule(
    rule_id: int,
    rule: RuleUpdate,
    current_user: User = Depends(get_current_user),
    rule_service: RuleService = Depends(get_rule_service),
) -> MonitorRule:
    logger.info(
        f"Пользователь {current_user.id} начал обновление правила с id {rule_id}"
    )
    return await rule_service.update(current_user.id, rule_id, rule)
