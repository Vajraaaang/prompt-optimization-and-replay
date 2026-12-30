"""Integration tests for isolated replay sessions, baselines, boundary checks, and MC sanity checks."""

from __future__ import annotations

from collections import Counter
import json
from math import sqrt
from random import Random

import pytest

from prompt_replay import (
    Archive,
    ListArchive,
    RankPlan,
    certified_cap,
    certified_study,
    open_session,
    purchase,
    seal,
)


def test_offline_purchase_fresh_slots_and_cap_35() -> None:
    calls: Counter[int] = Counter()

    def invoke(label: int) -> str:
        calls[label] += 1
        return f"label={label}|slot={calls[label] - 1}"

    packet = purchase(invoke, rng=Random(123))
    assert sum(calls.values()) <= 35 and min(calls.values()) >= 1

    for k in range(100):
        rng = Random(k)
        serve = open_session(packet, rng=Random(151 * k + 2))
        seen: Counter[int] = Counter()
        for _ in range(10):
            menu = set(rng.sample(range(20), 10))
            weights = [int(i in menu) for i in range(20)]
            label, text = serve(weights)
            assert label in menu and text == f"label={label}|slot={seen[label]}"
            seen[label] += 1
        with pytest.raises(ValueError):
            serve([1] * 20)


def test_cap_31_hard_budget_compliance() -> None:
    plan31 = certified_cap(31)
    rng = Random(999)
    for _ in range(100):
        bank = Archive(rng, plan31)
        assert sum(bank.cap) <= 31 and min(bank.cap) >= 1
        stream = bank.stream(rng)
        seen: Counter[int] = Counter()
        for _ in range(10):
            j, slot = stream.step([1] * 20)
            assert slot == seen[j] < bank.cap[j]
            seen[j] += 1


def test_invalid_requests_and_malformed_banks_rejected() -> None:
    packet = purchase(str, rng=Random(6))
    ask = open_session(packet, rng=Random(4))
    bad_requests = [
        [1] * 10,
        [-2] + [1] * 19,
        [0] * 20,
        [1] * 9 + [0] * 11,
        [True] * 20,
        [1.0] * 20,
        [10] + [1] * 19,
        None,
        "invalid",
    ]
    for req in bad_requests:
        with pytest.raises(ValueError):
            ask(req)

    # Deterministic replay under identical seeds
    assert ask([1] * 20) == open_session(packet, rng=Random(4))([1] * 20)

    for bad_bank in ([[1]] * 20, [["a"]] * 20, [[]] * 20, [["A"]] * 19, {}, None):
        with pytest.raises(ValueError):
            seal(bad_bank)
        with pytest.raises(ValueError):
            open_session(json.dumps(bad_bank))


def test_repeated_menu_exact_structural_identities_and_adaptive_early_stop() -> None:
    rng = Random(3031)
    plan = certified_study()
    for _ in range(150):
        bank = Archive(rng, plan)
        x = bank.stream(rng)
        y = bank.stream(rng)
        fixed_menu = rng.sample(range(20), 10)
        out: Counter[int] = Counter()
        for step in range(10):
            j, slot = x.subset(fixed_menu)
            assert j in fixed_menu and slot == out[j] < bank.cap[j]
            out[j] += 1
            # Second stream uses arbitrary high-precision adaptive integer weights
            j2, slot2 = y.step([(2**100) + rng.randrange(2**100) for _ in range(20)])
            assert slot2 < bank.cap[j2]
        # Exact optimality identities on any repeated fixed 10-menu:
        # 1. Every height >= 3 inside the menu is consumed completely
        assert all(max(0, out[j] - 2) == max(0, bank.cap[j] - 2) for j in fixed_menu)
        # 2. A repeat occurs iff the menu contains at least one second-layer stock
        assert (max(out.values()) >= 2) == (max(bank.cap[j] for j in fixed_menu) >= 2)
        with pytest.raises(ValueError):
            x.subset(fixed_menu)

    # Early stopping leaves remaining turns unconsumed without error
    packet = purchase(lambda i: f"r{i}", rng=Random(55))
    ask = open_session(packet, rng=Random(77))
    emitted = [ask([1] * 20) for _ in range(4)]
    assert len(emitted) == 4


def test_baseline_readers_executable() -> None:
    rng = Random(404)
    for _ in range(40):
        r_bank = RankPlan(20, 10, 10, rng)
        r_stream = r_bank.stream(rng)
        l_bank = ListArchive(20, 10, rng)
        l_stream = l_bank.stream(rng)
        assert sum(l_bank.cap) <= 42
        r_seen: Counter[int] = Counter()
        l_seen: Counter[int] = Counter()
        for _ in range(10):
            menu = rng.sample(range(20), 10)
            rj, rs = r_stream.subset(menu)
            lj, ls = l_stream.subset(menu)
            assert rj in menu and rs == r_seen[rj] < r_bank.cap[rj]
            assert lj in menu and ls == l_seen[lj] < l_bank.cap[lj]
            r_seen[rj] += 1
            l_seen[lj] += 1


def test_monte_carlo_sanity_check_adaptive_policy() -> None:
    """Monte Carlo sanity check (NOT a proof) verifying adaptive first-two-step frequencies.

    Policy: Turn 1 requests uniform on {0..9}. If emitted label < 5, Turn 2 requests
    uniform on {0..9}; else Turn 2 requests uniform on {10..19}.
    Under exact live sampling, P(Turn 2 label in {10..19}) == 0.5 and
    P(Turn 1 == Turn 2) == 0.5 * 0.1 = 0.05.
    """
    plan = certified_study()
    rng = Random(20261230)
    n_trials = 4000
    low_menu = [1] * 10 + [0] * 10
    high_menu = [0] * 10 + [1] * 10
    switched_high = 0
    repeats = 0
    for _ in range(n_trials):
        bank = Archive(rng, plan)
        stream = bank.stream(rng)
        l1, _ = stream.step(low_menu)
        l2, _ = stream.step(low_menu if l1 < 5 else high_menu)
        if l2 >= 10:
            switched_high += 1
        if l1 == l2:
            repeats += 1

    # 4-sigma sanity bounds (exact proof is via verify_plan labelled-mass audit)
    se_switch = sqrt(0.5 * 0.5 / n_trials)
    se_repeat = sqrt(0.05 * 0.95 / n_trials)
    assert abs(switched_high / n_trials - 0.5) < 4 * se_switch
    assert abs(repeats / n_trials - 0.05) < 4 * se_repeat
