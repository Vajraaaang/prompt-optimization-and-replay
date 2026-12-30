"""Exact baseline implementations, analytical lower bounds, and verified comparator catalog.

Includes executable exact implementations for:
- Cubitt-Ding list-coupling reduction (ListArchive / ListReader, mean 8321/225)
- Switch optimal iid proposal-budget dual certificate (exact rational)
- Independent-stock analytical lower bounds (product_prices & product_minima)
- Exact Rank and RankMax occupancy expectations
- Complete verified comparator table for Q=20, K=10, cap 0.1 equal-price responses.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction as F
from functools import cache, lru_cache
from itertools import accumulate
from math import comb, perm
from operator import index

from .allocation import OPTIMAL_MEAN
from .projection import dimensions, max_cdf, project
from .transport import require


# --- Cubitt-Ding list-coupling reduction (exact mean 8321/225 at q=20, k=10) ---


@lru_cache(maxsize=4096)
def list_coupling_law(q: int, k: int, s: int) -> tuple[int, F]:
    """Size D of a random list in the (q - k + s) active labels after s turns."""
    q, k, s = dimensions(q, k, s)
    if s >= k:
        raise ValueError("no further turn")
    target = F(k - s, k)
    prior = F(1)
    for d in range(1, q - k + 2):
        miss = F(comb(q - k, d), comb(q - k + s, d))
        if miss <= target:
            mix = (prior - target) / (prior - miss)
            return d - 1, mix
        prior = miss
    raise ArithmeticError("unreachable miss probability")


def list_coupling_price(q: int = 20, k: int = 10) -> tuple[F, int]:
    """Return exact (mean, max) prepaid purchases for the Cubitt-Ding reduction."""
    q, k, _ = dimensions(q, k, k)
    laws = [list_coupling_law(q, k, s) for s in range(1, k)]
    return q + sum((d + p for d, p in laws), F(0)), q + sum(d + 1 for d, _ in laws)


def _draw_list(active, q: int, k: int, s: int, rng) -> tuple[int, ...]:
    d, p = list_coupling_law(q, k, s)
    length = d + int(rng.randrange(p.denominator) < p.numerator)
    return tuple(rng.sample(active, length))


def _surrogate(active: set[int], menu: tuple[int, ...], used: list[int], s: int, k: int):
    initial = [i for i in menu if used[i]]
    pool = sorted(active.intersection(menu).difference(initial))
    core = set(initial + pool[: s - len(initial)])
    outside = sorted(set(range(len(used))) - active - set(menu))
    spares = sorted((set(menu) & active) - core)
    if not (
        len(core) == s
        and len(outside) == len(spares)
        and len(spares) + len(set(menu) - active) + s == k
        and not any(used[i] for i in spares)
    ):
        raise ArithmeticError("surrogate matching")
    return core, dict(zip(outside, spares, strict=True))


class ListArchive:
    """Offline exact adaptive replay combining Cubitt et al. (2010) and Ding et al. (2026)."""

    def __init__(self, q: int, k: int, rng):
        self.q, self.k, _ = dimensions(q, k, k)
        order = rng.sample(range(self.q), self.q)
        self.first = tuple(order[: self.q - self.k + 1])
        self.extra = tuple(
            (
                order[self.q - self.k + s],
                _draw_list(order[: self.q - self.k + s], self.q, self.k, s, rng),
            )
            for s in range(1, self.k)
        )
        lists = Counter(i for _, y in self.extra for i in y)
        self.cap = tuple(1 + lists[i] for i in range(self.q))

    def stream(self, rng) -> ListReader:
        return ListReader(self, rng)


class ListReader:
    """Causal trajectory reader for ListArchive."""

    def __init__(self, bank: ListArchive, rng):
        self.bank = bank
        self.rng = rng
        self.used = [0] * bank.q
        self.t = 0
        self.active = set(bank.first)

    def step(self, weights) -> tuple[int, int]:
        return self.subset(project(weights, self.bank.q, self.bank.k, self.rng))

    def subset(self, labels) -> tuple[int, int]:
        menu = tuple(map(index, labels))
        if self.t >= self.bank.k:
            raise ValueError("exhausted")
        if (
            len(menu) != self.bank.k
            or len(set(menu)) != self.bank.k
            or min(menu) < 0
            or max(menu) >= self.bank.q
        ):
            raise ValueError("invalid menu")
        if self.t == 0:
            label = self.rng.choice(sorted(self.active.intersection(menu)))
        else:
            core, move = _surrogate(self.active, menu, self.used, self.t, self.bank.k)
            new, sample = self.bank.extra[self.t - 1]
            inside = sorted(core.intersection(sample))
            label = self.rng.choice(inside) if inside else move.get(new, new)
            self.active.add(new)
        slot = self.used[label]
        if label not in menu or slot >= self.bank.cap[label]:
            raise ArithmeticError("insufficient purchases")
        self.used[label] += 1
        self.t += 1
        return label, slot


# --- Exact Rank and RankMax expectations ---


def rank_max_expected_purchases(q: int = 20, k: int = 10, n: int = 10) -> F:
    """Exact expected purchases for RankMax: q * E[max occupancy of n throws in k bins]."""
    cdfs = max_cdf(k, n)
    den = k**n
    expected_max = sum(F(den - cdfs[t], den) for t in range(n))
    return q * expected_max


def rank_expected_purchases(q: int = 20, k: int = 10, n: int = 10) -> F:
    """Exact expected purchases for Rank: n + (q - k) * E[max occupancy]."""
    cdfs = max_cdf(k, n)
    den = k**n
    expected_max = sum(F(den - cdfs[t], den) for t in range(n))
    return F(n) + (q - k) * expected_max


# --- Exact Switch optimal iid proposal-budget certificate ---

_SWITCH_SUPPORT = (6, 7, 13, 14)
_SWITCH_ACTIVE = (4, 5, 10)


@cache
def _switches(m: int, t: int) -> F:
    return F(1) if t == 10 else F(sum(comb(m, j) for j in range(t)), 2**m)


def _necessary(m: int, s: int) -> F:
    return _switches(m, 11 - s) - F(perm(10, s), 10**s)


@cache
def _billed(m: int) -> F:
    return 20 + 20 * sum(F(min(9, j) * comb(m, j) * 19 ** (m - j), 20**m) for j in range(m + 1))


def _solve_linear(A, b) -> tuple[F, ...]:
    n = len(b)
    M = [[F(x) for x in row] + [F(v)] for row, v in zip(A, b, strict=True)]
    for k in range(n):
        i = next(idx for idx in range(k, n) if M[idx][k])
        M[k], M[i] = M[i], M[k]
        M[k] = [x / M[k][k] for x in M[k]]
        for j in range(n):
            if j != k:
                M[j] = [x - M[j][k] * y for x, y in zip(M[j], M[k], strict=True)]
    return tuple(row[-1] for row in M)


@cache
def switch_certificate() -> dict:
    """Certify the exact optimal iid proposal-budget / irrevocable-switch price."""
    a = [[1] * 4] + [[_necessary(m, s) for m in _SWITCH_SUPPORT] for s in _SWITCH_ACTIVE]
    w = _solve_linear(a, [1, 0, 0, 0])
    require(min(w) > 0 and sum(w) == 1, "proposal probabilities")
    b, *d = _solve_linear(list(zip(*a)), [_billed(m) for m in _SWITCH_SUPPORT])
    dual = tuple(-v for v in d)
    require(
        min(dual) > 0 and sum(p * _billed(j) for p, j in zip(w, _SWITCH_SUPPORT)) == b,
        "dual mismatch",
    )
    bound = b + sum(v * F(perm(10, s), 10**s) for v, s in zip(dual, _SWITCH_ACTIVE))
    m = 0
    while _billed(m) < bound:
        require(
            _billed(m) + sum(v * _necessary(m, s) for v, s in zip(dual, _SWITCH_ACTIVE)) >= b,
            "lower bound failed",
        )
        m += 1
        require(m <= 100, "tail check exceeded")

    def A_fn(t: int) -> F:
        return sum(p * _switches(j, t) for j, p in zip(_SWITCH_SUPPORT, w))

    ratios = {
        (t, s): A_fn(t - s + 1) * 10**s / (A_fn(t) * perm(10, s))
        for t in range(2, 11)
        for s in range(2, t + 1)
    }
    require(max(ratios.values()) == 1, "sufficient conditions failed")
    return {
        "support": _SWITCH_SUPPORT,
        "probabilities": w,
        "minimum": b,
        "dual": dual,
        "tail_start": m,
    }


def return_expected_purchases() -> F:
    """Exact clipped mean purchases for the Return two-block proposal reader."""
    # Y in {0,1,2,3} with probs (1729, 243, 27, 1)/2000; Z ~ Bin(M, 1/20), M=8 (1/4) or 9 (3/4).
    # Unclipped mean = 20 + 3 + (1/4)*8 + (3/4)*9 = 31.75.
    # Clipped per-label saving = E[(Z - 7)_+] + P(Y=3) * P(Z >= 7).
    p_y = {0: F(1729, 2000), 1: F(243, 2000), 2: F(27, 2000), 3: F(1, 2000)}
    total_per_label = F(0)
    for m, pm in ((8, F(1, 4)), (9, F(3, 4))):
        for z in range(m + 1):
            pz = pm * F(comb(m, z) * 19 ** (m - z), 20**m)
            for y, py in p_y.items():
                total_per_label += py * pz * min(10, 1 + y + min(7, z))
    val = 20 * total_per_label
    require(val == F(1625599999719859, 51200000000000), "return price mismatch")
    return val


# --- Independent-stock lower bounds (product_prices & product_minima) ---


@cache
def _root_bounds(x: F, n: int, bits: int = 56) -> tuple[F, F]:
    if not 0 <= x <= 1 or n < 1:
        raise ValueError("not a root in [0, 1]")
    den = 1 << bits
    need = x.numerator * den**n
    a, b = -1, den
    while a + 1 < b:
        m = (a + b) // 2
        if m**n * x.denominator < need:
            a = m
        else:
            b = m
    return F(max(a, 0), den), F(b, den)


@cache
def _indep_thresholds(k: int):
    if k < 2:
        raise ValueError("at least two")
    one = tuple(
        F(sum(comb(k, j) * (k - 1) ** (k - j) for j in range(t + 1)), k**k) for t in range(k)
    )
    allk = tuple(F(x, k**k) for x in max_cdf(k, k)[:k])
    caps: list[tuple[F, ...]] = [()]
    for t in range(1, k):
        cap = one[t]
        if cap**k <= allk[t]:
            caps.append((cap,) * k)
        else:
            caps.append(
                tuple(min(cap, _root_bounds(allk[t] / cap**j, k - j)[1]) for j in range(k))
            )
    return one, allk, tuple(caps)


def _ordered_charge(weights: list[F], k: int, t: int) -> F:
    w = sorted(weights, reverse=True)
    one, _, caps = _indep_thresholds(k)
    total = sum(w)
    return min(
        (1 - one[t]) * sum(w[:j]) + (1 - r) * (total - sum(w[:j])) for j, r in enumerate(caps[t])
    )


@cache
def independent_minima(q: int, k: int) -> tuple[tuple[int, ...], ...]:
    """Enumerate minimal sorted support-minima vectors with zero allowed."""

    def finish(prev: int, remaining: int, total: int):
        if remaining == 1:
            if total >= prev:
                yield (total,) * (q - k + 1)
            return
        for i in range(prev, total // remaining + 1):
            for r in finish(i, remaining - 1, total - i):
                yield (i,) + r

    if not 2 <= k <= q:
        raise ValueError("require q >= k >= 2")
    return tuple((0,) + v for v in finish(0, k - 1, k))


def independent_linear_bounds(prices, k: int) -> tuple[F, F]:
    """Return (all_positive_floor, zero_allowed_floor) for independent label counts."""
    w = sorted(map(F, prices), reverse=True)
    q = len(w)
    if not 2 <= k <= q or min(w) < 0:
        raise ValueError("dimensions or price")
    b, _, _ = _indep_thresholds(k)
    gains = list(accumulate(b, initial=F(1)))
    positive = sum(w) + sum(_ordered_charge(w, k, t) for t in range(1, k))
    zero = min(sum(v * gains[r] for v, r in zip(w, y, strict=True)) for y in independent_minima(q, k))
    return positive, zero


def hungarian_assignment(cost) -> F:
    """Exact rational minimum-weight square assignment with dual optimality check."""
    n = len(cost)
    if n == 0 or any(len(row) != n for row in cost):
        raise ValueError("square matrix required")
    u = [0] * (n + 1)
    v = [0] * (n + 1)
    p = [0] * (n + 1)
    for r in range(1, n + 1):
        p[0] = r
        prev = [0] * (n + 1)
        best: list = [None] * (n + 1)
        used = set()
        j = 0
        while p[j]:
            used.add(j)
            i = p[j]
            for h in range(1, n + 1):
                if h in used:
                    continue
                slack = cost[i - 1][h - 1] - u[i] - v[h]
                if best[h] is None or slack < best[h]:
                    prev[h] = j
                    best[h] = slack
            change, z = min((best[h], h) for h in range(1, n + 1) if h not in used)
            for h in used:
                u[p[h]] += change
                v[h] -= change
            for h in range(1, n + 1):
                if h not in used:
                    best[h] -= change
            j = z
        while j:
            p[j] = p[prev[j]]
            j = prev[j]
    if sorted(p[1:]) != list(range(1, n + 1)) or any(
        u[i + 1] + v[j + 1] > x for i, row in enumerate(cost) for j, x in enumerate(row)
    ):
        raise ArithmeticError("invalid dual")
    value = sum(cost[p[j] - 1][j - 1] for j in range(1, n + 1))
    if value != sum(u[1:]) + sum(v[1:]):
        raise ArithmeticError("duality gap")
    return value


def independent_schedule_bounds(prices) -> tuple[F, F]:
    """Exact (all_positive_floor, zero_allowed_floor) for position-dependent schedules."""
    grid = tuple(tuple(map(F, row)) for row in prices)
    q = len(grid)
    k = len(grid[0])
    dimensions(q, k, k)
    if k < 2 or any(len(row) != k or min(row) < 0 for row in grid):
        raise ValueError("invalid grid")
    b, _, _ = _indep_thresholds(k)
    cols = tuple(zip(*grid, strict=True))
    positive = sum(cols[0]) + sum(_ordered_charge(list(cols[t]), k, t) for t in range(1, k))
    base = sum(c * (1 - p) for row in grid for c, p in zip(row, b, strict=True))
    inc = [tuple(accumulate((p * v for p, v in zip(b, row, strict=True)), initial=F(0))) for row in grid]
    best = min(hungarian_assignment([[d[i] for i in z] for d in inc]) for z in independent_minima(q, k))
    return positive, base + best


# --- Structured verified baseline table for Q=20, K=10, cap 0.1 ---


@dataclass(frozen=True)
class BaselineRecord:
    name: str
    expected_purchases: float
    exact_fraction: str | None
    is_lower_bound: bool
    hard_cap: int | None
    ten_saving_pct: float
    category: str
    notes: str


def baseline_table() -> list[BaselineRecord]:
    """Return the verified equal-price comparator table for Q=20, K=10, max p_i <= 0.1."""
    opt = OPTIMAL_MEAN
    rank_max = rank_max_expected_purchases(20, 10, 10)
    rank_val = rank_expected_purchases(20, 10, 10)
    list_mean, list_cap = list_coupling_price(20, 10)
    indep_pos, indep_zero = independent_linear_bounds([1] * 20, 10)
    indep_min = min(indep_pos, indep_zero)
    sw = switch_certificate()["minimum"]
    ret = return_expected_purchases()
    wildcard = F(47343053071717, 1562500000000)
    two_map = F(446271666297, 13750000000)
    cap31 = F("29.731622762")

    def rec(name, val, exact, is_lb, cap, cat, notes):
        saving = float((1 - opt / val) * 100)
        return BaselineRecord(
            name=name,
            expected_purchases=float(val),
            exact_fraction=exact,
            is_lower_bound=is_lb,
            hard_cap=cap,
            ten_saving_pct=saving,
            category=cat,
            notes=notes,
        )

    return [
        rec("Exhaustive Full", F(200), "200", False, 200, "naive", "10 independent slots per label; no-miss cursor replay."),
        rec("Dedicated Rounds", F(110), "110", True, None, "naive", "Optimal one-turn hitting list (11) repeated across 10 disjoint turns."),
        rec("RankMax", rank_max, f"{rank_max.numerator}/{rank_max.denominator}", False, 200, "baseline", "Shared rank digits buying maximum occupancy M on all 20 labels."),
        rec("Rank", rank_val, f"{rank_val.numerator}/{rank_val.denominator}", False, 100, "baseline", "10 base labels + 10 spare labels stocked to M."),
        rec("Cubitt-Ding List", list_mean, f"{list_mean.numerator}/{list_mean.denominator}", False, list_cap, "published_reduction", "Composition of Cubitt et al. (2010) and Ding et al. (2026); O(q) online reader."),
        rec("Promote (pre-lock)", F("33.99977902"), None, False, None, "internal_prelock", "Randomized subset promotion of eligible increments."),
        rec("Independent Stocks (floor)", indep_min, f"{indep_min.numerator}/{indep_min.denominator}", True, None, "lower_bound", "Necessary lower bound for any mutually independent label count law."),
        rec("Switch (pre-lock)", sw, f"{sw.numerator}/{sw.denominator}", False, 34, "internal_prelock", "Exact optimum for iid proposal budget with irrevocable switch to base."),
        rec("Two-Map Shared-History (floor)", two_map, f"{two_map.numerator}/{two_map.denominator}", True, None, "lower_bound", "Lower bound for couplings preserving conditional laws given full round 1-2 maps."),
        rec("Hand-Set Posterior", F("31.79602568"), None, False, None, "internal_prelock", "Adversarial choice on the disclosed Ten state space."),
        rec("Return (pre-lock)", ret, f"{ret.numerator}/{ret.denominator}", False, 32, "internal_prelock", "Two-block proposal reader; hard cap 32 beats registered Ten cap 35."),
        rec("Wildcard (post-lock)", wildcard, f"{wildcard.numerator}/{wildcard.denominator}", False, 200, "internal_postlock", "Independent deferred-rank 45-table reader; cuts margin over Ten to 2.01%."),
        rec("Ten Cap-31 (minimum cap)", cap31, f"{cap31.numerator}/{cap31.denominator}", False, 31, "optimal_capped", "Smallest feasible hard budget; +0.1375% mean premium over unconstrained optimum."),
        rec("Ten Cap-35 (study optimum)", opt, f"{opt.numerator}/{opt.denominator}", False, 35, "optimal", "Minimum expected inventory, minimum hard cap preserving optimum, minimum variance."),
        rec("Independent Reconstruction", opt, f"{opt.numerator}/{opt.denominator}", False, 36, "internal_postlock", "Problem-only derivation attaining identical optimal mean 29.69080076 (0% gap)."),
    ]
