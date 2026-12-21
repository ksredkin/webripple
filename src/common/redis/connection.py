from redis.asyncio import Redis

from src.common.core.settings import settings

if settings.redis_host is None:
    raise RuntimeError("REDIS_HOST не установлен в переменных среды")

if settings.redis_port is None:
    raise RuntimeError("REDIS_PORT не установлен в переменных среды")

r = Redis(host=settings.redis_host, port=settings.redis_port, decode_responses=True)
