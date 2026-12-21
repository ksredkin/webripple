from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.backend.repositories.monitor import MonitorRepository
from src.backend.repositories.rule import RuleRepository
from src.backend.repositories.user import UserRepository
from src.common.db.connection import get_session


def get_user_repository(session: AsyncSession = Depends(get_session)) -> UserRepository:
    return UserRepository(session)


def get_monitor_repository(
    session: AsyncSession = Depends(get_session),
) -> MonitorRepository:
    return MonitorRepository(session)


def get_rule_repository(session: AsyncSession = Depends(get_session)) -> RuleRepository:
    return RuleRepository(session)
