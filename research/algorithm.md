# Algorithm Exposition: Three Levels of Explanation

This document explains the exact adaptive replay algorithm implemented in [`src/prompt_replay/`](../src/prompt_replay/) at three progressive levels: intuition, algorithmic mechanics, and implementation mapping. Formal proofs of every lower bound and invariant appear in [`proofs.md`](proofs.md).

---

## Level 1 — Intuitive Explanation

Suppose you want to evaluate adaptive policies over 20 candidate prompt templates for up to 10 turns, after your access to the language model has ended. Each turn, the policy may put at most 10% probability mass on any single prompt.

Why does naive provisioning cost **200 responses**? Because if you choose which prompt to serve *without consulting your remaining inventory*, any single prompt could in principle be selected on all 10 turns (with probability $10^{-10}$), so to guarantee zero misses you must buy 10 independent completions for every one of the 20 prompts.

The key probabilistic insight is **hidden coupling with fresh slot consumption**:

1. **You only need the final visible transcript to follow the live distribution after averaging over your secret purchase lottery.** Because the client never sees which prompts received 1, 2, or 3+ prepaid responses, the reader can bias *which* prompt wins inside the client's requested set toward prompts that secretly hold more credits—provided that after averaging over the secret random permutation of capacities, every label in the client's requested set still wins with exact probability $q_t(i)$!
2. **Every prompt still needs at least 1 response (20 total), but extra copies are shared across the whole catalog.** On any 10-turn trajectory over a fixed 10-prompt menu, the expected number of prompts hit 3 or more times is small, and all 10 draws are distinct with probability $10!/10^{10} \approx 0.00036288$. So instead of buying 10 copies of every prompt, you buy:
   - **Layer 1 (Base):** 1 response for every one of the 20 prompts ($20.0000$).
   - **Layer 2 (Repeats):** A second response on **7 or 8** randomly selected prompts (averaging $7.995253376$).
   - **Layer 3+ (Heavy repeats):** Higher capacities ($3, 4, \dots, 10$) on a tiny random subset of those Layer-2 prompts, precisely matching the multinomial tail occupancy projected onto any 10-prompt subset (averaging $1.695547384$).
   - **Total average purchase:** $20 + 7.995253376 + 1.695547384 = \mathbf{29.69080076}$.
3. **Why virtual credit discarding makes adaptation work.** During a trajectory, the reader maintains a private vector of *virtual remaining credits* $z_i \le C_i - u_i$. It is **strictly forbidden to create credits** (you cannot call the model again), but it is **always legal to discard excess virtual credits** ($z' \le z$) to reshape the remaining hidden inventory into a clean, exchangeable posterior distribution for the next turn—regardless of which new prompts the adaptive client requests next!

### A Small Valid Numerical Example

Consider a scaled-down instance with $Q = 4$ prompts, menu size $K = 2$, and horizon $n = 2$ turns (verified exhaustively in [`verification/scripts/verify_small_exhaustive.py`](../verification/scripts/verify_small_exhaustive.py)). Naive provisioning costs $4 \times 2 = 8$ responses.

With exact replay (`compile_table(4, 2, 2)`):
- The reader buys 1 response for every prompt ($R_1 = 4$) and raises **1 or 2** randomly chosen prompts to capacity 2 (specifically: 1 extra copy with probability $1/2$ and 2 extra copies with probability $1/2$, or the balanced inverse-hit law). Wait—check the hitting condition on a repeated 2-menu: two uniform draws repeat with probability $1/2$. Choosing $R_2 = 1$ puts a second copy inside a random 2-subset of 4 with probability $1 - \binom{3}{2}/\binom{4}{2} = 1/2$!
- Thus **buying exactly 1 prompt with capacity 2 and 3 prompts with capacity 1** ($T = 5$ total instead of 8!) suffices for $K=2, n=2$:
  - **Turn 1** (menu $\lbrace 0, 1 \rbrace$): If the special capacity-2 prompt lies in $\lbrace 0, 1 \rbrace$ (probability $1/2$), emit it with probability $1/2$? Careful! If you emit the capacity-2 prompt whenever it is in $\lbrace 0,1 \rbrace$, its conditional repeat probability on Turn 2 becomes $1$, matching the $1/2$ overall repeat probability:
    - With prob $1/2$, the cap-2 prompt is in $\lbrace 0,1 \rbrace$; emit it on Turn 1 (remaining credit = 1) and on Turn 2 if the same menu $\lbrace 0,1 \rbrace$ is requested, emit it again (repeat!). If the client switches to $\lbrace 0, 2 \rbrace$ (keeping label 0), it still has credit 1 and label 2 has credit 1, so draw uniformly from $\lbrace 0, 2 \rbrace$!
    - With prob $1/2$, the cap-2 prompt is in $\lbrace 2, 3 \rbrace$; emit a uniform label from $\lbrace 0, 1 \rbrace$ on Turn 1 (remaining credit = 0), then on Turn 2 emit the other label from $\lbrace 0, 1 \rbrace$ (distinct!).
  - Averaged over the uniform hidden placement of the single capacity-2 prompt, EVERY 2-turn adaptive transcript—whether the client repeats $\lbrace 0,1 \rbrace$ or adapts to $\lbrace 0,2 \rbrace$ or $\lbrace 1,3 \rbrace$ based on Turn 1's output—has exact live probability $1/4$ per branch!

For $Q = 20, K = 10$, the exact same principle operates across up to 10 turns and heights $1 \dots 10$, with one subtle complication after Turn 1 that requires a special joint second transition.

---

## Level 2 — Algorithmic Explanation

![Mathematical Mechanism](../figures/rendered/fig06_mathematical_mechanism.svg)

### 2.1 Exact Systematic 10-Set Projection (`projection.py`)

At every turn, the client supplies nonnegative integer weights $w_0, \dots, w_{19}$ satisfying $W = \sum_i w_i > 0$ and $10 \max_i w_i \le W$. Because any point in the capped simplex $\mathcal{Q}$ is a convex combination of $10$-element subset indicators, the reader first reduces $w$ to a random 10-element menu $S \subset [20]$:

1. Sample one uniform integer phase $z \in \lbrace 0, 1, \dots, W - 1 \rbrace$.
2. Walk through intervals of length $10 w_i$ laid contiguously on $[0, 10W)$ and collect every label $i$ hit by a point of the form $z + rW$ ($r = 0, \dots, 9$).
3. Since $10 w_i \le W$, each label is hit at most once, exactly 10 distinct labels are hit, and $\Pr(i \in S) = 10 w_i / W$.

Emitting a uniformly random member of $S$ conditional on $S$ therefore yields marginal emission probability $\frac{1}{10} \cdot \frac{10 w_i}{W} = \frac{w_i}{W} = q_t(i)$ using purely exact integer arithmetic.

### 2.2 State Representation and Posterior Invariant

At any turn with $h \in \lbrace 1, \dots, 10 \rbrace$ remaining requests, let $D = \lbrace i \in [20] : u_i > 0 \rbrace$ be the set of labels already emitted in this trajectory, and let $s = 10 - |D|$ be the number of unused "blank" bins remaining in the 10-bin mental urn ($h \le s$).

Except at $h = 9$ (immediately after the first response), the reader maintains the following **ordinary posterior invariant** over its private vector of virtual remaining credits $z \in \mathbb{Z}_{\ge 0}^{20}$:

1. **Seen labels ($D$):** Assign each label in $D$ a named bin and create $s$ blank bins (10 bins total). Throw $h$ independent fair balls into these 10 bins. The conditional distribution of $z_D = (z_i)_{i \in D}$ equals the multinomial counts $X$ of the named bins.
2. **Unused labels ($[20] \setminus D$, size $10 + s$):** Conditional on $X$, let $a = h - \sum_{i \in D} X_i$ be the number of balls landing in the $s$ blank bins. The unused labels' virtual credits follow a uniformly permuted sorted histogram drawn from the precompiled certificate table at $(s, a)$. Each certificate entry `[s, a, H, j, w]` gives every unused label credit 1, raises $j$ of them to credit 2, and raises $|H|$ of those to heights $H$ (each $\ge 3$), with rational weight $w$. The root purchase distribution is table $(10, 10)$.

### 2.3 Ordinary Transitions ($h \le 8$)

Given the current 10-set $S$, partition $[20]$ into four disjoint blocks:
- $P = D \cap S$ (seen labels present in the current menu),
- $G = D \setminus S$ (omitted seen labels, size $g = |G|$),
- $F = S \setminus D$ (fresh labels inside the current menu, size $f = s + g$),
- $U = [20] \setminus (D \cup S)$ (unused labels outside the current menu, size $10 - g$).

Let $m = h - \sum_{i \in P} z_i$.

1. **Size-biased hit on a seen label ($P$):** Draw a uniform integer $u \in \lbrace 0, \dots, h - 1 \rbrace$. Each label $i \in P$ wins with probability $z_i / h$. Because size-biasing a multinomial bin count is equivalent to designating one uniformly chosen throw out of $h$ fair throws, each $i \in P$ has unconditional winning probability $1/10$ given $(H_{t-1}, S)$, and simply decrementing $z_i \leftarrow z_i - 1$ immediately restores the exact ordinary posterior for $h - 1$ without touching any other coordinate!
2. **Fresh-label branch (remaining probability $m / h$):**
   - If $m = 0$, a seen label in $P$ always wins.
   - If $m = 1$ (only one throw remains outside $P$), zero all omitted credits in $G$, set every unused label to credit 1 (always legal since every unused stock is $\ge 1$), and emit a uniformly random fresh label from $F$.
   - If $m \ge 2$, the reader executes a **monotone sorted transport** from table `(s, m, g)`:
     - Sort each of the three remaining blocks ($G$, $F$, $U$) in ascending order of current credit $z_i$, breaking equal-credit ties with a fresh uniform random permutation inside each block.
     - Look up the resulting concatenated sorted tuple $x$ in the precompiled integer wheel `plan.tables[s, m, g][x]`.
     - Draw a tagged successor $(y, \text{tag})$ satisfying $y \le x$ coordinatewise and $\text{tag}$ pointing to the first rank of the winning fresh height inside $F$.
     - Map $y$ back to physical label indices along the tie-broken rank ordering, decrement the marked winner's credit by 1, and emit that winner's next unused tape entry.

### 2.4 Why $h = 9$ Requires a Special Joint Transition

If the ordinary invariant were enforced immediately after Turn 1 ($h = s = 9$), the first winning label $i_1$ would carry exact credit $z_{i_1} \sim \mathrm{Bin}(9, 0.1)$. On the event $z_{i_1} = 0$ (probability $0.9^9 = 0.387420489$), continuing on the same menu forces all 9 remaining throws into the other 9 menu labels with tight upper layers ($\ge 3$). Exchangeability of the 19 unused labels then forces every 9-subset to match that multinomial high-count law, which by inclusion-exclusion yields a **negative probability** $-19{,}360 / 9^9 \approx -4.997 \times 10^{-5}$ for having zero high labels among the 19 unused labels!

To resolve this obstruction cleanly:
- The initial step (`s=10, m=10, g=0`) targets a special joint table indexed by `(-1, 0)` over `(x, unused_19_histogram)` that reduces the mass at $x = 0$ from $0.387420489$ to $\approx 0.350477138$ and shifts the difference to $x = 1$, keeping every probability strictly positive.
- On Turn 2 ($h = 9$), the reader **does not** use the $x / 9$ size-bias rule. Instead, it places the first observed label $i_1$ in slot 0 as its own singleton group and invokes the joint second-step transport table `(9, 9, g)` ($g = 0$ if $i_1 \in S_2$, $g = 1$ if $i_1 \notin S_2$), coupling both the repeat branch (mass $1/10$ when $g = 0$) and fresh branch directly into the exact ordinary invariant at $h = 8$.

### 2.5 Exact Pseudocode

```text
COMPILE (once per process, exact integer arithmetic):
    unpack rational certificate rows into 55 law tables (root (10,10), special (-1,0), ordinary (s,a))
    for each of 157 transition keys (s, m, g):
        build exact rational source & tagged-target distributions
        partition by active-menu heights >= 3
        solve coordinatewise-monotone integer max-flow (x >= y only)
        store outgoing integer edge weights as cumulative binary-search wheels

ACQUIRE (inside model-access window):
    draw sorted root histogram c from plan.initial
    apply uniform random permutation to obtain private capacities C[0..19]
    for i in 0..19: buy C[i] fresh independent completions reply[i][0..C[i]-1]
    close model access permanently

REPLAY (one isolated client session):
    z = copy(C), used = [0]*20, h = 10
    while h > 0 and client submits integer weights w (10*max(w) <= sum(w)):
        S = systematic_10_set(w, fresh_rng)
        old = {i : used[i] > 0};  s = 10 - |old|;  g = |old \ S|;  F = S \ old
        if h != 9:
            draw u ~ Uniform({0, ..., h - 1})
            test old & S with weights z[i]; if i wins: emit(i) and continue
        m = h - sum(z[i] for i in old & S)
        if m == 1:
            set z[i]=0 on old \ S, z[i]=1 on [20] \ old; emit(Uniform(F)) and continue
        order = sort_tiebreak(old if h==9 else old \ S) + sort_tiebreak(F) + sort_tiebreak([20] \ (old u S))
        (y, tag) = pick_wheel(plan.tables[s, m, g][tuple(z[i] for i in order)], fresh_rng)
        assign z[order[r]] = y[r] for all r
        emit(order[tag])  # decrements z[j], returns (j, reply[j][used[j]]), increments used[j], h -= 1
```

---

## Level 3 — Complexity and Code-to-Math Mapping

| Component | Mathematical Object | Source Implementation | Complexity / Verified Metric |
|---|---|---|---|
| Systematic projection | $q_t \mapsto$ random 10-set $S$ | [`projection.py::project`](../src/prompt_replay/projection.py) | $O(Q)$ integer ops per turn |
| Certificate unpacking | 55 rational posterior tables | [`allocation.py::unpack`](../src/prompt_replay/allocation.py) | 14 KB JSON (`hard_cap_35.json`, SHA-256 verified) |
| Monotone flow compiler | 157 disjoint bipartite flows | [`transport.py::flow`](../src/prompt_replay/transport.py), [`allocation.py::Plan`](../src/prompt_replay/allocation.py) | ~1.86 s once per process on CPU; 14,253 rows, 29,925 positive edges (Cap-35) |
| Online causal reader | Tie-broken sort + wheel binary search | [`replay.py::Reader`](../src/prompt_replay/replay.py) | $O(Q \log Q + \log d)$ per turn, $O(Q)$ mutable integer state |
| Labelled-mass verifier | Independent orbit-density proof check | [`verification.py::verify_plan`](../src/prompt_replay/verification.py) | Verifies all 157 tables & 299,295,981 labelled source states (Cap-36) in exact `Fraction` arithmetic |
| Hard-budget converse | Dual score enumeration ($B \le 35$) | [`verification.py::verify_hard_cap`](../src/prompt_replay/verification.py) | Checks 148–803 candidate pairs per cap; zero floating-point tolerances |

*Important limitation:* Compilation is specialized to the finite parameter regime $(Q=20, K=10)$ (with a separate small-horizon compiler `transport.Table` for general small $(q, k, n)$ verification). No polynomial-time compilation claim is made for arbitrary growing $(Q, K)$.
