# What Did Not Work: Negative Results and Research Decisions

Scientific progress in this investigation involved rejecting multiple initially promising mechanisms, closing overbroad claims, and encountering genuine theoretical and practical obstructions. Below we record the major negative findings and rejected hypotheses in standardized five-part form.

---

## 1. Early Multi-Draft Speculative Decoding Verifiers

1. **Original hypothesis.** An exact multi-draft verifier using random likelihood-ratio priority intervals and within-interval winner correction could achieve optimal acceptance over dependent (without-replacement) draft sets and translate directly into LLM inference speedups.
2. **Why it appeared promising.** Avoiding duplicate draft tokens in parallel target verification can strictly increase single-step acceptance probability over i.i.d. multi-draft verification, and exact rational flow verification could guarantee zero distributional bias.
3. **How it was tested and analyzed.** Adversarial prior-art checks were run alongside exact rational verification and real-prefix development pilots (including WikiText teacher-forced screens and Qwen2.5 0.5B/7B FP32/BF16 calibrations).
4. **What evidence changed the conclusion.**
   - *Prior-art collisions:* Both core primitives reduced to recently documented constructions (random priority-bin selection for i.i.d. drafts and leftmost chord mass transfer for successive draws).
   - *Vanishing empirical margin:* At temperature $T = 0.7$ and width 2, the proposed verifier (`0.65553`) lost to optimal successive verification (`0.65687`). Adding block verification (Sun et al., 2024) erased margins across both models (e.g., `9.886` vs. `9.868` calls—worse than the grouped control).
   - *Numerical instability:* Real BF16 cached forward passes diverged by up to `0.0623` TV from unpadded reference passes, and binary64 floating-point boundary rounding triggered zero-mass correction bugs requiring exact dyadic downward-rounded guards.
5. **What was learned.** Single-step theoretical acceptance improvements easily vanish against strong sequential/block controls and finite-precision systems realities. The investigation pivoted away from speculative decoding entirely toward the finite-access offline replay problem.

---

## 2. Naive Marginal Reservation After Turn 1 (`Bin(9, 0.1)`)

1. **Original hypothesis.** After emitting the first label $i_1$ at Turn 1, the replay reader could immediately commit $i_1$'s remaining virtual credit to $Z \sim \operatorname{Bin}(9, 0.1)$ while preserving an exchangeable, menu-independent posterior over the remaining 19 unused labels—making all 10 turns uniform under one single recursive rule.
2. **Why it appeared promising.** Every turn from $h = 8$ down to $h = 1$ obeys this exact clean multinomial + exchangeable-table invariant, and a fixed-menu transport directly from the root distribution already exists.
3. **How it was tested and analyzed.** Exact inclusion-exclusion over the 19 exchangeable unused labels conditioned on $Z = 0$ (probability $0.9^9 = 0.387420489$), followed by a general dual inequality (`first_reservation.md`).
4. **What evidence changed the conclusion.** Conditioned on $Z = 0$, tightness of layer $\ge 3$ forces the 9-subset high-credit law to equal the 9-ball multinomial law, which forces the global probability of zero high labels among the 19 unused labels to equal **$-19{,}360 / 9^9 \approx -4.997 \times 10^{-5} < 0$**—algebraically impossible! The general first-reservation inequality further proves $\frac{1}{2}(\mathbb{E}[T] - V^*) + \frac{6}{19}\epsilon + \rho \ge \frac{693}{296{,}875{,}000}$, so no exact mean-optimal reader with exchangeable unused residuals can set $\epsilon = 0$.
5. **What was learned.** Matching fixed-menu occupancy and single-step marginals is strictly insufficient for adaptive causal replay. Resolving the $h = 9$ obstruction required introducing the special joint table `(-1, 0)` (shifting $\approx 0.03694$ mass from $x = 0$ to $x = 1$) and the dedicated joint second-step transition `second(law, g)`.

---

## 3. Naive Spread Minimization Without Reopening the First-Step Target

1. **Original hypothesis.** Because unrestricted mean-optimal plans have freedom in pairing Layer-2 counts ($R_2 \in \{7, 8\}$) with Layer-3+ totals, one could simply pair high Layer-3+ histograms with $R_2 = 7$ at the root to reduce worst-case cap from 36 to 35 and minimize variance, while keeping the rest of the initial certificate unchanged.
2. **Why it appeared promising.** At the root level alone, reassigning the $0.004746624$ probability mass of $R_2 = 7$ to the largest high histograms immediately reduces $\max T$ from 36 to 35 and hits the convex-order variance lower bound `0.51846053`.
3. **How it was tested and analyzed.** Direct compilation via exact integer maximum flow (`transport.py::flow`) with separating-cut reporting.
4. **What evidence changed the conclusion.** Leaving the original first-step target intact caused an immediate infeasibility (`NoFlow`) at the initial step with an exact separating cut of missing mass **$1 / 34{,}989{,}724{,}224$**—because the original `(-1, 0)` target placed positive mass on $(x = 0, H = (9), j = 8)$, which requires $R_2 \ge 8$ simultaneously with a height-9 label, contradicting the minimum-variance root that puts $R_2 = 7$ on every height-9 stock!
5. **What was learned.** Root inventory geometry and downstream causal transition feasibility are tightly coupled. Achieving Cap-35 (and Caps 31–34) required reopening the intermediate posterior tables simultaneously and reconstructing exact rational certificates from connected flow components.

---

## 4. Hard Budget $B = 30$ and Naive Cap Clipping

1. **Original hypothesis.** Since the optimal mean is $29.6908$, a hard budget of $B = 30$ responses (buying either 29 or 30 responses per question) might remain feasible at a slight mean penalty.
2. **Why it appeared promising.** Under unrestricted optimal plans, $87\%$ of realizations already satisfy $T \le 30$, and naive truncation feels close to the mean.
3. **How it was tested and analyzed.** Exact finite dual converse (`verification.py::exclude_cap_30`) enumerating all 148 candidate $(H, j)$ stock pairs with $L(H, j) \le 30$.
4. **What evidence changed the conclusion.** Every exact service with hard cap $B \le 30$ is **provably impossible**—even with unbounded offline computation—incurring a mandatory worst-client total variation error of at least $154{,}314{,}013 / 2{,}011{,}225{,}000{,}000 \approx 7.67 \times 10^{-5}$. Simply clipping double stocks at $B = 31\dots 34$ without redesigning later states also failed flow feasibility.
5. **What was learned.** The true feasibility threshold is sharp at $B_{\min} = 31$ (costing only $+0.1375\%$ extra mean responses), and preserving the exact unconstrained mean requires $B = 35$ (with $B = 34$ falling strictly short by $4.5 \times 10^{-9}$).

---

## 5. Defeat of a Blanket 5% Efficiency Claim Against All Exact Challengers

1. **Original hypothesis.** The prospective study (`isolated-replay-1`) targeted a $> 5\%$ reduction in expected generated output tokens relative to the strongest pre-lock comparator family (`B` and `Return`, which capped symmetric equal-price savings at $6.486\%$).
2. **Why it appeared promising.** Against published/naive methods, Ten saves $85.15\%$ vs. Exhaustive Full (`200`), $20.80\%$ vs. Rank (`37.49`), $19.72\%$ vs. the Cubitt–Ding list reduction (`36.98`), $9.81\%$ vs. Switch (`32.92`), and $6.49\%$ vs. Return (`31.75`).
3. **How it was tested and analyzed.** Two independent post-lock blind mathematical challenges (`Wildcard` and `Independent Reconstruction`) were derived from the contract statement alone without revealing the project's optimum or tables.
4. **What evidence changed the conclusion.**
   - **Wildcard** (a structurally distinct 45-table deferred-rank construction) achieved **`30.29955397`** expected responses, shrinking Ten's equal-price margin from $6.49\%$ down to **$2.009\%$**.
   - **Independent Reconstruction** independently recovered the exact occupancy-and-joint-second-step mechanism and achieved **`29.69080076`** (**`0.00%` gap**, exact tie with Ten).
5. **What was learned.** Any blanket claim of "$> 5\%$ savings over all exact replay methods" is false. The lasting scientific value of Ten is **provable exact optimality** (matching the lower bound and characterizing the sharp hard-cap and variance frontiers), not an unassailable margin over every specialized competitor.

---

## 6. Heterogeneous Generated-Token Guarantees Across Unequal Prompt Lengths

1. **Original hypothesis.** Symmetric random label assignment might still guarantee $> 5\%$ generated-token savings over adaptive/shared-history competitors even when different prompts produce very different completion lengths.
2. **Why it appeared promising.** When prompt lengths are nearly balanced, symmetric allocation inherits the equal-price gap directly.
3. **How it was tested and analyzed.** Exact heterogeneous price duals (`conditional_prices.md`) bounding the ratio $\max_i \mu_i / \min_i \mu_i$ and evaluating eight development pilot length grids (ARC, CommonsenseQA, GSM8K, and smaller Qwen2.5 transfer pilots).
4. **What evidence changed the conclusion.** Against the two-map shared-history class, Ten is only provably guaranteed to save $> 5\%$ when $\max_i \mu_i / \min_i \mu_i < 1.34339$. On per-question generated-token lower bounds across the eight development grids, the certified lower bound dropped to $+0.19\%$ on CommonsenseQA (D166) and went **negative** ($-5.62\%$ and $-6.98\%$) on smaller-model ARC transfer grids (D175, D180) where prompt length variance was high. Furthermore, prospective power on the smaller Qwen2.5 ARC transfer pilot collapsed under raw resampling.
5. **What was learned.** Equal-price response-count optimality does not guarantee universal generated-token superiority under high per-prompt length heterogeneity. When prompt output lengths differ strongly and are predictable before purchase, asymmetric price-aware allocation becomes essential.

---

## 7. Misusing a Replay Bank for Score-Only Estimation or Repeated Independent Trials

1. **Original hypothesis.** Once a prepaid optimal archive is purchased, a user might (a) reuse it cheaply for scalar score estimation over unknown prompt subsets, or (b) run hundreds of replay sessions from the same bank to reduce Monte Carlo variance.
2. **Why it appeared promising.** Opening a new session on a sealed archive costs zero additional LLM calls.
3. **How it was tested and analyzed.** Exact minimax risk derivation for unknown-menu mean estimation (`score_buyer.md`) and exact joint-distribution total-variation bounds for repeated reads of a shared bank (`reset_dependence.md`).
4. **What evidence changed the conclusion.**
   - *Score-only buyer:* Under within-label variance $W$ and between-label variance $T$, simple balanced allocation with inverse-variance weights $f(c) = c/(W + Tc)$ is **exact minimax optimal among all estimators** (including nonlinear ones) and avoids paying for full trajectory replay.
   - *Shared-bank dependence:* Two reads on the same optimal bank have **$\mathrm{TV} \ge 0.82643637$** and **$\ge 4.1361$ shared bits** on identical 10-menus (and $\ge 0.5304$ on independent random menus), because high-layer counts ($\ge 3$) and the repeat bit are deterministically pinned to the hidden bank! Treating repeated sessions on one bank as independent replicates severely understates standard errors.
5. **What was learned.** Exact isolated replay is specifically designed for **serving full, interactive, history-dependent raw-text transcripts to isolated policies**. It should not be recommended when a user only needs a fixed scalar average or requires independent repeated trajectories from a single bank.

---

## 8. Incomplete Empirical Campaign

1. **What happened.** The preregistered multi-model empirical study (`isolated-replay-1`, 6 primary panels + 2 transfer panels) was intentionally stopped by the owner after completing C1 (480 ARC-Challenge questions) and verifying the midpoint of C2 (128 of 256 CommonsenseQA questions). All protected outcomes remained masked and unopened.
2. **Why this is recorded prominently.** Collection progress is an operational milestone, not a scientific result. Because confirmatory analysis was never executed and protected outcomes remain unopened, **no empirical claims of real-world GPU speedup, monetary savings, or confirmed token-cost superiority are made in this repository**.
