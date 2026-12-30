# Problem Formulation and Computational Economics

## 1. Formal Model of Stochastic Prompt Optimization

Let $\mathcal{X}$ denote a space of task inputs drawn from an underlying data distribution $\mathcal{D}$, and let $\mathcal{P}$ denote a finite or structured set of candidate prompt configurations (instructions, formatting templates, or ordered few-shot demonstration sets). Fix a language model $M$ together with its tokenizer, precision, and decoding rule (temperature, top-$p$, top-$k$, maximum token budget).

Given an input $x \in \mathcal{X}$ and prompt configuration $p \in \mathcal{P}$, the language model produces a stochastic completion

$$
Y \sim P_M(\cdot \mid x, p),
$$

where $P_M(\cdot \mid x, p)$ is a probability distribution over finite token sequences. An evaluation function $r(x, Y) \in \mathbb{R}$ (such as exact-match accuracy, extracted numeric correctness, JSON F1, or a scalar judge score) assigns a reward to each completion. The **true expected utility** of prompt configuration $p$ is

$$
J(p) = \mathbb{E}_{x \sim \mathcal{D}, Y \sim P_M(\cdot \mid x, p)} \bigl[r(x, Y)\bigr].
$$

The prompt optimization objective seeks a configuration maximizing expected utility:

$$
p^* \in \arg\max_{p \in \mathcal{P}} J(p).
$$

### Budget-Constrained Adaptive Evaluation

Because $P_M(\cdot \mid x, p)$ is a stochastic black box accessible only through forward inference calls, an evaluation policy $\pi$ must estimate $J(p)$ sequentially over rounds $t = 1, \dots, T$. At round $t$, conditioned on the interaction history $H_{t-1} = \bigl((x_1, p_1, Y_1), \dots, (x_{t-1}, p_{t-1}, Y_{t-1})\bigr)$, the policy selects an input-prompt pair $(x_t, p_t)$ (possibly randomly via a conditional distribution $q_t(\cdot \mid H_{t-1})$) and observes a fresh draw $Y_t \sim P_M(\cdot \mid x_t, p_t)$.

Each call incurs a nonnegative resource cost $c(x_t, p_t, Y_t)$ (measured in complete calls, generated output tokens, input-plus-output tokens, or accelerator wall time), subject to a finite evaluation budget $B$:

$$
\sum_{t=1}^{T} c(x_t, p_t, Y_t) \le B.
$$

### Key Statistical Distinctions

Evaluating prompt configurations under finite budgets requires separating seven distinct quantities:

| Quantity | Notation / Definition | Statistical Role |
|---|---|---|
| True expected utility | $J(p) = \mathbb{E}_{x, Y}[r(x, Y)]$ | Unobserved population target |
| Observed stochastic reward | $r_t = r(x_t, Y_t)$ | Single noisy realization mixing input difficulty and decoding randomness |
| Empirical utility | $\hat{J}_n(p) = \frac{1}{n_p}\sum_{t: p_t=p} r_t$ | Finite-sample estimator on visited trials |
| Selection uncertainty | $\mathrm{Var}(\hat{J}_n(p))$ | Driven by both between-question variance and within-prompt decoding variance |
| Evaluation cost | $c(x_t, p_t, Y_t)$ | Per-call metered compute, tokens, or API units |
| Search budget | $B$ | Cumulative resource ceiling over the adaptive search horizon |
| Held-out performance | $J_{\text{test}}(\hat{p})$ | True generalization of the selected prompt $\hat{p}$ on unseen inputs |

### Statistical Failure Modes

1. **Estimation noise and variance decomposition.** For a fixed question $x$ and prompt $p$, let $\mu_{x,p} = \mathbb{E}[r(x, Y) \mid x, p]$ and $\sigma^2_{x,p} = \mathrm{Var}(r(x, Y) \mid x, p)$. By the law of total variance, the variance of a single evaluation decomposes into between-item variance $\mathrm{Var}_x(\mu_{x,p})$ plus expected within-prompt decoding variance $\mathbb{E}_x[\sigma^2_{x,p}]$. Single-draw evaluation leaves within-prompt variance unquantified; repeated sampling at temperature $T > 0$ reduces within-prompt error at rate $O(1/\sqrt{m})$ while linearly multiplying decode cost.
2. **Adaptive selection bias and the winner's curse.** When a search policy selects $\hat{p} = \arg\max_{p \in \mathcal{P}} \hat{J}(p)$ from noisy estimates, $\mathbb{E}[\max_p \hat{J}(p)] \ge \max_p J(p)$ by Jensen's inequality. Prompts with higher estimation variance or fewer samples are disproportionately likely to appear optimal by chance, causing optimistic bias on the search set and degradation on held-out inputs.
3. **Evaluation leakage.** Reusing the same validation or test items to propose prompts, tune selection thresholds, and report final scores invalidates nominal confidence intervals. Separating development pilots, locked confirmation frames, and disjoint replication frames (as in [experiments/README.md](../experiments/README.md)) is necessary to prevent adaptive leakage.

---

## 2. Bayesian Optimization vs. Bayesian Conditioning in Exact Replay

It is important to distinguish three distinct statistical mechanisms that are frequently conflated:

1. **Bayesian Optimization (BO) for Prompt Search (Related Work / Alternative Formulation).**  
   In a Bayesian optimization formulation of prompt search (for example, surrogate-guided search over prompt embeddings or discrete combinatorial spaces), one places a prior over the latent objective $J(\cdot)$, updates a posterior surrogate (such as a Gaussian process or Bayesian neural/logistic model, cf. BatchRankBALD in Dossou & Cheung, 2026) from observed rewards, and chooses the next prompt by maximizing an acquisition function (Expected Improvement, Upper Confidence Bound, or Expected Information Gain).  
   **Scope clarification:** *Bayesian optimization was not implemented as a prompt-search algorithm in this repository.* We treat BO as related work and as a motivating example of an **adaptive client policy** $q_t(\cdot \mid H_{t-1})$ that could query a prepaid evaluation service.
2. **Ordinary Adaptive Search.**  
   Any history-dependent sequential policy—including multi-armed bandit rules, empirical-score elimination, consensus early stopping (Aggarwal et al., 2023), or prompt-order exploration—that maps past labels and raw responses $H_{t-1}$ to the next prompt distribution $q_t(\cdot \mid H_{t-1})$.
3. **Bayesian Posterior Conditioning Inside Exact Replay (Implemented Here).**  
   Our replay algorithm (`src/prompt_replay/allocation.py` and `replay.py`) does *not* place a prior over prompt rewards $J(p)$. Instead, it maintains an **exact conditional (posterior) distribution over the reader's hidden prepaid inventory state** $z$ given the visible label history observed so far, and transports that hidden state monotonically using exact integer network flows so that the conditional emission law matches $q_t(\cdot \mid H_{t-1})$ for *every* possible adaptive client simultaneously.

---

## 3. Transformer Inference and Computational Economics

Evaluating many candidate prompts and repeated stochastic completions is expensive because of the physical structure of autoregressive transformer inference.

### Anatomy of a Single Language Model Completion

Consider a decoder-only transformer with $L_{\text{layers}}$ layers, hidden dimension $d_{\text{model}}$, $n_q$ query heads, $n_{kv}$ key/value heads (grouped-query attention, GQA), head dimension $d_h = d_{\text{model}}/n_q$, and $P$ total parameters stored at $b_w$ bytes per weight (e.g., $b_w = 2$ bytes for BF16).

1. **Tokenization and Prompt Length ($L_{\text{in}}$).** Each prompt configuration $p$ combines system instructions, few-shot demonstrations, and the query $x$ into $L_{\text{in}}$ input tokens. Adding demonstrations or verbose formatting constraints increases $L_{\text{in}}$ directly.
2. **Prefill Phase (Compute-Bound).** All $L_{\text{in}}$ prompt tokens are processed in parallel. Linear projections require approximately $2 P L_{\text{in}}$ floating-point operations (FLOPs), while causal self-attention across all layers contributes $O(L_{\text{layers}} L_{\text{in}}^2 d_{\text{model}})$ FLOPs. Because $L_{\text{in}}$ tokens amortize loading the model weights once, prefill achieves high arithmetic intensity and is typically **compute-bound** on modern GPUs.
3. **Autoregressive Decode Phase (Memory-Bandwidth-Bound).** Generating $L_{\text{out}}$ completion tokens proceeds strictly serially, one token at a time. At step $t \in \lbrace 1, \dots, L_{\text{out}} \rbrace$, the model reads all $P$ weights ($P b_w$ bytes) plus the accumulated key-value (KV) cache of all previous $L_{\text{in}} + t - 1$ tokens from high-bandwidth memory (HBM). Per-sequence KV-cache memory at length $L = L_{\text{in}} + L_{\text{out}}$ is:

$$
M_{\text{KV}}(L) = 2 \cdot L_{\text{layers}} \cdot n_{kv} \cdot d_h \cdot L \cdot b_{kv} \quad \text{bytes},
$$

where the factor of $2$ accounts for keys and values and $b_{kv}$ is the cache precision (typically 2 bytes in BF16). At batch size $B_{\text{batch}}$, total HBM traffic per decode step scales as $P b_w + B_{\text{batch}} M_{\text{KV}}(L_{\text{in}} + t)$. When $B_{\text{batch}}$ is small, arithmetic intensity is low and decode latency is dominated by **HBM memory bandwidth** rather than peak FLOPs.
4. **Batching, Throughput, and Padding Overhead.** Increasing $B_{\text{batch}}$ amortizes weight reads across simultaneous sequences, improving tokens-per-second throughput until KV-cache capacity or compute ceilings saturate. However, when sequences in a batch terminate at different lengths (due to stochastic EOS sampling before the cap $c$), static batching pays **padding waste** across shorter trajectories unless continuous batching is used.
5. **Repeated Stochastic Sampling.** Drawing $m$ independent completions for each of $Q$ prompt configurations across $N$ evaluation items requires $N \cdot Q \cdot m$ completions. While prefix KV caching (e.g., radix/trie prefix sharing) can amortize the *prefill* cost of shared prompt prefixes across repeated draws at the same label, each stochastic completion still requires its own autoregressive *decode* trajectory once sampled tokens diverge.

### Simplified Cost Model and Metering Distinctions

Under a linear token-metering model (characteristic of hosted APIs and per-token accounting), the expected cost of acquiring $C_i$ independent completions for prompt configuration $i \in \lbrace 1, \dots, Q \rbrace$ on question $x$ is:

$$
\mathbb{E}\bigl[\text{Cost}(C)\bigr] = \sum_{i=1}^{Q} \mathbb{E}[C_i] \cdot \Bigl(\alpha_{\text{in}} L_{\text{in}, i} + \alpha_{\text{out}} \mu_{x, i}\Bigr) \quad \text{(uncached prefill)},
$$

or, with shared prompt prefill across repeated draws of the same label $i$:

$$
\mathbb{E}\bigl[\text{Cost}_{\text{cached}}(C)\bigr] = \sum_{i=1}^{Q} \Bigl(\mathbb{P}(C_i \ge 1) \alpha_{\text{in}} L_{\text{in}, i} + \mathbb{E}[C_i] \alpha_{\text{out}} \mu_{x, i}\Bigr),
$$

where $\mu_{x, i} = \mathbb{E}[L_{\text{out}} \mid x, p_i]$ is the expected generated completion length (including the sampled stopping token or truncation at the output cap) and $\alpha_{\text{in}}, \alpha_{\text{out}}$ are unit prices for input and output tokens.

### Critical Caveat: Why Fewer Prepaid Responses Do Not Automatically Equal Equivalent Wall-Clock or Monetary Savings

Reducing expected prepaid complete responses from $200$ to $29.6908$ (or from $31.75$ to $29.6908$) is a **mathematical theorem about complete-response counts**, not an automatic systems speedup. Six real-world effects can break proportionality between response counts and operational cost:

1. **Unequal response lengths (heterogeneous prices).** Under symmetric random label assignment, expected generated tokens scale as $\frac{29.6908}{20}\sum_{i=1}^{20}\mu_{x,i}$. If an alternative method knows in advance which prompts produce shorter completions, it can allocate higher capacity to cheaper prompts and lower capacity to verbose prompts; our [heterogeneous analysis](negative_results.md#6-heterogeneous-generated-token-guarantees) quantifies when this erodes savings.
2. **Prefill dominance on long-context, short-answer tasks.** Because the exact optimal inventory sets $C_i \ge 1$ on all 20 labels almost surely, every prompt label still requires at least one prefill pass. When $L_{\text{in}} \gg L_{\text{out}}$ (such as multiple-choice classification with single-letter answers and shared prefix caching), prefill cost dominates and reducing extra decode slots yields a smaller percentage reduction in total compute.
3. **Batch utilization and padding.** Purchasing a fixed large batch (e.g., 200 draws) on a GPU with high HBM bandwidth can exhibit higher hardware utilization per token than smaller irregular batches, so wall-clock time need not scale linearly with completion count.
4. **Offline compilation and storage overhead.** Compiling the 157 transition tables takes ~1.9 seconds once per process on CPU and occupies 14 KB on disk for the Cap-35 certificate; query-time replay takes $O(Q \log Q)$ integer work per step. While negligible relative to LLM inference, storage of archived text banks and integrity verification are separate operational costs.
5. **Single known policy with live access.** If only *one* known 10-turn policy will ever be executed while the model remains live, querying the model directly costs at most 10 calls—strictly cheaper than prepaying 29.69 completions for universal offline replay.
6. **Score-only objectives.** If a user only needs to estimate a scalar mean over an unknown subset of prompts rather than reconstruct interactive raw-text trajectories, inverse-variance balanced sampling ([research/mathematical_foundations.md](mathematical_foundations.md#5-scope-boundaries-and-non-guarantees)) achieves minimax squared error without paying for replayable trajectories.

Accordingly, throughout this repository we strictly separate **asymptotic complexity**, **exact prepaid response counts**, **token-weighted linear expectations**, **measured CPU compilation/verification times**, and **uncompleted GPU confirmatory experiments**.
