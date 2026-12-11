import hashlib
from datetime import UTC, datetime

from pydantic import BaseModel, Field, computed_field


class Item(BaseModel):
    title: str = Field(min_length=1)
    link: str = Field(min_length=1)
    source: str
    summary: str = ""
    published: datetime | None = None
    fetched_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    @computed_field
    @property
    def id(self) -> str:
        return hashlib.sha256(self.link.encode()).hexdigest()[:16]
