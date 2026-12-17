"""Thin LLM boundary.

Agents only depend on the `LLM` protocol, so tests swap in a fake and the provider
can change without touching agent code. Every call returns JSON that conforms to
a strict JSON schema (OpenAI Structured Outputs), so agents never parse free text.
"""

import json
import logging
from typing import Any, Protocol

log = logging.getLogger(__name__)


class LLMError(RuntimeError):
    """The model call failed or returned something unusable."""


class LLM(Protocol):
    def complete_json(self, *, name: str, system: str, user: str, schema: dict[str, Any]) -> dict[str, Any]:
        """Run one completion whose output must match `schema`. Raises LLMError."""
        ...


class OpenAILLM:
    def __init__(self, api_key: str, model: str, timeout_s: float = 90.0, max_retries: int = 2):
        import openai  # imported lazily so tests never need the SDK configured

        self._openai = openai
        # The SDK already retries transient errors (429/5xx/timeouts) with backoff;
        # we don't add a second retry loop on top, to keep cost predictable.
        self._client = openai.OpenAI(api_key=api_key, timeout=timeout_s, max_retries=max_retries)
        self.model = model

    def complete_json(self, *, name: str, system: str, user: str, schema: dict[str, Any]) -> dict[str, Any]:
        try:
            resp = self._client.responses.create(
                model=self.model,
                instructions=system,
                input=user,
                reasoning={"effort": "low"},
                text={"format": {"type": "json_schema", "name": name, "schema": schema, "strict": True}},
            )
        except self._openai.APIError as exc:
            raise LLMError(f"{name}: API call failed: {exc}") from exc

        if resp.usage:
            log.debug("%s: %d input / %d output tokens", name, resp.usage.input_tokens, resp.usage.output_tokens)
        if resp.status != "completed":
            raise LLMError(f"{name}: response {resp.status} ({resp.incomplete_details})")
        text = resp.output_text
        if not text:
            raise LLMError(f"{name}: empty response (possibly a refusal)")
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            raise LLMError(f"{name}: invalid JSON from model: {exc}") from exc
        if not isinstance(data, dict):
            raise LLMError(f"{name}: expected a JSON object, got {type(data).__name__}")
        return data
