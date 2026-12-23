from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, model_validator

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


class RuleUpdate(BaseModel):
    type: RuleType | None = None
    config: dict[str, Any] | None = None
    enabled: bool | None = None
    cooldown_seconds: int | None = Field(default=None, ge=0)

    @model_validator(mode="before")
    @classmethod
    def reject_null_values(cls, values: Any) -> Any:
        if isinstance(values, dict):
            null_fields = [field for field, value in values.items() if value is None]
            if null_fields:
                raise ValueError(f"Fields cannot be null: {', '.join(null_fields)}")
        return values
