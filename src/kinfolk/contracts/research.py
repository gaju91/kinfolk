from typing import Literal

from pydantic import BaseModel

from kinfolk.contracts.facts import Fact


class Contact(BaseModel):
    kind: Literal["email", "phone", "whatsapp", "linkedin", "x", "contact_form", "other"]
    value: str
    owner: Literal["company", "person"]
    person: str | None = None
    url: str


class Research(BaseModel):
    lead_id: str
    website: str | None = None
    facts: list[Fact] = []
    contacts: list[Contact] = []
    pages_read: list[str] = []
    stopped_because: Literal["finished", "turn limit", "no site found"]
