from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict

from src.common.enums import RuleType


class RuleResponse(BaseModel):
    id: int
    enabled: bool
    condition: dict[str, Any]
    cooldown_seconds: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class RuleCreate(BaseModel):
    type: RuleType
    config: dict[str, Any] = {}
    cooldown_seconds: int = 0
