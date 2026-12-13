from kinfolk.lib.llm import Llm

from kinfolk.stages.researcher.facts.extract import extract_facts

HTML = "<html><script>var x = 1;</script><body><h1>SILQ</h1><p>We are built for Saudi retailers.</p></body></html>"


class FakeLlm(Llm):
    def ask(self, model: str, system: str, prompt: str, max_tokens: int = 2000) -> str:
        return (
            '[{"claim": "SILQ serves Saudi retailers.", "quote": "built for Saudi retailers"},'
            ' {"claim": "SILQ has 500 staff.", "quote": "a team of 500 people"}]'
        )


def test_a_fact_whose_quote_is_not_on_the_page_is_dropped():
    facts = extract_facts(FakeLlm(), "any/model", "https://silq.sa", HTML)

    assert [f.claim for f in facts] == ["SILQ serves Saudi retailers."]
