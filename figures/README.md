# Publication Figures and Reproducible Visual Assets

All 11 figures in this repository (`hero_overview.svg` and `fig01` through `fig10`) are generated reproducibly as editable vector SVGs directly from machine-readable verified metrics ([`data/verified_metrics.json`](data/verified_metrics.json)) using a consistent Swiss editorial visual system (`source/svg_kit.py`).

## Visual Design Standards

- **Light & dark mode legibility:** Every SVG renders on an explicit opaque cool alabaster studio-paper card (`#EEEDF3`) with a `1px` hairline border (`#C4C4D2`), ensuring high contrast on both GitHub light and dark themes.
- **No invented data:** Every quantitative chart (`fig02` left panel, `fig05`, `fig07`, `fig08`, `fig10`) reads strictly from `data/verified_metrics.json`, exported by `source/export_verified_data.py` directly from `prompt_replay` exact arithmetic.
- **Conceptual vs. empirical separation:** `fig02` right panel (stochastic prompt search schematic) is explicitly labeled as a conceptual illustration; `fig10` explicitly distinguishes masked operational collection counts from scientific outcomes.

## Rebuilding All Figures

```bash
# Regenerate verified_metrics.json and all 11 vector SVGs (Python standard library only):
python3 -B figures/source/build_figures.py --refresh-data

# Optionally rasterize 2x retina PNG previews (requires Google Chrome or Chromium):
python3 -B figures/source/build_figures.py --refresh-data --png
```

## Figure Inventory

| File | Scientific Purpose | Data Provenance |
|---|---|---|
| `rendered/hero_overview.svg` | 20×10 slot lattice, exact `29.69080076` optimum, layer breakdown & comparator bar block | Verified `prompt_replay` exact arithmetic |
| `rendered/fig01_research_progression.svg` | 7-stage conceptual progression from Sadjoli et al. (2025) to exact adaptive replay | Conceptual lineage |
| `rendered/fig02_prompt_opt_uncertainty.svg` | Published Kendall's $\tau$ rank shifts (left) + conceptual stochastic budget schematic (right) | Sadjoli et al. (ACL 2025, Table 1) + Conceptual |
| `rendered/fig03_live_vs_replay.svg` | Side-by-side live evaluation vs. private archive replay with hard model-access boundary | Formal contract |
| `rendered/fig04_adaptive_decision_tree.svg` | Adaptive decision tree & Turn-1 algebraic obstruction (`-19360 / 9^9`) + $h=9$ repair | Exact analytical proof |
| `rendered/fig05_response_inventory.svg` | Realized Cap-35 20×10 inventory (`T=30`) with 10-turn adaptive slot consumption | Seeded `Archive` draw (seeds 11 / 17 / 83) |
| `rendered/fig06_mathematical_mechanism.svg` | 4-stage mechanism: systematic projection, symmetry, integer flow, posterior induction | Exact algorithm specification |
| `rendered/fig07_baseline_comparison.svg` | Full-scale (0–200) and close-up (29–38) baseline comparison including ties (`Wildcard`, `Reconstruction`) | Verified `baseline_table()` |
| `rendered/fig08_hard_budget_frontier.svg` | Discrete hard-budget frontier (Cap $\le 30$ infeasible, Caps 31–35) & Cap-31 vs. Cap-35 PMFs | Verified `verify_hard_cap()` |
| `rendered/fig09_systems_architecture.svg` | Software modules, SHA-256 certificates, and 3-layer verification architecture | Repository architecture |
| `rendered/fig10_experimental_protocol.svg` | Prospective protocol separation & masked operational collection status (`C1` 480/480, `C2` 128/256) | Authorized operational metadata (outcomes masked) |
