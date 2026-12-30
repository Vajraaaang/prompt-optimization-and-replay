"""Exact integer monotone transport, wheel sampling, and small-horizon urn compiler.

All arithmetic uses exact Python integers and Fractions. Infeasible transport
requests raise NoFlow with an explicit Hall separating cut.
"""

from __future__ import annotations

from bisect import bisect_right
from collections import Counter, deque
from fractions import Fraction as F
from functools import cache, lru_cache
from itertools import combinations_with_replacement
from math import comb, factorial, lcm, prod
from operator import index

from .projection import dimensions, max_cdf, project


def require(test: bool, reason: str) -> None:
    """Assert an invariant using ArithmeticError regardless of optimization flags."""
    if not test:
        raise ArithmeticError(reason)


def masses(row: dict) -> tuple[int, dict]:
    """Normalize a rational probability dictionary to a common integer denominator."""
    require(bool(row) and min(row.values()) > 0 and sum(row.values()) == 1, "not a probability")
    unit = lcm(*(x.denominator for x in row.values()))
    return unit, {y: int(v * unit) for y, v in row.items()}


def wheel(weights: dict) -> tuple[tuple[int, ...], tuple]:
    """Compile positive integer weights into cumulative cutpoints for O(log d) draws."""
    boundaries: list[int] = []
    values: list = []
    total = 0
    for y, v in weights.items():
        require(type(v) is int and v > 0, "not a positive integer")
        total += v
        boundaries.append(total)
        values.append(y)
    require(total > 0, "empty wheel")
    return tuple(boundaries), tuple(values)


def pick(w: tuple[tuple[int, ...], tuple], rng):
    """Sample one outcome from a compiled integer wheel."""
    cuts, y = w
    return y[bisect_right(cuts, rng.randrange(cuts[-1]))]


class NoFlow(ArithmeticError):
    """Raised when a monotone transport problem is infeasible, carrying a Hall cut."""

    def __init__(self, gap: F, source: tuple, demand: tuple):
        self.gap = gap
        self.source = source
        self.demand = demand
        super().__init__(f"missing mass {gap}")


def covers(x: tuple[int, ...], y: tuple[int, ...]) -> bool:
    """Return True iff every coordinate of source vector x dominates target vector y."""
    return all(a >= b for a, b in zip(x, y, strict=True))


def flow(source: dict, target: dict) -> tuple[int, dict]:
    """Compute an exact integer coordinatewise-monotone bipartite transport.

    Target keys have the form (vector, winner_tag). Raises NoFlow with a
    verifiable separating cut if no coordinatewise nonincreasing coupling exists.
    """
    a, stock = masses(source)
    b, need = masses(target)
    u = lcm(a, b)
    have = {x: v * (u // a) for x, v in stock.items()}
    required = {y: v * (u // b) for y, v in need.items()}
    links = {y: [x for x in source if covers(x, y[0])] for y in target}
    outgoing: dict = {x: {} for x in source}
    for goal in sorted(target, key=lambda y: (len(links[y]), -sum(y[0]))):
        left = required[goal]
        while left:
            queue = deque([goal])
            to_x: dict = {}
            to_y: dict = {goal: None}
            end = None
            while queue and end is None:
                y = queue.popleft()
                for x in links[y]:
                    if x in to_x:
                        continue
                    to_x[x] = y
                    if have[x]:
                        end = x
                        break
                    for d in outgoing[x]:
                        if d not in to_y:
                            to_y[d] = x
                            queue.append(d)
            if end is None:
                cut = sum(required[z] for z in to_y) - sum(stock[z] * (u // a) for z in to_x)
                require(cut == left, "bad cut")
                raise NoFlow(F(left, u), tuple(to_x), tuple(to_y))
            take = min(have[end], left)
            x = end
            while (y := to_x[x]) != goal:
                x = to_y[y]
                take = min(take, outgoing[x][y])
            require(take > 0, "stalled")
            have[end] -= take
            left -= take
            x = end
            while True:
                y = to_x[x]
                outgoing[x][y] = outgoing[x].get(y, 0) + take
                if y == goal:
                    break
                x = to_y[y]
                outgoing[x][y] -= take
                if not outgoing[x][y]:
                    del outgoing[x][y]
    got = Counter()
    for x, edges in outgoing.items():
        require(sum(edges.values()) == stock[x] * (u // a), "row conservation")
        for y, v in edges.items():
            require(v > 0 and covers(x, y[0]), "invalid move")
            got[y] += v
    require(dict(got) == required, "column conservation")
    return u, outgoing


@lru_cache(8192)
def split(row: tuple[int, ...], n: int) -> tuple[tuple[tuple[int, ...], tuple[int, ...], F], ...]:
    """Hypergeometric split of a sorted histogram into an n-subset and its complement."""
    tot = comb(len(row), n)
    items = tuple(Counter(row).items())
    res: list[tuple[tuple[int, ...], tuple[int, ...], F]] = []

    def candidates(i: int, remaining: int, ones: tuple[int, ...], other: tuple[int, ...], ways: int):
        if i == len(items):
            if remaining == 0:
                res.append((ones, other, F(ways, tot)))
            return
        v, m = items[i]
        for t in range(min(m, remaining) + 1):
            candidates(
                i + 1,
                remaining - t,
                ones + (v,) * t,
                other + (v,) * (m - t),
                ways * comb(m, t),
            )

    candidates(0, n, (), (), 1)
    require(tot > 0 and sum(x[2] for x in res) == 1, "group partition")
    return tuple(res)


def inverse(N: int, s: int, p: F) -> F:
    """Invert the linearly interpolated subset hit probability 1 - C(N - t, s) / C(N, s)."""
    if not p:
        return F(0)
    den = comb(N, s)
    lo, hi = 0, N - s + 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if den * (1 - p) <= comb(N - mid, s):
            lo = mid
        else:
            hi = mid
    t = (comb(N - lo, s) - den * (1 - p)) / comb(N - lo - 1, s - 1)
    require(0 <= t <= 1, "bad inversion")
    return lo + t


def balanced(layers: list[F]) -> dict[tuple[int, ...], F]:
    """Round layer expectations to adjacent integers while preserving monotone nesting."""
    mix: dict[tuple[int, ...], F] = {(): F(1)}
    for value in reversed(layers):
        base = int(value)
        frac = value - base
        new: Counter = Counter()
        for state, weight in sorted(
            mix.items(),
            key=lambda kv: (not kv[0] or kv[0][0] <= base, sum(kv[0])),
        ):
            up = min(frac, weight)
            if up:
                new[(base + 1,) + state] += up
                frac -= up
            if up < weight:
                new[(base,) + state] += weight - up
        require(frac == 0, "unrounded mass")
        mix = dict(new)
    for row in mix:
        require(all(a >= b for a, b in zip(row, row[1:])), "crossed layers")
    for i, y in enumerate(layers):
        require(sum(a[i] * p for a, p in mix.items()) == y, "layer mean")
    return mix


def stock_from_layers(N: int, row: tuple[int, ...]) -> tuple[int, ...]:
    """Convert layer counts (R_1, R_2, ...) into a sorted length-N capacity tuple."""
    ends = (N,) + tuple(row) + (0,)
    return tuple(i for i, (a, b) in enumerate(zip(ends, ends[1:]), 1) for _ in range(a - b))


@cache
def tails(s: int, m: int) -> tuple[F, ...]:
    if m < 2:
        return ()
    den = s**m
    return tuple(1 - F(z, den) for z in max_cdf(s, m)[1:-1])


def empty(q: int, r: int, s: int, seen: tuple[int, ...]) -> tuple[F, ...]:
    return (F(0),) * (r - 1)


def profile34(q: int, r: int, s: int, seen: tuple[int, ...]) -> tuple[F, ...]:
    if r <= 1 or not max(seen, default=0) or sum(seen) == r:
        return empty(q, r, s, seen)
    if r == 2:
        return (F(4, 100),)
    if r == 3:
        top = max(seen)
        return F(20 if top == 1 else 17, 100), F(3 if top == 2 and q >= 24 else 0, 1000)
    raise ValueError("profile out of range")


def states(q: int, k: int, r: int, d: int, floors=empty) -> dict:
    """Construct a symmetric candidate posterior law for small-horizon urn compilation."""
    if r == 0:
        return {((0,) * d, (0,) * (q - d)): F(1)}
    s = k - d
    N = q - d
    dist: Counter = Counter()
    for a in combinations_with_replacement(range(r + 1), d):
        m = r - sum(a)
        if m < 0:
            continue
        numerator = factorial(r) * s**m * factorial(d)
        denom = (
            k**r
            * factorial(m)
            * prod(map(factorial, a))
            * prod(map(factorial, Counter(a).values()))
        )
        p = F(numerator, denom)
        low = floors(q, r, s, a)
        require(len(low) == r - 1, "floor dimensions")
        hits = tails(s, m)
        vec = [
            max(N * low[j], inverse(N, s, hits[j]) if j < len(hits) else F(0))
            for j in range(r - 1)
        ]
        for layers, prob in balanced(vec).items():
            dist[a, stock_from_layers(N, layers)] += p * prob
    masses(dist)
    return dict(dist)


def inputs(pi: dict, k: int, b: int) -> dict:
    result: Counter = Counter()
    for (a, z), p in pi.items():
        for i, j, t in split(a, b):
            for x, y, u in split(z, k - b):
                result[i + j + x + y] += p * t * u
    return dict(result)


def outputs(pi: dict, k: int, d: int, b: int, is_new: bool) -> dict:
    active_count = k - b if is_new else b
    result: Counter = Counter()
    if not active_count:
        return {}
    for (a, z), p in pi.items():
        for (take,), others, w in split(a, 1):
            for i, j, t in split(others, b if is_new else b - 1):
                for x, y, u in split(z, k - b - int(is_new)):
                    base = d if is_new else 0
                    group = x if is_new else i
                    new = tuple(sorted((*group, take + 1)))
                    tag = base + new.index(take + 1)
                    need = i + j + new + y if is_new else new + j + x + y
                    result[need, tag] += p * w * t * u * F(active_count, k)
    return dict(result)


def distributions(priors: dict, r: int, d: int, b: int, k: int) -> tuple[dict, dict]:
    src = inputs(priors[r, d], k, b)
    dst: Counter = Counter()
    if b:
        dst.update(outputs(priors[r - 1, d], k, d, b, False))
    if b < k:
        dst.update(outputs(priors[r - 1, d + 1], k, d, b, True))
    return src, dict(dst)


def categories(q: int, k: int, n: int):
    for r in range(n, 0, -1):
        for d in (range(1, n - r + 1) if r < n else (0,)):
            for b in range(max(0, k + d - q), min(d, k) + 1):
                yield r, d, b


class Table:
    """Four-group transport compiler for small certified (q, k, n) urn instances."""

    def __init__(self, q: int, k: int, n: int, floors=None, priors=None):
        self.q, self.k, self.n = dimensions(q, k, n)
        if n > k:
            raise ValueError("default urn model requires n <= k")
        if floors is None:
            floors = {4: profile34, 3: profile34}.get(k, empty) if k == n else empty
        if priors is None:
            priors = {
                (r, d): states(q, k, r, d, floors)
                for r in range(n, -1, -1)
                for d in (range(1, n - r + 1) if r < n else (0,))
            }
        for (r, d), dist in priors.items():
            masses(dist)
            for a, z in dist:
                require(len(a) == d and len(z) == q - d, "bad stock lengths")
                require(a == tuple(sorted(a)) and z == tuple(sorted(z)), "unsorted law")
                require(all(type(t) is int and 0 <= t <= r for t in a + z), "bad credit")
        self.initial = wheel(masses(priors[n, 0])[1])
        self.links: dict = {}
        self.priors = priors
        for r, d, b in categories(q, k, n):
            x, y = distributions(priors, r, d, b, k)
            try:
                _, arcs = flow(x, y)
            except NoFlow as err:
                err.key = (r, d, b)
                raise
            self.links[r, d, b] = {s: wheel(row) for s, row in arcs.items()}


@lru_cache(16)
def compile_table(q: int, k: int, n: int) -> Table:
    return Table(q, k, n)


class Urn:
    """Exact causal sampler for small certified (q, k, n) instances."""

    def __init__(self, q: int, k: int, n: int, rng, table: Table | None = None):
        self.q, self.k, self.n = dimensions(q, k, n)
        self.table = compile_table(q, k, n) if table is None else table
        if (q, k, n) != (self.table.q, self.table.k, self.table.n):
            raise ValueError("different table")
        _, v = pick(self.table.initial, rng)
        self.cap = tuple(rng.sample(v, q))

    def stream(self, rng) -> UrnReader:
        return UrnReader(self, rng)


class UrnReader:
    """Causal reader for small certified Urn instances."""

    def __init__(self, bank: Urn, rng):
        self.bank = bank
        self.rng = rng
        self.left = list(bank.cap)
        self.used = [0] * bank.q
        self.t = 0
        self.d = 0

    def step(self, w) -> tuple[int, int]:
        b = self.bank
        return self.subset(project(w, b.q, b.k, self.rng))

    def subset(self, labels) -> tuple[int, int]:
        rng, b = self.rng, self.bank
        if self.t >= b.n:
            raise ValueError("archive horizon exhausted")
        menu = frozenset(map(index, labels))
        if len(labels) != b.k or len(menu) != b.k or min(menu) < 0 or max(menu) >= b.q:
            raise ValueError("invalid menu")
        groups: list[list[int]] = [[], [], [], []]
        for j in rng.sample(range(b.q), b.q):
            role = (0 if self.used[j] else 2) + int(j not in menu)
            groups[role].append(j)
        ordered = [j for group in groups for j in sorted(group, key=self.left.__getitem__)]
        state = tuple(self.left[j] for j in ordered)
        kernel = b.table.links[b.n - self.t, self.d, len(groups[0])]
        y, tag = pick(kernel[state], rng)
        j = ordered[tag]
        nxt = [0] * b.q
        for i, v in zip(ordered, y, strict=True):
            nxt[i] = v
        nxt[j] -= 1
        h = self.used[j]
        if j not in menu or h >= b.cap[j] or nxt[j] < 0:
            raise ArithmeticError("illegal allocation")
        self.t += 1
        self.d += int(h == 0)
        self.used[j] += 1
        self.left = nxt
        return j, h
