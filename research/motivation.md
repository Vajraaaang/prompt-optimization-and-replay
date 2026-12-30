# Research Motivation and Intellectual Lineage

## 1. The Original Inspiration: Sadjoli et al. (2025)

This research program was motivated by the empirical finding reported in:

> **Optimization before Evaluation: Evaluation with Unoptimized Prompts Can be Misleading**  
> Nicholas Sadjoli, Tim Siefken, Atin Ghosh, Yifan Mai, and Daniel Dahlmeier  
> *Proceedings of the 63rd Annual Meeting of the Association for Computational Linguistics (Volume 6: Industry Track)*, July 2025, pp. 619–638.  
> DOI: [10.18653/v1/2025.acl-industry.44](https://doi.org/10.18653/v1/2025.acl-industry.44) · arXiv: [2604.27637](https://arxiv.org/abs/2604.27637)

Standard language model evaluation frameworks—such as BIG-bench, LM Evaluation Harness, and HELM—evaluate competing checkpoints using a single static prompt template $P_{\text{static}}$ applied uniformly across all models. That convention reflects a **model-centric** assumption: the model is evaluated as a standardized interface expected to perform well under one fixed prompt.

Sadjoli et al. (2025) contrast this with **application-centric** practice, in which engineers treat the prompt $P = I + E + x$ (system/task instruction $I$, few-shot exemplars $E$, and user input $x$) as an optimizable variable tailored to each model $M$:

$$
P_M^* = F_{\text{opt}}(P_{\text{static}}, M, x_{\text{train}}, x_{\text{valid}}), \qquad
S_M^* = \frac{1}{n}\sum_{i=1}^{n} J\!\left(y_i^{\text{test}},\, M(P_M^*(x_i^{\text{test}}))\right).
$$

Evaluating five 2024 production language models (three closed-source multimodal models A–C and two open-weight instruction-tuned models D at 8B and E at 123B) across three public benchmarks (GSM8K, OpenbookQA, five MMLU subjects) and five internal enterprise datasets (Digital Assistant Routing, Copilot Help Docs, Copilot Consultancy, Text-to-SQL, and Enterprise Document Data Extraction), using TextGrad for instruction-only optimization and DSPy MIPRO (light) for instruction-with-exemplar optimization with GPT-4o as the optimizer critic, the authors document several structural phenomena:

| Dataset | Domain | Instruction-Only PO Kendall's $\tau$ | Instruction + Exemplar PO Kendall's $\tau$ |
|---|---|---:|---:|
| Copilot Consultancy | Internal | $-0.40000$ | — |
| OpenbookQA | Open-Source | $-0.10541$ | $+0.40000$ |
| Text-to-SQL | Internal | $0.00000$ | — |
| GSM8K | Open-Source | $+0.10541$ | $-0.10541$ |
| MMLU (5 subjects) | Open-Source | $+0.40000$ | $+0.80000$ |
| EDDE | Internal | $+0.40000$ | — |
| Copilot Help Docs | Internal | $+0.52704$ | — |
| Digital Assistant Routing | Internal | $+0.94868$ | — |
| **Mean across evaluated tasks** | — | **$+0.23446$** | **$+0.36486$** |

*Table 1: Verified Kendall's $\tau$ rank correlation between static-prompt and post-optimization model rankings reported in Sadjoli et al. (2025, Tables 1 and 2).*

### Core Observations from Sadjoli et al. (2025)

1. **Static prompt templates distort model rankings.** Across all eight tasks under instruction-only optimization, the mean rank correlation between baseline and post-optimization leaderboards is $\tau = 0.23446$; rankings invert on Copilot Consultancy ($\tau = -0.40$) and OpenbookQA ($\tau = -0.10541$) and show zero correlation on Text-to-SQL ($\tau = 0.00$). On GSM8K, Model B leads under the static prompt while Model D (an 8B open-weight model) becomes the top-ranked model after both instruction-only optimization (93.00%) and instruction-with-exemplar optimization (94.67%).
2. **Prompt quality is model-specific.** Sensitivity varies sharply across models and tasks. On EDDE, Model B improves from 24.60% to 73.10% once formatting instructions prevent unintended `null` outputs; on GSM8K, Model D fixes an answer-formatting error where an extra trailing integer caused the regex extractor to score a mathematically correct solution as wrong.
3. **Prompt optimization can also degrade performance.** Sadjoli et al. (Appendix D) document regressions when optimization over-constrains a model already near ceiling (Model A on OpenbookQA dropping from 97.40% to 85.40%) or when an optimizer critic rewrites exemplar formatting into a style that confuses a target model (Model E on MMLU answering the few-shot examples instead of the test item).

---

## 2. Unanswered Questions in the Original Paper

Sadjoli et al. (2025) explicitly note several limitations that expose a deeper algorithmic and systems problem:

1. **Stochastic uncertainty and repeated evaluation.** Their experiments did not repeat optimization runs to measure variance across stochastic completions or search trajectories. When generation is sampled at non-zero temperature, a single evaluation per candidate prompt mixes true prompt quality with decoding noise.
2. **Evaluation budgets and search cost.** Replacing one static evaluation per model with per-model iterative optimization multiplies inference demand: TextGrad evaluates batches across multiple epochs and validation steps (100 validation samples per step), while MIPRO searches across instructions and few-shot demonstrations over up to 200 training and 300 validation items. Under finite GPU hours or API budgets, the optimization budget directly constrains which prompts can be explored and how accurately they can be ranked.
3. **Model-specific comparison confounding.** Comparing models after separate prompt searches conflates model capability with optimizer budget, critic compatibility, and validation overfitting (for example, Text-to-SQL in Sadjoli et al. used 56 samples with overlap between optimization and test splits due to data scarcity).
4. **Reproducibility and temporary model access.** Closed-source models are anonymized, updated, or deprecated, and rented GPU sessions terminate. Once an acquisition window closes, re-running a new adaptive prompt-selection policy, changing stopping rules, or auditing sensitivity to demonstration ordering (Lu et al., 2022) normally requires live access to the original model checkpoint.

---

## 3. Conceptual Progression

These open questions motivate the conceptual progression investigated in this repository:

```text
Static prompt evaluation
        ↓
Prompt optimization
        ↓
Finite evaluation budgets
        ↓
Adaptive experimental decisions
        ↓
Restricted model access
        ↓
Precomputed stochastic responses
        ↓
Exact adaptive replay
```

![Research progression](../figures/rendered/fig01_research_progression.svg)

This diagram represents a **conceptual progression of constraints**, not a chronological claim about how the original authors conducted their work. Sadjoli et al. (2025) established the empirical case for moving from static prompt evaluation to per-model prompt optimization. The mathematical formulation of finite-window prepaid response inventories, the exact lower bounds, the 157-table causal transport construction, the hard-budget frontier, and the prospective protocol in this repository are independent work developed separately from that starting motivation.

### Preserving Scientific Scope

This repository unites two closely related layers under a single research umbrella without conflating them:

- **Problem layer (Prompt Optimization & Evaluation Economics):** Why evaluating prompt configurations—such as ordered few-shot demonstration pairs—under stochastic decoding creates a resource-allocation and statistical-estimation problem governed by transformer inference economics.
- **Constructive mathematical layer (Exact Adaptive Replay):** A self-contained probability and systems problem answering how many prepaid completions must be purchased during a finite model-access window to serve *any* future isolated adaptive policy over 20 fixed prompt configurations for up to 10 turns (with per-step probability cap $0.1$) while preserving the **exact joint transcript distribution** of live model interaction.

The mathematical solution does not itself constitute a general-purpose prompt optimizer, nor does it assume that every prompt optimization workflow obeys the $(Q=20, K=10, p_{\max}=0.1)$ contract. Its role is to characterize the exact information-theoretic and computational boundary of reusable prepaid stochastic evaluation.
