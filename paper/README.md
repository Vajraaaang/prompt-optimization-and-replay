# Technical Research Report

This directory contains the standalone technical research report (**Independent Technical Report — Unreviewed Preprint**):

- [`technical_report.pdf`](technical_report.pdf): Typeset PDF report embedding all publication vector figures and verified quantitative tables (reproducibly generated from `figures/data/verified_metrics.json` via [`build_report.py`](build_report.py)).
- [`main.tex`](main.tex), [`references.bib`](references.bib), [`appendices/proof_details.tex`](appendices/proof_details.tex), and [`appendices/experimental_protocol.tex`](appendices/experimental_protocol.tex): Editable LaTeX manuscript sources ready for compilation with `pdflatex`/`latexmk` + `bibtex` (note: a local TeX distribution was not installed on the build host, so `technical_report.pdf` was compiled via the reproducible HTML5/CSS Paged Media print pipeline in `build_report.py`).

## Rebuilding the Typeset PDF

```bash
python3 -B paper/build_report.py
```

Or with TeX Live installed:

```bash
cd paper && latexmk -pdf main.tex
```
