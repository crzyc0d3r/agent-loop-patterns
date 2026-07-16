"""Single entrypoint that runs any of the four loop demos.

    python -m agent_loops.cli --loop turn
    python -m agent_loops.cli --loop goal
    python -m agent_loops.cli --loop time
    python -m agent_loops.cli --loop proactive
"""
from __future__ import annotations

import argparse

from . import goal_based, proactive, time_based, turn_based


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--loop", choices=["turn", "goal", "time", "proactive"], required=True)
    args = parser.parse_args(argv)

    if args.loop == "turn":
        turns = turn_based.repl(
            scripted_prompts=["Draft a title for a blog post about caching", "Make it shorter"]
        )
        for t in turns:
            print(t)
    elif args.loop == "goal":
        result = goal_based.run_goal_loop("get the homepage Lighthouse score to 90", target=90, budget=5)
        print(result)
    elif args.loop == "time":
        for tick in time_based.run_time_loop("check the PR, fix CI", interval_seconds=0.5, max_ticks=3):
            print(tick)
    elif args.loop == "proactive":
        events = proactive.synthetic_event_source(["CI failing on PR #42", "Disk usage alert on host-7"])
        for outcome in proactive.run_proactive_loop(events, max_events=2):
            print(outcome)


if __name__ == "__main__":
    main()
