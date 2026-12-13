from pydantic import BaseModel


class Problem(BaseModel):
    sentence: str
    reason: str


class Check(BaseModel):
    lead_id: str
    problems: list[Problem]

    @property
    def passed(self) -> bool:
        return not self.problems
