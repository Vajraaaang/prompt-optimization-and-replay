# Research Status

**Snapshot Date:** December 30, 2026  
**Repository Role:** Independent technical publication of verified mathematical results, executable reference implementation, and frozen experimental design.

## Summary Matrix

| Component | Status | Evidence Basis |
|---|---|---|
| Equal-price lower bound ($29.69080076$) | **Proved & Verified** | Analytical proof + exact rational check (`verify_theory.py`) |
| Exact causal replay construction (Cap-35 & Cap-36) | **Implemented & Certified** | 157 tables, 14,253 / 15,461 rows, exact labelled-mass audit |
| Hard-budget feasibility frontier ($B \le 30$ infeasible; $B = 31 \dots 35$ exact) | **Proved & Verified** | Exact finite dual converse + 5 compiled plans + 5 tail plans (`verify_hard_cap.py`) |
| Baseline reductions & adversarial challengers (`List`, `Switch`, `Return`, `Wildcard`, `Reconstruction`) | **Verified** | Exact rational formulas & dual certificates (`verify_baselines.py`) |
| Shared-bank dependence ($\mathrm{TV} \ge 0.8264$) & 20-turn notice gap | **Proved (analytical/rational)** | Documented in `research/proofs.md` and `research/mathematical_foundations.md` |
| Confirmatory LLM Study (`isolated-replay-1`) — Panel C1 (ARC, Qwen3-4B) | **Collected (Masked)** | 480 / 480 questions operationally verified; outcomes unopened |
| Confirmatory LLM Study — Panel C2 (CommonsenseQA, SmolLM2-1.7B) | **Partial (Masked)** | 128 / 256 midpoint durably verified; remainder discarded at stop; outcomes unopened |
| Confirmatory LLM Study — Panels C3, R1, R2, R3, C4, R4 | **Not Collected** | Campaign intentionally stopped by owner |
| Real-world token savings, diversity witness, GPU latency, monetary cost | **Unverified / Open** | Protected outcomes remain masked; no empirical claims inferred |

## Operational Boundaries Respected

- The original empirical collection campaign was intentionally stopped and has **not** been resumed.
- Protected C1/C2 outcome files have **not** been opened, inspected, or analyzed.
- No GPUs, cloud compute sessions, paid API calls, or external publication steps were initiated in building this repository.
- All code and figures in this repository are reproducible on a standard CPU using only Python 3.10+ (plus `pytest` for tests and `matplotlib`/Chrome only if optionally regenerating raster previews).
