# Experimental Design and Operational Status (`isolated-replay-1`)

> **Important Status Notice:** The empirical LLM collection campaign was intentionally stopped after completing panel **C1** (480 ARC-Challenge questions) and verifying the **C2** midpoint (128 of 256 CommonsenseQA questions). All protected outcomes remain **masked and unopened**. No confirmatory statistical analysis has been executed, and **no empirical performance claims** are made from collection progress.

## Overview

To evaluate whether exact prepaid adaptive replay (`Ten`, Cap-35) reduces **expected sampled output-token cost** on real language-model workloads while delivering observable within-label completion diversity, a prospective local experimental protocol (`isolated-replay-1`) was frozen prior to downloading protected test splits or launching GPU inference.

| Panel Code | Phase | Role | Model Checkpoint (License) | Dataset Split (License) | Eligible Pool | Planned $n$ | Collected $n$ | Operational Status |
|---|---|---|---|---|---:|---:|---:|---|
| **C1** | Confirmation | Primary | `Qwen/Qwen3-4B` (Apache-2.0) | AI2 ARC-Challenge test (CC-BY-SA-4.0) | 1,086 | 480 | **480** | Complete (Outcomes Masked) |
| **C2** | Confirmation | Primary | `HuggingFaceTB/SmolLM2-1.7B-Instruct` (Apache-2.0) | CommonsenseQA test (MIT, unlabeled) | 1,118 | 256 | **128** | Midpoint Verified (Outcomes Masked) |
| **C3** | Confirmation | Primary | `Qwen/Qwen2.5-1.5B-Instruct` (Apache-2.0) | GSM8K main test (MIT) | 1,272 | 192 | 0 | Not Collected |
| **R1** | Replication | Primary | `Qwen/Qwen3-4B` (Apache-2.0) | AI2 ARC-Challenge test (disjoint half) | 1,086 | 480 | 0 | Not Collected |
| **R2** | Replication | Primary | `HuggingFaceTB/SmolLM2-1.7B-Instruct` (Apache-2.0) | CommonsenseQA test (disjoint half) | 1,118 | 256 | 0 | Not Collected |
| **R3** | Replication | Primary | `Qwen/Qwen2.5-1.5B-Instruct` (Apache-2.0) | GSM8K main test (disjoint half) | 1,272 | 192 | 0 | Not Collected |
| **C4** | Confirmation | Transfer | `Qwen/Qwen2.5-1.5B-Instruct` (Apache-2.0) | ARC-Challenge (first 128 of C1) | 1,086 | 128 | 0 | Not Collected |
| **R4** | Replication | Transfer | `Qwen/Qwen2.5-1.5B-Instruct` (Apache-2.0) | ARC-Challenge (first 128 of R1) | 1,086 | 128 | 0 | Not Collected |

![Experimental Protocol and Collection Status](../figures/rendered/fig10_experimental_protocol.svg)

## Directory Contents

- [`protocols/frozen_study_summary.md`](protocols/frozen_study_summary.md): Sanitized summary of the locked experimental design, prompt catalog construction, decoding target, contamination controls, randomization, and masking rules.
- [`protocols/statistical_analysis_plan_summary.md`](protocols/statistical_analysis_plan_summary.md): Formal estimands, anytime-valid finite-sample e-value tests (via Maclaurin's inequality for sampling without replacement), conjunction error budget ($\alpha = 0.046 + 0.002 + 0.002 = 0.05$), diversity witness, and prospective power analysis.
- [`configurations/study_design.json`](configurations/study_design.json): Sanitized machine-readable study specification (panel dimensions, token ceilings, decoding configuration, hardware qualification criteria).
- [`verified_results/certificate_audit.json`](verified_results/certificate_audit.json): Machine-verified exact rational outputs for the mathematical theorems (data-free, CPU-only; no model outcomes).

## Why Protected Outcomes Remain Excluded

Under the frozen protocol, scientific analysis is authorized only after sealing all six primary panels (C1–C3, R1–R3). Because the campaign was halted mid-collection, opening partial outcomes would violate the preregistered stopping rule and risk invalid inference. Raw GPU archives, protected test draws, and masked checkpoints are deliberately excluded from this public repository.
