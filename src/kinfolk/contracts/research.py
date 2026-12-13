from typing import Literal

from pydantic import BaseModel

from kinfolk.contracts.contacts import Contact
from kinfolk.contracts.facts import Fact


class Research(BaseModel):
    lead_id: str
    website: str | None = None
    facts: list[Fact] = []
    contacts: list[Contact] = []
    pages_read: list[str] = []
    stopped_because: Literal["finished", "turn limit", "no site found"]
