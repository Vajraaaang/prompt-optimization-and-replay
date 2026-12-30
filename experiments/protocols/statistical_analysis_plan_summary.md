# Statistical Analysis Plan Summary

This document summarizes the finite-sample inference procedure locked in `protocols/statistical_analysis_plan.md` prior to protected collection. Because the empirical campaign was stopped while outcomes remained masked, these procedures have **not** been executed on protected test data and are documented for methodological transparency and future replication.

## 1. Population Estimands

Condition on each panel's eligible frame of size $N$, the random split into disjoint confirmation and replication halves, and the accelerator/numerical map assigned before that panel begins. For question $i \in \lbrace 1, \dots, N \rbrace$ and prompt label $j \in \lbrace 1, \dots, 20 \rbrace$, let $L_{ij} \in \lbrace 1, \dots, c \rbrace$ denote the sampled output length (including the sampled EOS token or truncation at cap $c \in \lbrace 64, 128 \rbrace$), and let $\mu_{ij} = \mathbb{E}[L_{ij} \mid i, j]$.

- **Candidate linear cost (`Ten`):** Because `Ten` assigns label permutations symmetrically independent of response lengths,
  $$
 A(\mu_i) = \frac{29.69080076}{20} \sum_{j=1}^{20} \mu_{ij}.
 $$
- **Comparator lower envelope ($B(\mu_i)$):** Pointwise minimum over four specified lower bounds evaluated on the descending-sorted vector of label means $\mu_i$:
  1. Oracle-ordered `Rank` placing the larger multiplier ($2.74868911$) on the 10 cheapest labels and $1$ on the 10 most expensive labels.
  2. Independent-stock lower bound assuming all labels positive.
  3. Independent-stock lower bound allowing zeros (minimum over all 41 minimal sorted support patterns).
  4. Exact optimal iid proposal-budget `Switch` price ($\frac{32.92004757}{20}\sum_j \mu_{ij}$).
- **Frame-level saving parameters:**
  $$
 \theta = 1 - \frac{\sum_{i=1}^{N} A(\mu_i)}{\sum_{i=1}^{N} B(\mu_i)}, \qquad
 \phi = \min\left\lbrace \theta, 1 - \frac{29.69080076}{K_{\text{Return}}}\right \rbrace = \min\lbrace \theta, 0.0648566688\dots \rbrace.
 $$
  Using ratios of frame totals rather than averages of per-item percentages prevents sign reversal under unequal question lengths.

## 2. Distribution-Free Finite-Sample E-Value Tests

From the 10 independent draws per label in `Full`, compute empirical label means $\hat{\mu}_{ij}$, $a_i = A(\hat{\mu}_i)$, and $b_i = B(\hat{\mu}_i)$. Because $A$ is linear, $\mathbb{E}[a_i \mid i] = A(\mu_i)$ is unbiased; because $B$ is a minimum of linear forms, $B$ is **concave**, so by Jensen's inequality $\mathbb{E}[b_i \mid i] \le B(\mu_i)$—making $b_i$ a conservative (harder-to-beat) comparator in expectation.

To test the null $H_0(d): \theta \le d$ for a fixed grid margin $d \in (l, h]$:

1. Define $D_i(d) = (1 - d) b_i - a_i$. Under $H_0(d)$, the finite-frame average $\frac{1}{N}\sum_{i=1}^N \mathbb{E}[D_i(d)] \le 0$.
2. Compute the deterministic worst-case loss $L_d = \max_{\mu \in [1, c]^{20}} (A(\mu) - (1-d)B(\mu))$ exactly over the 21 extreme corners of the length box $[1, c]^{20}$.
3. Form the fixed-stake betting martingale (e-value) with prespecified stake $f = 0.55$:
   $$
 E(d) = \prod_{i \in \mathcal{S}} \left(1 + \frac{0.55 D_i(d)}{L_d}\right).
 $$
4. **Exact finite-population validity without replacement.** Conditional on the sampled subset $\mathcal{S}$ of size $n$, panels across questions are independent, so the expectation of the product equals the product of expectations. Averaging over simple random sampling without replacement yields the normalized elementary symmetric mean of $\mathbb{E}[1 + 0.55 D_i(d)/L_d]$ across the frame, which by **Maclaurin's inequality** is bounded above by the arithmetic mean raised to the $n$-th power—hence $\mathbb{E}[E(d)] \le 1$ under $H_0(d)$! By Markov's inequality, $p(d) = \min(1, 1/E(d))$ is a valid finite-sample conservative $p$-value, inverted monotonically on a $0.0001$ grid in exact rational arithmetic.

The identical without-replacement e-value argument applies to the decoded-text diversity witness $w_i \in [0, U]$ ($U = 1 - (20)_{10}/20^{10}$) using stake $0.1$: $\prod_{i \in \mathcal{S}} (0.9 + 0.1 w_i / d)$.

## 3. Familywise Error Budget and Multiplicity Control

The total familywise error rate $\alpha = 0.05$ is partitioned across the three ordered stages:

- **Primary conjunction (6 panels $\times$ 2 endpoints):** $\alpha_1 = 23/500 = 0.046$. All 12 component nulls must be rejected at $\alpha_1$ simultaneously. By ordering components chronologically by first worker start and conditioning on the first true null component (whose identity is fixed before its within-frame data are drawn), the intersection-union conjunction controls false rejection at $\le \alpha_1$ without requiring cross-panel independence beyond conditional hardware assignment independence.
- **Secondary gate 1 (unrestricted optimal price ratio $< 1.05$):** $\alpha_2 = 1/500 = 0.002$ (tested only if primary gate passes).
- **Secondary gate 2 (per-question oracle $B^+$ saving $> 0.05$):** $\alpha_3 = 1/500 = 0.002$ (tested only if secondary gate 1 passes).
- Separate simultaneous Bonferroni one-sided confidence limits at $0.05 / 12$ are also specified for all 12 primary parameters.

## 4. Prospective Power Calibration (Development Pilots Only)

Planning sample sizes ($n = 480, 256, 192$ per phase) were calibrated solely on separate development training pilots (`D165` ARC $n=48$, `D166` CommonsenseQA $n=48$, `D169` GSM8K $n=32$) under a conservative entropically tilted planning alternative ($\theta_{\text{obs}} = 0.075$ on uncapped $B$, 150% of pilot paired SD, and $\bar{W} \ge 0.30$):

| Development Pilot (Training Only) | Pilot $n$ | Training Est. Reduction vs. $B$ | Planned $n$ / Phase | Moment-Robust Joint Lower Bound ($\alpha = 0.046$) |
|---|---:|---:|---:|---:|
| ARC-Challenge (`Qwen3-4B`) | 48 | 8.066% | 480 | $\ge 0.96558$ (all 6 primary panels jointly, fixed-frame) |
| CommonsenseQA (`SmolLM2-1.7B`) | 48 | 8.716% | 256 | Included in joint bound above |
| GSM8K (`Qwen2.5-1.5B`) | 32 | 9.785% | 192 | Included in joint bound above |

*Caveats documented in the protocol:* Under raw training resampling on the smaller Qwen2.5 ARC transfer model, projected power collapsed; secondary gate 2 (`B+` per-question oracle) achieved only 11.44% simulated success on `D165`; and training pilot estimates are exploratory design inputs—not confirmatory results.
