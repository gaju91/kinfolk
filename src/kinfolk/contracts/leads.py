from datetime import UTC, datetime
from typing import Literal

from pydantic import BaseModel, Field

from kinfolk.contracts.contacts import Contact
from kinfolk.contracts.facts import Fact

# The start of the funding news is enough to say why now; the full article would pull a
# draft away from the website facts.
NEWS_CHARS = 600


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

    @property
    def news(self) -> str:
        return self.summary[:NEWS_CHARS]
