# Agent Loop Patterns

Four small, runnable reference implementations of the control-flow patterns
that show up again and again when you wrap an LLM in a loop: **turn-based**,
**goal-based**, **time-based**, and **proactive**. Each pattern answers the
same two questions differently: *what starts a run*, and *what decides the
work is done*.

The point of this repo isn't the (deliberately trivial, stubbed) "agent"
work each loop performs — it's the four control-flow shapes themselves,
isolated so you can see exactly where the human, the clock, the budget, or
the reviewer sits in each one.

| Loop | Starts a run | Decides "done" | Use it when |
|---|---|---|---|
| Turn-based | a user prompt | a human reads the output and writes the next prompt | requirements are still forming and every output changes the next question |
| Goal-based | a goal + a budget | an evaluator checks the goal, or the attempt budget runs out | the outcome is measurable but the path there doesn't need supervision |
| Time-based | a clock / interval | never — it just keeps firing a fixed prompt on each tick | recurring work where the task is known and only the timing repeats |
| Proactive | an event (no human present) | an adversarial reviewer approves the fix | standing responsibilities where you can't predict what arrives, only that something will |

## Why this matters

"Which loop should my agent use" is really a mapping problem, not a
sophistication ladder: turn-based keeps both jobs (triggering and judging)
with a human, goal-based automates the judging, time-based automates the
triggering, and proactive automates both while also deciding the workflow
shape at runtime. Picking the wrong shape is usually why an "agent" either
needs constant babysitting or runs away unsupervised on work nobody can
verify.

## Code map

```
agent-loop-patterns/
├── agent_loops/
│   ├── llm.py            # single "brain" call every loop uses. Deterministic
│   │                      stub by default (zero setup, zero cost); routes to
│   │                      the real Anthropic API if ANTHROPIC_API_KEY is set.
│   ├── turn_based.py      # Loop 1: one bounded turn (gather -> act -> self-
│   │                      check), human decides the next prompt.
│   ├── goal_based.py      # Loop 2: bounded retry loop with a separate
│   │                      evaluator function/model checking a numeric goal.
│   ├── time_based.py      # Loop 3: fixed-interval scheduler firing an
│   │                      unchanging prompt (max_ticks bounds it for demos).
│   ├── proactive.py       # Loop 4: event-driven triage -> fix -> adversarial
│   │                      review pipeline, spawned per incoming event.
│   └── cli.py              # `python -m agent_loops.cli --loop {turn,goal,time,proactive}`
├── examples/
│   └── demo_all.py         # runs all four loops back-to-back, non-interactively
├── tests/
│   └── test_loops.py        # sanity tests (pytest)
├── requirements.txt
└── .gitignore
```

## Architecture

```mermaid
flowchart TD
    subgraph T["1. Turn-based"]
        T1[User prompt] --> T2[Gather context]
        T2 --> T3[Act]
        T3 --> T4[Self-check]
        T4 --> T5{Human reads output}
        T5 -->|writes next prompt| T1
    end

    subgraph G["2. Goal-based"]
        G1[Goal + budget] --> G2[Worker step]
        G2 --> G3{Evaluator: goal met?}
        G3 -->|no, budget remains| G2
        G3 -->|yes| G4[Done]
        G3 -->|budget exhausted| G4
    end

    subgraph Ti["3. Time-based"]
        Ti1((Clock tick)) --> Ti2[Run fixed prompt]
        Ti2 --> Ti3[Wait interval]
        Ti3 --> Ti1
    end

    subgraph P["4. Proactive"]
        P1[Event arrives] --> P2[Triage agent]
        P2 --> P3[Fix agent]
        P3 --> P4{Adversarial reviewer}
        P4 -->|reject| P3
        P4 -->|approve| P5[Task closes]
    end
```

## Run it

```bash
pip install -r requirements.txt   # optional: only pytest, for the test suite

# Run any single loop demo:
python -m agent_loops.cli --loop turn
python -m agent_loops.cli --loop goal
python -m agent_loops.cli --loop time
python -m agent_loops.cli --loop proactive

# Or run all four back-to-back:
python examples/demo_all.py

# Run the test suite:
pytest
```

To drive the loops with a real model instead of the offline stub, set
`ANTHROPIC_API_KEY` in your environment before running — no code changes
needed:

```bash
export ANTHROPIC_API_KEY=sk-...
python examples/demo_all.py
```

`turn_based.repl()` is interactive by default (it blocks on `input()` for
each next prompt, matching the real control flow) — run
`python -m agent_loops.turn_based` directly to try it that way; the CLI and
demo script above pass `scripted_prompts` instead so they run unattended.
