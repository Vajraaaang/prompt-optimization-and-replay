# Publication-Readiness Audit

This document records the local quality-assurance audit performed across all five verification pillars prior to handing off `prompt-optimization-and-replay` for owner review. No external publication, Git remote push, GPU execution, or unblinding of protected empirical outcomes was performed.

---

## 1. Scientific Review

| Check | Status | Verification Basis |
|---|---|---|
| Formal contract & assumptions | **Pass** | Explicit bounds ($Q = 20, K = 10, p_{\max} = 0.1$), zero post-cutoff model/logit access, isolation vs. shared-bank non-independence ($\mathrm{TV} \ge 0.8264$) documented in `research/mathematical_foundations.md`, `README.md`, and `paper/main.tex`. |
| Exact numerical claims | **Pass** | Every quantitative figure and table generated directly from `figures/data/verified_metrics.json` and `experiments/verified_results/certificate_audit.json`, cross-checked against exact `fractions.Fraction` arithmetic (`742270019/25000000 = 29.69080076`, Cap-30 TV gap `154314013/2011225000000`, Cap-31..35 optima, variance interval `[0.5184605299834224, 0.5497203219834224]`, tail bounds `b = 27..35`). |
| Baseline fairness & ties | **Pass** | Exhaustive `Full` (`200`) is never presented alone. All 15 comparators appear on a unified scale, prominently highlighting `Cubitt–Ding List` (`8321/225 ≈ 36.9822`, `-19.72%`), `Return` (`31.7500`, Cap 32, `-6.49%`), `Wildcard` (`30.2996`, `-2.01%`, refuting blanket 5% claims), and `Independent Reconstruction` (`29.6908`, `0%` tie). |
| Proof scope & priority disclosure | **Pass** | Analytical lower bounds, exact finite rational LP/flow verification (157 tables, 299,295,981 labelled source configurations), and exhaustive small-horizon enumeration (`(4,2,2)`, `(6,3,3)`) are strictly distinguished from Monte Carlo sanity checks. Conceptual priority collision with Exact Frontier Coupling (Eq. 13, $\sim 4.63 \times 10^{62}$ menu-string keys) is explicitly disclosed. |
| Theoretical vs. empirical separation | **Pass** | Response-count savings are explicitly distinguished from GPU compute, latency, heterogeneous token cost, and monetary expenditure. Empirical LLM study `isolated-replay-1` is clearly marked **Stopped Under Masking** (`C1` 480/480, `C2` 128/256 midpoint; `C3`, `R1`–`R3`, `C4`, `R4` uncollected; protected outcomes unopened). |
| Negative results & limitations | **Pass** | Documented transparently in `research/negative_results.md`, `research/limitations.md`, `README.md`, and `paper/main.tex` (including rejected speculative-decoding ideas, `-19360/9^9` Turn-1 obstruction, `NoFlow` root-only cut, Cap-30 infeasibility, heterogeneous ratio threshold `1.3434`, and score-only minimaxity). |

---

## 2. Engineering Review

All installation, verification, example, and automated test commands were executed locally on CPU in a fresh isolated Python 3.13.5 virtual environment (`pip install -e ".[dev]"`):

| Verification Command | Outcome | Observed Metrics |
|---|---|---|
| `pip install -e ".[dev]"` (fresh venv) | **Pass** | Zero third-party runtime dependencies; installs cleanly via `setuptools.build_meta`. |
| README Quick Start snippet (synthetic) | **Pass** | Purchases Cap-35 bank and serves 10 adaptive turns cleanly. |
| `(cd src/prompt_replay/certificates && shasum -a 256 -c ../../../verification/certificates/SHA256SUMS.txt)` | **Pass** | 7 / 7 immutable rational JSON certificates verified (`hard_cap_35.json`: `4fa77ba53d0eb1e3509933f326a35f38f849637d9b8d8fd702e8cf272f222357`). |
| `python3 -B verification/scripts/verify_theory.py` | **Pass** | Cap-36: 157 tables, 15,461 rows, 32,193 moves (`2.28 s`); Cap-35: 157 tables, 14,253 rows, 29,925 moves (`1.92 s`); 11th request raises `ValueError`. |
| `python3 -B verification/scripts/verify_hard_cap.py` | **Pass** | Cap ≤ 30 infeasible (148 pairs); Caps 31–35 exact means & variances verified; all 9 tail intervals `b = 27..35` verified. |
| `python3 -B verification/scripts/verify_baselines.py` | **Pass** | `Switch` dual certificate (`32.9200475718`) and all 15 baseline values verified. |
| `python3 -B verification/scripts/verify_small_exhaustive.py` | **Pass** | 100% exhaustive coin/state check: `(4,2,2)` (4 transcripts, 3 tables) and `(6,3,3)` (27 transcripts, 8 tables) match live law identically. |
| `python3 -B examples/minimal_replay.py` | **Pass** | Deterministic seeded Cap-35 purchase & 10-turn adaptive transcript. |
| `python3 -B examples/adaptive_client.py` | **Pass** | Adaptive client, early stopping, invalid weight rejection, and Monte Carlo sanity check. |
| `python3 -B examples/inventory_comparison.py` | **Pass** | Prints exact comparator and hard-cap tables from live code. |
| `pytest -v tests` | **Pass** | **18 passed in 29.26 s** across `tests/unit/`, `tests/mathematical/`, and `tests/integration/`. |
| `python3 -B figures/source/build_figures.py --refresh-data --png` | **Pass** | Rebuilds `verified_metrics.json`, all 11 vector SVGs, and 2× PNG exports cleanly. |

---

## 3. Visual Review

- **Individual figure inspection:** All 11 generated figures (`figures/rendered/hero_overview.svg` and `fig01_research_progression.svg` through `fig10_experimental_protocol.svg`) were rendered at 2× resolution and visually inspected. Identified minor overlaps during initial rendering (hero subtitle width, Figure 2 negative label margin and annotation arrow, Figure 3 box padding, Figure 4 curve labels, Figure 7 Panel B margins, Figure 8 badge clearance, Figure 9 module wrap, and Figure 10 status column alignment) were corrected in `figures/source/` and re-verified clean.
- **GitHub Light & Dark mode compatibility:** `README.md` and all 11 SVG figures were rendered against both GitHub Light (`#ffffff`) and GitHub Dark (`#0d1117`) backgrounds via headless Chromium and visually inspected. Self-contained `#EEEDF3` editorial plates preserve high contrast and zero clipping on both themes.
- **Technical report PDF inspection:** Every page (pages 1–15) of `paper/technical_report.pdf` was visually inspected; margins, headers, page numbers, theorem boxes, tables, and embedded vector SVGs render cleanly with no clipped text or orphan headings.

---

## 4. Editorial Review

- **Link integrity:** Automated audit across all Markdown files confirmed **0 broken internal links** and **0 missing figure assets**.
- **Tone & terminology:** Automated scan for promotional hype terminology across all prose, documentation, code comments, and report sources returned **0 hits**. Notation (`Q, K, p_max, C_i, u_t, H_{t-1}, V*, B`) is consistent across `README.md`, `research/*.md`, `paper/main.tex`, figures, and code.
- **Primary-source citations:** Sadjoli et al. (ACL 2025 Industry Track, pp. 619–638; DOI `10.18653/v1/2025.acl-industry.44`; arXiv:`2604.27637`) and all cited prior-art references in `paper/references.bib` were verified against primary bibliographic records.
- **GitHub MathJax safety:** Standalone currency-like numeric spans (e.g. `$200$`, `$0.1$`) in `README.md` were replaced with plain text while reserving `$...$` and `$$...$$` for genuine mathematical expressions.

---

## 5. Privacy & Release Review

- **Automated repository-wide scan:** All tracked files (including binary PDF strings) were scanned for local home-directory paths, personal identifiers, private source workspace names, cloud compute-unit balances, API keys/tokens, private keys, and personal email addresses: **0 hits**.
- **Workspace & Git hygiene:** The original read-only research workspace was left completely untouched. No private Git history, temporary `__pycache__`, `.pytest_cache`, or `*.egg-info` artifacts exist in the publication repository. Protected outcomes from `isolated-replay-1` were never opened or copied. No model weights or third-party datasets are redistributed.

---

## 6. Release Status & Post-Release Notes

Prior to initial GitHub publication, the following owner release decisions were finalized:

1. **License selected (`MIT`):** Added [`LICENSE`](../LICENSE) (MIT License, Copyright 2026 Vajraang Padisetti) and updated `pyproject.toml`, `CITATION.cff`, and `README.md`.
2. **Author attribution & canonical URL:** Configured author attribution (`Vajraang Padisetti`), canonical GitHub repository URL (`https://github.com/Vajraaaang/prompt-optimization-and-replay`), and GitHub's privacy-safe noreply commit email in Git history.

Remaining optional items for future iterations:

1. **Optional LaTeX build of `paper/main.tex`:** The local build environment did not have TeX Live (`pdflatex`/`xelatex`/`tectonic`) installed, so `paper/technical_report.pdf` (15 pages) was reproducibly compiled from `paper/build_report.py` via headless Chromium while keeping `paper/main.tex` + `paper/appendices/*.tex` + `paper/references.bib` ready for LaTeX. If a TeX-compiled PDF is preferred for archival upload (e.g., arXiv), run `latexmk -pdf main.tex` on a TeX-equipped machine.
2. **Disposition of `isolated-replay-1`:** The stopped, masked empirical campaign remains archived under masking unless a separate preregistered future campaign is executed in a follow-up release.
