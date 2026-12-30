"""Mathematical certificate checks, lower bounds, hard-budget theorems, and exact enumeration."""

from __future__ import annotations

from collections import Counter
from copy import copy
from fractions import Fraction as F
from itertools import combinations_with_replacement, permutations, product
from random import Random

import pytest

from prompt_replay import (
    HARD_CAP_MEANS,
    OPTIMAL_MEAN,
    baseline_table,
    certified_cap,
    certified_initial,
    certified_study,
    compile_table,
    exclude_cap_30,
    hard_cap_lower_bound,
    independent_linear_bounds,
    independent_minima,
    independent_schedule_bounds,
    list_coupling_price,
    load_certificate,
    rank_expected_purchases,
    rank_max_expected_purchases,
    return_expected_purchases,
    switch_certificate,
    unpack,
    verify_hard_cap,
    verify_plan,
    verify_tail_bounds,
    verify_urn_table,
)
from prompt_replay.verification import wheel_weights


def test_certified_study_and_initial_labelled_mass_proofs() -> None:
    study = certified_study()
    study_rows = load_certificate("hard_cap_35.json", verify_digest=True)
    proof_35 = verify_plan(study, study_rows)
    assert proof_35["value"] == OPTIMAL_MEAN == F(742270019, 25000000)
    assert proof_35["tables"] == 157
    assert proof_35["rows"] == 14_253
    assert proof_35["moves"] == 29_925
    assert max(proof_35["totals"]) == 35

    initial = certified_initial()
    initial_rows = load_certificate("adaptive_general_ten_profile.json", verify_digest=True)
    proof_36 = verify_plan(initial, initial_rows)
    assert proof_36["value"] == OPTIMAL_MEAN
    assert proof_36["tables"] == 157
    assert proof_36["rows"] == 15_461
    assert proof_36["moves"] == 32_193
    assert proof_36["physical_sources"] == 299_295_981
    assert max(proof_36["totals"]) == 36


def test_tampered_certificate_rejected() -> None:
    plan = certified_study()
    rows = load_certificate("hard_cap_35.json", verify_digest=True)
    bad = copy(plan)
    bad.tables = dict(plan.tables)
    bad.tables[10, 10, 0] = row = dict(plan.tables[10, 10, 0])
    key = next(iter(row))
    cuts, choices = row[key]
    row[key] = (cuts, ((choices[0][0], -1),) + choices[1:])
    with pytest.raises(ArithmeticError):
        verify_plan(bad, rows)
    with pytest.raises(ArithmeticError):
        unpack(rows[:-1])


def test_hard_cap_30_infeasible_and_frontier_31_to_35() -> None:
    cap30 = exclude_cap_30()
    assert cap30["checked_pairs"] == 148
    assert cap30["tv_lower_bound"] == F(154314013, 2011225000000)

    for budget in range(31, 36):
        res = verify_hard_cap(budget)
        assert res["mean"] == HARD_CAP_MEANS[budget]
        assert max(res["pmf"]) == budget

    tails = verify_tail_bounds()
    assert tails["min_variance"] == F("0.5184605299834224")
    assert tails["max_variance"] == F("0.5497203219834224")


def test_exact_baselines_and_independent_stock_bounds() -> None:
    assert list_coupling_price(20, 10) == (F(8321, 225), 42)
    assert rank_expected_purchases(20, 10, 10) == F(374868911, 10_000_000)
    assert rank_max_expected_purchases(20, 10, 10) == F(549737822, 10_000_000)
    assert return_expected_purchases() == F(1625599999719859, 51_200_000_000_000)

    sw = switch_certificate()
    assert sw["minimum"] == F(56382988477479408872099029, 1712725000000000000000000)
    assert len(independent_minima(20, 10)) == 41

    rng = Random(8273)
    for k in range(2, 5):
        for q in range(k, k + 3):
            patterns = independent_minima(q, k)
            assert all(
                len(x) == q and x[0] == 0 and sum(x[:k]) == k and sorted(x) == list(x) and x[k - 1] == x[-1]
                for x in patterns
            )
            for _ in range(3):
                p = [rng.randrange(0, 20) for _ in range(q)]
                assert independent_schedule_bounds([[v] * k for v in p]) == independent_linear_bounds(p, k)

    table = baseline_table()
    assert len(table) >= 12
    assert any(r.name == "Wildcard (post-lock)" and abs(r.ten_saving_pct - 2.009) < 0.01 for r in table)
    assert any(r.name == "Independent Reconstruction" and r.ten_saving_pct == 0.0 for r in table)


def test_exhaustive_exact_transcript_law_small_adaptive_regime() -> None:
    """Exhaustively enumerate every hidden state & coin on (q=4, k=2, n=2) adaptive policy."""
    q, k, n = 4, 2, 2
    tbl = compile_table(q, k, n)
    audit = verify_urn_table(tbl)
    assert audit["tables"] > 0

    def policy(hist: tuple[int, ...]) -> tuple[int, ...]:
        if not hist:
            return (0, 1)
        return (0, 2) if hist[0] == 0 else (1, 3)

    # Exact replay enumeration
    root_weights = wheel_weights(tbl.initial)
    states: Counter = Counter()
    for (_, sorted_cap), p_root in root_weights.items():
        perms = list(set(permutations(sorted_cap)))
        for cap in perms:
            states[(cap, (0,) * q, ())] += p_root / len(perms)

    for step in range(n):
        nxt: Counter = Counter()
        r = n - step
        for (left, used, hist), prob in states.items():
            menu = frozenset(policy(hist))
            d = sum(1 for u in used if u > 0)
            b = sum(1 for j in menu if used[j] > 0)
            kernel = tbl.links[r, d, b]
            groups = [
                [j for j in range(q) if used[j] > 0 and j in menu],
                [j for j in range(q) if used[j] > 0 and j not in menu],
                [j for j in range(q) if used[j] == 0 and j in menu],
                [j for j in range(q) if used[j] == 0 and j not in menu],
            ]
            group_orders = []
            for g in groups:
                by_val: dict[int, list[int]] = {}
                for j in g:
                    by_val.setdefault(left[j], []).append(j)
                level_perms = [list(permutations(by_val[val])) for val in sorted(by_val)]
                group_orders.append(
                    [tuple(x for chunk in combo for x in chunk) for combo in product(*level_perms)]
                )
            all_orders = [tuple(x for block in combo for x in block) for combo in product(*group_orders)]
            for order in all_orders:
                row = wheel_weights(kernel[tuple(left[j] for j in order)])
                for (y, tag), w_move in row.items():
                    winner = order[tag]
                    new_left = [0] * q
                    for idx_label, val in zip(order, y, strict=True):
                        new_left[idx_label] = val
                    new_left[winner] -= 1
                    new_used = list(used)
                    new_used[winner] += 1
                    nxt[(tuple(new_left), tuple(new_used), hist + (winner,))] += (
                        prob / len(all_orders) * w_move
                    )
        states = nxt

    replay_law = Counter()
    for (_, _, hist), prob in states.items():
        replay_law[hist] += prob

    # Exact live transcript law: 4 equally likely transcripts, each probability 1/4
    expected_live = {(0, 0): F(1, 4), (0, 2): F(1, 4), (1, 1): F(1, 4), (1, 3): F(1, 4)}
    assert dict(replay_law) == expected_live
