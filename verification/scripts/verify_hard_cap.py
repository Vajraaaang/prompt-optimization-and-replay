#!/usr/bin/env python3
"""Verify the finite hard-budget converse (Cap <= 30 infeasible, Caps 31..35 sharp)
and sharp marginal threshold tail intervals at the unrestricted optimum.
"""

from __future__ import annotations

from prompt_replay import exclude_cap_30, verify_hard_cap, verify_tail_bounds


def main() -> None:
    if not __debug__:
        raise RuntimeError("Run without -O so assertions remain active.")

    cap30 = exclude_cap_30()
    print(
        f"Cap <= 30: INFEASIBLE (verified {cap30['checked_pairs']} pairs; "
        f"supported TV lower bound = {cap30['tv_lower_bound']} ≈ {float(cap30['tv_lower_bound']):.10f})"
    )
    print()
    print(f"{'Cap':>4} {'Minimum Mean':>16} {'Variance':>14} {'P(T = Cap)':>14} {'Rows':>8} {'Moves':>8}")
    print("-" * 70)
    for budget in range(31, 36):
        res = verify_hard_cap(budget)
        print(
            f"{budget:>4} {float(res['mean']):>16.10f} {float(res['variance']):>14.10f} "
            f"{float(res['prob_at_cap']):>14.10f} {res['rows']:>8,} {res['moves']:>8,}"
        )

    print()
    tail_info = verify_tail_bounds()
    print(
        f"Sharp variance range at optimal mean: "
        f"[{float(tail_info['min_variance']):.16f}, {float(tail_info['max_variance']):.16f}]"
    )
    print()
    print(f"{'Threshold b':>12} {'Min P(T > b)':>16} {'Max P(T > b)':>16}")
    print("-" * 48)
    for b, (lo, hi) in tail_info["intervals"].items():
        print(f"{b:>12} {float(lo):>16.10f} {float(hi):>16.10f}")


if __name__ == "__main__":
    main()
