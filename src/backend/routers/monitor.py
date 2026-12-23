from fastapi import APIRouter, Depends

from src.backend.dependencies.auth import get_current_user
from src.backend.dependencies.service import get_monitor_service
from src.backend.schemas.monitor import MonitorCreate, MonitorResponse, MonitorUpdate
from src.backend.services.monitor import MonitorService
from src.common.db.models import Monitor, User
from src.common.utils.logger import Logger

monitor_router = APIRouter(prefix="/monitors")
logger = Logger(__name__)


@monitor_router.get("/", response_model=list[MonitorResponse])
async def get_monitors(
    current_user: User = Depends(get_current_user),
    monitor_service: MonitorService = Depends(get_monitor_service),
) -> list[Monitor]:
    logger.info(f"Пользователь {current_user.id} получил список своих мониторов")
    return await monitor_service.get_user_monitors(current_user.id)


@monitor_router.post("/", response_model=MonitorResponse, status_code=201)
async def create_monitor(
    monitor: MonitorCreate,
    current_user: User = Depends(get_current_user),
    monitor_service: MonitorService = Depends(get_monitor_service),
) -> Monitor:
    logger.info(f"Пользователь {current_user.id} создал новый монитор")
    return await monitor_service.create(current_user.id, monitor)


@monitor_router.delete("/{monitor_id}", response_model=MonitorResponse)
async def delete_monitor(
    monitor_id: int,
    current_user: User = Depends(get_current_user),
    monitor_service: MonitorService = Depends(get_monitor_service),
) -> Monitor:
    logger.info(
        f"Пользователь {current_user.id} начал удаление монитора с id {monitor_id}"
    )
    return await monitor_service.delete(current_user.id, monitor_id)


@monitor_router.put("/{monitor_id}", response_model=MonitorResponse)
async def update_monitor(
    monitor_id: int,
    monitor: MonitorUpdate,
    current_user: User = Depends(get_current_user),
    monitor_service: MonitorService = Depends(get_monitor_service),
) -> Monitor:
    logger.info(
        f"Пользователь {current_user.id} начал обновление монитора с id {monitor_id}"
    )
    return await monitor_service.update(current_user.id, monitor_id, monitor)
