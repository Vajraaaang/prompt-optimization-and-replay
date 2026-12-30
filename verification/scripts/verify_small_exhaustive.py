#!/usr/bin/env python3
"""Exhaustive finite-case verification of complete adaptive transcript laws.

Unlike Monte Carlo checks, this script computes exact rational trajectory
probabilities by enumerating every hidden inventory, tie-breaking permutation,
and transition branch on small (q, k, n) instances of the same four-group
monotone transport mechanism, verifying exact equality Law(T_replay(A)) == Law(T_live(A))
for adaptive policies whose next menu depends on previous labels and responses.
"""

from __future__ import annotations

from collections import Counter
from fractions import Fraction as F
from itertools import permutations, product

from prompt_replay import compile_table, verify_urn_table
from prompt_replay.verification import wheel_weights


def exact_urn_transcript_law(q: int, k: int, n: int, policy_fn) -> dict[tuple[int, ...], F]:
    """Compute the exact rational law of label transcripts under Urn replay for an adaptive policy.

    policy_fn(history) returns a k-tuple of distinct labels in range(q).
    Exactness over all deterministic label-history policies implies exactness
    over arbitrary response-dependent adaptive policies when response tapes are
    independent fresh draws per (label, slot).
    """
    tbl = compile_table(q, k, n)
    root_weights = wheel_weights(tbl.initial)

    # State: (left_tuple, used_tuple, history_tuple) -> exact Fraction probability
    states: dict[tuple[tuple[int, ...], tuple[int, ...], tuple[int, ...]], F] = Counter()
    for (_, sorted_cap), p_root in root_weights.items():
        perms = list(set(permutations(sorted_cap)))
        p_each = p_root / len(perms)
        for cap in perms:
            states[(cap, (0,) * q, ())] += p_each

    for step in range(n):
        nxt: Counter = Counter()
        r = n - step
        for (left, used, hist), prob in states.items():
            menu = frozenset(policy_fn(hist))
            assert len(menu) == k
            d = sum(1 for u in used if u > 0)
            b = sum(1 for j in menu if used[j] > 0)
            kernel = tbl.links[r, d, b]

            # Build the 4 canonical groups: (used&menu, used&~menu, ~used&menu, ~used&~menu)
            groups = [
                [j for j in range(q) if used[j] > 0 and j in menu],
                [j for j in range(q) if used[j] > 0 and j not in menu],
                [j for j in range(q) if used[j] == 0 and j in menu],
                [j for j in range(q) if used[j] == 0 and j not in menu],
            ]

            # Uniform tie-breaking within each group: enumerate permutations of equal-credit ties.
            group_orders = []
            for g in groups:
                by_val: dict[int, list[int]] = {}
                for j in g:
                    by_val.setdefault(left[j], []).append(j)
                level_perms = [list(permutations(by_val[val])) for val in sorted(by_val)]
                orders = [tuple(x for chunk in combo for x in chunk) for combo in product(*level_perms)]
                group_orders.append(orders)

            all_orders = [
                tuple(x for block in combo for x in block) for combo in product(*group_orders)
            ]
            p_order = prob / len(all_orders)
            for order in all_orders:
                state_vec = tuple(left[j] for j in order)
                row = wheel_weights(kernel[state_vec])
                for (y, tag), w_move in row.items():
                    winner = order[tag]
                    assert winner in menu
                    new_left = [0] * q
                    for idx_label, val in zip(order, y, strict=True):
                        new_left[idx_label] = val
                    assert new_left[winner] >= 1
                    new_left[winner] -= 1
                    new_used = list(used)
                    new_used[winner] += 1
                    nxt[(tuple(new_left), tuple(new_used), hist + (winner,))] += p_order * w_move
        states = nxt

    transcript_law: Counter = Counter()
    for (_, _, hist), prob in states.items():
        transcript_law[hist] += prob
    assert sum(transcript_law.values()) == 1
    return dict(transcript_law)


def exact_live_transcript_law(k: int, n: int, policy_fn) -> dict[tuple[int, ...], F]:
    """Compute the exact rational transcript law under direct live sampling."""
    states: dict[tuple[int, ...], F] = {(): F(1)}
    for _ in range(n):
        nxt: Counter = Counter()
        for hist, prob in states.items():
            menu = policy_fn(hist)
            assert len(set(menu)) == k
            for label in menu:
                nxt[hist + (label,)] += prob / k
        states = nxt
    assert sum(states.values()) == 1
    return dict(states)


def main() -> None:
    if not __debug__:
        raise RuntimeError("Run without -O so assertions remain active.")

    # Case 1: q=4, k=2, n=2 with a history-adaptive policy
    def adaptive_4_2(hist: tuple[int, ...]) -> tuple[int, ...]:
        if not hist:
            return (0, 1)
        return (0, 2) if hist[0] == 0 else (1, 3)

    tbl4 = compile_table(4, 2, 2)
    audit4 = verify_urn_table(tbl4)
    live4 = exact_live_transcript_law(2, 2, adaptive_4_2)
    rep4 = exact_urn_transcript_law(4, 2, 2, adaptive_4_2)
    assert rep4 == live4
    print(
        f"Exact exhaustive check (q=4, k=2, n=2, adaptive): PASSED "
        f"({len(live4)} transcripts matched identically; {audit4['tables']} tables audited)"
    )

    # Case 2: q=6, k=3, n=3 with a non-stationary 3-step adaptive policy
    def adaptive_6_3(hist: tuple[int, ...]) -> tuple[int, ...]:
        if not hist:
            return (0, 1, 2)
        if len(hist) == 1:
            return (0, 3, 4) if hist[0] in (0, 1) else (2, 4, 5)
        extra = next(x for x in range(6) if x not in hist)
        return (hist[0], hist[1], extra) if hist[0] != hist[1] else (1, 3, 5)

    tbl6 = compile_table(6, 3, 3)
    audit6 = verify_urn_table(tbl6)
    live6 = exact_live_transcript_law(3, 3, adaptive_6_3)
    rep6 = exact_urn_transcript_law(6, 3, 3, adaptive_6_3)
    assert rep6 == live6
    print(
        f"Exact exhaustive check (q=6, k=3, n=3, adaptive): PASSED "
        f"({len(live6)} transcripts matched identically; {audit6['tables']} tables audited)"
    )


if __name__ == "__main__":
    main()
