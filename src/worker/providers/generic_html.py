from typing import Any

from httpx import AsyncClient

from src.worker.providers.base import BaseProvider


class GenericHTMLProvider(BaseProvider):
    async def fetch(self, url: str, config: dict[str, Any]) -> str:
        async with AsyncClient(timeout=10) as client:
            response = await client.get(url)
            response.raise_for_status()

            return response.text
