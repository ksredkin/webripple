from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.backend.repositories.monitor_observation import (
    MonitorObservationRepository,
)
from src.common.db.models import Monitor, User
from src.common.enums import MonitorObservationStatus, ProviderType


async def test_create(db_session: async_sessionmaker[AsyncSession]) -> None:
    async with db_session() as session:
        user = User(max_id=1005)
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

        checked_at = datetime(2026, 12, 22, 10, 0, tzinfo=timezone.utc)
        repository = MonitorObservationRepository(session)
        observation = await repository.create(
            monitor_id=monitor.id,
            status=MonitorObservationStatus.ERROR,
            value=None,
            error_message="Request failed",
            checked_at=checked_at,
        )

        assert observation.id is not None
        assert observation.monitor_id == monitor.id
        assert observation.status == MonitorObservationStatus.ERROR
        assert observation.value is None
        assert observation.error_message == "Request failed"
        assert observation.checked_at == checked_at


async def test_update(db_session: async_sessionmaker[AsyncSession]) -> None:
    async with db_session() as session:
        user = User(max_id=1006)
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
        repository = MonitorObservationRepository(session)
        observation = await repository.create(
            monitor_id=monitor.id,
            status=MonitorObservationStatus.ERROR,
            value="old value",
            error_message="old error",
        )
        checked_at = datetime(2026, 12, 22, 10, 0, tzinfo=timezone.utc)

        updated = await repository.update(
            observation.id,
            new_status=MonitorObservationStatus.SUCCESS,
            new_value=None,
            new_error_message=None,
            new_checked_at=checked_at,
        )

        assert updated is not None
        assert updated.status == MonitorObservationStatus.SUCCESS
        assert updated.value is None
        assert updated.error_message is None
        assert updated.checked_at == checked_at

        unchanged = await repository.update(observation.id)
        assert unchanged is not None
        assert unchanged.id == observation.id
        assert await repository.update(999999) is None
        assert await repository.update(999999, new_value="not found") is None


async def test_get_last_successful_observation(
    db_session: async_sessionmaker[AsyncSession],
) -> None:
    async with db_session() as session:
        user = User(max_id=1007)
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
        repository = MonitorObservationRepository(session)
        first_success = await repository.create(
            monitor.id,
            MonitorObservationStatus.SUCCESS,
            checked_at=datetime(2026, 12, 20, tzinfo=timezone.utc),
        )
        await repository.create(
            monitor.id,
            MonitorObservationStatus.ERROR,
            checked_at=datetime(2026, 12, 22, tzinfo=timezone.utc),
        )
        latest_success = await repository.create(
            monitor.id,
            MonitorObservationStatus.SUCCESS,
            checked_at=datetime(2026, 12, 21, tzinfo=timezone.utc),
        )

        result = await repository.get_last_successful_observation(monitor.id)
        assert result is not None
        assert result.id == latest_success.id
        assert result.id != first_success.id
        assert await repository.get_last_successful_observation(999999) is None
