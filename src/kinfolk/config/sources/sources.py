from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, HttpUrl


class Source(BaseModel):
    name: str
    type: Literal["rss"]
    url: HttpUrl


class SourceConfig(BaseModel):
    sources: list[Source]


DEFAULT_PATH = Path(__file__).parent / "sources.yml"


def load_sources(path: Path = DEFAULT_PATH) -> SourceConfig:
    data = yaml.safe_load(path.read_text())
    return SourceConfig.model_validate(data)
