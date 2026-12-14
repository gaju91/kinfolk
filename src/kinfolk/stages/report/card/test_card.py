from kinfolk.contracts.checks import Problem
from kinfolk.contracts.contacts import Contact
from kinfolk.contracts.drafts import Draft, Sentence
from kinfolk.contracts.facts import Fact
from kinfolk.contracts.leads import Lead

from kinfolk.stages.report.card.card import card

LEAD = Lead(
    id="a1",
    verdict="yes",
    company="Ziina",
    country="UAE",
    reason="UAE fintech raised a Series B",
    source="Wamda",
    title="t",
    link="https://wamda.com/ziina",
    website="https://ziina.com",
    facts=[Fact(claim="Licensed.", quote="Licensed by the Central Bank of the UAE", url="https://ziina.com")],
    contacts=[Contact(kind="email", value="hello@ziina.com", owner="company", url="https://ziina.com/contact")],
    draft=Draft(
        lead_id="a1",
        sentences=[
            Sentence(text="Ziina is licensed by the Central Bank of the UAE.", sources=["F1"]),
            Sentence(text="Would a short call be useful?"),
        ],
    ),
)


def test_a_card_puts_the_message_in_a_copy_block_with_its_quote_and_contact():
    text = card(LEAD)

    assert text.startswith("🟢 <b>Ziina</b>")
    assert "<pre>Ziina is licensed by the Central Bank of the UAE. Would a short call be useful?</pre>" in text
    assert "“Licensed by the Central Bank of the UAE”" in text
    assert "hello@ziina.com" in text


def test_a_flagged_card_says_what_to_fix():
    problem = Problem(sentence="Ziina is licensed.", reason="the quote says something else")

    text = card(LEAD.model_copy(update={"problems": [problem]}))

    assert text.startswith("🟠")
    assert "Fix before sending" in text and "the quote says something else" in text


def test_text_from_websites_cannot_break_the_message_markup():
    lead = LEAD.model_copy(update={"company": "R&D <Labs>", "reason": "a < b"})

    text = card(lead)

    assert "<b>R&amp;D &lt;Labs&gt;</b>" in text and "a &lt; b" in text
