import logging

import litellm

log = logging.getLogger(__name__)


class Llm:
    def __init__(self, api_key: str | None = None):
        self.api_key = api_key

    def ask(self, model: str, system: str, prompt: str, max_tokens: int = 2000) -> str:
        response = litellm.completion(
            model=model,
            max_tokens=max_tokens,
            api_key=self.api_key,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
        )
        assert isinstance(response, litellm.ModelResponse)

        usage = response.usage  # pyright: ignore[reportAttributeAccessIssue]
        log.info("%s: %d tokens in, %d out", model, usage.prompt_tokens, usage.completion_tokens)

        return response.choices[0].message.content or ""
