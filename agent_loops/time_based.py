"""Loop type 3: time-based.

Trigger: a clock / interval.
Repetition: an interval fires, the agent runs a FIXED prompt (e.g. "check
the PR, fix CI"), then waits for the next tick. Nothing about the task
changes between ticks -- only the timing repeats.

Use this shape for recurring work where the task is known in advance and
only the timing repeats. (In production you'd run this under a local,
cron-like interval, or a persistent scheduler so it survives a closed
laptop -- this module models the control-flow, not the deployment
mechanism.)
"""
from __future__ import annotations

import time
from dataclasses import dataclass


@dataclass
class TickResult:
    tick: int
    response: str


def run_time_loop(fixed_prompt: str, interval_seconds: float, max_ticks: int | None = None) -> list[TickResult]:
    """Fires `fixed_prompt` every `interval_seconds`.

    max_ticks bounds the loop for demos/tests; omit it (None) to run
    forever, matching the real "keeps firing on a timer" behavior.
    """
    from .llm import call_llm  # local import keeps this module import-cheap

    results: list[TickResult] = []
    tick = 0
    while max_ticks is None or tick < max_ticks:
        tick += 1
        response = call_llm(fixed_prompt)
        results.append(TickResult(tick=tick, response=response.text))
        if max_ticks is None or tick < max_ticks:
            time.sleep(interval_seconds)
    return results


if __name__ == "__main__":  # pragma: no cover
    for r in run_time_loop("check the PR, fix CI", interval_seconds=1, max_ticks=3):
        print(r)
