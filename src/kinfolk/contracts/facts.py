from datetime import UTC, datetime

from pydantic import BaseModel, Field


class Fact(BaseModel):
    claim: str
    quote: str
    url: str
    found_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
