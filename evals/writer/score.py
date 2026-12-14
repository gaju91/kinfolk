import re

from kinfolk.contracts.drafts import Draft

MIN_WORDS, MAX_WORDS = 50, 100
EMOJI = re.compile("[\U0001f000-\U0001faff☀-➿]")


def broken_rules(draft: Draft) -> list[str]:
    """The writing rules code can check without judgement. Empty means all are kept."""
    broken = []
    opening = next((s for s in draft.sentences if s.sources), None)

    if opening is None or not any(source.startswith("F") for source in opening.sources):
        broken.append("opening does not cite a website fact")

    words = len(draft.text.split())

    if not MIN_WORDS <= words <= MAX_WORDS:
        broken.append(f"{words} words")

    if "!" in draft.text or EMOJI.search(draft.text):
        broken.append("exclamation mark or emoji")

    return broken
