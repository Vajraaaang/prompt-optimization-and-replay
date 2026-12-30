"""Unit tests for systematic projection, integer max-flow transport, and assignments."""

from __future__ import annotations

from collections import Counter
from fractions import Fraction as F
from itertools import permutations
from random import Random

import pytest

from prompt_replay.baselines import hungarian_assignment
from prompt_replay.projection import dimensions, max_cdf, project
from prompt_replay.transport import NoFlow, covers, flow, masses, pick, split, wheel


def test_dimensions_validation() -> None:
    assert dimensions(20, 10, 10) == (20, 10, 10)
    with pytest.raises(ValueError):
        dimensions(5, 6, 3)
    with pytest.raises(ValueError):
        dimensions(5, 0, 3)
    with pytest.raises(ValueError):
        dimensions(5, 2, 0)


def test_systematic_projection_exact_marginals() -> None:
    # Exact enumeration over all W phases z in [0, W) verifies inclusion prob = k * w_i / W.
    weights = [1, 2, 3, 2, 2, 1, 3, 2, 2, 2, 0, 1, 1, 3, 2, 1, 1, 0, 1, 0]
    total = sum(weights)
    assert max(weights) * 10 <= total

    class FixedPhaseRng:
        def __init__(self, phase: int):
            self.phase = phase

        def randrange(self, n: int) -> int:
            assert n == total
            return self.phase

    hits = Counter()
    for phase in range(total):
        subset = project(weights, 20, 10, FixedPhaseRng(phase))
        assert len(subset) == 10 and len(set(subset)) == 10
        for idx in subset:
            hits[idx] += 1

    for i, w in enumerate(weights):
        assert F(hits[i], total) == F(10 * w, total)


def test_systematic_projection_rejects_invalid_weights() -> None:
    rng = Random(1)
    with pytest.raises(ValueError):
        project([1] * 19, 20, 10, rng)
    with pytest.raises(ValueError):
        project([0] * 20, 20, 10, rng)
    with pytest.raises(ValueError):
        project([-1] + [1] * 19, 20, 10, rng)
    with pytest.raises(ValueError):
        project([3] + [1] * 19, 20, 10, rng)


def test_flow_conservation_and_separating_cut() -> None:
    src = {(2, 1): F(1, 2), (1, 1): F(1, 2)}
    dst = {((2, 0), 0): F(1, 4), ((1, 1), 1): F(3, 4)}
    unit, out = flow(src, dst)
    assert unit > 0
    for x, edges in out.items():
        for (y, _), w in edges.items():
            assert w > 0 and covers(x, y)

    # Infeasible demand: target requires more mass at (2, 1) than source provides
    bad_dst = {((2, 1), 0): F(3, 4), ((1, 1), 1): F(1, 4)}
    with pytest.raises(NoFlow) as exc_info:
        flow(src, bad_dst)
    assert exc_info.value.gap == F(1, 4)


def test_wheel_and_split_invariants() -> None:
    w = wheel({"a": 3, "b": 7})
    rng = Random(42)
    counts = Counter(pick(w, rng) for _ in range(1000))
    assert set(counts) == {"a", "b"}

    parts = split((1, 1, 2, 3), 2)
    assert sum(p for _, _, p in parts) == 1
    assert all(len(a) == 2 and len(b) == 2 for a, b, _ in parts)


def test_hungarian_matches_bruteforce() -> None:
    rng = Random(284)
    for q in range(1, 7):
        for _ in range(8):
            mat = [[rng.randrange(-18, 22) for _ in range(q)] for _ in range(q)]
            expected = min(sum(mat[i][j] for i, j in enumerate(p)) for p in permutations(range(q)))
            assert hungarian_assignment(mat) == expected


def test_max_cdf_known_values() -> None:
    # For k=10, n=10: all-distinct words = 10! = 3628800; total = 10^10
    cdfs = max_cdf(10, 10)
    assert cdfs[0] == 0
    assert cdfs[1] == 3_628_800
    assert cdfs[10] == 10**10
