"""Systematic k-subset projection and rank-based replay primitives.

Implements exact integer systematic sampling from the capped simplex
(max_i p_i <= 1/k) and exact occupancy-maximum counting, together with the
Rank baseline archive and reader.
"""

from __future__ import annotations

from math import comb
from operator import index


def dimensions(q: int, k: int, n: int) -> tuple[int, int, int]:
    """Validate and coerce positive replay dimensions (q labels, k-set, n turns)."""
    q, k, n = map(index, (q, k, n))
    if not 1 <= k <= q or n < 1:
        raise ValueError("need q >= k >= 1 and n >= 1")
    return q, k, n


def project(weights, q: int, k: int, rng) -> tuple[int, ...]:
    """Draw a k-subset of range(q) with exact inclusion probabilities k * p_i.

    Accepts exact nonnegative integer weights w with total W > 0 and
    k * max(w) <= W. Draws one uniform integer phase z in [0, W) and places k
    equally spaced points across adjacent intervals of length k * w_i on [0, kW).
    """
    if len(weights) != q:
        raise ValueError("row length mismatch")
    w = tuple(map(index, weights))
    total = sum(w)
    if min(w) < 0 or not total or max(w) * k > total:
        raise ValueError("weights outside the capped simplex")
    z = rng.randrange(total)
    active: list[int] = []
    for i, v in enumerate(w):
        z -= k * v
        if z < 0:
            active.append(i)
            z += total
    if len(active) != k:
        raise ArithmeticError("wrong projection size")
    return tuple(active)


def bind(height: list[int], spares: tuple[int, ...], free: dict[int, tuple[int, ...]], active) -> list[int]:
    """Construct a bijection between base ranks and an active k-set independent of hidden digits."""
    pool = set(active)
    move = list(range(len(height)))
    for i in sorted(move, key=height.__getitem__):
        if i in pool:
            pool.remove(i)
        else:
            for j in free.get(height[i], spares):
                if j in pool:
                    move[i] = j
                    pool.remove(j)
                    break
            else:
                raise ArithmeticError("no legal assignment")
    if pool:
        raise ArithmeticError("not a bijection")
    return move


class RankPlan:
    """Rank-based exact replay baseline.

    Assigns k base labels binomial occupancy counts and (q - k) spare labels the
    maximum occupancy M of n uniform draws into k bins.
    """

    def __init__(self, q: int, k: int, n: int, rng, order=None):
        self.q, self.k, self.n = dimensions(q, k, n)
        self.order = tuple(range(q)) if order is None else tuple(map(index, order))
        if sorted(self.order) != list(range(q)):
            raise ValueError("expect a full label permutation")
        self.index = {j: i for i, j in enumerate(self.order)}
        self.digits = tuple(rng.randrange(k) for _ in range(n))
        count = [0] * k
        for i in self.digits:
            count[i] += 1
        count.extend([max(count)] * (q - k))
        self.cap = tuple(count[self.index[j]] for j in range(q))

    def stream(self, rng) -> RankReader:
        return RankReader(self, rng)

    def scheduled(self, rows, rng) -> tuple[tuple[int, int], ...]:
        if len(rows) != self.n:
            raise ValueError("wrong horizon")
        s = self.stream(rng)
        return tuple(s.step(w) for w in rows)

    def schedule(self, w, rng) -> tuple[tuple[int, int], ...]:
        return self.scheduled((w,) * self.n, rng)


class RankReader:
    """Private trajectory reader for RankPlan."""

    def __init__(self, bank: RankPlan, rng):
        self.bank = bank
        self.rng = rng
        self.height = [0] * bank.k
        self.spares = tuple(range(bank.k, bank.q))
        self.free: dict[int, tuple[int, ...]] = {}
        self.used = [0] * bank.q
        self.t = 0

    def step(self, w) -> tuple[int, int]:
        b = self.bank
        return self.subset(project(w, b.q, b.k, self.rng))

    def subset(self, labels) -> tuple[int, int]:
        b = self.bank
        if self.t >= b.n:
            raise ValueError("archive horizon exhausted")
        active = tuple(b.index[index(j)] for j in labels)
        if len(active) != b.k or len(set(active)) != b.k:
            raise ValueError("need k distinct labels")
        move = bind(self.height, self.spares, self.free, active)
        i = b.digits[self.t]
        r = self.height[i]
        j = move[i]
        if i != j:
            row = self.free.get(r, self.spares)
            self.free[r] = tuple(i if v == j else v for v in row)
        self.height[i] += 1
        self.t += 1
        label = b.order[j]
        h = self.used[label]
        if h >= b.cap[label]:
            raise ArithmeticError("capacity exhausted")
        self.used[label] += 1
        return label, h


def max_cdf(k: int, n: int) -> list[int]:
    """Counts of k-ary words of length n attaining maximum bin occupancy <= 0, ..., n."""
    if k < 1 or n < 1:
        raise ValueError("positive integers required")
    limits: list[int] = []
    for cutoff in range(n + 1):
        ways = [1] + [0] * n
        for _ in range(k):
            ways = [
                sum(comb(t, j) * ways[t - j] for j in range(min(t, cutoff) + 1))
                for t in range(n + 1)
            ]
        limits.append(ways[n])
    return limits
