from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from src.backend.schemas.rule import RuleCreate, RuleResponse
from src.common.enums import ProviderType


class MonitorResponse(BaseModel):
    id: int
    name: str
    provider: ProviderType
    source_url: str
    config: dict[str, Any]
    interval_seconds: int
    enabled: bool
    created_at: datetime
    rules: list[RuleResponse]

    model_config = ConfigDict(from_attributes=True)


class MonitorCreate(BaseModel):
    name: str | None = None
    provider: ProviderType
    source_url: str
    interval_seconds: int = Field(default=900, ge=300)
    enabled: bool = True
    config: dict[str, Any] = {}
    rules: list[RuleCreate] = Field(min_length=1)
