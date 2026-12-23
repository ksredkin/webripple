from datetime import datetime, timedelta, timezone

from httpx import HTTPStatusError, RequestError

from src.backend.repositories.monitor import MonitorRepository
from src.backend.repositories.monitor_observation import MonitorObservationRepository
from src.backend.repositories.outbox import OutboxRepository
from src.backend.repositories.rule import RuleRepository
from src.backend.services.monitor import MonitorService
from src.common.db.connection import get_session
from src.common.enums import MonitorObservationStatus, RuleType
from src.common.utils.logger import Logger
from src.worker.broker import broker
from src.worker.providers.registry import PROVIDERS

logger = Logger(__name__)


@broker.task(
    schedule=[
        {
            "cron": "* * * * *",
            "schedule_id": "process-monitors",
        }
    ],
)
async def process_monitors() -> None:
    logger.info("Проверка мониторов...")
    async with get_session() as session:
        outbox_repo = OutboxRepository(session)
        monitor_observation_repo = MonitorObservationRepository(session)
        monitor_repo = MonitorRepository(session)
        rule_repo = RuleRepository(session)
        monitor_service = MonitorService(monitor_repo, rule_repo)

        pending_monitors = await monitor_service.get_pending()

        for monitor in pending_monitors:
            if monitor.provider not in PROVIDERS:
                continue

            provider = PROVIDERS[monitor.provider]()

            last_observation = (
                await monitor_observation_repo.get_last_successful_observation(
                    monitor.id
                )
            )

            now = datetime.now(timezone.utc)
            try:
                current_value = await provider.fetch(monitor.source_url, monitor.config)
                observation = await monitor_observation_repo.create(
                    monitor.id,
                    MonitorObservationStatus.SUCCESS,
                    value=current_value,
                    checked_at=now,
                )
            except HTTPStatusError as e:
                observation = await monitor_observation_repo.create(
                    monitor.id,
                    MonitorObservationStatus.ERROR,
                    error_message=e.response.text,
                    checked_at=now,
                )
                continue
            except RequestError as e:
                observation = await monitor_observation_repo.create(
                    monitor.id,
                    MonitorObservationStatus.ERROR,
                    error_message=str(e),
                    checked_at=now,
                )
                continue
            finally:
                await monitor_service.update_check_times(
                    monitor.id,
                    next_check_at=now + timedelta(seconds=monitor.interval_seconds),
                    last_check_at=now,
                )

            if not last_observation or not monitor.rules:
                continue

            triggered_rules = []

            for rule in monitor.rules:
                try:
                    rule_type = RuleType(rule.condition["type"])
                except KeyError, ValueError:
                    logger.warning(
                        f"Неизвестный тип правила: {rule.condition.get('type')}"
                    )
                    continue

                match rule_type:
                    case RuleType.CHANGED:
                        triggered_rules.append(last_observation.value != current_value)

            if triggered_rules and all(triggered_rules):
                await outbox_repo.create(
                    user_id=monitor.user_id,
                    observation_id=observation.id,
                    event_type="html_changed",
                    payload={"name": monitor.name, "source_url": monitor.source_url},
                )
