"""Prepaid allocation compiler for Q=20 labels, K=10 adaptive turns, cap 0.1.

Compiles reduced rational histogram certificates into exact sorted-capacity
transition wheels across all 157 causal transport tables using integer maximum
flow. No linear solver or floating-point arithmetic is used at compilation or
query time.
"""

from __future__ import annotations

from bisect import bisect_left
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
import json
from math import comb
from pathlib import Path

from .transport import flow, masses, pick, require, split, wheel

K = 10
Q = 20
OPTIMAL_MEAN = F(742270019, 25000000)

CERTIFICATES_DIR = Path(__file__).resolve().parent / "certificates"
CERTIFICATE_SHA256 = {
    "adaptive_general_ten_profile.json": "81e593f714c39ec838e483f20c293ea2d8e76d6759c7fd98e35176343ca6efc9",
    "hard_cap_31.json": "2fef76fd46faca602628c1fd382a6301f44b9e6a0055503820a2e126bb5326d7",
    "hard_cap_32.json": "e150e428b8f94bb6a0f2c95eb1c10510a386399178ba80329c5d6c4307b1e69e",
    "hard_cap_33.json": "a8c306afa008e7b36fd1c5d127c36c0f809dd157579e7e4aa5e4c43c86611c79",
    "hard_cap_34.json": "70360a5c993f071881a0bb14728cabda60b68aa3bbaabdf8c3069274991cef0c",
    "hard_cap_35.json": "4fa77ba53d0eb1e3509933f326a35f38f849637d9b8d8fd702e8cf272f222357",
    "hard_cap_tails.json": "69b992154d7ff8eee233a8f426af2c3886c831554b36994e5921b81a7a1707de",
}


def certificate_path(filename: str) -> Path:
    """Return the path to a bundled rational certificate file."""
    path = CERTIFICATES_DIR / filename
    if not path.is_file():
        raise FileNotFoundError(f"missing certificate {filename}")
    return path


def load_certificate(filename: str, verify_digest: bool = True):
    """Load and optionally SHA-256-verify a bundled JSON certificate."""
    path = certificate_path(filename)
    raw = path.read_bytes()
    if verify_digest and filename in CERTIFICATE_SHA256:
        digest = sha256(raw).hexdigest()
        if digest != CERTIFICATE_SHA256[filename]:
            raise ValueError(f"SHA-256 mismatch for {filename}: {digest}")
    return json.loads(raw)


def unpack(rows) -> dict:
    """Expand compact [s, a, high, j, weight] certificate rows into sorted-histogram laws."""
    law: dict = defaultdict(dict)
    for s, a, high, j, w in rows:
        n = 19 if s == -1 else 10 + s
        z = (1,) * (n - j) + (2,) * (j - len(high)) + tuple(high)
        key = (-1, 0) if s == -1 else (s, a)
        v = (a,) + z if s == -1 else z
        require(
            0 <= a <= 10
            and len(z) == n
            and 0 <= len(high) <= j <= n
            and (not high or min(high) >= 3)
            and max(z) <= K
            and z == tuple(sorted(z))
            and v not in law[key],
            "invalid histogram",
        )
        law[key][v] = F(w)
    keys = {(10, 10), (-1, 0)} | {
        (s, a) for s in range(1, 10) for a in range(min(s, 8) + 1)
    }
    require(set(law) == keys, "missing profile")
    for (s, a), row in law.items():
        masses(row)
        if not a and s != -1:
            require(set(row) == {(1,) * (s + 10)}, "terminal idle law")
    return dict(law)


@lru_cache(None)
def marks(m: int, n: int, b: int) -> tuple[tuple[tuple[int, ...], int, F], ...]:
    """Sorted counts for n named bins and b pooled blank bins across m fair throws."""
    row: dict = {((0,) * n, 0): 1}
    for _ in range(m):
        new: Counter = Counter()
        for (x, a), v in row.items():
            if b:
                new[x, a + 1] += v * b
            for j in range(n):
                y = x[:j] + (x[j] + 1,) + x[j + 1 :]
                new[tuple(sorted(y)), a] += v
        row = new
    den = (n + b) ** m
    require(sum(row.values()) == den, "wrong multinomial")
    return tuple((x, a, F(v, den)) for (x, a), v in row.items())


def named(m: int, s: int, g: int):
    """Joint law of g omitted-old counts and one newly distinguished fresh count u."""
    f = s + g
    for u in range(m + 1):
        w = F(comb(m, u) * (f - 1) ** (m - u), f**m)
        for x, a, p in marks(m - u, g, s - 1):
            yield x, u, a, p * w


def fresh(dest: Counter, old: tuple[int, ...], n: int, u: int, stock: tuple[int, ...], prob: F) -> None:
    """Insert a distinguished fresh winner of height u + 1 into the sorted fresh menu block."""
    for v, w, t in split(stock, n - 1):
        j = bisect_left(v, u + 1)
        y = old + v[:j] + (u + 1,) + v[j:] + w
        dest[y, len(old) + j] += prob * t


def ordinary(law: dict, s: int, m: int, g: int) -> tuple[Counter, Counter]:
    """Source and tagged-target distributions for an ordinary fresh-branch transition (h <= 8)."""
    src: Counter = Counter()
    dst: Counter = Counter()
    for x, a, p in marks(m, g, s):
        for c, v in law[s, a].items():
            for b, d, w in split(c, s + g):
                src[x + b + d] += p * v * w
    for x, u, a, p in named(m - 1, s, g):
        for c, v in law[s - 1, a].items():
            fresh(dst, x, s + g, u, c, p * v)
    return src, dst


def initial(law: dict) -> tuple[Counter, Counter]:
    """Source and tagged-target distributions for the first request (h = 10)."""
    src: Counter = Counter()
    dst: Counter = Counter()
    for c, p in law[10, 10].items():
        for a, b, v in split(c, 10):
            src[a + b] += p * v
    for (x, *c), p in law[-1, 0].items():
        fresh(dst, (), 10, x, tuple(c), p)
    return src, dst


def second(law: dict, g: int) -> tuple[Counter, Counter]:
    """Source and tagged-target distributions for the special second transition (h = 9).

    Places the first observed label in slot 0 regardless of whether it lies in the
    second menu (g = 0: present; g = 1: omitted).
    """
    src: Counter = Counter()
    dst: Counter = Counter()
    f = 9 + g
    for (x, *c), p in law[-1, 0].items():
        for b, d, w in split(tuple(c), f):
            src[(x,) + b + d] += p * w
    if not g:
        for (x,), a, p in marks(8, 1, 9):
            for c, v in law[9, a].items():
                for b, d, w in split(c, 9):
                    dst[(x + 1,) + b + d, 0] += p * v * w / 10
    for x, u, a, p in named(8, 9, 1):
        for c, v in law[8, a].items():
            fresh(dst, x, f, u, c, p * v * f / 10)
    return src, dst


def compile_moves(src: dict, dst: dict, left: int, width: int) -> dict:
    """Partition by active-menu heights >= 3 and compile disjoint integer transport wheels."""

    def part(x):
        return tuple(t for t in x[left : left + width] if t >= 3)

    grouped: dict = defaultdict(dict)
    goals: dict = defaultdict(dict)
    for x, v in src.items():
        grouped[part(x)][x] = v
    for (y, j), v in dst.items():
        goals[part(y)][y, j] = v
    require(
        set(grouped) == set(goals) and sum(src.values()) == sum(dst.values()) == 1,
        "bad partition",
    )
    wheels: dict = {}
    for a, row in grouped.items():
        p = sum(row.values())
        _, out = flow(
            {x: v / p for x, v in row.items()},
            {y: v / p for y, v in goals[a].items()},
        )
        for x, weights in out.items():
            wheels[x] = wheel(weights)
    return wheels


class Plan:
    """Compiled exact replay plan for Q=20 labels and K=10 turns."""

    def __init__(self, law: dict):
        self.law = law
        self.initial = wheel(masses(law[K, K])[1])
        self.mean: F = sum(sum(v) * p for v, p in law[K, K].items())
        self.max_total: int = max(sum(v) for v in law[K, K])
        self.min_total: int = min(sum(v) for v in law[K, K])
        self.tables: dict[tuple[int, int, int], dict] = {
            (K, K, 0): compile_moves(*initial(law), 0, K)
        }
        for g in (0, 1):
            self.tables[9, 9, g] = compile_moves(*second(law, g), 1, 9 + g)
        for s in range(2, 10):
            for m in range(2, min(s, 8) + 1):
                for g in range(11 - s):
                    self.tables[s, m, g] = compile_moves(*ordinary(law, s, m, g), g, s + g)


@lru_cache(1)
def certified_study() -> Plan:
    """Compile and cache the SHA-256-verified Cap-35 mean-optimal plan (study protocol)."""
    rows = load_certificate("hard_cap_35.json", verify_digest=True)
    plan = Plan(unpack(rows))
    require(
        plan.mean == OPTIMAL_MEAN and len(plan.tables) == 157 and plan.max_total == 35,
        "invalid study certificate",
    )
    return plan


@lru_cache(1)
def certified_initial() -> Plan:
    """Compile and cache the SHA-256-verified Cap-36 initial mean-optimal plan."""
    rows = load_certificate("adaptive_general_ten_profile.json", verify_digest=True)
    plan = Plan(unpack(rows))
    require(
        plan.mean == OPTIMAL_MEAN and len(plan.tables) == 157 and plan.max_total == 36,
        "invalid initial certificate",
    )
    return plan


@lru_cache(8)
def certified_cap(budget: int) -> Plan:
    """Compile and cache the SHA-256-verified optimal plan for hard budget B in {31..35}."""
    if budget not in (31, 32, 33, 34, 35):
        raise ValueError("hard-budget certificates exist for budgets 31..35")
    if budget == 35:
        return certified_study()
    rows = load_certificate(f"hard_cap_{budget}.json", verify_digest=True)
    plan = Plan(unpack(rows))
    require(len(plan.tables) == 157 and plan.max_total == budget, "invalid capped certificate")
    return plan


class Archive:
    """Private prepaid inventory drawn from a compiled Plan."""

    q = Q
    k = n = K

    def __init__(self, rng, plan: Plan | None = None):
        self.plan = certified_study() if plan is None else plan
        self.cap: tuple[int, ...] = tuple(rng.sample(pick(self.plan.initial, rng), Q))

    def stream(self, rng):
        from .replay import Reader

        return Reader(self, rng)
