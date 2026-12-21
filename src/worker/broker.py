from taskiq import TaskiqScheduler
from taskiq.schedule_sources import LabelScheduleSource
from taskiq_redis import RedisStreamBroker

from src.common.core.settings import settings

broker = RedisStreamBroker(
    url=f"redis://{settings.redis_host}:{settings.redis_port}",
)

scheduler = TaskiqScheduler(
    broker=broker,
    sources=[LabelScheduleSource(broker)],
)
