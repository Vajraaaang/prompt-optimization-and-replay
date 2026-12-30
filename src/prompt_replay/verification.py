"""Independent exact rational verification of replay plans, lower bounds, and hard budgets.

All proofs verified here use exact Python integer and Fraction arithmetic:
1. Independent labelled-mass verification across all 157 transition tables
   (verifying 299,295,981 labelled source configurations for the Cap-36 profile
   and 14,253 sorted source rows for Cap-35).
2. Finite converse proving hard cap <= 30 is infeasible (with exact TV gap
   154314013 / 2011225000000) and proving sharp lower bounds, dispersion optima,
   and threshold tail intervals for hard caps 31..35.
3. Independent labelled-mass checker for small-horizon Urn tables.
"""

from __future__ import annotations

from collections import Counter
from fractions import Fraction as F
from functools import cache, lru_cache
from itertools import combinations
from math import comb, factorial as fact, prod

from .allocation import OPTIMAL_MEAN, Plan, initial, load_certificate, ordinary, second, unpack

D = comb(20, 10)
DISTINCT = F(fact(10), 10**10)
HARD_CAP_MEANS = {
    31: F("29.731622762"),
    32: F("29.6908580777"),
    33: F("29.6908011857"),
    34: F("29.6908007645"),
    35: F("29.69080076"),
}


def ensure(ok: bool, msg: str = "invalid transition certificate") -> None:
    if not ok:
        raise ArithmeticError(msg)


@lru_cache(8192)
def choices(row: tuple[int, ...]) -> int:
    """Multinomial orbit size of a sorted tuple."""
    return fact(len(row)) // prod(fact(k) for k in Counter(row).values())


def wheel_weights(wheel: tuple[tuple[int, ...], tuple]) -> dict:
    """Recover exact rational transition probabilities from a compiled integer wheel."""
    v, names = wheel
    ensure(len(v) == len(names) and len(set(names)) == len(names), "duplicate wheel keys")
    ensure(
        all(type(b) is int and a < b for a, b in zip((0,) + v[:-1], v, strict=True)),
        "non-monotone wheel cutpoints",
    )
    return {name: F(b - a, v[-1]) for name, a, b in zip(names, (0,) + v[:-1], v, strict=True)}


def count_p(m: int, den: int, b: tuple[int, ...]) -> F:
    """Exact multinomial probability of assigning m balls to specific named counts b."""
    left = m - sum(b)
    if min(b, default=0) < 0 or left < 0:
        return F(0)
    return F(fact(m) * (den - len(b)) ** left, den**m * fact(left) * prod(fact(t) for t in b))


def contents(rows) -> Counter:
    """Parse raw certificate rows into exact histogram-keyed probability masses."""
    laws: Counter = Counter()
    for s, a, H, j, w in rows:
        n = 19 if s == -1 else 10 + s
        ensure(all(type(u) is int and 3 <= u <= 10 for u in H) and len(H) <= j <= n)
        v = Counter(H)
        v[2] = j - len(H)
        v[1] = n - j
        key = (s, a, tuple(v[t] for t in range(1, 11)))
        ensure(key not in laws and F(w) > 0)
        laws[key] = F(w)
    return laws


def density(law: Counter, s: int, a: int, z: tuple[int, ...]) -> F:
    if any(v < 1 or v > 10 for v in z):
        return F(0)
    return law[s, a, tuple(z.count(i) for i in range(1, 11))] / choices(tuple(sorted(z)))


def verify_root_prices(law: Counter, root: dict) -> dict:
    """Independently certify the exact lower bound 29.69080076 and high-layer projection match."""
    ensure(
        all(
            len(c) == 20
            and min(c) >= 1
            and max(c) <= 10
            and tuple(sorted(c)) == c
            and v == density(law, 10, 10, c) * choices(c)
            for c, v in root.items()
        )
    )
    hit = lambda j: 1 - F(comb(20 - j, 10), comb(20, 10))
    slope = 1 / (hit(8) - hit(7))
    bound = lambda p: 7 + slope * (p - hit(7))
    ensure(
        all(
            min(j, 10) >= bound(hit(j)) and ((min(j, 10) == bound(hit(j))) == (j in (7, 8)))
            for j in range(21)
        )
    )
    double = bound(1 - DISTINCT)
    excess_sum = 20 * sum(F(comb(10, j) * 9 ** (10 - j) * (j - 2), 10**10) for j in range(3, 11))
    value = sum(sum(c) * v for c, v in root.items())
    ensure(value == 20 + double + excess_sum == OPTIMAL_MEAN)

    occupancy: Counter = Counter({(0,) * 10: 1})
    for _ in range(10):
        nxt: Counter = Counter()
        for row, v in occupancy.items():
            for i in range(10):
                c = row[:i] + (row[i] + 1,) + row[i + 1 :]
                nxt[tuple(sorted(c))] += v
        occupancy = nxt
    need: Counter = Counter()
    for a, v in occupancy.items():
        need[tuple(i for i in a if i >= 3)] += F(v, 10**10)
    supply: Counter = Counter()
    totals: Counter = Counter()
    for c, p in root.items():
        high = tuple(i for i in c if i >= 3)
        totals[sum(c)] += p
        for subset in range(1 << len(high)):
            picked = tuple(v for j, v in enumerate(high) if (subset >> j) & 1)
            supply[picked] += p * F(comb(20 - len(high), 10 - len(picked)), comb(20, 10))
    ensure(need == supply)
    return {
        "value": value,
        "extra_seconds": double,
        "extra_higher": excess_sum,
        "totals": dict(sorted(totals.items())),
        "high_histograms": len(need),
    }


def verify_plan(plan: Plan, rows) -> dict:
    """Independently verify every labelled transition density across all 157 tables."""
    law = contents(rows)
    stats = verify_root_prices(law, wheel_weights(plan.initial))
    expected = {
        (s, m, g) for s in range(2, 10) for m in range(2, min(s, 8) + 1) for g in range(11 - s)
    }
    ensure(set(plan.tables) == expected | {(10, 10, 0), (9, 9, 0), (9, 9, 1)})
    for s in range(1, 10):
        ensure(density(law, s, 0, (1,) * (s + 10)) == 1)
        for a in range(min(8, s) + 1):
            ensure(sum(v for (u, b, _), v in law.items() if (u, b) == (s, a)) == 1)
    ensure(sum(v for (u, _, _), v in law.items() if u == -1) == 1)

    nr = nc = na = labels = 0
    for (s, m, g), kernel in sorted(plan.tables.items()):
        is_second = s == m == 9
        width = 1 if is_second else g
        f = s + g

        def blocks(x):
            ensure(len(x) == width + 10 + s and max(x) <= 10 and min(x) >= 0)
            groups = (x[:width], x[width : width + f], x[width + f :])
            ensure(all(z == tuple(sorted(z)) for z in groups))
            return groups

        columns: Counter = Counter()
        total = F(0)
        for x, menu in kernel.items():
            b, v, w = blocks(x)
            if is_second:
                p = density(law, -1, b[0], v + w)
            else:
                p = count_p(m, f, b) * density(law, s, m - sum(b), v + w)
            n = prod(map(choices, (b, v, w)))
            ensure(p > 0)
            labels += n
            nr += 1
            total += n * p
            for (y, j), a in wheel_weights(menu).items():
                na += 1
                ensure(type(j) is int and 0 <= j < len(y) and y[j] >= 1)
                ensure(all(l <= u for u, l in zip(x, y, strict=True)))
                old = is_second and g == 0 and j == 0
                ensure(old or width <= j < width + f)
                by, vy, wy = blocks(y)
                copies = prod(map(choices, (by, vy, wy))) * (1 if old else vy.count(y[j]))
                columns[by, vy, wy, old, y[j]] += p * n * a / copies
        ensure(total == 1)
        for (b, v, w, old, h), p in columns.items():
            if old:
                a = h - 1
                need = count_p(8, 10, (a,)) * density(law, 9, 8 - a, v + w) / 10
            else:
                removed = list(v)
                removed.remove(h)
                idle = tuple(removed) + w
                if s == 10:
                    need = density(law, -1, h - 1, idle) / 10
                else:
                    counts = b + (h - 1,)
                    denom = 10 if is_second else f
                    need = (
                        count_p(m - 1, denom, counts)
                        * density(law, s - 1, m - 1 - sum(counts), idle)
                        / denom
                    )
            ensure(p == need and p > 0)
        nc += len(columns)
    return {
        **stats,
        "rows": nr,
        "physical_sources": labels,
        "marked_columns": nc,
        "moves": na,
        "tables": len(plan.tables),
    }


def verify_urn_table(tbl) -> dict:
    """Independently check a compiled small-horizon Urn Table in labelled probability units."""
    q, k, n = tbl.q, tbl.k, tbl.n
    pri = tbl.priors
    ensure(wheel_weights(tbl.initial) == pri[n, 0])
    ensure(
        set(tbl.links)
        == {
            (n - j, d, b)
            for j in range(n)
            for d in range(int(j != 0), j + 1)
            for b in range(k + 1)
            if b <= d and k - b <= q - d
        }
    )

    def labelled(p, a, v):
        return p[tuple(sorted(a)), tuple(sorted(v))] / (choices(a) * choices(v))

    def split_blocks(row, d, b):
        groups = row[:b], row[b:d], row[d : d + k - b], row[d + k - b :]
        ensure(all(tuple(sorted(g)) == g for g in groups))
        return groups

    orders = rows = arcs = cells = 0
    for (r, d, b), links in tbl.links.items():
        out: Counter = Counter()
        goal: dict = {}
        size: dict = {}
        for x, w in links.items():
            gx = split_blocks(x, d, b)
            ensure(len(x) == q)
            nx = prod(map(choices, gx))
            pin = labelled(pri[r, d], x[:d], x[d:])
            rows += 1
            orders += nx
            for (y, m), weight in wheel_weights(w).items():
                arcs += 1
                ensure(len(y) == q and 0 <= m < q and y[m] > 0)
                ensure(all(a >= c for a, c in zip(x, y, strict=True)))
                gy = split_blocks(y, d, b)
                is_fresh = m >= d
                offset = d if is_fresh else 0
                menu = gy[2 * int(is_fresh)]
                ensure(m - offset < len(menu))
                ny = prod(map(choices, gy)) * menu.count(y[m])
                key = (y, is_fresh, y[m])
                xr, vr = list(y[:d]), list(y[d:])
                if is_fresh:
                    xr.append(vr.pop(m - d) - 1)
                else:
                    xr[m] -= 1
                target = labelled(pri[r - 1, d + int(is_fresh)], tuple(xr), tuple(vr)) / k
                ensure(goal.setdefault(key, target) == target and size.setdefault(key, ny) == ny)
                out[key] += pin * nx * weight / ny
        ensure(sum(p * size[c] for c, p in out.items()) == 1 and out == goal)
        cells += len(out)
    return {
        "tables": len(tbl.links),
        "rows": rows,
        "arcs": arcs,
        "physical_sources": orders,
        "successor_orbits": cells,
    }


# --- Hard-budget finite converse, dispersion, and threshold tail verification ---


def excess(h: tuple[int, ...]) -> int:
    return sum(h) - 2 * len(h)


@cache
def occupancy_high_histograms() -> dict[tuple[int, ...], F]:
    """Exact high-count (>= 3) histogram law from 10 fair throws into 10 bins."""
    v: Counter = Counter({(0,) * 10: 1})
    for _ in range(10):
        d: Counter = Counter()
        for h, n in v.items():
            for i in range(10):
                new = (*h[:i], h[i] + 1, *h[i + 1 :])
                d[tuple(sorted(new))] += n
        v = d
    p: Counter = Counter()
    for h, n in v.items():
        p[tuple(x for x in h if x >= 3)] += F(n, 10**10)
    ensure(len(v) == 42 and len(p) == 20 and sum(p.values()) == 1)
    ensure(F(v[(1,) * 10], 10**10) == DISTINCT)
    return dict(p)


@cache
def project_high_subset(h: tuple[int, ...]) -> Counter:
    subs: Counter = Counter()
    for r in range(len(h) + 1):
        for subset in combinations(h, r):
            subs[subset] += comb(20 - len(h), 10 - r)
    ensure(sum(subs.values()) == D)
    return subs


def invert_high_matrix(p: dict, need) -> dict:
    table: dict = {}
    for h in sorted(p, key=len):
        law = project_high_subset(h)
        lower = sum(table[t] * n for t, n in law.items() if t != h)
        table[h] = F(D * need(h) - lower, law[h])
    return table


def fits(t: tuple[int, ...], h: tuple[int, ...]) -> bool:
    return len(t) <= len(h) and all(a <= b for a, b in zip(reversed(t), reversed(h)))


def high_profiles(b: int, h: tuple[int, ...] = ()):
    yield h
    for i in range(h[-1] if h else 3, min(10, b + 2) + 1):
        yield from high_profiles(b - i + 2, h + (i,))


def candidate_tests(budget: int, score: dict):
    @cache
    def max_score(h):
        return max(w for t, w in score.items() if fits(t, h))

    for h in high_profiles(budget - 20):
        for j in range(len(h), 21):
            low = 20 + min(10, j) + excess(h)
            if low > budget:
                break
            ensure(len(h) <= 10)
            z = sum(n * max_score(t) for t, n in project_high_subset(h).items()) / D
            yield h, j, low, z


def exclude_cap_30() -> dict:
    """Certify that hard budget B <= 30 is infeasible with an exact TV lower bound."""
    p = occupancy_high_histograms()
    score = invert_high_matrix(p, lambda h: comb(10 + excess(h), 10) if h else 0)
    count = 0
    for _, j, _, z in candidate_tests(30, score):
        ensure(z <= comb(20 - j, 10))
        count += 1
    ensure(count == 148)
    gap = max(
        (sum(p[h] * min(c, b) for h, b in score.items()) - D * DISTINCT) / (D + c)
        for c in score.values()
    )
    ensure(min(score.values()) == 0 and gap == F(154314013, 2011225000000) > 0)
    return {"checked_pairs": count, "tv_lower_bound": gap}


def hard_cap_lower_bound(budget: int) -> dict:
    """Certify the sharp minimum expected inventory for hard budget B in {31..35}."""
    p = occupancy_high_histograms()
    r = 8 if budget == 31 else 7
    d = comb(19 - r, 9)

    def line(j):
        return min(10, j) + F(comb(20 - j, 10), d)

    base = line(r)
    ensure(base == line(r + 1) == min(line(j) for j in range(21)))

    def upper(h):
        return budget - 20 - excess(h)

    extra = invert_high_matrix(p, lambda h: line(min(r, upper(h))) - base)
    score = {h: 2 * excess(h) + extra[h] for h in p}
    ensure(all(score[t] < score[h] for t in p for h in p if t != h and fits(t, h)))
    intercept = 20 + base
    count = 0
    for h, j, low, z in candidate_tests(budget, score):
        slack = low - z + F(comb(20 - j, 10), d) - intercept
        expected = h in p and j in {min(r, upper(h)), min(r + 1, upper(h))}
        ensure(slack >= 0 and (slack == 0) == expected)
        count += 1
    ensure(count == {31: 211, 32: 302, 33: 422, 34: 588, 35: 803}[budget])
    value = intercept + sum(p[h] * w for h, w in score.items()) - D * DISTINCT / d
    ensure(value == HARD_CAP_MEANS[budget])
    return {"budget": budget, "checked_pairs": count, "lower_bound": value}


def full_high_law() -> dict[tuple[int, ...], F]:
    """Invert the hypergeometric projection matrix to obtain the unique global high law pi."""
    p = occupancy_high_histograms()
    out: dict[tuple[int, ...], F] = {}
    for h in sorted(p, key=len, reverse=True):
        known = sum(w * project_high_subset(t)[h] for t, w in out.items())
        out[h] = (p[h] * D - known) / project_high_subset(h)[h]
    ensure(min(out.values()) > 0 and sum(out.values()) == 1)
    return out


def optimal_spread_pmf(budget: int, reverse: bool = False) -> Counter:
    """Compute the convex-order minimum-spread (or maximum-spread if reverse) PMF of total T."""
    r = 8 if budget == 31 else 7
    d = comb(19 - r, 9)
    baseline: Counter = Counter()
    for h, w in full_high_law().items():
        j = min(r, budget - 20 - excess(h))
        baseline[20 + j + excess(h), j] += w
    available = (sum(w * comb(20 - j, 10) for (c, j), w in baseline.items()) - D * DISTINCT) / d
    ensure(available >= 0)
    out: Counter = Counter()
    for (c, j), w in sorted(baseline.items(), reverse=reverse):
        buy = min(w, available) if j == r and c < budget else 0
        out[c] += w - buy
        out[c + 1] += buy
        available -= buy
    ensure(available == 0)
    return +out


def audit_transitions(law: dict, plan: Plan) -> tuple[int, int]:
    """Expand every compiled integer wheel and check marginals + monotonicity across 157 tables."""
    expected = {
        (s, m, g) for s in range(2, 10) for m in range(2, min(s, 8) + 1) for g in range(11 - s)
    } | {(10, 10, 0), (9, 9, 0), (9, 9, 1)}
    ensure(set(plan.tables) == expected and len(expected) == 157)
    nrow = moves = 0
    for (s, m, g), table in plan.tables.items():
        if s == 10:
            src, dst = initial(law)
        elif m == 9:
            src, dst = second(law, g)
        else:
            src, dst = ordinary(law, s, m, g)
        ensure(table.keys() == src.keys() and sum(src.values()) == sum(dst.values()) == 1)
        got: Counter = Counter()
        for x, wheel in table.items():
            row = wheel_weights(wheel)
            ensure(min(row.values()) > 0 and sum(row.values()) == 1)
            nrow += 1
            for (y, j), a in row.items():
                ensure(0 <= j < len(y) and y[j] > 0)
                ensure(all(l <= u for u, l in zip(x, y, strict=True)))
                got[y, j] += a * src[x]
                moves += 1
        ensure(dict(got) == dict(dst))
    return nrow, moves


def verify_hard_cap(budget: int) -> dict:
    """Verify both the finite converse and attaining compiled Plan for hard budget B in 31..35."""
    lb = hard_cap_lower_bound(budget)
    optimal = optimal_spread_pmf(budget)
    rows = load_certificate(f"hard_cap_{budget}.json", verify_digest=True)
    law = unpack(rows)
    plan = Plan(law)
    ensure(wheel_weights(plan.initial) == law[10, 10])
    pmf: Counter = Counter()
    observed: Counter = Counter()
    miss = F(0)
    for c, mass in wheel_weights(plan.initial).items():
        ensure(len(c) == 20 and min(c) >= 1 and max(c) <= 10)
        pmf[sum(c)] += mass
        observed[tuple(i for i in c if i >= 3)] += mass
        miss += mass * comb(c.count(1), 10) / D
    ensure(dict(observed) == full_high_law() and miss == DISTINCT)
    ensure(dict(pmf) == dict(optimal) and max(pmf) == budget)
    value = lb["lower_bound"]
    ensure(sum(c * w for c, w in pmf.items()) == plan.mean == value)
    variance = sum((c - value) ** 2 * w for c, w in pmf.items())
    nrow, moves = audit_transitions(law, plan)
    if budget == 35:
        report = verify_plan(plan, rows)
        ensure(report["moves"] == moves and report["rows"] == nrow)
        ensure(variance == F("0.5184605299834224"))
    return {
        "budget": budget,
        "mean": value,
        "variance": variance,
        "prob_at_cap": pmf[budget],
        "checked_pairs": lb["checked_pairs"],
        "rows": nrow,
        "moves": moves,
        "pmf": dict(sorted(pmf.items())),
    }


def verify_tail_bounds() -> dict:
    """Verify sharp marginal tail bounds P(T > b) for b = 27..35 and sharp variance range."""
    cap35 = verify_hard_cap(35)
    profiles = load_certificate("hard_cap_tails.json", verify_digest=True)
    plans = {35: cap35["pmf"]}
    for threshold in range(27, 32):
        rows = profiles[str(threshold)] + ([] if threshold == 27 else profiles["shared"])
        plan = Plan(unpack(rows))
        report = verify_plan(plan, rows)
        ensure(report["tables"] == 157)
        plans[threshold] = report["totals"]
    ensure(plans[27] == dict(optimal_spread_pmf(36, reverse=True)))
    mean = HARD_CAP_MEANS[35]
    max_var = sum((c - mean) ** 2 * w for c, w in plans[27].items())
    min_var = cap35["variance"]
    delta = F(D * DISTINCT - comb(12, 10), comb(12, 9))
    ensure(delta == F("0.004746624"))
    high: Counter = Counter()
    for h, w in full_high_law().items():
        high[excess(h)] += w
    intervals = {}
    for b in range(27, 36):
        v = high[b - 27]
        nominal = sum(w for e, w in high.items() if e >= b - 27)
        lo, hi = nominal - min(delta, v), nominal - max(0, delta + v - 1)
        actual = {t: sum(w for c, w in pmf.items() if c > b) for t, pmf in plans.items()}
        ensure(min(actual.values()) == lo == actual[b if b <= 31 else 35])
        ensure(max(actual.values()) == hi)
        intervals[b] = (lo, hi)
    return {
        "min_variance": min_var,
        "max_variance": max_var,
        "intervals": intervals,
    }
