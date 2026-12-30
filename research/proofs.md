# Mathematical Proofs and Finite Computational Certificates

This document provides self-contained analytical proofs alongside exact links to the finite rational verifiers in [`src/prompt_replay/verification.py`](../src/prompt_replay/verification.py). Every step cleanly distinguishes **analytical arguments** from **finite exact integer/rational verification**.

---

## Theorem 1 — Exact Minimum Expected Inventory ($Q=20, K=10$)

**Statement.** Under the isolated adaptive replay contract for $Q = 20$ equal-price prompt labels, up to $K = 10$ adaptive requests, and per-label concentration cap $q_t(i \mid H_{t-1}) \le 1/10$, the minimum expected number of complete prepaid responses is

$$
V^* = 20 + 7.995253376 + 1.695547384 = \frac{742{,}270{,}019}{25{,}000{,}000} = 29.69080076.
$$

This value is attained by the compiled causal reader (`src/prompt_replay/allocation.py`, `replay.py`) using either the Cap-36 initial certificate (`adaptive_general_ten_profile.json`) or the Cap-35 minimum-variance study certificate (`hard_cap_35.json`).

### Proof of the Lower Bound (Analytical)

Let $C = (C_0, \dots, C_{19}) \in \mathbb{Z}_{\ge 0}^{20}$ be any random prepaid inventory supporting an exact reader, clipped above at $10$ (copies beyond $10$ can never be consumed in a 10-turn trajectory). Define the layer counts

$$
R_t = |\lbrace i \in [20] : C_i \ge t \rbrace|, \qquad t = 1, \dots, 10.
$$

**Step 1 (Pointwise truncated-layer inequality).** Consider the finitely many deterministic constant-menu policies that repeatedly request uniform draws on a fixed $10$-element subset $S \in \binom{[20]}{10}$ for all $10$ turns. Since each fixed menu must deliver $10$ total fresh slots with probability $1$, intersecting these $\binom{20}{10}$ probability-one events implies almost surely that

$$
\sum_{i \in S} C_i \ge 10 \qquad \forall S \in \binom{[20]}{10}.
$$

In particular, the $10$ smallest coordinates of $C$ sum to at least $10$ almost surely (forcing $R_1 \ge 11$). Meanwhile, the $10$ largest coordinates each satisfy $C_i \ge 1$ and contribute at least $10 + \sum_{t=2}^{10} \min(10, R_t)$. Summing the bottom $10$ and top $10$ coordinates yields the pointwise bound

$$
\sum_{i=0}^{19} C_i \ge 20 + \sum_{t=2}^{10} \min(10, R_t) \qquad \text{almost surely.}
$$

**Step 2 (Second layer $t = 2$).** Choose a $10$-subset $S \in \binom{[20]}{10}$ uniformly at random, independently of the archive $C$, and run the constant-menu test on $S$. In $10$ uniform draws on $10$ labels, at least one label repeats with probability $1 - p_0$, where $p_0 = 10!/10^{10} = 0.00036288$. A repeat can occur only if $S$ contains at least one label with $C_i \ge 2$, which—conditional on $R_2 = j$—occurs with hypergeometric hitting probability

$$
f(j) = 1 - \frac{\binom{20 - j}{10}}{\binom{20}{10}}.
$$

Exactness therefore requires $\mathbb{E}[f(R_2)] \ge 1 - p_0$. Because the forward increments $f(j+1) - f(j) = \binom{19-j}{9}/\binom{20}{10}$ are strictly decreasing in $j \in \lbrace 0, \dots, 10 \rbrace$ (and zero for $j \ge 11$), the secant line passing through $j = 7$ and $j = 8$ supports $\min(10, j)$ from below on all $j \in \lbrace 0, \dots, 20 \rbrace$:

$$
\min(10, j) \ge 7 + \frac{f(j) - f(7)}{f(8) - f(7)},
$$

with equality **if and only if** $j \in \lbrace 7, 8 \rbrace$ (verified explicitly on all 21 integers by `verification.py::verify_root_prices`). Taking expectations and substituting $\mathbb{E}[f(R_2)] \ge 1 - p_0$ yields

$$
\mathbb{E}[\min(10, R_2)] \ge 7 + \frac{(1 - p_0) - f(7)}{f(8) - f(7)} = 7 + \frac{286 - \binom{20}{10}\frac{10!}{10^{10}}}{220} = 7.995253376.
$$

**Step 3 (Higher layers $t \ge 3$).** On the same uniformly chosen constant menu $S$, let $D_t$ count labels in $S$ emitted at least $t$ times, and let $H_t$ count labels in $S$ with stock $C_i \ge t$. Necessarily $D_t \le H_t$ and deterministically $D_t \le \lfloor 10/t \rfloor \le 3 < 5$. Conditional on $R_t = j$, we have $\mathbb{E}[H_t \mid R_t = j] = j/2$, so

$$
\mathbb{E}[D_t \mid R_t = j] \le \min\left(\frac{j}{2}, \lfloor 10/t \rfloor\right) \le \frac{\min(j, 10)}{2}.
$$

No conditional independence between demand and stock is assumed. Taking expectations over $R_t$ gives $\mathbb{E}[\min(10, R_t)] \ge 2 \mathbb{E}[D_t] = 20 \Pr(B \ge t)$, where $B \sim \mathrm{Bin}(10, 0.1)$. Summing over $t = 3, \dots, 10$:

$$
\sum_{t=3}^{10} \mathbb{E}[\min(10, R_t)] \ge 20 \mathbb{E}\bigl[(B - 2)_+\bigr] = 1.695547384.
$$

Adding Steps 1–3 gives $\mathbb{E}[\sum C_i] \ge 20 + 7.995253376 + 1.695547384 = 29.69080076$. $\square$

### Equality Structure

Attaining $V^*$ forces:
1. $R_2 \in \lbrace 7, 8 \rbrace$ almost surely (with $\Pr(R_2 = 7) = 0.004746624$ and $\Pr(R_2 = 8) = 0.995253376$), which in turn forces $C_i \ge 1$ for all $i \in [20]$ almost surely.
2. Exact equality in every upper-layer bound $t \ge 3$: on every constant 10-menu $S$, the realized multiset of high demands ($\ge 3$) equals the multiset of high stocks ($\ge 3$) in $S$ almost surely. Because the hypergeometric projection matrix $A_{Ht}$ on the 20 feasible high histograms $\mathcal{H}$ is upper-triangular with positive diagonal, the global high-histogram law $\pi$ solving $\pi A = p$ is **uniquely determined**.

---

## Theorem 2 — Necessity of the Special First-Step Posterior

**Statement (Algebraic Obstruction).** Suppose a mean-optimal reader maintains after Turn 1 ($h = 9$) the ordinary invariant in which the first winner $i_1$ retains virtual credit $Z \sim \mathrm{Bin}(9, 0.1)$ and, conditional on $Z = 0$, the remaining 19 unused labels have exchangeable high-credit ($\ge 3$) indicators independent of which 9 labels accompanied $i_1$ in $S_1$. Then no valid probability distribution on those 19 unused labels exists.

### Proof

On a repeated fixed 10-menu containing $i_1$, the remaining future usage $X$ of $i_1$ obeys $X \sim \mathrm{Bin}(9, 0.1)$ and satisfies $X \le Z$ pointwise. Since $X$ and $Z$ have identical marginal distributions, $Z = X$ almost surely. Conditioning on $Z = X = 0$ leaves all 9 remaining draws distributed uniformly across the other 9 menu labels. By tightness of layer $t \ge 3$ at the mean optimum, the 9-label projection of the 19 unused high-credit stocks must coincide in law with the high-count law of 9 fair throws into 9 bins.

Because 9 draws can produce at most 3 bins of count $\ge 3$, no 4 of the 19 unused labels may simultaneously carry stock $\ge 3$ (else some 9-subset would contain 4 high labels, forcing $\ge 12$ draws). By inclusion-exclusion and exchangeability, the probability that none of the 19 unused labels has stock $\ge 3$ given $Z = 0$ is fixed at:

$$
\sum_{j=0}^{3} (-1)^j \binom{19}{j} \Pr(X_1, \dots, X_j \ge 3) = -\frac{19{,}360}{9^9} = -\frac{19{,}360}{387{,}420{,}489} \approx -4.99715 \times 10^{-5} < 0,
$$

a contradiction. $\square$

### Quantitative Generalization (First-Reservation Inequality)

More generally, for *any* exact reader (even one retaining arbitrary extra state), let $\epsilon = \Pr(X = 0, Z > 0)$ be the excess first-label reservation on zero repeats and let $\rho$ be the total variation distance between the subprobability distribution of high-credit counts inside the other 9 offered labels on $\lbrace Z = 0 \rbrace$ and the nearest mixture of hypergeometric laws on population 19, sample 9. Keeping the slack at layer $t = 3$ and evaluating the dual score $f(j) = \min(j, 4) - \sum_{\ell \le \min(3, j)} a_\ell$ with $a = (69/55, 15/22, 3/2)$ yields:

$$
\frac{\mathbb{E}[T] - 29.69080076}{2} + \frac{6}{19}\epsilon + \rho \ge b = \frac{693}{296{,}875{,}000}.
$$

Thus any reader preserving exchangeable unused residuals ($\rho = 0$) at the exact optimum ($\mathbb{E}[T] = V^*$) must reserve strictly positive excess credit $\epsilon \ge \frac{231}{31{,}250{,}000} = 7.392 \times 10^{-6}$ on $\lbrace X = 0 \rbrace$. While quantitatively tiny, this strictly rules out naive marginal reservation and explains the structural necessity of the special `(-1, 0)` table and joint `h = 9` transition in `allocation.py::second`.

---

## Theorem 3 — Inductive Exactness and Finite Labelled-Mass Certification

**Statement.** The compiled causal reader (`src/prompt_replay/allocation.py`, `replay.py`) achieves $\mathrm{Law}(T_{\text{replay}}(A)) = \mathrm{Law}(T_{\text{live}}(A))$ for every admissible adaptive client $A$ and every black-box completion law family $\lbrace P_i \rbrace_{i=0}^{19}$.

### Proof Sketch (Analytical Induction + Finite Exact Verification)

1. **Reduction to uniform 10-sets.** Condition on any positive-probability visible history $H_{t-1}$ and client coins $\omega_A$. The client's request $q_t \in \mathcal{Q}$ depends only on $(H_{t-1}, \omega_A)$, so drawing an independent systematic phase yields a 10-set $S$ with $\Pr(i \in S \mid H_{t-1}, \omega_A) = 10 q_t(i)$ while leaving the posterior invariant over virtual credits $z$ untouched.
2. **Orbit lifting via uniform tie-breaking.** Within each of the disjoint label groups ($G$, $F$, $U$, or singleton $\lbrace i_1 \rbrace$ at $h = 9$), the source invariant is permutation-symmetric. Sorting each group by ascending credit $z_i$ with fresh independent uniform tie-breaking implies that conditional on the sorted tuple $x$, the physical label assignment is uniformly distributed over its multinomial orbit of size $\prod_{\text{group}} \text{choices}(\text{group})$. For each tagged target $(y, \text{tag})$ where $\text{tag}$ marks the first rank of the winning height $v^*$ inside $F$, uniformly permuting ties assigns the winning physical label uniformly over the `vy.count(v*)` labels of height $v^*$ inside $F$ while leaving the remaining credits uniformly permuted conditional on the winner.
3. **Finite rational mass verification.** The independent verifier [`verification.py::verify_plan`](../src/prompt_replay/verification.py) checks in exact `Fraction` arithmetic—without calling the flow compiler—that across all **157** tables:
   - every wheel row sums to $1$ with strictly positive integer weights;
   - every edge satisfies coordinatewise monotonicity $y \le x$ (credits are never created) and $y_{\text{tag}} \ge 1$ inside the current menu;
   - summing labelled orbit densities across all incoming edges exactly equals the prescribed multinomial $\times$ certificate posterior density for every marked successor orbit (checking `15,461` rows / `299,295,981` labelled source configurations / `32,193` moves for Cap-36, and `14,253` rows / `29,925` moves for Cap-35).
4. **Inductive step and fresh tapes.** Because the emitted label $I_t$ has exact conditional probability $1/10$ on $S$ (hence $q_t(i)$ unconditionally given $H_{t-1}, \omega_A$), the consumed slot $u_t(I_t) < C_{I_t}$ is strictly unused, and the tape entries $\lbrace Y_{i,h} \rbrace$ are i.i.d. draws from $P_i$ independent of capacities and reader coins, the next response $Y_t$ has exact conditional law $P_{I_t}$ and observing $Y_t$ preserves the posterior invariant over remaining virtual credits. Induction over $t = 1, \dots, 10$ (including arbitrary history-dependent stopping rules) establishes exact equality of the complete transcript law. $\square$

---

## Theorem 4 — Hard-Budget Feasibility Frontier, Dispersion, and Tail Bounds

**Statement.** Under the $(Q = 20, K = 10, p_{\max} = 0.1)$ contract with an almost-sure hard cap $T = \sum_i C_i \le B$:

1. **Infeasibility for $B \le 30$.** No exact replay algorithm exists with $T \le 30$ almost surely. Any fresh, always-supported service capped at $30$ incurs a worst-client total variation error of at least
   $$
 \mathrm{TV}_{\min}(B \le 30) \ge \frac{154{,}314{,}013}{2{,}011{,}225{,}000{,}000} \approx 7.67264 \times 10^{-5}.
 $$
2. **Sharp frontier for $B \in \lbrace 31, 32, 33, 34, 35 \rbrace$.** Each budget $B \in \lbrace 31, \dots, 35 \rbrace$ is feasible with exact sharp minimum expected inventory $V^*(B)$, attained by the certified plans `hard_cap_31.json` through `hard_cap_35.json`, which simultaneously minimize $\mathbb{E}[\phi(T)]$ for every convex function $\phi$ among plans attaining $V^*(B)$:

| Hard Cap $B$ | Exact Minimum Mean $V^*(B)$ | Premium over $V^*$ | Minimum Variance $\mathrm{Var}(T)$ | $\Pr(T = B)$ | Checked Pairs |
|---:|---:|---:|---:|---:|---:|
| $\le 30$ | Infeasible | — | — | — | 148 |
| **31** | `29.7316227620` | +0.1375% | `0.4567700161` | `0.1302095600` | 211 |
| **32** | `29.6908580777` | +0.000193% | `0.5186175850` | `0.0108905977` | 302 |
| **33** | `29.6908011857` | $+1.43 \times 10^{-6}$% | `0.5184613303` | `0.0000248000` | 422 |
| **34** | `29.6908007645` | $+1.52 \times 10^{-8}$% | `0.5184605343` | `0.0000001820` | 588 |
| **35** | `29.6908007600` | **0% (exact)** | `0.5184605300` | `0.0000000020` | 803 |

3. **Sharp variance and tail intervals at $V^*$.** Across all unrestricted mean-optimal plans ($\mathbb{E}[T] = V^*$), the sharp attainable variance interval is $[0.5184605299834224, 0.5497203219834224]$, and every integer tail probability $\Pr(T > b)$ ($b = 27, \dots, 35$) attains exact sharp lower and upper endpoints (verified by `verification/scripts/verify_hard_cap.py`).

### Proof Structure (Finite Dual Converse + Exact Compilation)

Let $H$ list stock heights $\ge 3$ in increasing order, $e(H) = \sum_{a \in H} (a - 2)$, and $j = R_2$. For $T \le B \le 35$, the truncated-layer bound gives $T \ge L(H, j) = 20 + \min(j, 10) + e(H)$ (having $> 10$ high labels would already force $T \ge 40$). For any score vector $w$ on the 20 high histograms $\mathcal{H}$, define the upper-enveloped expected menu score $Z_w(H) = \sum_h A_{Hh} \max_{t \in \mathcal{H}, t \preceq h} w(t)$, where $t \preceq h$ means $t$ fits coordinatewise inside $h$. Subtracting a penalty $a \ge 0$ when a random 10-menu has all 10 labels distinct yields the necessary constraint $\mathbb{E}[Z_w(H) - a \binom{20-j}{10}/\binom{20}{10}] \ge p \cdot w - a p_0$.

- **For $B = 30$:** Solving $Aw = g$ with $g(\varnothing) = 0$ and $g(H) = \binom{10 + e(H)}{10}$ otherwise, `verification.py::exclude_cap_30` verifies $Z_w(H) \le \binom{20-j}{10}$ across all 148 feasible pairs $(H, j)$ with $L(H, j) \le 30$. Yet $p \cdot w - \binom{20}{10} p_0 > 0$, yielding the exact TV lower bound after clipping $w$ at its optimal ceiling.
- **For $B \in \lbrace 31, \dots, 35 \rbrace$:** Setting $r = 8$ at $B = 31$ and $r = 7$ for $B \ge 32$, $d = \binom{19-r}{9}$, $\ell(j) = \min(10, j) + \binom{20-j}{10}/d$, and solving $(A\beta)(H) = \ell(\min(r, B - 20 - e(H))) - \ell(r)$ with $w(t) = 2e(t) + \beta(t)$, `verification.py::hard_cap_lower_bound` verifies strict monotonicity of $w$ and checks $L(H, j) - Z_w(H) + \binom{20-j}{10}/d \ge 20 + \ell(r)$ over all 211, 302, 422, 588, and 803 admissible pairs respectively, with equality only when $H \in \mathcal{H}$ and $j \in \lbrace \min(r, u_H), \min(r+1, u_H) \rbrace$.
- **Convex-order optimality:** At equality, $\pi$ is uniquely fixed by $\pi A = p$, and the total probability mass of upgrading $j$ from its smaller allowed value to its larger allowed value is fixed by $\mathbb{E}[\binom{20-j}{10}] = \binom{20}{10} p_0$. Because $\phi(t+1) - \phi(t)$ is nondecreasing for convex $\phi$, assigning upgrades to the smallest totals $t$ first minimizes $\mathbb{E}[\phi(T)]$. Compilation and full 157-table audits confirm attainability for all five budgets and all tail plans. $\square$

---

## Theorem 5 — Shared-Bank Dependence and Non-Independence of Repeated Reads

**Statement.** Let two isolated clients each query the **same** fixed 10-menu $S$ for 10 turns on a **single shared** mean-optimal archive ($\mathbb{E}[T] = V^*$). Regardless of private reader coins or independent tape permutations, the total variation distance between the joint pair of label transcripts and two independent live runs satisfies

$$
\mathrm{TV}\left(\mathrm{Law}(T_1, T_2), \mathrm{Law}(T_1^{\text{live}}) \otimes \mathrm{Law}(T_2^{\text{live}})\right) \ge 0.82643637,
$$

with mutual information $I(T_1; T_2) \ge 4.1361$ bits. When each client instead selects an independent uniformly random fixed 10-menu, the joint TV distance (including menu identities) remains at least $0.53041688$.

### Proof Sketch

By the equality conditions of Theorem 1:
1. For every label $i \in S$ and height $h \ge 3$, $\mathbf{1}\lbrace N_i \ge h \rbrace = \mathbf{1}\lbrace C_i \ge h \rbrace$ almost surely, where $N_i$ is the number of emissions of $i$ in a 10-turn read on $S$.
2. A repeated label occurs in $S$ ($\max_{i \in S} N_i \ge 2$) **if and only if** $S$ contains at least one second-layer stock ($\max_{i \in S} C_i \ge 2$).

Define the observable signature $Z(T)$ recording the vector of counts on $S$ thresholded at $\ge 3$ (replacing counts $\le 2$ with $0$), together with the all-distinct indicator bit. Both reads $T_1$ and $T_2$ deterministically recover the exact same archive signature $Z(T_1) = Z(T_2)$ with probability $1$! Under two independent live runs, $\Pr(Z_1 = Z_2) = \sum_z p_z^2$ across the 1,237 distinct signature atoms, yielding $\mathrm{TV} \ge 1 - \sum_z p_z^2 = 0.82643637$ and $I(T_1; T_2) \ge H(Z) = 4.1361$ bits. Moreover, away from the optimum at mean $V^* + \delta$, a slack-accounting union bound gives $\Pr(Z_1 \ne Z_2) \le \delta$, so even the Cap-31 plan ($\delta \approx 0.04082$) retains $\mathrm{TV} \ge 0.7856$. $\square$

---

## Summary of Analytical vs. Computational Verification

| Result | Analytical Component | Computational Component (Exact Rational) | Verification Command |
|---|---|---|---|
| Lower bound $V^* = 29.69080076$ | Truncated layers, secant line, binomial tails | 21-point secant check + 20-histogram projection | `python3 -B verification/scripts/verify_theory.py` |
| Upper bound (Cap-35 & Cap-36) | Systematic projection + orbit lifting + induction | 157 tables, 14,253 / 15,461 rows, 29,925 / 32,193 moves | `python3 -B verification/scripts/verify_theory.py` |
| First-step obstruction | Inclusion-exclusion on 19 exchangeable bins | Exact rational $-19{,}360 / 9^9$ and dual $b = 693/296{,}875{,}000$ | Closed-form verification in `proofs.md` |
| Hard-cap frontier ($B \le 30$, $B = 31\dots 35$) | Finite dual score inequalities + convex-order upgrade | 148–803 candidate pairs + 157-table audits for 5 caps + 5 tail plans | `python3 -B verification/scripts/verify_hard_cap.py` |
| Small-case complete trajectory law | Exhaustive probability summation | 100% state/coin enumeration on $(4,2,2)$ and $(6,3,3)$ adaptive policies | `python3 -B verification/scripts/verify_small_exhaustive.py` |
| Baselines (`List`, `Switch`, `Return`, `Indep`) | Exact rational formulas & dual certificates | Exact `Fraction` evaluation & Hungarian dual check | `python3 -B verification/scripts/verify_baselines.py` |
