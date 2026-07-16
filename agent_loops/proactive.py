"""Loop type 4: proactive.

Trigger: an event (no human present). A routine watches a channel and
spawns a workflow when something needs handling.
Termination: that workflow runs a triage agent, a fix agent, and a
reviewer who adversarially judges the work before the task closes -- the
reviewer's judgment is what closes each task, not a human or a clock.

Use this shape for standing responsibilities where nobody can predict what
will come in, only that something will.
"""
from __future__ import annotations

import queue
import threading
import time
from dataclasses import dataclass

from .llm import call_llm


@dataclass
class TaskOutcome:
    event: str
    triage: str
    fix: str
    review: str
    approved: bool


def triage_agent(event: str) -> str:
    return call_llm(f"Triage this incoming event and classify its urgency/type: {event}").text


def fix_agent(event: str, triage: str) -> str:
    return call_llm(f"Given triage result '{triage}', resolve this event: {event}").text


def reviewer_agent(event: str, fix: str) -> tuple[str, bool]:
    """Adversarial reviewer: judges the fix before the task is allowed to close."""
    verdict = call_llm(f"Adversarially critique this fix and say APPROVE or REJECT: {fix}")
    approved = "reject" not in verdict.text.lower()
    return verdict.text, approved


def handle_event(event: str) -> TaskOutcome:
    """The 3-stage sub-pipeline spawned per incoming event: triage -> fix -> adversarial review."""
    triage = triage_agent(event)
    fix = fix_agent(event, triage)
    review, approved = reviewer_agent(event, fix)
    return TaskOutcome(event=event, triage=triage, fix=fix, review=review, approved=approved)


def run_proactive_loop(
    event_source: "queue.Queue[str]",
    max_events: int | None = None,
    stop_sentinel: str = "__STOP__",
) -> list[TaskOutcome]:
    """Watches event_source and spawns handle_event() for each item.

    In production the "routine that watches a channel" would be a webhook
    handler / queue consumer / polling job; here event_source is any
    queue.Queue so both real and synthetic event streams work unchanged.
    """
    outcomes: list[TaskOutcome] = []
    seen = 0
    while max_events is None or seen < max_events:
        event = event_source.get()
        if event == stop_sentinel:
            break
        outcomes.append(handle_event(event))
        seen += 1
    return outcomes


def synthetic_event_source(events: list[str]) -> "queue.Queue[str]":
    """Convenience: builds a pre-filled queue for demos/tests. A real
    deployment would instead have a background thread/webhook *pushing*
    into this same queue as events arrive -- see background_producer()
    below for that shape."""
    q: "queue.Queue[str]" = queue.Queue()
    for e in events:
        q.put(e)
    return q


def background_producer(q: "queue.Queue[str]", events: list[str], delay: float = 0.0) -> threading.Thread:
    """Illustrates the real deployment shape: a producer thread pushes
    events as they happen while a separate consumer (run_proactive_loop)
    drains them concurrently. Not used by the default demo/tests (which use
    synthetic_event_source for determinism), but wired up and runnable --
    see examples/demo_all.py is intentionally kept deterministic, so this
    is exercised directly in tests instead."""

    def _produce() -> None:
        for e in events:
            time.sleep(delay)
            q.put(e)

    t = threading.Thread(target=_produce, daemon=True)
    t.start()
    return t


if __name__ == "__main__":  # pragma: no cover
    demo_events = synthetic_event_source(["CI failing on PR #42", "Disk usage alert on host-7"])
    for outcome in run_proactive_loop(demo_events, max_events=2):
        print(outcome)
