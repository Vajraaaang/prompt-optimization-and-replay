#!/usr/bin/env python3
"""Compare exact analytical expectations and seeded synthetic realizations across baselines.

Evaluates Exhaustive Full, Rank, Cubitt-Ding List Coupling, Ten Cap-31, and Ten Cap-35
on CPU without any model weights or external dependencies.
"""

from __future__ import annotations

from random import Random

from prompt_replay import (
    Archive,
    ListArchive,
    RankPlan,
    baseline_table,
    certified_cap,
    certified_study,
    list_coupling_price,
    rank_expected_purchases,
)


def main(n_trials: int = 2000, seed: int = 2026) -> None:
    rng = Random(seed)
    study_plan = certified_study()
    cap31_plan = certified_cap(31)

    methods = [
        ("Exhaustive Full", 200.0, lambda r: 200),
        ("Rank", float(rank_expected_purchases(20, 10, 10)), lambda r: sum(RankPlan(20, 10, 10, r).cap)),
        ("Cubitt-Ding List", float(list_coupling_price(20, 10)[0]), lambda r: sum(ListArchive(20, 10, r).cap)),
        ("Ten (Cap-31)", float(cap31_plan.mean), lambda r: sum(Archive(r, cap31_plan).cap)),
        ("Ten (Cap-35)", float(study_plan.mean), lambda r: sum(Archive(r, study_plan).cap)),
    ]

    print(f"Seeded Synthetic Inventory Realizations (n={n_trials:,}, seed={seed}, Q=20, K=10)")
    print("-" * 78)
    print(f"{'Method':<20} {'Exact Mean':>12} {'Empirical Mean':>15} {'Min':>6} {'Max':>6}")
    print("-" * 78)
    for name, exact_mean, sampler in methods:
        totals = [sampler(rng) for _ in range(n_trials)]
        emp = sum(totals) / len(totals)
        print(f"{name:<20} {exact_mean:>12.6f} {emp:>15.6f} {min(totals):>6} {max(totals):>6}")

    print("\nComplete Verified Comparator Summary (Equal-Price Complete Responses):")
    print("-" * 78)
    for row in baseline_table():
        sym = ">=" if row.is_lower_bound else "  "
        print(
            f"{row.name:<32} {sym}{row.expected_purchases:10.6f}  "
            f"(Ten saving: {'>=' if row.is_lower_bound else '  '}{row.ten_saving_pct:5.2f}%)"
        )


if __name__ == "__main__":
    main()
