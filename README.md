# Prompt Optimization Under Limited Model Access

### Adaptive Evaluation, Exact Stochastic Replay, and the Economics of Language Model Inference

<p align="center">
  <img src="figures/rendered/hero_overview.svg" alt="Hero overview showing the 20x10 prepaid response slot lattice, exact minimum expected inventory of 29.69080076 out of 200 exhaustive slots, layer decomposition, and honest comparator landscape." width="100%" />
</p>

<p align="center">
  <a href="paper/technical_report.pdf"><strong>Technical Report (PDF)</strong></a> ·
  <a href="paper/main.tex"><strong>LaTeX Source</strong></a> ·
  <a href="research/proofs.md"><strong>Proofs &amp; Certificates</strong></a> ·
  <a href="REPRODUCIBILITY.md"><strong>Reproducibility</strong></a> ·
  <a href="docs/research_status.md"><strong>Research Status</strong></a>
</p>

---

## Abstract

Evaluating language models with a single static prompt template can distort model rankings once per-model prompt optimization is applied (Sadjoli et al., ACL 2025). Yet optimizing and comparing prompts over stochastic completions multiplies inference cost and creates a fundamental systems question when model access is expensive, rate-limited, or temporary: **how many stochastic model completions must be purchased in advance, during a finite model-access window, to support arbitrary future adaptive evaluation policies while preserving the exact joint probability distribution of live model interaction?**

This repository investigates that question from first principles and presents a complete mathematical and computational solution for a concrete finite-access contract: $Q = 20$ fixed prompt configurations, up to $K = 10$ adaptive turns per isolated trajectory, and per-label request probability capped at 0.1, with zero live model calls, logits, or cross-label response synthesis permitted after acquisition. We prove that the exact minimum expected prepaid inventory is $\frac{742{,}270{,}019}{25{,}000{,}000} = 29.69080076$ complete responses (compared to 200 under exhaustive no-miss provisioning), identify a structural first-step obstruction ($-19{,}360/9^9$) showing why single-step marginal reservations fail, and provide a zero-dependency Python compiler and causal reader certified in exact rational arithmetic across all **157** sorted transition tables. We further characterize the exact hard-budget frontier (proving cap $\le 30$ infeasible, cap 31 minimum feasible at 29.7316, and cap 35 the smallest hard cap preserving the exact unconstrained optimum and minimum variance 0.518461), while documenting strong internal challengers (`Wildcard` at 30.30, narrowing the equal-price margin to 2.01%, and an independent reconstruction tying at 29.69) and proving sharp bounds on shared-bank cross-client dependence ($\mathrm{TV} \ge 0.8264$).

---

## Research Status

> **Clear Separation of Verified Mathematics and Incomplete Empirical Validation**
>
> - **Mathematically Proved & Computationally Certified (CPU-Only, Reproducible Now):** All lower bounds, the 29.69080076 equal-price optimum, the 157-table Cap-35 and Cap-36 causal readers, the Cap-30..35 hard-budget frontier, sharp dispersion/tail intervals, exact baseline comparisons, and exhaustive small-horizon trajectory checks pass in exact integer/rational arithmetic with zero floating-point tolerances.
> - **Empirical LLM Campaign (`isolated-replay-1`): Stopped Under Masking:** A prospectively locked multi-model study was intentionally stopped by the owner after collecting **480 / 480** ARC-Challenge items in confirmation panel `C1` and verifying the **128 / 256** CommonsenseQA midpoint in `C2`. Panels `C3`, `R1`–`R3`, `C4`, and `R4` were not collected. **All protected outcomes remain masked and unopened.** Collection progress is strictly an operational fact: **no empirical claims of real-world GPU speedup, token-cost superiority, model accuracy, or monetary savings are made here.** See [`docs/research_status.md`](docs/research_status.md) and [`docs/publication_readiness_audit.md`](docs/publication_readiness_audit.md).

---

## Table of Contents

- [Central Research Questions](#central-research-questions)
- [Main Contributions](#main-contributions)
- [Research Motivation and Intellectual Lineage](#research-motivation-and-intellectual-lineage)
- [Why Stochastic Prompt Evaluation Is Hard](#why-stochastic-prompt-evaluation-is-hard)
- [Exact Adaptive Replay & Formal Contract](#exact-adaptive-replay--formal-contract)
- [Algorithm Overview](#algorithm-overview)
- [Mathematical Results & Hard-Budget Frontier](#mathematical-results--hard-budget-frontier)
- [Honest Baseline Comparisons](#honest-baseline-comparisons)
- [Experimental Design and Verified Collection Status](#experimental-design-and-verified-collection-status)
- [Systems Architecture](#systems-architecture)
- [Worked Example & Quick Start](#worked-example--quick-start)
- [Reproducibility](#reproducibility)
- [What Did Not Work](#what-did-not-work)
- [Limitations and Open Research Questions](#limitations-and-open-research-questions)
- [Repository Structure](#repository-structure)
- [References, Citation & License](#references-citation--license)

---

## Central Research Questions

1. **Broad research problem:** How can we optimize and evaluate language model prompts when model access is expensive, stochastic, restricted, or temporary?
2. **Exact mathematical question:** How much model computation must be purchased in advance during a finite access window to support arbitrary future adaptive evaluation over a fixed prompt catalog while preserving the exact joint probability law of live model interactions?

This title serves as an editorial umbrella connecting prompt-evaluation economics to exact prepaid replay. The repository preserves the scientific boundary between the two layers: the replay algorithm does not claim to be an end-to-end prompt optimizer, and its optimality theorem applies to the specific finite-catalog contract formalized below.

---

## Main Contributions

1. **Exact Prepaid Inventory Characterization ($Q = 20, K = 10, p_{\max} = 0.1$):** Proves the sharp equal-price lower bound $20 + 7.995253376 + 1.695547384 = \frac{742{,}270{,}019}{25{,}000{,}000} = 29.69080076$ complete responses and certifies an executable causal reader that attains it with strictly unused slots per trajectory ([`research/proofs.md`](research/proofs.md)).
2. **First-Step Algebraic Obstruction & Joint Second-Step Repair:** Proves that reserving exact $\operatorname{Bin}(9, 0.1)$ credit after Turn 1 forces a negative global probability ($-19{,}360 / 9^9$) under exchangeable unused residuals (generalized via the first-reservation inequality with $b = 693/296{,}875{,}000$), and resolves it via a joint $h = 9$ transition that compresses $\binom{20}{10}^{10}$ adaptive histories into **157** sorted integer transport tables ([`research/algorithm.md`](research/algorithm.md)).
3. **Complete Hard-Budget & Dispersion Frontier:** Proves hard cap $B \le 30$ infeasible ($\mathrm{TV} \ge 154{,}314{,}013 / 2{,}011{,}225{,}000{,}000$), certifies exact sharp optima for $B \in \{31, \dots, 35\}$ ($B_{\min} = 31$ at 29.7316; $B = 35$ minimum cap preserving $V^*$), and establishes the sharp variance interval `[0.518461, 0.549720]` and sharp tail intervals $\Pr(T > b)$ ([`verification/scripts/verify_hard_cap.py`](verification/scripts/verify_hard_cap.py)).
4. **Zero-Dependency Reference Package & Rational Audit Suite:** Provides `prompt_replay` (pure Python standard library, SHA-256-locked rational certificates, independent labelled-mass verifier checking up to `299,295,981` labelled source states, and exhaustive small-horizon trajectory checkers).
5. **Adversarial Baselines & Structural Non-Guarantees:** Implements the published-technique Cubitt–Ding list reduction (`8321/225` ≈ 36.9822) and exact `Switch` dual certificate (32.9200), discloses strong post-lock internal challengers (`Wildcard` 30.2996; `Independent Reconstruction` 29.6908 tie), and quantifies cross-client shared-bank dependence ($\mathrm{TV} \ge 0.8264$, $\ge 4.136$ shared bits) and the 20-turn notice-vs.-online separation.

---

## Research Motivation and Intellectual Lineage

This work was motivated by **Sadjoli, Siefken, Ghosh, Mai, and Dahlmeier (ACL 2025 Industry Track, pp. 619–638; [arXiv:2604.27637](https://arxiv.org/abs/2604.27637))**, *"Optimization before Evaluation: Evaluation with Unoptimized Prompts Can be Misleading."* Evaluating five leading 2024 models across three public benchmarks (GSM8K, OpenbookQA, five MMLU subjects) and five enterprise datasets using TextGrad and DSPy MIPRO, Sadjoli et al. demonstrated that static prompt templates yield weak rank correlation with post-optimization rankings: mean Kendall's $\tau = 0.23446$ across eight tasks for instruction-only optimization (including negative inversions on Copilot Consultancy, $\tau = -0.40$, and OpenbookQA, $\tau = -0.105$) and $\tau = 0.36486$ across three public tasks for instruction-with-exemplar optimization.

<p align="center">
  <img src="figures/rendered/fig01_research_progression.svg" alt="Figure 1: Seven-stage conceptual progression from static prompt evaluation through prompt optimization, finite evaluation budgets, adaptive decisions, restricted model access, and precomputed responses to exact adaptive replay." width="100%" />
</p>

Sadjoli et al. explicitly noted open challenges left outside their study: they did not run repeated stochastic optimization trials to quantify decoding variance, per-model prompt optimization multiplies inference costs across candidate prompts, and closed-source or temporary models impede reproducible re-evaluation. Those constraints trace a conceptual progression from static prompt evaluation to adaptive evaluation under finite budgets and, ultimately, to exact offline replay of precomputed stochastic responses. Sadjoli et al. motivated the starting problem; all replay theory, algorithms, certificates, and protocols in this repository are independent work. See [`research/motivation.md`](research/motivation.md) for the full analysis.

---

## Why Stochastic Prompt Evaluation Is Hard

Given input $x \sim \mathcal{D}$, prompt configuration $p \in \mathcal{P}$, and language model $M$, completions are stochastic draws $Y \sim P_M(\cdot \mid x, p)$ with true expected utility

$$
J(p) = \mathbb{E}_{x \sim \mathcal{D},\, Y \sim P_M(\cdot \mid x, p)}[r(x, Y)], \qquad p^* \in \arg\max_{p \in \mathcal{P}} J(p),
$$

evaluated sequentially under a finite inference budget $\sum_{t=1}^T c(x_t, p_t, Y_t) \le B$.

<p align="center">
  <img src="figures/rendered/fig02_prompt_opt_uncertainty.svg" alt="Figure 2: Left panel shows verified Kendall's tau rank shifts from Sadjoli et al. (ACL 2025). Right panel presents an explicitly labeled conceptual illustration of prompt utility uncertainty and the winner's curse under finite evaluation budgets." width="100%" />
</p>

Three interacting constraints make naive evaluation expensive and statistically fragile (detailed in [`research/problem_formulation.md`](research/problem_formulation.md)):

- **Stochastic estimation noise & winner's curse:** Empirical utility $\hat{J}(p)$ mixes between-question variance with within-prompt decoding variance; choosing $\arg\max_p \hat{J}(p)$ from small noisy samples induces optimistic bias on the search split.
- **Autoregressive inference economics:** While prefill is compute-bound ($O(L_{\text{in}}^2)$ attention + weight projections), autoregressive decoding is HBM memory-bandwidth-bound ($P b_w + B_{\text{batch}} M_{\text{KV}}$ read per output token). Even with shared prefix KV caching across repeated draws of a prompt, each stochastic completion requires a separate decode trajectory once sampled tokens diverge.
- **Scope caveat on Bayesian optimization:** Bayesian optimization is discussed as related work and as an example adaptive client policy; **no Bayesian prompt optimizer is implemented here**. The Bayesian conditioning inside `prompt_replay` acts strictly on the reader's *hidden prepaid inventory state* given visible emitted labels.

---

## Exact Adaptive Replay & Formal Contract

Consider one evaluation item and $Q = 20$ fixed prompt labels (for instance, all 20 ordered pairs of 2 demonstrations chosen from 5 exemplars, motivated by demonstration-order sensitivity in Lu et al., 2022). During an initial **acquisition window**, an organizer buys $C_i$ independent draws $Y_{i,0}, \dots, Y_{i,C_i-1} \stackrel{\text{i.i.d.}}{\sim} P_i$ for each label $i \in \{0, \dots, 19\}$ from a secret randomized capacity law $\mu$. The window then closes permanently.

<p align="center">
  <img src="figures/rendered/fig03_live_vs_replay.svg" alt="Figure 3: Side-by-side systems diagram comparing direct live model evaluation against prepaid private archive replay across an irreversible model-access boundary." width="100%" />
</p>

After model access closes, an isolated adaptive client $A$ may make up to $K = 10$ sequential requests (or stop early). At turn $t$, given visible history $H_{t-1} = ((I_1, Y_1), \dots, (I_{t-1}, Y_{t-1}))$, $A$ submits any probability vector $q_t(\cdot \mid H_{t-1})$ in the capped simplex:

$$
q_t(i \mid H_{t-1}) \ge 0, \qquad \sum_{i=0}^{19} q_t(i \mid H_{t-1}) = 1, \qquad \max_{0 \le i < 20} q_t(i \mid H_{t-1}) \le 0.1.
$$

A causal reader $R$ returns $(I_t, Y_{I_t, u_t(I_t)})$, strictly consuming a previously unused slot of label $I_t$ without peeking at future requests or unread response strings, such that for every admissible adaptive client $A$ and every black-box completion distribution family $\{P_i\}$,

$$
\operatorname{Law}\!\bigl(T_{\text{replay}}(A)\bigr) \;=\; \operatorname{Law}\!\bigl(T_{\text{live}}(A)\bigr),
$$

averaged over the hidden capacities $C \sim \mu$, independent response tapes, fresh reader coins, and client coins.

**What this contract does NOT guarantee:** Exactness for one isolated client does *not* imply independence between multiple sessions sharing one archive ($\mathrm{TV} \ge 0.8264$ on shared fixed menus), exactness conditional on an exposed archive, validity under cross-client feedback, or validity for probabilities exceeding 0.1 ([`research/mathematical_foundations.md`](research/mathematical_foundations.md)).

---

## Algorithm Overview

Ordinary response caching repeats the exact same string on repeated prompt visits; exhaustive cursor replay avoids misses only by purchasing $20 \times 10 = 200$ completions. Matching single-step marginals is also insufficient:

<p align="center">
  <img src="figures/rendered/fig04_adaptive_decision_tree.svg" alt="Figure 4: Adaptive two-step decision tree illustrating why reserving naive Bin(9, 0.1) credit after Turn 1 produces an algebraically impossible negative probability (-19360/9^9), repaired by the special h=9 joint transition." width="100%" />
</p>

The exact causal reader implemented in `src/prompt_replay/` operates in four stages (detailed at intuitive, algorithmic, and proof levels in [`research/algorithm.md`](research/algorithm.md) and [`research/proofs.md`](research/proofs.md)):

<p align="center">
  <img src="figures/rendered/fig06_mathematical_mechanism.svg" alt="Figure 6: Four-stage mathematical mechanism showing systematic 10-set projection, four-group exchangeability with uniform tie-breaking, monotone integer network flow, and posterior induction." width="100%" />
</p>

1. **Systematic 10-set projection (`projection.py`):** Maps exact integer weights $w$ ($10 \max w_i \le W$) to a 10-label subset $S$ with exact inclusion probabilities $10 w_i / W$ using one uniform phase $z \in \{0, \dots, W - 1\}$.
2. **Posterior invariant over virtual credits (`allocation.py`):** Maintains virtual remaining credits $z \le C - u$. For $h \le 8$ remaining turns, seen labels $D$ follow multinomial counts of $h$ throws across $|D|$ named bins and $s = 10 - |D|$ blank bins, while the $10 + s$ unused labels follow a uniformly permuted sorted histogram from certificate table $(s, a)$.
3. **Special $h = 9$ joint second transition:** Because naive $\operatorname{Bin}(9, 0.1)$ reservation after Turn 1 forces probability $-19{,}360/9^9 < 0$ on the empty high-layer event, Turn 1 targets a special joint law `(-1, 0)` (shifting $\approx 0.03694$ mass from $x = 0$ to $x = 1$), and Turn 2 jointly transports the first label and 19 unused labels to restore the ordinary invariant at $h = 8$.
4. **Monotone integer flow & uniform tie-breaking (`transport.py`, `replay.py`):** At compile time (~1.86 s once on CPU), exact integer bipartite max-flow computes coordinatewise nonincreasing moves ($y \le x$, credits discarded but never created) across all 157 tables. At query time ($O(Q \log Q)$ per turn), breaking ties uniformly within each label group lifts sorted moves back to exact labelled probabilities.

<p align="center">
  <img src="figures/rendered/fig05_response_inventory.svg" alt="Figure 5: Verified Cap-35 realization (bank seed 11, total T=30 out of 200) serving a 10-turn adaptive trajectory (session seed 17) with strictly distinct slot consumption including three separate slots on repeated label 11." width="100%" />
</p>

---

## Mathematical Results & Hard-Budget Frontier

Under equal-price complete responses ($Q = 20, K = 10, p_{\max} = 0.1$), the minimum expected prepaid inventory decomposes cleanly by capacity layer:

$$
V^* \;=\; \underbrace{20}_{\text{Layer 1 (base)}} \;+\; \underbrace{7.995253376}_{\text{Layer 2 (secant at } R_2 \in \{7,8\}\text{)}} \;+\; \underbrace{1.695547384}_{\text{Layers } 3\dots 10 \text{ (}20\,\mathbb{E}[(B-2)_+]\text{)}} \;=\; \frac{742{,}270{,}019}{25{,}000{,}000} \;=\; 29.69080076.
$$

Imposing an almost-sure hard cap $T = \sum_i C_i \le B$ yields a sharp discrete Pareto frontier verified in exact rational arithmetic (`verification/scripts/verify_hard_cap.py`):

| Hard Cap $B$ | Exact Minimum Mean $V^*(B)$ | Premium vs. $V^*$ | Minimum Variance | $\Pr(T = B)$ | Checked Pairs | Tables / Moves |
|---:|---:|---:|---:|---:|---:|---:|
| $\le 30$ | **Infeasible** ($\mathrm{TV} \ge 7.67 \times 10^{-5}$) | — | — | — | 148 | — |
| **31** | `29.7316227620` | `+0.1375%` | `0.4567700161` | `0.1302095600` | 211 | 157 / 31,848 |
| **32** | `29.6908580777` | `+0.000193%` | `0.5186175850` | `0.0108905977` | 302 | 157 / 31,456 |
| **33** | `29.6908011857` | `+1.43e-6%` | `0.5184613303` | `0.0000248000` | 422 | 157 / 31,048 |
| **34** | `29.6908007645` | `+1.52e-8%` | `0.5184605343` | `0.0000001820` | 588 | 157 / 29,958 |
| **35** | **`29.6908007600`** | **`0%` (exact)** | **`0.5184605300`** | `0.0000000020` | 803 | 157 / 29,925 |

<p align="center">
  <img src="figures/rendered/fig08_hard_budget_frontier.svg" alt="Figure 8: Hard-budget Pareto frontier showing Cap <= 30 infeasibility, exact discrete excess premiums at Caps 31-35, and realized total PMFs for Cap-31 versus Cap-35." width="100%" />
</p>

Across all unrestricted mean-optimal plans ($\mathbb{E}[T] = V^*$), the sharp attainable variance range is **`[0.5184605299834224, 0.5497203219834224]`**, with the Cap-35 study plan attaining the exact convex-order minimum.

---

## Honest Baseline Comparisons

Comparing only against naive exhaustive provisioning (`200`) exaggerates practical margins. Every verified comparator (including published reductions, restricted-class analytical lower bounds, pre-lock challengers, and post-lock independent derivations) is shown below on the same equal-price scale (`verification/scripts/verify_baselines.py`):

<p align="center">
  <img src="figures/rendered/fig07_baseline_comparison.svg" alt="Figure 7: Expected prepaid inventory comparison across all verified baselines on full scale (0 to 200) and detailed competitive regime (29 to 38), highlighting the 2.01% gap over Wildcard and 0% tie with Independent Reconstruction." width="100%" />
</p>

| Method / Class | Expected Responses | Hard Cap | Ten Saving | Origin & Scope |
|---|---:|---:|---:|---|
| Exhaustive `Full` | `200.0000` | 200 | `85.15%` | Naive no-miss cursor bank (10 per label) |
| Dedicated Rounds | $\ge 110.0000$ | — | $\ge 73.01\%$ | One-turn hitting list (11) repeated disjointly |
| `RankMax` | `54.9738` | 200 | `45.99%` | Shared rank digits, max occupancy on all 20 labels |
| `Rank` | `37.4869` | 100 | `20.80%` | 10 base labels + 10 spare labels stocked to max |
| `Cubitt–Ding List` | `36.9822` (`8321/225`) | 42 | `19.72%` | Reduction of Cubitt et al. (2010) & Ding et al. (2026); $O(Q)$ online |
| `Promote` (pre-lock) | `33.9998` | — | `12.67%` | Internal randomized subset promotion |
| Independent Stocks (floor) | $\ge 33.0186$ | — | $\ge 10.08\%$ | Necessary lower bound for mutually independent label counts |
| `Switch` (pre-lock) | `32.9200` | 34 | `9.81%` | Exact optimum for i.i.d. proposal budget + irrevocable base switch |
| Two-Map Shared-History (floor) | $\ge 32.4561$ | — | $\ge 8.52\%$ | Lower bound for couplings preserving round 1–2 joint-map conditionals |
| `Hand-Set Posterior` | `31.7960` | — | `6.62%` | Pre-lock adversarial choice on Ten's state space |
| `Return` (pre-lock) | `31.7500` | **32** | `6.49%` | Two-block proposal reader; beats Cap-35 on hard cap |
| **`Wildcard` (post-lock)** | **`30.2996`** | 200 | **`2.01%`** | Structurally distinct 45-table deferred-rank reader; **defeats blanket 5% claim** |
| `Ten Cap-31` | `29.7316` | **31** | `0.14%` | Minimum feasible hard budget |
| **`Ten Cap-35` (study optimum)** | **`29.6908`** | **35** | **`0.00%`** | **Exact minimum mean, minimum cap preserving $V^*$, minimum variance** |
| **`Independent Reconstruction`** | **`29.6908`** | 36 | **`0.00%` (tie)** | Problem-only post-lock derivation achieving identical exact optimum |

> **Important Metering Distinction:** All numbers above count **equal-price complete prepaid responses**. They do **not** represent measured wall-clock time, GPU hours, token counts under heterogeneous prompt lengths, or dollar savings. When a rival achieves the same optimum (`Independent Reconstruction`), the scientific value of Ten lies in its **sharp optimality proof, hard-budget/dispersion characterization, and compact certified compiler**, rather than an uncontested margin.

---

## Experimental Design and Verified Collection Status

To test whether exact prepaid replay translates into expected sampled output-token savings and observable within-label textual diversity on real open-weight LLMs, we froze a prospective local protocol (`isolated-replay-1`) prior to downloading test splits or running GPU inference ([`experiments/README.md`](experiments/README.md)).

<p align="center">
  <img src="figures/rendered/fig10_experimental_protocol.svg" alt="Figure 10: Frozen experimental protocol separating development, confirmation, replication, and transfer panels, showing verified operational collection status (C1 480/480, C2 128/256) with protected outcomes masked." width="100%" />
</p>

- **Design:** Six primary panels across three model/task pairs: Confirmation (`C1` ARC-Challenge / `Qwen3-4B`, $n=480$; `C2` CommonsenseQA / `SmolLM2-1.7B-Instruct`, $n=256$; `C3` GSM8K / `Qwen2.5-1.5B-Instruct`, $n=192$) and strictly disjoint Replication (`R1`–`R3`), plus paired transfer sensitivity panels (`C4`, `R4`, $n=128$). Inference uses distribution-free without-replacement e-value tests (via Maclaurin's inequality) under a familywise error budget $\alpha = 0.046 + 0.002 + 0.002 = 0.05$.
- **Verified Operational Status (Stopped):** `C1` completed all 480 questions; `C2` reached a verified 128-question midpoint before the owner stopped the campaign. Remaining panels were not collected, and **all protected outcomes remain masked**. This incomplete study is documented transparently as planned future validation rather than empirical proof.

---

## Systems Architecture

<p align="center">
  <img src="figures/rendered/fig09_systems_architecture.svg" alt="Figure 9: Software and verification architecture of prompt_replay showing SHA-256-locked certificates, stdlib-only core modules, and three independent verification layers." width="100%" />
</p>

The package `prompt_replay` (`src/prompt_replay/`) has **zero third-party runtime dependencies**, runs entirely on CPU, and separates SHA-256-locked rational certificates, compile-once integer transport tables, private runtime replay (`open_session`), baseline comparators, and three independent verification tiers. See [`docs/architecture.md`](docs/architecture.md).

---

## Worked Example & Quick Start

All commands below were executed locally on CPU in an isolated Python virtual environment with zero GPU or API access.

### 1. Install

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

### 2. Minimal Python Usage (Synthetic Payloads)

```python
from random import Random
from prompt_replay import open_session, purchase

# Phase 1: Acquisition window — call(label) returns a fresh independent completion string
gen = Random(2026)
sealed_bank = purchase(lambda label: f"prompt_{label:02d}: Answer: {gen.choice('ABCD')}", rng=Random(42))

# Phase 2: Offline isolated evaluation — zero model access, adaptive weights (max p_i <= 0.1)
ask = open_session(sealed_bank, rng=Random(99))
weights = [1] * 20
for turn in range(1, 11):
    label, text = ask(weights)
    offset = ord(text[-1]) - ord("A")
    weights = [1 if ((j - label - offset) % 20) < 10 else 0 for j in range(20)]
```

### 3. Run Exact Mathematical Verification & Tests

```bash
python3 -B verification/scripts/verify_theory.py
python3 -B verification/scripts/verify_hard_cap.py
python3 -B verification/scripts/verify_baselines.py
python3 -B verification/scripts/verify_small_exhaustive.py
pytest -v tests
```

Run the CPU-only worked examples:

```bash
python3 -B examples/minimal_replay.py
python3 -B examples/adaptive_client.py
python3 -B examples/inventory_comparison.py
```

---

## Reproducibility

- **Exact mathematical proofs, certificates, and tests:** 100% reproducible locally on CPU in ~35 seconds with Python 3.10+ (`REPRODUCIBILITY.md`).
- **SHA-256 verification:** `(cd src/prompt_replay/certificates && shasum -a 256 -c ../../../verification/certificates/SHA256SUMS.txt)` verifies all 7 certificates.
- **Figure regeneration:** `python3 -B figures/source/build_figures.py --refresh-data` regenerates `figures/data/verified_metrics.json` and all 11 vector SVGs (pass `--png` if Chrome/Chromium is available for 2× raster exports).

---

## What Did Not Work

Meaningful negative findings and rejected approaches are documented in full in [`research/negative_results.md`](research/negative_results.md):

1. **Early speculative-decoding verifiers (rejected):** Prior-art collisions and vanishing margins under block verification and BF16 drift prompted pivoting to finite-access offline replay.
2. **Naive `Bin(9, 0.1)` Turn-1 reservation (disproved):** Produces algebraic probability $-19{,}360/9^9 < 0$ on the empty high-layer event.
3. **Root-only spread minimization (failed flow):** Keeping the original Turn-1 target while pairing $R_2 = 7$ with height-9 stocks caused a `NoFlow` cut of $1/34{,}989{,}724{,}224$, forcing simultaneous table redesign.
4. **Hard cap $B = 30$ (proved infeasible):** Incurs mandatory TV error $\ge 7.67 \times 10^{-5}$.
5. **Blanket $> 5\%$ efficiency claims (refuted post-lock):** `Wildcard` narrowed the equal-price gap to 2.01% and `Independent Reconstruction` tied at 0%.
6. **Universal heterogeneous token savings (not guaranteed):** Certified bounds only cover prompt-length ratios below 1.3434 against two-map shared-history rivals, turning negative on high-variance small-model pilots.
7. **Score-only reuse & multi-session independence (ruled out):** Inverse-variance balanced sampling is already exact minimax for unknown-menu scalar means, while two reads of one optimal bank have $\mathrm{TV} \ge 0.8264$ from independent runs.

---

## Limitations and Open Research Questions

See [`research/limitations.md`](research/limitations.md) for the complete analysis. Key boundaries include:

- **Fixed finite parameters:** Exact compilation is specialized to $(Q = 20, K = 10, p_{\max} = 0.1)$; scalable optimal compilation for arbitrary growing $(Q, K)$ remains open.
- **Static prompt catalog:** All 20 prompt configurations must be fixed before acquisition closes; dynamically rewritten prompts cannot be synthesized offline.
- **Isolation & metering boundaries:** Response-count reductions do not automatically equal wall-clock, GPU, or dollar savings under prefill dominance or unequal completion lengths; single known live policies cost $\le 10$ calls directly.
- **Open problems:** Asymptotic scaling of $V^*(2K, K)$, optimal heterogeneous-price asymmetric replay, exact $\varepsilon$-TV vs. inventory Pareto frontiers, multi-client independent adaptive replay, and completing fresh empirical LLM validation.

---

## Repository Structure

```text
prompt-optimization-and-replay/
├── README.md                              # Project overview and publication entry point
├── LICENSE                                # MIT License
├── REPRODUCIBILITY.md                     # CPU verification, test, and figure build commands
├── CITATION.cff                           # Machine-readable citation metadata
├── CONTRIBUTING.md / SECURITY.md / CHANGELOG.md
├── pyproject.toml                         # Zero-dependency Python package configuration
├── src/prompt_replay/                     # Core implementation & SHA-256-locked certificates
│   ├── projection.py                      # Systematic 10-set projection & Rank baseline
│   ├── transport.py                       # Exact integer max-flow, wheels & small Urn compiler
│   ├── allocation.py                      # 157-table compiler, Plan & Archive
│   ├── replay.py                          # Causal Reader & offline operator API
│   ├── verification.py                    # Independent labelled-mass & hard-cap converse verifier
│   ├── baselines.py                       # Cubitt-Ding List, Switch dual cert & comparator table
│   └── certificates/                      # 7 immutable rational JSON certificates (~127 KB)
├── verification/                          # Standalone proof checkers & SHA-256 manifest
├── examples/                              # CPU-only worked examples (synthetic payloads)
├── tests/                                 # Automated unit, mathematical & integration tests
├── research/                              # Formal motivation, formulation, algorithm, proofs & limits
├── experiments/                           # Frozen protocol summaries, sanitized config & audit JSON
├── figures/                               # Reproducible SVG builder, verified JSON data & 11 figures
├── paper/                                 # Standalone LaTeX report, BibTeX & typeset PDF
└── docs/                                  # Architecture, methodology, status & readiness audit
```

---

## References, Citation & License

### Primary Inspiration

- Sadjoli, N., Siefken, T., Ghosh, A., Mai, Y., & Dahlmeier, D. (2025). *Optimization before Evaluation: Evaluation with Unoptimized Prompts Can be Misleading*. Proceedings of the 63rd Annual Meeting of the Association for Computational Linguistics (Volume 6: Industry Track), pp. 619–638. DOI: [10.18653/v1/2025.acl-industry.44](https://doi.org/10.18653/v1/2025.acl-industry.44) · [arXiv:2604.27637](https://arxiv.org/abs/2604.27637).

### Selected Core Literature

Full verified BibTeX entries appear in [`paper/references.bib`](paper/references.bib) and are discussed in [`research/related_work.md`](research/related_work.md):

- Cubitt, T. S., Leung, D., Matthews, W., & Winter, A. (2011). Zero-Error Channel Capacity and Simulation Assisted by Non-Local Correlations. *IEEE Trans. Inf. Theory*, 57(8), 5509–5523.
- Ding, T., Liu, H., Yin, Y., & Zhou, C. (2026). Tight Bounds for Sampling $q$-Colorings via Coupling from the Past. *ICALP 2026*.
- Eckstein, S., & Pammer, G. (2024). Computational Methods for Adapted Optimal Transport. *Ann. Appl. Probab.*, 34(1A), 328–389.
- Acciaio, B., Kršek, D., & Pammer, G. (2025). Multicausal Transport: Barycenters and Dynamic Matching. *SIAM J. Fin. Math.*
- Lu, Y., Bartolo, M., Moore, A., Riedel, S., & Stenetorp, P. (2022). Fantastically Ordered Prompts and Where to Find Them. *ACL 2022*.
- Li, L., Chu, W., Langford, J., & Wang, X. (2011). Unbiased Offline Evaluation of Contextual-Bandit-Based News Article Recommendation Algorithms. *WSDM 2011*.
- Potamitis, N., et al. (2025). Cache Saver: A Modular Framework for Efficient, Affordable, and Reproducible LLM Inference. *Findings of EMNLP 2025*.

### Citation

```bibtex
@techreport{padisetti2026promptreplay,
  title       = {Prompt Optimization Under Limited Model Access: Exact Adaptive Replay with Finite Response Inventories},
  author      = {Padisetti, Vajraang},
  year        = {2026},
  month       = dec,
  institution = {Independent Technical Report (Unreviewed Preprint)},
  url         = {https://github.com/Vajraaaang/prompt-optimization-and-replay},
  note        = {Repository: prompt-optimization-and-replay, v0.1.0}
}
```

### License Information

The original source code, rational certificates, reproducible figure scripts, rendered figures, and technical documentation in this repository are released under the **MIT License** (see [`LICENSE`](LICENSE)). Third-party datasets and open-weight model checkpoints referenced solely in the experimental protocol metadata carry their own upstream licenses (`Qwen/Qwen3-4B`, `Qwen/Qwen2.5-1.5B-Instruct`, and `HuggingFaceTB/SmolLM2-1.7B-Instruct` under Apache-2.0; `allenai/ai2_arc` under CC-BY-SA-4.0; `tau/commonsense_qa` and `openai/gsm8k` under MIT); no third-party weights or dataset records are redistributed in this repository.
