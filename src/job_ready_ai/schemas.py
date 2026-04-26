from __future__ import annotations

from pydantic import BaseModel, Field


class TaskRequest(BaseModel):
    objective: str = Field(min_length=10, max_length=4000)


class MemorySearchRequest(BaseModel):
    query: str = Field(min_length=2, max_length=1000)
    limit: int = Field(default=5, ge=1, le=20)

