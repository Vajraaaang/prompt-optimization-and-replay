# Frozen Experimental Protocol Summary (`isolated-replay-1`)

This document summarizes the prospective experimental protocol frozen before downloading protected test splits (`design_lock.json`) and before any GPU inference (`inputs_lock.json`). All registration locks were local Git commits; no third-party public preregistration service was used.

## 1. Research Hypotheses and Primary Conjunction

For each question $i$ in a finite eligible test frame of size $N$, construct $Q = 20$ fixed prompt labels corresponding to all $5 \times 4 = 20$ ordered pairs of few-shot demonstrations drawn from five fixed training examples for that benchmark. Each label specifies the exact prompt text, chat template, model revision, BF16 static computation, SDPA attention, TF32 disabled, temperature $0.8$, top-$k = 20$, top-$p = 0.85$, and pinned sparse integer categorical sampler controlled by a 128-bit PCG64DXSM seed.

The primary confirmatory claim requires a **joint conjunction across all six primary panels** (C1, C2, C3, R1, R2, R3):

1. **Expected Sampled Output-Token Reduction ($\phi > 0.05$):** A one-sided $95.4\%$ marginal lower confidence bound strictly above $5\%$ (tested at the strict grid point $0.0501$) on the fixed-family expected sampled output-token saving against the best whole-frame total among the registered comparator envelope $B$ (pointwise minimum of oracle-ordered `Rank`, independent-stock lower bounds with/without zeros, and optimal iid proposal `Switch`) and the symmetric pre-lock challengers (`Return` at $31.75$ and `Hand-Set` at $31.796$). Note that `Return` caps the maximum possible symmetric fixed-family saving at $1 - 29.69080076 / 31.75 = 6.4857\%$.
2. **Visible Within-Label Textual Diversity Witness ($\bar{W} > 0.10$):** A one-sided $95.4\%$ marginal lower confidence bound strictly above $10\%$ (strict grid point $0.1001$) on the probability $W_i$ that ten independent uniform requests over the 20 prompts produce at least one label with two distinct decoded text strings (where a scalar one-entry cache has $W_i = 0$ identically).
3. **Zero Integrity Violations:** All manifest hashes, common-path seed equivalence checks, permutation checks, isolated padded replay checks, and uncached total-variation diagnostics ($\le 0.18$ at anchor prefixes) must pass without unexplained discrepancy.

Two **ordered secondary questions** are tested sequentially (each at $\alpha = 0.002$) *only* if the entire primary conjunction passes:
1. Ratio of mean Ten output-token cost to a certified lower bound on the **unrestricted optimal** heterogeneous-price archive cost strictly below $1.05$.
2. Expected output-token saving strictly above $5\%$ against the per-question oracle $B^+(\mu_i) = \min(B(\mu_i), K_{\text{Return}} \bar{\mu}_i)$ allowed to route each individual question between $B$ and `Return`.

## 2. Models, Datasets, and Token Ceilings

| Panel (C / R) | Model Checkpoint | Public Split | $n$ / Phase | Prefix / Tail / Output Caps | Role |
|---|---|---|---:|---|---|
| 1 | `Qwen/Qwen3-4B` (thinking disabled) | AI2 ARC-Challenge test | 480 | 160 / 112 / 64 tokens | Primary |
| 2 | `HuggingFaceTB/SmolLM2-1.7B-Instruct` | CommonsenseQA test | 256 | 176 / 64 / 64 tokens | Primary (no gold labels) |
| 3 | `Qwen/Qwen2.5-1.5B-Instruct` | GSM8K main test | 192 | 192 / 160 / 128 tokens | Primary |
| 4 | `Qwen/Qwen2.5-1.5B-Instruct` | ARC-Challenge (first 128 of Panel 1) | 128 | 192 / 112 / 64 tokens | Paired transfer sensitivity |

## 3. Experimental Units, Randomization, and Contamination Controls

- **Experimental unit:** The **question** is the independent sampling unit—never individual model calls, tokens, labels, or replay controllers.
- **Label-blind filtering and decontamination:** Before touching answers or outcomes, candidate test items are filtered solely on IDs, stems, formatting, and token-length ceilings: removing malformed rows, exact matches against training or exposed splits (ARC-Easy test, CommonsenseQA validation, quarantined example IDs), and within-pool near-duplicates ($\ge 0.8$ Jaccard similarity on normalized word trigrams).
- **Disjoint confirmation and replication frames:** Eligible IDs are permuted using OS entropy via unbiased Fisher–Yates sampling and partitioned into two strictly disjoint halves. Confirmation (C) samples without replacement from the first half; Replication (R) samples independently without replacement from the second half with fresh OS entropy and fresh runtime executions.
- **Matched common-seed evaluation:** For each selected question, 200 independent 128-bit seeds govern `Full` (20 labels $\times$ 10 slots). Physical arms (`Ten`, fitted `Rank`, `Promote`, `Full`) execute in randomized per-block arm order using matched `(question, label, slot)` seeds, while `Switch` and `Return` are reconstructed offline from the prefix of `Full`'s independent tapes.
- **Development vs. Confirmation separation:** All pilot exploration, power modeling, and protocol tuning used separate training splits (D165–D204). Protected test splits were masked throughout collection.

## 4. Operational Masking and Stopping Rules

- Only operational metadata (device assignment, elapsed time, checkpoint block counts, SHA-256 digests, and masked integrity checks) is visible during collection; no scientific outcomes or method comparisons may be displayed before terminal sealing.
- No early stopping based on interim price differences or effect forecasts is permitted.
- If collection is terminated before all six primary panels are sealed, the joint confirmatory claim is withheld and any partial collection is reported strictly as operational status.
