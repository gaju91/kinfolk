from pydantic import BaseModel


class Sentence(BaseModel):
    text: str
    # What the sentence rests on: "F3" for fact 3 of the lead, "news" for the funding news,
    # "me" for the sender's profile. Empty for a greeting or the ask.
    sources: list[str] = []


class Draft(BaseModel):
    lead_id: str
    sentences: list[Sentence]

    @property
    def text(self) -> str:
        return " ".join(sentence.text for sentence in self.sentences)
