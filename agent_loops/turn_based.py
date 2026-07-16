"""Loop type 1: turn-based.

Trigger: a user prompt.
Termination: the human reads the output and decides whether/what to ask
next.

The agent gathers context, acts, and self-checks inside ONE bounded turn.
Nothing continues automatically -- the loop as a whole is closed by a human
reading the result and writing the next prompt. Use this shape while
requirements are still forming and every output changes what should be
asked next.
"""
from __future__ import annotations

from .llm import call_llm


def run_turn(prompt: str, context: list[str]) -> dict:
    """Runs exactly one bounded turn: gather context -> act -> self-check."""
    gathered = "\n".join(context[-5:])  # gather: last few turns as context
    full_prompt = f"Context so far:\n{gathered}\n\nUser: {prompt}"
    response = call_llm(full_prompt)  # act
    self_check = call_llm(f"Self-check this answer for obvious mistakes: {response.text}")  # checks its own work
    return {
        "prompt": prompt,
        "response": response.text,
        "self_check": self_check.text,
        "source": response.source,
    }


def repl(scripted_prompts: list[str] | None = None) -> list[dict]:
    """Runs the turn-based loop.

    Interactive by default (blocks on input() for each next prompt, exactly
    matching the "human decides the next prompt" control flow). Pass
    scripted_prompts to drive it non-interactively -- used by the test
    suite and by examples/demo_all.py so this can be sanity-checked without
    a human sitting at a keyboard.
    """
    context: list[str] = []
    turns: list[dict] = []
    prompts = iter(scripted_prompts) if scripted_prompts is not None else None

    while True:
        if prompts is not None:
            try:
                prompt = next(prompts)
            except StopIteration:
                break
        else:  # pragma: no cover - interactive path
            try:
                prompt = input("you> ")
            except EOFError:
                break
            if prompt.strip().lower() in {"exit", "quit"}:
                break

        turn = run_turn(prompt, context)
        context.append(f"User: {prompt}")
        context.append(f"Agent: {turn['response']}")
        turns.append(turn)
        print(f"agent> {turn['response']}")

    return turns


if __name__ == "__main__":  # pragma: no cover
    repl()
