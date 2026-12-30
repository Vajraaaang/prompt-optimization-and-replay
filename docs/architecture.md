# Software Architecture

![Systems Architecture](../figures/rendered/fig09_systems_architecture.svg)

## Design Principles

1. **Zero external runtime dependencies.** Every mathematical module in `src/prompt_replay/` runs solely on the Python 3.10+ standard library (`fractions`, `math`, `collections`, `bisect`, `functools`, `itertools`, `json`, `hashlib`, `random`, `pathlib`). No LP solver, floating-point tolerance, or GPU library enters compilation, replay, or proof checking.
2. **Exact integer and rational arithmetic.** Certificate probabilities are parsed as exact `fractions.Fraction` objects, cleared to a common integer denominator via `math.lcm`, solved by exact integer augmenting-path bipartite maximum flow, and compiled into integer cumulative-weight lookup wheels.
3. **Strict separation of compilation, runtime, and verification.**
   - **Certificates (`src/prompt_replay/certificates/`):** Seven immutable JSON files (totaling ~127 KB) checked against hardcoded SHA-256 digests (`verification/certificates/SHA256SUMS.txt`).
   - **Offline Compilation (`allocation.py`, `transport.py`):** Compiles a certificate into 157 transition lookup tables once per process (~1.86 s for Cap-35 on a single CPU core, cached via `functools.lru_cache`).
   - **Private Runtime (`projection.py`, `replay.py`):** Draws a private capacity vector (`Archive`), seals raw response strings (`purchase`, `seal`), and serves isolated adaptive clients (`open_session`, `Reader`) in $O(Q \log Q + \log d)$ integer operations per turn using $O(Q)$ mutable state.
   - **Independent Audit (`verification.py`):** Verifies compiled wheels from scratch in labelled probability units without calling the compiler, checks the finite hard-budget converse for Caps 30–35, and checks sharp variance/tail bounds.
   - **Verified Baselines (`baselines.py`):** Implements exact executable comparators (`RankPlan`, `ListArchive` Cubitt–Ding reduction, `switch_certificate`, `independent_linear_bounds`, `baseline_table`).

## Module Map

| Module | Primary Symbols | Responsibility |
|---|---|---|
| `src/prompt_replay/projection.py` | `project`, `RankPlan`, `RankReader`, `max_cdf` | Exact integer systematic $k$-subset projection on the capped simplex and Rank baseline |
| `src/prompt_replay/transport.py` | `flow`, `NoFlow`, `wheel`, `pick`, `split`, `Table`, `Urn` | Integer augmenting-path max-flow with separating Hall cuts and small-horizon Urn compiler |
| `src/prompt_replay/allocation.py` | `unpack`, `Plan`, `Archive`, `certified_study`, `certified_cap` | SHA-256 certificate loader, 157-table compiler, and private randomized inventory sampler |
| `src/prompt_replay/replay.py` | `Reader`, `fixed_plan`, `purchase`, `seal`, `decode`, `open_session` | Causal online reader and operator session API hiding capacities and slot indices |
| `src/prompt_replay/verification.py` | `verify_plan`, `verify_hard_cap`, `exclude_cap_30`, `verify_tail_bounds` | Independent labelled-mass checker and finite hard-budget converse auditor |
| `src/prompt_replay/baselines.py` | `ListArchive`, `switch_certificate`, `independent_linear_bounds`, `baseline_table` | Executable baselines, exact rational floors, and full comparator table |

## Trust Boundary

The operator API (`purchase`, `open_session`) models a trusted server process holding the sealed JSON archive and handing an isolated client only the `(weights) -> (label, text)` callback. It is a reference sampling implementation, not a hardened security sandbox: production isolation requires separate processes, timing-channel mitigation, and input hardening outside the scope of this research package.
