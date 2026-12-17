"""Thin LLM boundary.

Agents only depend on the `LLM` protocol, so tests swap in a fake and the provider
can change without touching agent code. Every call returns JSON that conforms to
a strict JSON schema (OpenAI Structured Outputs), so agents never parse free text.

`EscalatingLLM` wraps a light primary model and an optional heavier one: calls whose
output is unusable (or fails the agent's quality check) are retried once on the
heavier model, within a per-run escalation budget.
"""

import json
import logging
import threading
from collections.abc import Callable
from typing import Any, Protocol

log = logging.getLogger(__name__)

# Agent-supplied quality check: returns a problem description, or None if the output is fine.
Check = Callable[[dict[str, Any]], str | None]


class LLMError(RuntimeError):
    """The model call failed or returned something unusable."""


class APIError(LLMError):
    """The API could not be reached or returned an error status. A bigger model won't help."""


class BadOutputError(LLMError):
    """The model answered, but the output is unusable (truncated, empty, not JSON)."""


class FatalAPIError(RuntimeError):
    """Misconfiguration that every further call would hit too: bad key, no permission, unknown model.

    Deliberately *not* an LLMError: the orchestrator's fallbacks and graceful degradation catch
    LLMError, and must not keep making calls that are certain to fail. The run aborts instead.
    """


# HTTP statuses that mean "fix the configuration", not "try again or elsewhere".
_FATAL_STATUSES = {401: "authentication failed", 403: "permission denied", 404: "model or endpoint not found"}


class LLM(Protocol):
    def complete_json(
        self,
        *,
        name: str,
        system: str,
        user: str,
        schema: dict[str, Any],
        check: Check | None = None,
        upgrade: str | None = None,
    ) -> dict[str, Any]:
        """Run one completion whose output must match `schema`.

        Raises LLMError for per-call failures and FatalAPIError for misconfiguration.

        `check` is an optional quality check and `upgrade` an optional reason to use a heavier
        model from the start; implementations that cannot act on them may ignore them.
        """
        ...


class OpenAILLM:
    def __init__(self, api_key: str, model: str, timeout_s: float = 90.0, max_retries: int = 2):
        import openai  # imported lazily so tests never need the SDK configured

        self._openai = openai
        # The SDK already retries transient errors (429/5xx/timeouts) with backoff;
        # we don't add a second retry loop on top, to keep cost predictable.
        self._client = openai.OpenAI(api_key=api_key, timeout=timeout_s, max_retries=max_retries)
        self.model = model

    def complete_json(
        self,
        *,
        name: str,
        system: str,
        user: str,
        schema: dict[str, Any],
        check: Check | None = None,
        upgrade: str | None = None,
    ) -> dict[str, Any]:
        try:
            resp = self._client.responses.create(
                model=self.model,
                instructions=system,
                input=user,
                reasoning={"effort": "low"},
                text={"format": {"type": "json_schema", "name": name, "schema": schema, "strict": True}},
            )
        except self._openai.APIStatusError as exc:
            if exc.status_code in _FATAL_STATUSES:
                hint = _FATAL_STATUSES[exc.status_code]
                raise FatalAPIError(f"{hint} (model {self.model!r}): {exc.message}") from exc
            raise APIError(f"{name}: API call failed: {exc}") from exc
        except self._openai.APIError as exc:
            raise APIError(f"{name}: API call failed: {exc}") from exc

        if resp.usage:
            log.debug(
                "%s [%s]: %d input / %d output tokens",
                name,
                self.model,
                resp.usage.input_tokens,
                resp.usage.output_tokens,
            )
        if resp.status != "completed":
            raise BadOutputError(f"{name}: response {resp.status} ({resp.incomplete_details})")
        text = resp.output_text
        if not text:
            raise BadOutputError(f"{name}: empty response (possibly a refusal)")
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            raise BadOutputError(f"{name}: invalid JSON from model: {exc}") from exc
        if not isinstance(data, dict):
            raise BadOutputError(f"{name}: expected a JSON object, got {type(data).__name__}")
        return data


class EscalatingLLM:
    """Routes calls between a light primary model and an optional heavier `fallback` model.

    Two ways onto the heavier model, sharing one per-run budget (`max_escalations`):
    - Reactive: the primary model's output is unusable (BadOutputError) or fails the
      agent's quality check -> retry once on the heavier model.
    - Proactive: the caller passes `upgrade=<reason>` (the planner flagged the subtask as
      sensitive) -> start on the heavier model directly. There is nothing further to
      escalate to, so such a call is never retried.

    API errors are never escalated (the SDK already retried them; a bigger model won't help),
    and FatalAPIError (bad key/model) always propagates. Create one instance per run so the
    budget is per run. Thread-safe: specialists run concurrently. Without a fallback, or once
    the budget is spent, behaviour matches the plain primary model: bad output raises,
    quality problems are logged and the output is used as is.
    """

    def __init__(self, primary: LLM, fallback: LLM | None = None, max_escalations: int = 0):
        self.primary = primary
        self.fallback = fallback
        self._budget = max_escalations if fallback is not None else 0
        self._lock = threading.Lock()
        self.escalations: list[tuple[str, str]] = []  # (call name, reason), for reporting

    def complete_json(
        self,
        *,
        name: str,
        system: str,
        user: str,
        schema: dict[str, Any],
        check: Check | None = None,
        upgrade: str | None = None,
    ) -> dict[str, Any]:
        call: dict[str, Any] = {"name": name, "system": system, "user": user, "schema": schema}

        if upgrade is not None:
            if self.fallback is None:
                log.debug("%s: heavier model requested (%s) but escalation is off", name, upgrade)
            elif self._take_budget(name, f"planner requested heavier model: {upgrade}", verb="upgrading"):
                return self._call_fallback(call, check)

        try:
            data = self.primary.complete_json(**call)
        except BadOutputError as exc:
            if not self._take_budget(name, str(exc)):
                raise
            return self._call_fallback(call, check)

        problem = check(data) if check else None
        if problem is None:
            return data
        reason = f"{name}: quality check failed: {problem}"
        if not self._take_budget(name, reason):
            log.warning("%s (no escalation available; using output as is)", reason)
            return data
        return self._call_fallback(call, check)

    def _call_fallback(self, call: dict[str, Any], check: Check | None) -> dict[str, Any]:
        assert self.fallback is not None  # guaranteed by _take_budget
        data = self.fallback.complete_json(**call)
        problem = check(data) if check else None
        if problem is not None:
            log.warning(
                "%s: heavier model's output fails quality check too (%s); using it anyway", call["name"], problem
            )
        return data

    def _take_budget(self, name: str, reason: str, verb: str = "escalating") -> bool:
        if self.fallback is None:
            return False
        with self._lock:
            if self._budget <= 0:
                log.warning("escalation budget exhausted; not %s %s", verb, name)
                return False
            self._budget -= 1
            self.escalations.append((name, reason))
        log.warning("%s %s to heavier model: %s", verb, name, reason)
        return True
