# Limitations and Open Research Questions

## 1. Theoretical and Scope Limitations

1. **Fixed finite parameter regime ($Q = 20, K = 10, p_{\max} = 0.1$).**  
   The exact certificate (`hard_cap_35.json`), 157-table compiler, and hard-cap frontier are constructed specifically for 20 fixed prompt labels, up to 10 adaptive turns, and per-step probability mass capped at $0.1$. While `transport.py` compiles general small $(q, k, n)$ urn instances and `baselines.py::ListArchive` scales cleanly to arbitrary $(q, k)$ in $O(q)$ per step, **no general polynomial-time optimal compiler** is established for arbitrary $(Q, K)$ or arbitrary concentration caps $\alpha \in [1/Q, 1]$.
2. **Equal-price optimality vs. heterogeneous token lengths.**  
   $V^* = 29.69080076$ minimizes expected **complete responses** under symmetric equal unit prices. When different prompts generate substantially different output lengths (heterogeneous $\mu_{i}$), symmetric allocation need not minimize expected generated tokens against asymmetric price-aware competitors.
3. **Isolation and non-independence across sessions.**  
   Exact transcript equality $\operatorname{Law}(T_{\text{replay}}(A)) = \operatorname{Law}(T_{\text{live}}(A))$ holds **marginally per isolated session** after averaging over hidden archive capacities and fresh reader coins. It does **not** hold:
   - conditional on an exposed or inspected archive;
   - jointly across multiple sessions sharing the same archive ($\mathrm{TV} \ge 0.8264$ on repeated fixed menus);
   - when a client selects a winning prompt using the archive and evaluates that same winner on the same archive;
   - when cross-client feedback or side channels (timing, stock sizes, slot indices) leak archive metadata.
4. **Static catalog of fixed prompt configurations.**  
   All 20 prompt configurations must be specified before the acquisition window closes. The archive cannot answer dynamically edited prompts (such as free-form instructions rewritten mid-run by TextGrad or an LLM critic) unless every candidate prompt belongs to the pre-committed catalog.
5. **No advantage for single known policies with live access.**  
   If only one known 10-turn policy will be evaluated while live model access remains open, running that policy directly costs at most 10 calls—cheaper than buying 29.69 completions for universal offline support.
6. **Ideal randomness vs. finite pseudorandom generators.**  
   The mathematical proofs assume ideal independent uniform integers. Executable code uses Python's `SystemRandom` (OS CSPRNG) in production helpers (`purchase`, `open_session`) and seeded `random.Random` for reproducible deterministic tests.

---

## 2. Systems and Economic Limitations

1. **Response counts do not equal wall-clock time, GPU compute, or dollar cost.**  
   Because $C_i \ge 1$ almost surely on all 20 labels, every prompt still incurs at least one prefill pass. On long-prompt, short-output benchmarks, prefill work and GPU batch padding can dominate total latency, reducing the operational benefit of fewer decode slots.
2. **Not a hardened security sandbox.**  
   `prompt_replay.replay.open_session` demonstrates the exact sampling contract inside a trusted operator process. It does not implement process isolation, constant-time execution to prevent timing side channels, rate limiting, or network authentication.
3. **Narrow margin against strong internal baselines.**  
   While Ten cuts prepaid responses by $85.15\%$ relative to exhaustive provisioning (`200`) and $19.72\%$ relative to the Cubitt–Ding list reduction (`36.98`), the post-lock `Wildcard` construction narrows the gap to $2.01\%$, and `Independent Reconstruction` ties Ten at $0\%$. In settings where implementation simplicity or stricter hard caps dominate (e.g., `Return` at Cap 32, or `ListArchive` with $O(q)$ online logic and no table compilation), simpler baselines may be preferable operationally.

---

## 3. Empirical Status Limitations

1. **Confirmatory LLM experiments are incomplete and masked.**  
   Only 480 ARC-Challenge items (C1) and 128 of 256 CommonsenseQA items (C2 midpoint) were collected before the empirical campaign was intentionally stopped. Panels C3, R1–R3, C4, and R4 were not collected, and all protected outcomes remain masked. Consequently, **zero empirical claims** regarding real-world generated-token savings, diversity witnesses, model accuracy, or GPU wall-time comparisons are established by this repository.
2. **Local registration only.**  
   The frozen design (`design_lock.json`) and input locks (`inputs_lock.json`) were local Git commits rather than externally timestamped third-party registrations.
3. **Internal adversarial reviews are not external peer review.**  
   All independent derivations, prior-art audits, and reconstructions cited from the development record were conducted within one research environment and do not substitute for external peer review or independent laboratory replication.

---

## 4. Open Research Questions

1. **Asymptotic scaling and scalable optimal compilers.**  
   For general $Q = 2K$ and horizon $K$, how does the exact online optimum $V^*(2K, K)$ scale relative to the repeated-menu lower bound and relative to the $O(K)$ Cubitt–Ding list coupling (which approaches $\approx 4.13K$)? At what exact threshold $(Q, K)$ does advance schedule notice first separate from online causal access? (We established separation at $Q = 20, K_{\text{menu}} = 10, T = 20$ turns, leaving intermediate horizons $T \in \{11, \dots, 19\}$ open.)
2. **Heterogeneous-price exact replay.**  
   Given known positive prompt-length weights $\mu_0, \dots, \mu_{Q-1}$, what is the exact minimum expected token cost $\inf_{(\mu, R)} \sum_i \mu_i \mathbb{E}[C_i]$, and can asymmetric randomized acquisition laws be compiled efficiently?
3. **Controlled-approximation ($\varepsilon$-TV) trade-offs.**  
   How much further can prepaid inventory shrink if a caller tolerates a certified total-variation distance $\varepsilon \in (0, 0.05)$ between $\operatorname{Law}(T_{\text{replay}}(A))$ and $\operatorname{Law}(T_{\text{live}}(A))$? (For $B = 30$, our converse shows $\varepsilon \ge 7.67 \times 10^{-5}$ is necessary, but the full $\varepsilon$-vs.-budget Pareto frontier remains open.)
4. **Multi-client independent replay.**  
   For $m \ge 2$ jointly independent adaptive trajectories served from one bank, what is the exact minimum expected inventory? (For two independent fixed-menu *label words* allowing cross-word slot reuse, the exact minimum is $34.09811934$; the adaptive raw-response multi-client optimum remains open.)
5. **Adaptive prompt spaces beyond fixed finite catalogs.**  
   Can prepaid stochastic replay be combined with prefix-tree sharing or importance-weighted surrogate evaluation when candidate prompts share long system instructions or evolve continuously?
6. **Completing empirical validation.**  
   Executing a fresh, prospectively registered multi-model, multi-task benchmark comparing actual generated tokens, prefix-cached KV work, wall-clock GPU time, and downstream adaptive prompt-selection fidelity against `Full`, `ListArchive`, `Return`, `Wildcard`, and live sequential access remains open future work.
