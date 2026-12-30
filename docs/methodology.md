# Research Methodology and Verification Hierarchy

This project separates claims into distinct epistemic tiers so that readers can immediately identify what is mathematically proved, what is computationally certified, what is synthetic sanity-checking, and what remains empirically unverified.

## Epistemic Classification of Results

| Tier | Description | Examples in This Repository |
|---|---|---|
| **1. Established background & prior literature** | Published results verified from primary sources | Sadjoli et al. (ACL 2025) prompt rank shifts; Cubitt et al. (2010) 11-element hitting channel; Ding et al. (ICALP 2026) color lists; EFC Eq. 13 LP representability |
| **2. Independent mathematical derivations** | Analytical lower bounds, obstructions, and structural theorems | Equal-price lower bound $29.69080076$; $-19{,}360/9^9$ obstruction; first-reservation floor; shared-bank $\mathrm{TV} \ge 0.8264$; 20-turn notice vs. online gap |
| **3. Exact finite rational verification** | Zero-tolerance integer/Fraction audits replacing floating-point approximations | 157-table labelled-mass check (299.3M labelled source states); Cap $\le 30$ infeasibility (148 pairs); Caps 31–35 exact frontier & tails; Switch dual certificate |
| **4. Exhaustive small-case enumeration** | 100% state-and-coin enumeration over complete adaptive trajectories | Exact transcript-law equality on adaptive $(q=4, k=2, n=2)$ and $(q=6, k=3, n=3)$ policies (`verify_small_exhaustive.py`) |
| **5. Software integration & MC sanity checks** | Seeded tests checking code paths and empirical frequencies (**not proofs**) | `tests/integration/test_replay_sessions.py`, `examples/*.py` |
| **6. Exploratory development pilots** | Training-split measurements used only for study design & power calibration | Training pilot length reductions on ARC/CSQA/GSM8K (D165–D204); never cited as confirmatory results |
| **7. Confirmatory empirical study** | Preregistered multi-model test panels (`isolated-replay-1`) | **Stopped under masking** (C1 480/480, C2 128/256 collected; outcomes unopened; zero empirical claims made) |

## Verification Rules

- **Assertions required:** Run verification scripts with Python assertions enabled (never pass `-O` or set `PYTHONOPTIMIZE`).
- **No floating-point proof steps:** Floating-point linear programs were used only offline during discovery to propose rational candidate profiles. Every verification check in this repository operates solely on saved rational certificates via exact integer arithmetic.
- **No silent cherry-picking:** Strong internal challengers discovered after the local protocol lock (`Wildcard` at $30.2996$, `Independent Reconstruction` tying at $29.6908$) are reported prominently alongside naive and published comparators.
