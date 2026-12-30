# Reproducibility Guide

This repository cleanly separates **local CPU-only mathematical verification** (100% reproducible with zero GPU, zero model weights, zero API keys, and zero third-party runtime dependencies) from the **uncompleted GPU empirical campaign** (`isolated-replay-1`).

## Environment Requirements

- **Python:** 3.10+ (tested locally on CPython 3.13.5 and verified on CPython 3.12.1)
- **Core package (`prompt_replay`) dependencies:** None (Python standard library only)
- **Test dependencies:** `pytest>=8.0`
- **Figure regeneration:** Python standard library only for all 11 vector SVGs (`figures/rendered/*.svg`); headless Chrome/Chromium optional for 2× PNG rasterization (`--png`).
- **Hardware:** Any modern CPU (< 1 GB RAM; full verification + test suite runs in ~35 seconds on Apple Silicon).

> **Important:** Always run verification commands with assertions enabled. Do **not** pass `-O` or set `PYTHONOPTIMIZE`.

## 1. Install in an Isolated Local Environment

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## 2. Verify Certificate Integrity (SHA-256)

```bash
(cd src/prompt_replay/certificates && shasum -a 256 -c ../../../verification/certificates/SHA256SUMS.txt)
```

Expected output: all 7 JSON certificates report `OK` (including `hard_cap_35.json`: `4fa77ba53d0eb1e3509933f326a35f38f849637d9b8d8fd702e8cf272f222357`).

## 3. Run Exact Mathematical Verification Scripts

```bash
# 1. Exact labelled-mass audit of Cap-36 & Cap-35 plans (157 tables each) + synthetic adaptive trajectory
python3 -B verification/scripts/verify_theory.py

# 2. Finite converse proving Cap <= 30 infeasible + exact frontier Caps 31..35 + sharp variance & tail bounds
python3 -B verification/scripts/verify_hard_cap.py

# 3. Exact rational baseline comparison table & Switch dual certificate
python3 -B verification/scripts/verify_baselines.py

# 4. Exhaustive exact trajectory enumeration on small adaptive (q, k, n) instances
python3 -B verification/scripts/verify_small_exhaustive.py
```

### Expected Key Verification Outputs

- `verify_theory.py`:
  - `Initial (Cap-36)`: exact mean `742270019/25000000`, cap `36`, `15,461` rows, `32,193` moves (~2.2 s)
  - `Study   (Cap-35)`: exact mean `742270019/25000000`, cap `35`, `14,253` rows, `29,925` moves (~1.9 s)
  - Deterministic synthetic trajectory labels: `11 9 6 7 11 11 8 18 13 3`; 11th request raises `ValueError`.
- `verify_hard_cap.py`:
  - `Cap <= 30`: INFEASIBLE (`148` pairs; TV lower bound `154314013/2011225000000`)
  - `Cap 31..35`: exact means `29.7316227620` down to `29.6908007600`
  - Sharp variance interval: `[0.5184605299834224, 0.5497203219834224]`
- `verify_small_exhaustive.py`:
  - `(q=4, k=2, n=2)` and `(q=6, k=3, n=3)` adaptive trajectories match exact live laws identically (`4` and `27` transcripts).

## 4. Run Automated Tests and CPU-Only Examples

```bash
pytest -v tests
python3 -B examples/minimal_replay.py
python3 -B examples/adaptive_client.py
python3 -B examples/inventory_comparison.py
```

## 5. Rebuild Machine-Readable Data and All 11 Figures

```bash
python3 -B figures/source/build_figures.py --refresh-data
# Add --png if Google Chrome / Chromium is available for 2x raster exports:
python3 -B figures/source/build_figures.py --refresh-data --png
```

## 6. Relationship to Unfinished Empirical LLM Experiments

The commands above reproduce **all mathematical theorems, rational certificates, baseline calculations, software tests, and figures** in this repository without requiring GPUs or model weights. Replicating the prospective LLM study (`isolated-replay-1`) requires fresh, independently sampled test items, fresh OS entropy, access to the pinned open-weight checkpoints (`Qwen/Qwen3-4B`, `HuggingFaceTB/SmolLM2-1.7B-Instruct`, `Qwen/Qwen2.5-1.5B-Instruct`), and a newly frozen registration protocol as described in [`experiments/README.md`](experiments/README.md).
