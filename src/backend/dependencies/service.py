from fastapi import Depends

from src.backend.dependencies.database import (
    get_monitor_repository,
    get_rule_repository,
)
from src.backend.repositories.monitor import MonitorRepository
from src.backend.repositories.rule import RuleRepository
from src.backend.services.monitor import MonitorService
from src.backend.services.rule import RuleService


def get_monitor_service(
    monitor_repository: MonitorRepository = Depends(get_monitor_repository),
    rule_repository: RuleRepository = Depends(get_rule_repository),
) -> MonitorService:
    return MonitorService(monitor_repository, rule_repository)


def get_rule_service(
    rule_repository: RuleRepository = Depends(get_rule_repository),
) -> RuleService:
    return RuleService(rule_repository)
