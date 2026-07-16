"""Runs a short, non-interactive demonstration of all four loop types back
to back. Useful as a smoke test and as a tour of the whole repo.

    python examples/demo_all.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agent_loops import goal_based, proactive, time_based, turn_based  # noqa: E402


def main() -> None:
    print("=== 1. Turn-based loop ===")
    turns = turn_based.repl(
        scripted_prompts=["Summarize what this repo demonstrates", "Now do it in one sentence"]
    )
    for t in turns:
        print(f"  prompt: {t['prompt']!r} -> {t['response']!r}")

    print("\n=== 2. Goal-based loop ===")
    goal_result = goal_based.run_goal_loop("get the homepage Lighthouse score to 90", target=90, budget=5)
    print(f"  achieved={goal_result.achieved} final_value={goal_result.final_value} attempts={len(goal_result.attempts)}")

    print("\n=== 3. Time-based loop ===")
    ticks = time_based.run_time_loop("check the PR, fix CI", interval_seconds=0.1, max_ticks=3)
    for tick in ticks:
        print(f"  tick {tick.tick}: {tick.response!r}")

    print("\n=== 4. Proactive loop ===")
    events = proactive.synthetic_event_source(["CI failing on PR #42", "Disk usage alert on host-7"])
    outcomes = proactive.run_proactive_loop(events, max_events=2)
    for outcome in outcomes:
        print(f"  event={outcome.event!r} approved={outcome.approved}")


if __name__ == "__main__":
    main()
