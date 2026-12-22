from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.backend.repositories.rule import RuleRepository
from src.backend.schemas.rule import RuleCreate
from src.common.db.models import Monitor, MonitorRule, User
from src.common.enums import ProviderType, RuleType


async def test_create_many(db_session: async_sessionmaker[AsyncSession]) -> None:
    async with db_session() as session:
        user = User(max_id=1001)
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

        repository = RuleRepository(session)
        rules = await repository.create_many(
            monitor,
            [
                RuleCreate(
                    type=RuleType.CHANGED,
                    config={"selector": ".price"},
                    cooldown_seconds=30,
                ),
                RuleCreate(type=RuleType.CHANGED),
            ],
        )

        assert len(rules) == 2
        assert all(isinstance(rule, MonitorRule) for rule in rules)
        assert [rule.condition for rule in rules] == [
            {"type": "changed", "config": {"selector": ".price"}},
            {"type": "changed", "config": {}},
        ]
        assert [rule.cooldown_seconds for rule in rules] == [30, 0]
        assert all(rule.monitor_id == monitor.id for rule in rules)

        assert await repository.create_many(monitor, []) == []
