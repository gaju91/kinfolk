from datetime import UTC, datetime
from typing import Literal

from pydantic import BaseModel, Field


class Lead(BaseModel):
    id: str
    verdict: Literal["yes", "maybe"]
    company: str | None = None
    country: str | None = None
    reason: str
    source: str
    title: str
    link: str
    summary: str = ""
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
