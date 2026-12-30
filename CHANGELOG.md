# Changelog

## 0.1.0 — 2026-12-30

### Mathematical & Algorithmic Artifacts
- Packaged the zero-dependency Python implementation (`prompt_replay`) of exact adaptive replay for $Q = 20$ fixed prompt labels, $K = 10$ turns, and concentration cap $p_{\max} = 0.1$.
- Bundled SHA-256-verified rational certificates for the study Cap-35 minimum-variance optimum (`hard_cap_35.json`), hard-budget frontier Caps 31–34 (`hard_cap_31..34.json`), sharp threshold tail plans (`hard_cap_tails.json`), and initial Cap-36 optimum (`adaptive_general_ten_profile.json`).
- Included independent exact rational verification scripts (`verify_theory.py`, `verify_hard_cap.py`, `verify_baselines.py`, `verify_small_exhaustive.py`) and automated pytest suites (`tests/unit`, `tests/mathematical`, `tests/integration`).
- Implemented exact executable baseline comparators (`RankPlan`, `ListArchive` Cubitt–Ding reduction, `switch_certificate`, independent-stock lower bounds) alongside full disclosure of post-lock internal challengers (`Wildcard` at $30.2996$, `Independent Reconstruction` tying at $29.6908$).

### Publication & Visualization
- Created 11 reproducible Swiss-editorial vector SVG figures (Hero + Figures 1–10) backed by machine-readable verified metrics (`figures/data/verified_metrics.json`).
- Authored standalone technical research report (`paper/main.tex`, `paper/references.bib`, `paper/technical_report.pdf`) and full research documentation (`research/`, `experiments/`, `docs/`).
- Documented the frozen empirical protocol (`isolated-replay-1`) and verified masked operational collection status (C1 complete at 480/480; C2 midpoint verified at 128/256; protected outcomes unopened).
