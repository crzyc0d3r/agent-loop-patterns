"""Pluggable "brain" call used by every loop demo in this project.

By default this returns deterministic, canned responses so the demos run
offline with zero setup and zero API cost. Set ANTHROPIC_API_KEY to route
calls through the real Anthropic API instead -- useful once you want to see
the loops driven by an actual model rather than a stub.
"""
from __future__ import annotations

import json
import os
import urllib.request
from dataclasses import dataclass


@dataclass
class LLMResponse:
    text: str
    source: str  # "stub" or "anthropic"


def _stub_response(prompt: str) -> str:
    """Deterministic offline stand-in for a real model call.

    Real usage would swap this out entirely; it exists so every loop in
    this repo can run in CI / sandboxes with no network access and no key.
    """
    lowered = prompt.lower()
    if "score" in lowered or "evaluate" in lowered or "critique" in lowered:
        # crude deterministic "evaluation" text, used by the goal-based
        # and proactive loops' evaluator/reviewer steps.
        return "SCORE: " + str(min(100, 40 + 15 * (hash(prompt) % 5)))
    return f"[stub-response] handled: {prompt[:80]}"


def _anthropic_response(prompt: str, api_key: str) -> str:
    body = json.dumps(
        {
            "model": "claude-3-5-haiku-latest",
            "max_tokens": 256,
            "messages": [{"role": "user", "content": prompt}],
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=body,
        headers={
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    return payload["content"][0]["text"]


def call_llm(prompt: str) -> LLMResponse:
    """Single entry point every loop uses to "think."

    Swap-in point: point this at any model provider you like. Only ever
    reads ANTHROPIC_API_KEY from the environment; never hardcode a key.
    """
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if api_key:
        try:
            return LLMResponse(text=_anthropic_response(prompt, api_key), source="anthropic")
        except Exception as exc:  # pragma: no cover - network dependent
            return LLMResponse(
                text=f"[anthropic-error: {exc}] falling back to stub -- {_stub_response(prompt)}",
                source="stub",
            )
    return LLMResponse(text=_stub_response(prompt), source="stub")
