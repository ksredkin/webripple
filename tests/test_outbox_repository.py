from datetime import datetime, timedelta, timezone

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.backend.repositories.outbox import OutboxRepository
from src.common.db.models import Monitor, MonitorObservation, User
from src.common.enums import (
    MonitorObservationStatus,
    OutboxStatus,
    ProviderType,
)


async def test_create(db_session: async_sessionmaker[AsyncSession]) -> None:
    async with db_session() as session:
        user = User(max_id=1002)
        session.add(user)
        await session.flush()
        monitor = Monitor(
            user_id=user.id,
            name="Example",
            provider=ProviderType.GENERIC_HTML,
            source_url="https://example.com",
            config={},
            interval_seconds=600,
        )
        session.add(monitor)
        await session.flush()
        observation = MonitorObservation(
            monitor_id=monitor.id,
            status=MonitorObservationStatus.SUCCESS,
            value="new value",
        )
        session.add(observation)
        await session.flush()

        repository = OutboxRepository(session)
        default_message = await repository.create(
            user_id=user.id,
            observation_id=observation.id,
            event_type="monitor.changed",
        )
        custom_message = await repository.create(
            user_id=user.id,
            observation_id=observation.id,
            event_type="monitor.failed",
            payload={"reason": "timeout"},
            status=OutboxStatus.PROCESSING,
            attempts=3,
        )

        assert default_message.id is not None
        assert default_message.payload == {}
        assert default_message.status == OutboxStatus.PENDING
        assert default_message.attempts == 1
        assert custom_message.payload == {"reason": "timeout"}
        assert custom_message.status == OutboxStatus.PROCESSING
        assert custom_message.attempts == 3


async def test_update(db_session: async_sessionmaker[AsyncSession]) -> None:
    async with db_session() as session:
        user = User(max_id=1003)
        session.add(user)
        await session.flush()
        monitor = Monitor(
            user_id=user.id,
            name="Example",
            provider=ProviderType.GENERIC_HTML,
            source_url="https://example.com",
            config={},
            interval_seconds=600,
        )
        session.add(monitor)
        await session.flush()
        observation = MonitorObservation(
            monitor_id=monitor.id,
            status=MonitorObservationStatus.SUCCESS,
        )
        session.add(observation)
        await session.flush()
        repository = OutboxRepository(session)
        message = await repository.create(
            user_id=user.id,
            observation_id=observation.id,
            event_type="monitor.changed",
        )

        available_at = datetime(2026, 12, 22, 10, 0, tzinfo=timezone.utc)
        sent_at = datetime(2026, 12, 22, 10, 5, tzinfo=timezone.utc)
        updated = await repository.update(
            message.id,
            new_observation_id=None,
            new_event_type="monitor.sent",
            new_payload={"delivered": True},
            new_status=OutboxStatus.SENT,
            new_attempts=4,
            new_available_at=available_at,
            new_sent_at=sent_at,
            new_last_error=None,
        )

        assert updated is not None
        assert updated.observation_id is None
        assert updated.event_type == "monitor.sent"
        assert updated.payload == {"delivered": True}
        assert updated.status == OutboxStatus.SENT
        assert updated.attempts == 4
        assert updated.available_at == available_at
        assert updated.sent_at == sent_at
        assert updated.last_error is None

        unchanged = await repository.update(message.id)
        assert unchanged is not None
        assert unchanged.id == message.id
        assert await repository.update(999999) is None
        assert await repository.update(999999, new_attempts=5) is None


async def test_get_pending(db_session: async_sessionmaker[AsyncSession]) -> None:
    async with db_session() as session:
        user = User(max_id=1004)
        session.add(user)
        await session.flush()
        monitor = Monitor(
            user_id=user.id,
            name="Example",
            provider=ProviderType.GENERIC_HTML,
            source_url="https://example.com",
            config={},
            interval_seconds=600,
        )
        session.add(monitor)
        await session.flush()
        observation = MonitorObservation(
            monitor_id=monitor.id,
            status=MonitorObservationStatus.SUCCESS,
        )
        session.add(observation)
        await session.flush()
        repository = OutboxRepository(session)

        due_message = await repository.create(user.id, observation.id, "monitor.due")
        future_message = await repository.create(
            user.id, observation.id, "monitor.future"
        )
        await repository.update(
            future_message.id,
            new_available_at=datetime.now(timezone.utc) + timedelta(days=1),
        )
        await repository.create(
            user.id,
            observation.id,
            "monitor.processing",
            status=OutboxStatus.PROCESSING,
        )

        pending = await repository.get_pending()

        assert [message.id for message in pending] == [due_message.id]
