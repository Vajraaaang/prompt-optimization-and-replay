# Related Work, Prior Art Matrix, and Novelty Boundaries

This literature review positions the problem and mathematical results against primary literature across prompt optimization, LLM evaluation, stochastic response reuse, off-policy evaluation, channel simulation, probability coupling, and adapted optimal transport. Every reference has been checked against primary papers or repositories; no novelty is claimed for tools established in prior work.

---

## 1. Prompt Optimization and LLM Evaluation

- **Prompt sensitivity and per-model prompt optimization.** Sadjoli et al. (2025, ACL Industry Track; arXiv:2604.27637) show that evaluating LLMs with a single static prompt template yields weak rank correlation with post-optimization rankings (mean Kendall's $\tau = 0.234$ across eight tasks). Lu et al. (2022, ACL) demonstrate severe sensitivity to few-shot demonstration ordering, directly motivating treating ordered demonstration pairs (e.g., all 20 ordered pairs from 5 exemplars) as distinct prompt configurations. ReliableEval (Lior et al., Findings of EMNLP 2025) estimates performance distributions across prompt perturbations via method-of-moments resampling.
- **Automatic prompt optimization (APO).** Gradient-like textual feedback methods such as APO (Pryzant et al., EMNLP 2023) and TextGrad (Yuksekgonul et al., *Nature* 2025), evolutionary/LLM-optimizer methods such as OPRO (Yang et al., ICLR 2024), reinforcement-learning editors such as TEMPERA (Zhang et al., ICLR 2023), and joint instruction-and-exemplar compilers such as DSPy/MIPRO (Khattab et al., ICLR 2024; Opsahl-Ong et al., EMNLP 2024) perform iterative adaptive searches that multiply evaluation calls across candidate prompts.
- **Adaptive evaluation, stopping, and active ranking.** Adaptive-Consistency (Aggarwal et al., EMNLP 2023), Optimal Bayesian Stopping (Huang, Ma & Zhou, ICML 2026), and marginal-gain budgeted self-consistency (Wang et al., 2026) stop or route sampling dynamically based on observed answers. BatchRankBALD (Dossou & Cheung, TMLR 2026) selects informative evaluation batches for model ranking using Bayesian ability posteriors, while importance-weighted rare-failure estimation (Kim et al., COLM 2026) and exact linear-report feedback reduction (Zhang et al., 2026, CAFA) minimize samples for fixed scalar aggregates. *Distinction:* Estimating a fixed scalar aggregate or model ranking is strictly weaker than supporting arbitrary future interactive raw-text transcripts after model access ends; for unknown-subset scalar means, inverse-variance balanced sampling already achieves minimax squared error without replay transport.

---

## 2. Stochastic Response Reuse, Caching, and Off-Policy Replay

| Closest Work | Established Mechanism & Scope | Controlled Distinction / Equivalence |
|---|---|---|
| **LM Evaluation Harness** (Gao et al., 2024) | Explicitly bypasses scalar response caches for stochastic `generate_until` calls to avoid repeating identical completions. | Confirms scalar memoization is invalid for stochastic evaluation; motivates slot-indexed freshness. |
| **Cache Saver** (Potamitis et al., Findings of EMNLP 2025), **Mnimi** (Dai et al., 2025), **Copula** (Sun et al., 2026) | Maintain per-prompt lists of independent completions with per-namespace cursors/iterators; generate live on shortfall or raise an exception in offline replication mode. | When prompt selection is independent of remaining inventory and misses are forbidden offline, every label can be hit 10 times, forcing **200** prepaid entries. Exact replay deliberately couples label selection to private inventory while preserving the unconditional live law. |
| **FEval-TTC** (Rumiantsev et al., 2025), **Representation Consistency** (Jiang et al., NeurIPS 2025) | Precompute stored completion banks to compare test-time compute or multi-template aggregation (e.g., 35-response prefix envelope for known schedules). | Tied to known schedules or fixed bank replay; drawing one entry at a time without cursor advancement risks repeated physical slots (sampling with replacement). |
| **Logged Bandit Replay** (Li et al., WSDM 2011; Dudík et al., UAI 2012; Block et al., COLT 2022) | Thin an i.i.d. uniform exploration log via rejection sampling or doubly robust estimation. | Under $Q=20, p_{\max}=0.1$, uniform proposals accept at rate $1/2$. Any fixed finite i.i.d. log has positive probability of producing fewer than 10 acceptances (e.g., $\approx 0.11476$ with 25 logs); zero-abort completion requires insuring the tail. |
| **Shared Arm Stacks & Tree-Coupled Sharing** (Meng et al., 2026; Wen, 2026; Sun & Li, 2026) | Share ordered reward streams or couple actions along predictable policy trees for a **known** set of policies while the environment remains online. | With two known 10-turn clients online, a shared live stack costs at most 20 pathwise. Here clients are unknown during acquisition and the model is unavailable during replay. |
| **Exact Frontier Coupling (EFC)** (Anonymous, ICLR 2027 submission) | Minimizes expected distinct requests over a shared frontier (Eq. 13 latent-set LP with monotone set costs and free actions). | **Material priority collision on LP representability:** Encoding all $\binom{20}{10}^{10}$ menu strings as policies with a prefix-consistency penalty expresses our exact optimum $V^*$ inside EFC Eq. 13. However, that synthetic frontier has $\sim 4.63 \times 10^{62}$ keys and cannot be executed. Furthermore, imposing EFC's literal stepwise joint-history conditioning across rounds 1–2 forces a provable lower bound of **$\ge 32.45612118$** (at least 8.52% more expensive than our isolated optimum). |
| **Coupled Token Generation & Judge Pairing** (Corvelo Benz et al., AISTATS 2026; Luo & Cheng, 2026) | Share random noise across models at the token level or cross coupled pairs to estimate independent-win probabilities. | Clarifies that marginal trajectory preservation does not automatically preserve joint covariance or cross-client independence (quantified by our $\mathrm{TV} \ge 0.8264$ shared-bank bound). |

---

## 3. Channel Simulation, Probability Coupling, and Adapted Transport

- **One-shot universal channel simulation and random color lists.** Cubitt, Leung, Matthews & Winter (2010/2011, *IEEE Trans. Inf. Theory*) establish that simulating a uniform draw on an arbitrary $k$-subset of $q$ labels requires a random hitting list of exact size $q - k + 1$ ($11$ for $q=20, k=10$). Oufkir, Fawzi & Berta (2024) analyze the same hypergeometric hitting probability $1 - \binom{q-m}{k}/\binom{q}{k}$ used in our Layer-2 secant bound. Ding, Liu, Yin & Zhou (ICALP 2026) construct permutation-prefix color lists with adjacent integer sizes for coupling-from-the-past. Composing Cubitt et al. (first step) with Ding et al. (later steps) plus base-slot reassignment yields a clean, $O(q)$-per-step exact adaptive replay baseline costing **$8321/225 \approx 36.9822$** expected responses (`src/prompt_replay/baselines.py::ListArchive`)—a strong published-technique reduction that already eliminates $81.5\%$ of exhaustive provisioning!
- **Adapted and multicausal optimal transport.** Causal/bicausal transport (Eckstein & Pammer, *Ann. Appl. Probab.* 2024), multicausal transport (Acciaio, Kršek & Pammer, *SIAM J. Fin. Math.* 2025), causal response trees (Maniches, 2026), stochastic relations (Leskelä, *J. Theor. Probab.* 2010), and common-image Markov couplings (Crane, Holroyd & Russell, 2026) establish the general framework of prefix-consistent LPs, conditional fibre equations, and monotone state relations. No originality is claimed for LP formulation, hypergeometric projections, or bipartite flow itself.

---

## 4. Narrowest Defensible Original Contribution (Novelty Audit)

Based on our adversarial prior-art audit, we explicitly **reject** priority claims for:
- exact offline replay or slot-indexed response caches in general;
- systematic rounding of capped simplices to uniform subsets;
- the one-step hitting bound (11) or hypergeometric miss curves;
- abstract finite LP representability of causal response trees;
- generic network-flow transport or exchangeability reductions.

The **narrowest defensible original mathematical and constructive contribution** is:

1. **Exact characterization of the $(Q=20, K=10, p_{\max}=0.1)$ prepaid adaptive inventory optimum** at $V^* = \frac{742{,}270{,}019}{25{,}000{,}000} = 29.69080076$, together with the proof that naive Binomial$(9, 0.1)$ first-step reservation fails algebraically (inclusion-exclusion deficit $-19{,}360/9^9$ and quantitative first-reservation bound $b = 693/296{,}875{,}000$).
2. **A compact, exact, integer-certified causal reader** that resolves the $h = 9$ obstruction via a joint second-step transition and compresses $\binom{20}{10}^{10}$ adaptive histories into **157 finite sorted transition tables** (`14,253` rows, `29,925` edges at Cap-35), independently auditable in exact rational arithmetic in $< 2$ seconds on CPU.
3. **Complete hard-budget frontier and dispersion characterization:** proof that hard cap $B \le 30$ is infeasible ($\mathrm{TV} \ge 154{,}314{,}013 / 2{,}011{,}225{,}000{,}000$), exact sharp minima for $B \in \{31, \dots, 35\}$ showing $B = 31$ is minimum feasible ($29.731622762$) and $B = 35$ is the smallest cap preserving $V^*$ with minimum convex-order dispersion ($\operatorname{Var}(T) = 0.51846053$).
4. **Structural boundary theorems:** exact quantification of cross-client dependence on a shared optimal bank ($\mathrm{TV} \ge 0.82643637$, $\ge 4.1361$ bits), separation of two-map shared-history couplings ($\ge 32.45612118$), and strict separation between advance schedule notice and causal online access at 20 turns ($53.58673085$ vs. $53.58673708$).

### Honest Disclosure of Close Competitors and Ties

Two internal post-lock developments directly bound the practical interpretation of this contribution:
- **Wildcard (`30.29955397`):** An independently derived 45-table deferred-rank construction reduces Ten's equal-price advantage to **$2.009\%$**, refuting any blanket $5\%$ superiority claim against all distinct causal mechanisms.
- **Independent Reconstruction (`29.69080076`, Cap-36):** A problem-only derivation using conjugate extra-layer profiles and pooled omitted-count thinning reached the **exact same optimal mean (`0%` gap)** with different hidden posterior coefficients (total variation $0.2791$ at $h=9$ hidden states). This strengthens confidence in mathematical correctness while showing that the optimal occupancy-and-joint-second-step mechanism can be rediscovered from the problem statement alone.
