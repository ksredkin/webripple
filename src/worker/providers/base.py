from abc import ABC, abstractmethod
from typing import Any


class BaseProvider(ABC):
    @abstractmethod
    async def fetch(self, url: str, config: dict[str, Any]) -> str:
        pass
