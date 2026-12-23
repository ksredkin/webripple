from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, model_validator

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


class MonitorUpdate(BaseModel):
    name: str | None = None
    provider: ProviderType | None = None
    source_url: str | None = None
    interval_seconds: int | None = Field(default=None, ge=300)
    enabled: bool | None = None
    config: dict[str, Any] | None = None

    @model_validator(mode="before")
    @classmethod
    def reject_null_values(cls, values: Any) -> Any:
        if isinstance(values, dict):
            null_fields = [field for field, value in values.items() if value is None]
            if null_fields:
                raise ValueError(f"Fields cannot be null: {', '.join(null_fields)}")
        return values
