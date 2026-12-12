from typing import Any
from pydantic import BaseModel, Field

class HardwareResult(BaseModel):
    category: str
    available: bool = True
    data: dict[str, Any] = Field(default_factory=dict)
    warnings: list[str] = Field(default_factory=list)
