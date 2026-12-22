from typing import Any

from pydantic import BaseModel, Field


class BaseResponse(BaseModel):
    success: bool = True
    detail: dict[str, Any] = Field(default_factory=dict)
