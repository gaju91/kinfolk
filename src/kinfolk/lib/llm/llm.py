import logging
from typing import Any

import litellm

log = logging.getLogger(__name__)


class Llm:
    def __init__(self, api_key: str | None = None):
        self.api_key = api_key

    def ask(
        self,
        model: str,
        system: str,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None = None,
        max_tokens: int = 2000,
    ) -> Any:
        """One turn with the model. Returns its message: `content` is the text, and
        `tool_calls` lists any tools it asked for (empty when it just replied)."""
        response = litellm.completion(
            model=model,
            max_tokens=max_tokens,
            api_key=self.api_key,
            messages=[{"role": "system", "content": system}, *messages],
            tools=tools,
        )
        assert isinstance(response, litellm.ModelResponse)

        usage = response.usage  # pyright: ignore[reportAttributeAccessIssue]
        log.info("%s: %d tokens in, %d out", model, usage.prompt_tokens, usage.completion_tokens)

        return response.choices[0].message
