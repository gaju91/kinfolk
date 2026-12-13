import json
import logging
from typing import Literal

from kinfolk.contracts.research import Research

from kinfolk.lib.http.fetcher import Fetcher
from kinfolk.lib.llm import Llm

from kinfolk.stages.researcher.agent.prompt import SYSTEM_PROMPT
from kinfolk.stages.researcher.agent.tools import TOOLS, ResearchTools

log = logging.getLogger(__name__)

MAX_TURNS = 8


def research_company(
    llm: Llm, model: str, fetcher: Fetcher, lead_id: str, company: str, website: str
) -> Research:
    tools = ResearchTools(fetcher, website)
    messages = [{"role": "user", "content": f"Company: {company}\nHomepage: {website}"}]
    stopped_because: Literal["finished", "turn limit"] = "turn limit"

    for _ in range(MAX_TURNS):
        reply = llm.ask(model, SYSTEM_PROMPT, messages, TOOLS)
        messages.append(reply.model_dump(exclude_none=True))

        if not reply.tool_calls:
            stopped_because = "finished"
            break

        done = False

        for call in reply.tool_calls:
            if call.function.name == "finish":
                done = True
                result = "Done."
            else:
                args = json.loads(call.function.arguments)
                result = tools.run(call.function.name, args)
                log.info("%s: %s -> %s", company, call.function.name, result[:60])

            messages.append({"role": "tool", "tool_call_id": call.id, "content": result})

        if done:
            stopped_because = "finished"
            break

    return Research(
        lead_id=lead_id,
        website=website,
        facts=tools.facts,
        contacts=tools.contacts,
        pages_read=tools.pages_read,
        stopped_because=stopped_because,
    )
