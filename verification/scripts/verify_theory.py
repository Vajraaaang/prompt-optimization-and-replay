#!/usr/bin/env python3
"""Data-free exact verification of the Cap-36 (initial) and Cap-35 (study) replay plans.

Runs with standard-library exact rational arithmetic only. Requires assertions enabled.
"""

from __future__ import annotations

from fractions import Fraction
import json
from random import Random
import time

from prompt_replay import (
    OPTIMAL_MEAN,
    certified_initial,
    certified_study,
    load_certificate,
    open_session,
    purchase,
    verify_plan,
)


def main() -> None:
    if not __debug__:
        raise RuntimeError("Run without -O so verification assertions remain active.")

    cases = [
        ("Initial (Cap-36)", "adaptive_general_ten_profile.json", certified_initial, 36),
        ("Study   (Cap-35)", "hard_cap_35.json", certified_study, 35),
    ]
    print("Exact Labelled-Mass Verification (Q=20, K=10, max p_i <= 0.1)")
    print("-" * 82)
    print(f"{'Profile':<18} {'Exact Mean':>20} {'Cap':>5} {'Rows':>8} {'Moves':>8} {'Time (s)':>9}")
    print("-" * 82)
    for label, filename, builder, expected_cap in cases:
        t0 = time.perf_counter()
        plan = builder()
        rows = load_certificate(filename, verify_digest=True)
        proof = verify_plan(plan, rows)
        dt = time.perf_counter() - t0
        assert proof["value"] == OPTIMAL_MEAN
        assert proof["tables"] == 157
        assert max(proof["totals"]) == expected_cap
        print(
            f"{label:<18} {str(proof['value']):>20} {expected_cap:>5} "
            f"{proof['rows']:>8,} {proof['moves']:>8,} {dt:>9.2f}"
        )

    print("-" * 82)
    coins = Random(83)
    packet = purchase(lambda label: str(coins.randrange(1_000_000)), rng=Random(11))
    inventory = json.loads(packet)
    total_purchased = sum(map(len, inventory))
    assert total_purchased <= 35

    ask = open_session(packet, rng=Random(17))
    weights = [1] * 20
    labels = []
    for _ in range(10):
        label, text = ask(weights)
        assert weights[label] > 0 and isinstance(text, str)
        labels.append(label)
        weights = [int((j - label - int(text)) % 20 < 10) for j in range(20)]

    try:
        ask(weights)
    except ValueError:
        pass
    else:
        raise AssertionError("client obtained an eleventh response")

    print(f"Synthetic Cap-35 bank total purchased: {total_purchased} / 200")
    print("Synthetic adaptive trajectory labels :", *labels)
    print("11th request correctly rejected      : ValueError")


if __name__ == "__main__":
    main()
