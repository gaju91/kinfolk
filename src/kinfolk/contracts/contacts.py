from typing import Literal

from pydantic import BaseModel


class Contact(BaseModel):
    kind: Literal["email", "phone", "whatsapp", "linkedin", "x", "contact_form", "other"]
    value: str
    owner: Literal["company", "person"]
    person: str | None = None
    url: str
