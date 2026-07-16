"""Loop type 2: goal-based.

Trigger: a /goal command carrying success criteria and a budget
(e.g. "get the homepage Lighthouse score to 90, stop after 5 tries").
Termination: an evaluator checks whether the goal is met -- OR the attempt
budget runs out, whichever comes first.

Use this shape when the outcome is measurable but the path there doesn't
need a human watching every step.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .llm import call_llm


@dataclass
class GoalResult:
    attempts: list[dict] = field(default_factory=list)
    achieved: bool = False
    final_value: float = 0.0


def evaluate(value: float, target: float) -> bool:
    """The evaluator is a *separate* check from the worker step below --
    architecturally its own model/function call, not the same step that
    produced the work. Here it's a plain threshold check; swap in
    call_llm(...) for a real evaluator model that judges qualitative
    output instead of a number.
    """
    return value >= target


def worker_step(current_value: float, goal_description: str) -> float:
    """One attempt at making progress towards the goal.

    Uses call_llm as the "worker" -- in a real system this would actually
    edit code / re-run Lighthouse / etc. Here it nudges a numeric score so
    the loop *mechanics* (not the domain-specific work) are what's on
    display.
    """
    response = call_llm(f"Improve towards goal: {goal_description}. Current value: {current_value}")
    # Deterministic nudge derived from the response so re-runs are reproducible.
    bump = 3 + (hash(response.text) % 10)
    return min(100.0, current_value + bump)


def run_goal_loop(goal_description: str, target: float, budget: int, start_value: float = 40.0) -> GoalResult:
    result = GoalResult(final_value=start_value)
    value = start_value

    for attempt_num in range(1, budget + 1):
        value = worker_step(value, goal_description)
        met = evaluate(value, target)
        result.attempts.append({"attempt": attempt_num, "value": value, "goal_met": met})
        if met:
            result.achieved = True
            break

    result.final_value = value
    return result


if __name__ == "__main__":  # pragma: no cover
    r = run_goal_loop("get the homepage Lighthouse score to 90", target=90, budget=5)
    print(r)
