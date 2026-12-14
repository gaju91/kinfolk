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


def test_a_card_shows_the_message_the_quote_behind_it_and_who_to_send_it_to():
    text = card(LEAD)

    assert "Ready to send" in text
    assert "Ziina is licensed by the Central Bank of the UAE. Would a short call be useful?" in text
    assert '- F1: "Licensed by the Central Bank of the UAE" (https://ziina.com)' in text
    assert "- email: hello@ziina.com (https://ziina.com/contact)" in text


def test_a_flagged_card_says_so_and_shows_why():
    problem = Problem(sentence="Ziina is licensed.", reason="the quote says something else")

    text = card(LEAD.model_copy(update={"problems": [problem]}))

    assert text.startswith("Ziina (UAE)\nFLAGGED")
    assert "the quote says something else" in text
