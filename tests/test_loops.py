"""Sanity tests for all four loop demos. Run with: pytest"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agent_loops import goal_based, proactive, time_based, turn_based


def test_turn_based_runs_scripted_prompts():
    turns = turn_based.repl(scripted_prompts=["hello", "hello again"])
    assert len(turns) == 2
    assert all("response" in t for t in turns)


def test_goal_based_stops_on_budget_or_success():
    result = goal_based.run_goal_loop("raise the score", target=90, budget=5)
    assert len(result.attempts) <= 5
    if result.achieved:
        assert result.attempts[-1]["goal_met"] is True


def test_time_based_respects_max_ticks():
    ticks = time_based.run_time_loop("noop", interval_seconds=0.01, max_ticks=3)
    assert len(ticks) == 3
    assert [t.tick for t in ticks] == [1, 2, 3]


def test_proactive_runs_pipeline_per_event():
    events = proactive.synthetic_event_source(["event A", "event B"])
    outcomes = proactive.run_proactive_loop(events, max_events=2)
    assert len(outcomes) == 2
    for outcome in outcomes:
        assert outcome.triage and outcome.fix and outcome.review is not None


def test_background_producer_feeds_queue():
    import queue

    q: "queue.Queue[str]" = queue.Queue()
    t = proactive.background_producer(q, ["event C"], delay=0.0)
    outcomes = proactive.run_proactive_loop(q, max_events=1)
    t.join(timeout=2)
    assert len(outcomes) == 1
    assert outcomes[0].event == "event C"
