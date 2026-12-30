# Mathematical Verification Suite and Certificates

This directory contains the SHA-256 manifest for all bundled rational certificates and standalone executable proof checkers. Every script runs on CPU using Python's standard library exact integer and `fractions.Fraction` arithmetic—with zero floating-point tolerances or external solvers.

> **Important:** Run all scripts with assertions enabled (do not pass `-O` or set `PYTHONOPTIMIZE`).

## Scripts

- [`scripts/verify_theory.py`](scripts/verify_theory.py): Independently verifies all 157 transition tables for both the initial Cap-36 certificate (`15,461` rows, `32,193` moves, `299,295,981` labelled source configurations) and the study Cap-35 certificate (`14,253` rows, `29,925` moves), plus a deterministic 10-turn synthetic adaptive trajectory and 11th-turn rejection test.
- [`scripts/verify_hard_cap.py`](scripts/verify_hard_cap.py): Runs the exact finite dual converse proving hard cap $B \le 30$ is infeasible (148 candidate pairs, worst-client TV gap $\ge 154{,}314{,}013 / 2{,}011{,}225{,}000{,}000$), verifies exact sharp means, minimum convex-order variances, and 157-table transitions for $B \in \{31, \dots, 35\}$, and verifies all sharp threshold tail bounds $\Pr(T > b)$ for $b = 27 \dots 35$.
- [`scripts/verify_baselines.py`](scripts/verify_baselines.py): Certifies the exact `Switch` dual linear system, recomputes exact `Rank`, `RankMax`, `Cubitt–Ding List` (`8321/225`), `Return`, and independent-stock lower bounds, and prints the complete equal-price comparator table.
- [`scripts/verify_small_exhaustive.py`](scripts/verify_small_exhaustive.py): Performs 100% exhaustive state-and-coin probability summation on small adaptive parameter regimes (`(q=4, k=2, n=2)` and `(q=6, k=3, n=3)`) to confirm exact transcript-law equality $\operatorname{Law}(T_{\text{replay}}(A)) = \operatorname{Law}(T_{\text{live}}(A))$ without Monte Carlo sampling noise.

## Certificate Integrity Manifest

[`certificates/SHA256SUMS.txt`](certificates/SHA256SUMS.txt) records the SHA-256 digests of all 7 immutable JSON certificates stored in `src/prompt_replay/certificates/`:

```bash
(cd src/prompt_replay/certificates && shasum -a 256 -c ../../../verification/certificates/SHA256SUMS.txt)
```
