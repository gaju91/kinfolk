from datetime import UTC, datetime
from typing import Literal

from pydantic import BaseModel, Field

from kinfolk.contracts.contacts import Contact
from kinfolk.contracts.facts import Fact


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

    # Filled in by the researcher.
    website: str | None = None
    facts: list[Fact] = []
    contacts: list[Contact] = []
