#!/usr/bin/env python3
"""Minimal CPU-only example of prepaid acquisition and isolated adaptive replay.

Uses synthetic string payloads (no GPU, no external API, no third-party packages).
"""

from __future__ import annotations

import json
from random import Random

from prompt_replay import open_session, purchase


def main() -> None:
    # 1. Acquisition window: purchase a private Cap-35 randomized response archive.
    #    Each call(label) simulates a fresh independent stochastic model completion.
    model_rng = Random(2026)
    call_counts = [0] * 20

    def synthetic_model_call(label: int) -> str:
        call_counts[label] += 1
        choice = model_rng.choice(["A", "B", "C", "D"])
        return f"prompt_{label:02d}_draw_{call_counts[label]}: Answer: {choice}"

    sealed_bank = purchase(synthetic_model_call, rng=Random(42))
    inventory = json.loads(sealed_bank)
    capacities = [len(slots) for slots in inventory]
    print(f"Acquisition window closed. Total prepaid completions: {sum(capacities)} / 200")
    print(f"Per-label purchased capacities: {capacities}")
    print()

    # 2. Offline evaluation window: open an isolated adaptive session (no model access).
    ask = open_session(sealed_bank, rng=Random(99))
    weights = [1] * 20  # Initial uniform request over all 20 prompt labels (max p_i = 0.05 <= 0.1)

    for step in range(1, 11):
        label, completion = ask(weights)
        print(f"Turn {step:2d} | emitted prompt {label:2d} | {completion}")

        # Adapt the next request distribution based on the observed label and raw completion.
        parsed_choice = completion.rsplit("Answer: ", 1)[-1]
        offset = ord(parsed_choice) - ord("A")
        # Assign weight 1 to 10 labels (each probability 0.1) and 0 to the other 10.
        weights = [1 if ((j - label - offset) % 20) < 10 else 0 for j in range(20)]

    # 3. Verify horizon enforcement: an 11th request must fail cleanly.
    try:
        ask(weights)
    except ValueError as exc:
        print(f"\nTurn 11 rejected as expected: {exc}")


if __name__ == "__main__":
    main()
