"""Causal replay reader and offline operator session interface.

Implements the private online Reader for Q=20 labels and K=10 turns together
with the operator API (purchase, seal, decode, open_session) that hides hidden
inventories, private coins, and response slot indices from isolated clients.
"""

from __future__ import annotations

from dataclasses import dataclass
import json
from operator import index
from random import SystemRandom

from .allocation import Archive, K, Plan, Q, certified_study
from .projection import project
from .transport import pick, require


class Reader:
    """Causal trajectory reader. Returns (label, zero_based_slot) using private coins."""

    def __init__(self, archive, rng):
        self.bank = archive
        self.rng = rng
        self.h = K
        self.left = list(archive.cap)
        self.used = [0] * Q

    def step(self, w) -> tuple[int, int]:
        """Accept integer weights in the capped simplex and return (label, slot)."""
        return self.subset(project(w, Q, K, self.rng))

    def subset(self, labels) -> tuple[int, int]:
        """Serve one uniform draw from an explicit 10-element subset of range(20)."""
        if self.h <= 0:
            raise ValueError("exhausted")
        seq = tuple(map(index, labels))
        S = set(seq)
        if len(seq) != K or len(S) != K or min(S) < 0 or max(S) >= Q:
            raise ValueError("invalid menu")
        old = {j for j, n in enumerate(self.used) if n}
        s = K - len(old)
        g = len(old - S)
        f = S - old
        z = self.left
        m = self.h
        if self.h != 9:
            u = self.rng.randrange(m)
            for j in sorted(old & S):
                m -= z[j]
                u -= z[j]
                if u < 0:
                    return self.emit(j)
        if m == 1:
            for i in old - S:
                z[i] = 0
            for i in range(Q):
                if i not in old:
                    z[i] = 1
            return self.emit(self.rng.choice(sorted(f)))

        def ranks(block):
            return sorted(self.rng.sample(sorted(block), len(block)), key=z.__getitem__)

        order = (
            ranks(old if self.h == 9 else old - S)
            + ranks(f)
            + ranks(set(range(Q)) - old - S)
        )
        x = tuple(z[i] for i in order)
        y, i = pick(self.bank.plan.tables[s, m, g][x], self.rng)
        for a, v in zip(order, y, strict=True):
            z[a] = v
        require(order[i] in S, "missed menu")
        return self.emit(order[i])

    def emit(self, j: int) -> tuple[int, int]:
        h = self.used[j]
        require(self.left[j] > 0 and h < self.bank.cap[j], "exhausted stock")
        self.h -= 1
        self.left[j] -= 1
        self.used[j] += 1
        return j, h


def fixed_plan() -> Plan:
    """Return the SHA-256-verified Cap-35 mean-optimal plan."""
    return certified_study()


@dataclass(frozen=True, slots=True)
class _PrivateBank:
    cap: tuple[int, ...]
    plan: Plan
    replies: tuple[tuple[str, ...], ...]


def decode(replies, *, plan: Plan | None = None) -> _PrivateBank:
    """Validate and decode a 20-list string bank against an allowed Plan root support."""
    if (
        not isinstance(replies, (tuple, list))
        or len(replies) != Q
        or any(
            not isinstance(row, (list, tuple)) or not all(type(s) is str for s in row)
            for row in replies
        )
    ):
        raise ValueError("expected exactly twenty lists of strings")
    cap = tuple(map(len, replies))
    active_plan = fixed_plan() if plan is None else plan
    if tuple(sorted(cap)) not in active_plan.initial[1]:
        raise ValueError("not an allowed inventory")
    return _PrivateBank(cap, active_plan, tuple(map(tuple, replies)))


def seal(replies, *, plan: Plan | None = None) -> bytes:
    """Validate and serialize a prepaid response bank to compact UTF-8 JSON bytes."""
    decode(replies, plan=plan)
    return json.dumps(replies, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def purchase(call, *, rng=None, plan: Plan | None = None) -> bytes:
    """Acquire a private prepaid response bank by invoking call(label) independently.

    Each invocation of call(label) must return an independent fresh string from
    that label's fixed response distribution without observing private capacities.
    """
    active_plan = fixed_plan() if plan is None else plan
    bank = Archive(SystemRandom() if rng is None else rng, active_plan)
    return seal([[call(i) for _ in range(n)] for i, n in enumerate(bank.cap)], plan=active_plan)


def open_session(payload: bytes | str, *, rng=None, plan: Plan | None = None):
    """Open one isolated adaptive replay session over a sealed response bank.

    Returns a callable respond(weights) -> (label, text) accepting up to 10
    requests of 20 nonnegative integer weights satisfying 10 * max(w) <= sum(w).
    Never exposes capacities, slot indices, or private coins.
    """
    active_plan = fixed_plan() if plan is None else plan
    bank = decode(json.loads(payload), plan=active_plan)
    engine = Reader(bank, SystemRandom() if rng is None else rng)

    def respond(weights) -> tuple[int, str]:
        if engine.h <= 0:
            raise ValueError("ten requests exhausted")
        if (
            not isinstance(weights, (tuple, list))
            or len(weights) != Q
            or any(type(x) is not int or x < 0 for x in weights)
            or not (0 < K * max(weights) <= sum(weights))
        ):
            raise ValueError("invalid weights")
        j, h = engine.step(weights)
        return j, bank.replies[j][h]

    return respond
