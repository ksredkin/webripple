from redis import RedisError
from redis.asyncio import Redis

from src.common.redis.connection import r
from src.common.utils.logger import Logger

logger = Logger(__name__)


class CacheService:
    def __init__(self, redis: Redis = r) -> None:
        self.r = redis

    async def cache_image_token(self, name: str, token: str, ex: int = 86400) -> None:
        try:
            await self.r.set(f"images:{name}", token, ex=ex)
        except RedisError as e:
            logger.error(
                f"Произошла ошибка при записи ключа images:{name} из кэша: {e}"
            )

    async def get_cached_image_token(self, name: str) -> str | None:
        try:
            value = await self.r.get(f"images:{name}")
            if value is None:
                return None
            if not isinstance(value, str):
                await self.r.delete(f"images:{name}")
                return None
            return value
        except UnicodeDecodeError as e:
            logger.error(
                f"Ошибка декодирования ключа images:{name}, удаляем битые данные: {e}"
            )
            try:
                await self.r.delete(f"images:{name}")
            except RedisError:
                pass
            return None
        except RedisError as e:
            logger.error(
                f"Произошла ошибка при чтении ключа images:{name} из кэша: {e}"
            )
            return None
