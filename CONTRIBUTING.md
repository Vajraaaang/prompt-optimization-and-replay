# Contributing

Contributions that strengthen mathematical verification, expand parameter coverage, add independent prior-art comparisons, or improve software quality are welcome.

## Standards for Mathematical and Algorithmic Contributions

1. **Exact arithmetic for proofs and certificates.** Any claim of distributional exactness or lower-bound tightness must be supported by exact integer/rational verification (`fractions.Fraction`) with assertions enabled. Monte Carlo simulations are welcome as sanity checks but do not substitute for exact proofs.
2. **Preserve verified certificate hashes.** Do not modify bundled certificates in `src/prompt_replay/certificates/` without updating `verification/certificates/SHA256SUMS.txt` and passing both `verify_theory.py` and `verify_hard_cap.py`.
3. **Fair baselines and negative results.** Compare new constructions against the strongest known baselines (`Wildcard`, `Return`, `Switch`, `Cubitt-Ding List`), not only against exhaustive provisioning (`Full`), and document counterexamples or failure modes transparently.
4. **Reproducible figures.** Quantitative figures must be generated strictly from machine-readable verified data (`figures/data/verified_metrics.json`) via `figures/source/build_figures.py`.

## Local Validation Checklist Before Submitting Changes

```bash
python3 -B verification/scripts/verify_theory.py
python3 -B verification/scripts/verify_hard_cap.py
python3 -B verification/scripts/verify_baselines.py
python3 -B verification/scripts/verify_small_exhaustive.py
pytest -v tests
```
