# Mathematical Foundations: Formal Replay Contract and Optimization Problem

## 1. The Finite-Access Exact Replay Setting

Consider a single evaluation item $x$ and a fixed catalog of $Q = 20$ prompt configurations (labels) indexed by $[Q] = \lbrace 0, 1, \dots, 19 \rbrace$. Each label $i \in [Q]$ specifies a complete deterministic inference configuration (checkpoint revision, prompt template, ordered demonstrations, decoding hyperparameters, and numerical engine) inducing a fixed black-box completion law $P_i = P_M(\cdot \mid x, p_i)$ over arbitrary strings $\Sigma^*$.

Interaction splits into two strictly separated phases separated by an irreversible **model-access boundary**:

1. **Acquisition Window (Online, Policy-Blind).** Before any downstream evaluation policy is known, an organizer samples a randomized integer inventory vector $C = (C_0, \dots, C_{Q-1}) \in \lbrace 0, 1, \dots, K \rbrace^Q$ from a public acquisition distribution $\mu$ using private randomness $\omega_{\text{acq}}$. For each label $i$, the organizer purchases $C_i$ independent draws $Y_{i,0}, Y_{i,1}, \dots, Y_{i,C_i-1} \overset{\text{i.i.d.}}{\sim} P_i$ from the live model without inspecting response contents to alter purchases. The window then closes permanently: no further model calls, logits, token-level couplings, cross-label substitutions, or response synthesis are permitted.
2. **Offline Evaluation Window (Causal, Adaptive).** A downstream adaptive client $A$ interacts with a private causal reader $R$ for up to $K = 10$ turns. At turn $t \in \lbrace 1, \dots, K \rbrace$, given the visible transcript history
   $$
 H_{t-1} = \bigl((I_1, Y_1), \dots, (I_{t-1}, Y_{t-1})\bigr),
 $$
   the client may either **stop** or submit an admissible probability vector $q_t(\cdot \mid H_{t-1}) \in \mathcal{Q}$ over the $Q$ labels.

![Live vs Replay Architecture](../figures/rendered/fig03_live_vs_replay.svg)

---

## 2. Admissible Request Class and Formal Contract

### Definition 2.1 (Admissible Capped Simplex $\mathcal{Q}$)

For $Q = 20$ labels and per-label concentration ceiling $1/K = 0.1$, the admissible request class is the capped probability simplex:

$$
\mathcal{Q} = \left\lbrace q \in \mathbb{R}^{20} \middle| q_i \ge 0, \sum_{i=0}^{19} q_i = 1, \max_{0 \le i < 20} q_i \le \frac{1}{10} \right \rbrace.
$$

In the exact integer implementation (`src/prompt_replay/projection.py`), requests are supplied as nonnegative integer weights $w \in \mathbb{Z}_{\ge 0}^{20}$ with $W = \sum_i w_i > 0$ and $10 \max_i w_i \le W$, representing exact rational probabilities $q_i = w_i / W$.

*Interpretation:* The cap $q_i \le 0.1$ permits placing uniform mass on any preferred half of the 20 prompt configurations (e.g., filtering to 10 candidate demonstration orderings out of 20) or any convex mixture of such subsets, while ruling out deterministic point masses ($q_i = 1$) that would force exhaustive provisioning of 10 copies on every single label.

### Definition 2.2 (Live Interaction Process $T_{\text{live}}(A)$)

Given an adaptive client $A$ (possibly randomized with private client coins $\omega_A$ independent of the model), the **live transcript** $T_{\text{live}}(A)$ is generated recursively for $t = 1, \dots, 10$:
1. $A(H_{t-1}, \omega_A)$ either halts (emitting $T_{\text{live}} = H_{t-1}$) or outputs $q_t \in \mathcal{Q}$.
2. Draw label $I_t \sim q_t$ independently of past completions given $(H_{t-1}, q_t)$.
3. Query the live model for a fresh independent draw $Y_t \sim P_{I_t}$.
4. Append $(I_t, Y_t)$ to form $H_t$.

### Definition 2.3 (Causal Replay Process $T_{\text{replay}}(A)$)

A **prepaid archive and causal reader** $(\mu, R)$ operates with private archive capacities $C \sim \mu$, independent response tapes $\lbrace Y_{i,h} \rbrace_{0 \le h < C_i}$, and fresh private reader randomness $\omega_R$ (all mutually independent of $\omega_A$ and hidden from $A$). At each turn $t$:
1. $A$ submits $q_t \in \mathcal{Q}$ (or stops) based solely on $(H_{t-1}, \omega_A)$.
2. Using only $q_t$, the remaining private state, and $\omega_R$ (never peeking at future requests or unread response strings), $R$ selects a label $I_t \in [Q]$ with $u_t(I_t) < C_{I_t}$, where $u_t(i)$ counts prior emissions of label $i$ in this trajectory.
3. $R$ returns the pair $(I_t, Y_{I_t, u_t(I_t)})$—strictly consuming a previously unused purchased slot of label $I_t$—and increments $u_t(I_t)$.

### Definition 2.4 (Exact Distributional Transcript Preservation)

The pair $(\mu, R)$ satisfies **exact adaptive replay** if, for every black-box completion family $\lbrace P_i \rbrace_{i=0}^{19}$ and every admissible adaptive client $A$,

$$
\mathrm{Law}\bigl(T_{\text{replay}}(A)\bigr) = \mathrm{Law}\bigl(T_{\text{live}}(A)\bigr),
$$

where the probability law on the left is averaged jointly over:
- the hidden archive capacities $C \sim \mu$,
- the independent prepaid response tapes $\lbrace Y_{i,h} \rbrace$,
- the fresh private reader coins $\omega_R$, and
- the client's internal randomness $\omega_A$.

### Why Exact Replay Differs from Caching, Memoization, and Resampling

| Mechanism | Behavior on Repeated Prompt $i$ | Preserves $\mathrm{Law}(T_{\text{live}}(A))$ Offline? |
|---|---|---|
| Scalar response cache / deterministic memoization | Returns the identical string $Y_{i,0}$ every time | **No.** Collapses within-label variance to zero ($W_i = 0$ visible disagreement). |
| Dataset replay with replacement | Resamples uniformly from stored replies of label $i$ | **No.** Duplicates physical slots with positive probability; induces positive TV error. |
| Exhaustive cursor tape (`Full`) | Advances independent cursor per label, 10 slots each | **Yes**, but requires $20 \times 10 = 200$ prepaid responses per item. |
| Rejection / logged replay (Li et al., 2011) | Thins an i.i.d. uniform proposal log (acceptance $1/2$) | **No zero-abort guarantee.** Any finite fixed i.i.d. log aborts with positive probability. |
| Approximate / best-of-$N$ archive selection | Selects or simulates replies from a small pool | **No.** Alters conditional response distribution and induces selection bias. |
| **Exact Adaptive Replay (`Ten`)** | **Couples label choice to hidden private stock via causal monotone transport; returns strictly unused slot** | **Yes.** Exact full-transcript equality for every admissible adaptive $A$ at mean $29.69080076$. |

---

## 3. Four Distinct Optimization Objectives

Let $N_i = C_i \in \lbrace 0, 1, \dots, 10 \rbrace$ denote the number of completions purchased for label $i$, and let $T = \sum_{i=0}^{19} N_i$ be the realized total inventory. Under equal unit response prices, four distinct optimization problems arise:

1. **Unconstrained Minimum Expected Stock:**
   $$
 V^* = \inf_{(\mu, R)\ \text{exact}} \mathbb{E}_{\mu}\left[\sum_{i=0}^{19} N_i\right].
 $$
   *Verified result:* $V^* = \frac{742{,}270{,}019}{25{,}000{,}000} = 29.69080076$.
2. **Minimum Feasible Hard Budget:**
   $$
 B_{\min} = \min \left\lbrace B \in \mathbb{Z}_{\ge 0} \middle| \exists (\mu, R)\ \text{exact with}\ \sum_{i=0}^{19} N_i \le B \ \text{almost surely} \right \rbrace.
 $$
   *Verified result:* $B_{\min} = 31$ (any $B \le 30$ is provably infeasible with worst-client TV lower bound $\ge \frac{154{,}314{,}013}{2{,}011{,}225{,}000{,}000}$).
3. **Hard-Budget Constrained Minimum Mean ($V^*(B)$):**
   $$
 V^*(B) = \inf \left\lbrace \mathbb{E}_{\mu}[T] \middle| (\mu, R)\ \text{exact and}\ T \le B \ \text{a.s.} \right \rbrace.
 $$
   *Verified result:* $V^*(31) = 29.731622762$ (+0.1375% premium); $V^*(35) = V^*$ is the smallest hard cap preserving the exact unconstrained optimum.
4. **Minimum Dispersion / Convex-Order Optimum:**
   Among all plans attaining $V^*(B)$, minimize $\mathbb{E}[\phi(T)]$ for every convex function $\phi$ (in particular, $\mathrm{Var}(T)$).
   *Verified result:* The study Cap-35 plan uniquely attains the sharp minimum variance $\mathrm{Var}(T) = 0.5184605299834224$ across all unrestricted mean optimizers (whose feasible variance interval is $[0.5184605299834224, 0.5497203219834224]$).

Note that **realized stock** $T$, **worst-case storage** $B$, **expected response count** $\mathbb{E}[T]$, and **operational GPU/token/monetary serving cost** are separate quantities; minimizing $\mathbb{E}[T]$ does not automatically minimize worst-case $B$ (Cap-31 has lower worst case and lower variance $0.45677$ than Cap-35), nor does it minimize heterogeneous token bills when prompt completion lengths vary widely.

---

## 4. Exact Linear Program Equivalence and Why Compression Matters

Every admissible request $q \in \mathcal{Q}$ is a convex combination of indicator vectors of $10$-element subsets of $[20]$, so it suffices to serve uniform draws on arbitrary sequences of $10$-element menus $(S_1, \dots, S_{10}) \in \binom{[20]}{10}^{10}$.

A deterministic causal strategy maps every menu sequence $x = (S_1, \dots, S_{10})$ to an output word $y(x) \in S_1 \times \dots \times S_{10}$ such that whenever two input strings share a prefix $(S_1, \dots, S_t)$, their output words share the prefix $(y_1, \dots, y_t)$. Its required prepaid stock is $\sum_{i=0}^{19} \max_x \mathrm{count}_i(y(x))$. Randomizing over prefix-consistent causal tuples subject to uniform word marginals ($10^{-10}$ per valid word) shows that $V^*$ is mathematically represented by a **finite linear program** (also reducible to the abstract set-cost formulation of Exact Frontier Coupling Eq. 13; see [related_work.md](related_work.md)).

However, that abstract LP has $n = \binom{20}{10}^{10} \approx 4.63 \times 10^{52}$ deterministic menu strings and $10^{10}$ words per string ($\sim 4.63 \times 10^{62}$ keys), making direct enumeration computationally impossible. The contribution of this repository is proving the exact closed-form value $V^* = 29.69080076$ and constructing an executable causal reader that compresses all $\binom{20}{10}^{10}$ adaptive histories into **157 finite sorted transition tables** (`14,253` rows and `29,925` positive integer edges for Cap-35), verifiable in under 2 seconds on a single CPU core.

---

## 5. Scope Boundaries and Non-Guarantees

Exact transcript preservation for an **isolated** client **does not** imply any of the following stronger properties, each of which has been explicitly analyzed and bounded:

1. **No cross-client independence from one shared bank.**  
   Running two isolated clients on the *same* mean-optimal archive forces a **total variation distance of at least $0.82643637$** (and at least **$4.1361$ bits** of mutual information) between their joint law and two independent live runs on the same fixed 10-menu—and at least **$0.53041688$** even when each client chooses an independent uniform random 10-menu! Even requiring two independent *label words* (allowing slot reuse across words) raises the minimum expected price from $29.6908$ to **$34.09811934$** (hard cap $\ge 38$). Requiring two independently randomized reset sessions on one bank to obey a product law unconditionally collapses back to the **200-call exhaustive lower bound**.
2. **No exactness conditional on an exposed archive.**  
   If the archive capacities $C$ or response tapes are revealed to the client before or during interaction (or if the client is chosen based on inspecting the archive), exactness breaks immediately: conditioning on fixed capacities forces $C_i = 10$ for all $i$ ($200$ calls).
3. **No cross-client feedback.**  
   Passing information from Client 1's transcript to Client 2 while both read the same archive violates the isolation hypothesis and invalidates the marginal guarantee.
4. **No validity outside $\mathcal{Q}$ or under model drift.**  
   Submitting probabilities exceeding $0.1$, requesting an 11th turn, or substituting a different model checkpoint/precision/decoding rule lies outside the theorem.
5. **Not optimal for scalar score-only estimation.**  
   When an evaluator only wants to estimate the unknown-menu mean $\theta = \frac{1}{k}\sum_{i \in S} \mu_i$ under within-label variance bound $W$ and between-label variance bound $T$, a simple balanced allocation ($a$ or $a+1$ draws per label) with inverse-variance random-effects weights $f(c) = c / (W + Tc)$ achieves exact minimax squared error across *all* estimators (including nonlinear ones) without any replay transport machinery.
6. **Advance notice strictly separates from online access at larger horizons.**  
   While the repeated-menu optimum *does* extend to arbitrary online adaptive clients at $K = 10$ turns ($Q = 20$), at $20$ turns on $20$ labels ($10$ labels per menu) an offline reader given advance notice of a schedule with at most one menu substitution achieves $53.58673085$, whereas any causal online reader requires at least $53.58673708$ (a strict gap of $> 6.23 \times 10^{-6}$ replies; and when constant menus are excluded, the online penalty widens to $\ge 0.12960$ replies). Thus causal realizability at the static lower bound is a non-trivial structural property of the $(20, 10)$ regime, not an automatic consequence of fixed-menu bounds.
