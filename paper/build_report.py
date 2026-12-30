#!/usr/bin/env python3
"""Build a professionally typeset PDF technical report (paper/technical_report.pdf).

Uses reproducible HTML5/CSS Paged Media matching paper/main.tex and embeds the
verified vector SVG figures directly from figures/rendered/, compiling via
headless Chrome/Chromium. (LaTeX source paper/main.tex is also maintained in
parallel for environments with TeX Live / latexmk installed.)
"""

from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess

HERE = Path(__file__).resolve().parent
REPO = HERE.parent


CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    shutil.which("google-chrome") or "",
    shutil.which("chromium") or "",
    shutil.which("chromium-browser") or "",
]


def find_chrome() -> str:
    for cand in CHROME_CANDIDATES:
        if cand and Path(cand).is_file():
            return cand
    raise RuntimeError("Google Chrome / Chromium not found; cannot compile PDF via headless print.")


def inline_svg(filename: str) -> str:
    raw = (REPO / "figures" / "rendered" / filename).read_text(encoding="utf-8")
    # Strip XML declaration so SVG embeds cleanly inside HTML5
    if raw.startswith("<?xml"):
        raw = raw.split("?>", 1)[1].strip()
    return raw


def build_html(data: dict) -> str:
    frontier_rows = []
    for item in data["frontier"]:
        prem = "0% (exact)" if item["cap"] == 35 else f"+{item['premium_pct']:.4f}%" if item["cap"] == 31 else f"+{item['premium_pct']:.2e}%"
        frontier_rows.append(
            f"<tr><td class='num'><b>{item['cap']}</b></td>"
            f"<td class='num mono'>{item['mean']:.10f}</td>"
            f"<td class='num mono'>{prem}</td>"
            f"<td class='num mono'>{item['variance']:.10f}</td>"
            f"<td class='num mono'>{item['prob_at_cap']:.10f}</td>"
            f"<td class='num mono'>{item['checked_pairs']}</td></tr>"
        )

    baseline_rows = []
    for b in data["baselines"]:
        pref = "&ge;&nbsp;" if b["is_lower_bound"] else ""
        cap_s = str(b["hard_cap"]) if b["hard_cap"] is not None else "&mdash;"
        sav_s = f"{pref}{b['ten_saving_pct']:.2f}%"
        cls = " class='highlight'" if b["category"] in ("optimal", "internal_postlock") else ""
        baseline_rows.append(
            f"<tr{cls}><td>{b['name']}</td>"
            f"<td class='num mono'>{pref}{b['expected_purchases']:.4f}</td>"
            f"<td class='num mono'>{cap_s}</td>"
            f"<td class='num mono'>{sav_s}</td>"
            f"<td>{b['notes']}</td></tr>"
        )

    panel_rows = []
    for p in data["collection_status"]["panels"]:
        panel_rows.append(
            f"<tr><td class='mono'><b>{p['code']}</b></td>"
            f"<td>{p['phase']} ({p['role']})</td>"
            f"<td>{p['task']}</td>"
            f"<td class='mono'>{p['model']}</td>"
            f"<td class='num mono'>{p['collected_n']} / {p['planned_n']}</td>"
            f"<td>{p['status']}</td></tr>"
        )

    sadjoli_rows = []
    for r in data["sadjoli_2025"]["instruction_only_tau"]:
        sadjoli_rows.append(
            f"<tr><td>{r['dataset']}</td><td>{r['domain']}</td>"
            f"<td class='num mono'>{r['tau']:+.5f}</td></tr>"
        )

    html = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>Prompt Optimization Under Limited Model Access: Exact Adaptive Replay with Finite Response Inventories</title>
<style>
  @page {
    size: A4;
    margin: 21mm 20mm 22mm 20mm;
    @top-left {
      content: "PROMPT OPTIMIZATION UNDER LIMITED MODEL ACCESS";
      font-family: 'Helvetica Neue', Arial, sans-serif;
      font-size: 7.5pt;
      letter-spacing: 0.08em;
      color: #666677;
    }
    @top-right {
      content: "INDEPENDENT TECHNICAL REPORT (PREPRINT)";
      font-family: 'Helvetica Neue', Arial, sans-serif;
      font-size: 7.5pt;
      letter-spacing: 0.06em;
      color: #666677;
    }
    @bottom-center {
      content: counter(page);
      font-family: 'SF Mono', Menlo, monospace;
      font-size: 8.5pt;
      color: #444455;
    }
  }
  @page :first {
    @top-left { content: none; }
    @top-right { content: none; }
  }
  body {
    font-family: 'Georgia', 'Times New Roman', serif;
    font-size: 10pt;
    line-height: 1.52;
    color: #14141A;
    margin: 0;
  }
  .banner {
    font-family: 'SF Mono', Menlo, monospace;
    font-size: 8pt;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #5040D4;
    border-top: 2px solid #14141A;
    border-bottom: 1px solid #C4C4D2;
    padding: 6px 0;
    margin-bottom: 16px;
    display: flex;
    justify-content: space-between;
  }
  h1.title {
    font-family: 'Helvetica Neue', Inter, Arial, sans-serif;
    font-size: 19pt;
    line-height: 1.22;
    font-weight: 700;
    letter-spacing: -0.02em;
    margin: 0 0 6px 0;
    color: #111116;
  }
  .subtitle {
    font-family: 'Helvetica Neue', Inter, Arial, sans-serif;
    font-size: 11.5pt;
    font-weight: 400;
    color: #4A4A5C;
    margin: 0 0 14px 0;
  }
  .meta {
    font-family: 'Helvetica Neue', Arial, sans-serif;
    font-size: 9pt;
    color: #5A5A6C;
    margin-bottom: 16px;
  }
  .abstract {
    background: #F4F4F8;
    border-left: 3px solid #7666F5;
    padding: 11px 14px;
    margin: 0 0 18px 0;
    font-size: 9.4pt;
    line-height: 1.48;
  }
  .abstract-label {
    font-family: 'Helvetica Neue', Arial, sans-serif;
    font-size: 8.2pt;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #5040D4;
    margin-bottom: 4px;
  }
  .status-box {
    background: #FDF6F4;
    border: 1px solid #E34D2B;
    padding: 9px 13px;
    margin: 10px 0 16px 0;
    font-family: 'Helvetica Neue', Arial, sans-serif;
    font-size: 8.8pt;
    line-height: 1.45;
  }
  h2 {
    font-family: 'Helvetica Neue', Inter, Arial, sans-serif;
    font-size: 12.5pt;
    font-weight: 700;
    color: #111116;
    border-bottom: 1px solid #D0D0DC;
    padding-bottom: 3px;
    margin: 18px 0 8px 0;
    page-break-after: avoid;
  }
  h3 {
    font-family: 'Helvetica Neue', Inter, Arial, sans-serif;
    font-size: 10.3pt;
    font-weight: 700;
    color: #2B2B38;
    margin: 12px 0 5px 0;
    page-break-after: avoid;
  }
  p { margin: 0 0 8px 0; text-align: justify; }
  ul, ol { margin: 4px 0 10px 0; padding-left: 20px; }
  li { margin-bottom: 4px; }
  .eq {
    font-family: 'Georgia', serif;
    font-style: italic;
    text-align: center;
    background: #F8F8FB;
    border: 1px solid #E2E2EC;
    padding: 7px 12px;
    margin: 9px 0;
    font-size: 10.2pt;
    page-break-inside: avoid;
  }
  .eq .rm { font-style: normal; }
  .theorem {
    border: 1px solid #C8C6E8;
    background: #FAFAFE;
    padding: 9px 12px;
    margin: 10px 0;
    page-break-inside: avoid;
  }
  .theorem-title {
    font-family: 'Helvetica Neue', Arial, sans-serif;
    font-weight: 700;
    font-size: 9.5pt;
    color: #5040D4;
    margin-bottom: 3px;
  }
  .proof-label {
    font-style: italic;
    font-weight: 700;
  }
  .mono, code {
    font-family: 'SF Mono', Menlo, Consolas, monospace;
    font-size: 8.6pt;
  }
  pre {
    font-family: 'SF Mono', Menlo, Consolas, monospace;
    font-size: 8.0pt;
    line-height: 1.42;
    background: #F4F4F8;
    border: 1px solid #D4D4E0;
    padding: 9px 11px;
    overflow-x: hidden;
    white-space: pre-wrap;
    page-break-inside: avoid;
  }
  table {
    width: 100%;
    border-collapse: collapse;
    margin: 10px 0 12px 0;
    font-family: 'Helvetica Neue', Arial, sans-serif;
    font-size: 8.3pt;
    page-break-inside: avoid;
  }
  th {
    background: #14141A;
    color: #FFFFFF;
    font-weight: 600;
    text-align: left;
    padding: 5px 6px;
  }
  td {
    border-bottom: 1px solid #DCDCE6;
    padding: 4.5px 6px;
    vertical-align: top;
  }
  td.num, th.num { text-align: right; }
  tr.highlight td { background: #F1EFFD; font-weight: 600; }
  figure {
    margin: 12px 0 14px 0;
    page-break-inside: avoid;
  }
  figure svg {
    width: 100%;
    height: auto;
    display: block;
  }
  figcaption {
    font-family: 'Helvetica Neue', Arial, sans-serif;
    font-size: 8.3pt;
    color: #4A4A5C;
    margin-top: 5px;
    line-height: 1.4;
  }
  .refs {
    font-size: 8.6pt;
    line-height: 1.44;
  }
  .refs li { margin-bottom: 5px; }
  .page-break { page-break-before: always; }
</style>
</head>
<body>

<div class="banner">
  <span>INDEPENDENT TECHNICAL REPORT &middot; UNREVIEWED RESEARCH PREPRINT</span>
  <span>DECEMBER 30, 2026 &middot; v0.1.0</span>
</div>

<h1 class="title">Prompt Optimization Under Limited Model Access:<br/>Exact Adaptive Replay with Finite Response Inventories</h1>
<div class="subtitle">Adaptive Evaluation, Exact Stochastic Replay, and the Economics of Language Model Inference</div>
<div class="meta">
  <strong>Author:</strong> Vajraang Padisetti &nbsp;&middot;&nbsp;
  <strong>Repository:</strong> <a href="https://github.com/Vajraaaang/prompt-optimization-and-replay"><code>github.com/Vajraaaang/prompt-optimization-and-replay</code></a> &nbsp;&middot;&nbsp;
  <strong>Notice:</strong> Independent preprint; not peer-reviewed; no institutional affiliation implied.
</div>

<div class="abstract">
  <div class="abstract-label">Abstract</div>
  Evaluating language models with static prompt templates can distort model rankings once per-model prompt optimization is applied (Sadjoli et al., ACL 2025). Optimizing and comparing prompts under stochastic decoding multiplies inference demand and raises a central mathematical and systems question when model access is costly, rate-limited, or temporary: <em>how many stochastic completions must be purchased in advance during a finite model-access window to support arbitrary future adaptive evaluation policies while preserving the exact joint probability distribution of live model interaction?</em> We solve this exact adaptive replay problem for a concrete finite-access contract: <i>Q</i> = 20 fixed prompt configurations, up to <i>K</i> = 10 adaptive turns per isolated trajectory, and per-label request probability capped at 0.1, with zero live calls, logits, or cross-label response synthesis permitted after acquisition. We prove that the minimum expected prepaid inventory is <code>742,270,019 / 25,000,000 = 29.69080076</code> complete responses (compared to 200 under exhaustive no-miss provisioning), identify an algebraic Turn-1 obstruction (<code>&minus;19,360 / 9<sup>9</sup></code>) explaining why single-step marginal reservations fail, and construct a zero-dependency causal reader certified in exact rational arithmetic across 157 integer transport tables. We characterize the exact hard-budget frontier (cap &le; 30 infeasible; cap 31 minimum feasible at 29.7316; cap 35 minimum cap preserving the exact optimum and minimum variance 0.518461), report honest comparisons against strong challengers (including post-lock <code>Wildcard</code> at 30.30, a 2.01% gap, and an independent reconstruction tying at 29.69), and prove sharp bounds on shared-bank cross-client dependence (TV &ge; 0.8264). A prospectively locked empirical LLM study (<code>isolated-replay-1</code>) was stopped after collecting 480 ARC-Challenge items (C1) and a verified 128-item CommonsenseQA midpoint (C2) with all protected outcomes masked; accordingly, no empirical claims of real-world token or wall-clock savings are made.
</div>

<div class="status-box">
  <strong>Scope &amp; Epistemic Status:</strong> Every mathematical theorem, rational certificate, hard-cap bound, and baseline table in Sections 5&ndash;9 is proved analytically and verified in exact Python integer/<code>Fraction</code> arithmetic on CPU. The empirical GPU campaign (<code>isolated-replay-1</code>) was halted mid-collection with protected outcomes unopened; Section 10 documents the frozen methodology and verified collection counts strictly as operational status.
</div>

<h2>1. Introduction</h2>
<p>Standard large language model (LLM) benchmarks apply a single static prompt template uniformly across all evaluated checkpoints. While convenient for model-centric benchmarking, static evaluation diverges from application-centric engineering, where prompts (instructions, output schemas, and few-shot exemplars) are optimized separately for each model. Sadjoli et al. (2025, ACL Industry Track; arXiv:2604.27637) demonstrated that per-model prompt optimization substantially alters model leaderboards across both public academic benchmarks and enterprise tasks.</p>
<p>Replacing one static prompt evaluation with per-model prompt search multiplies inference consumption and exposes three coupled challenges: (1) stochastic decoding creates estimation variance and adaptive selection bias (the winner's curse); (2) autoregressive decoding is memory-bandwidth-bound across repeated draws; and (3) model access is often expensive, quota-constrained, or temporary due to API deprecation or finite GPU leases. Once model access expires, re-running a new adaptive prompt-selection policy normally becomes impossible unless responses were acquired in advance.</p>
<p>This report studies two tightly linked questions: broadly, how to evaluate prompts under stochasticity and finite inference budgets; and mathematically, how many stochastic completions must be prepaid during a finite access window to support arbitrary future adaptive policies over a fixed prompt catalog while preserving the <em>exact joint distribution</em> of live model transcripts.</p>

<h2>2. Research Motivation and Intellectual Lineage</h2>
<p>Our motivation builds directly on Sadjoli, Siefken, Ghosh, Mai, and Dahlmeier (2025), <em>Optimization before Evaluation: Evaluation with Unoptimized Prompts Can be Misleading</em> (ACL 2025 Industry Track, pp. 619&ndash;638; DOI 10.18653/v1/2025.acl-industry.44). Testing five production 2024 models (Models A&ndash;E) with TextGrad (instruction-only) and DSPy MIPRO (instruction-with-exemplars) using GPT-4o as critic, Sadjoli et al. found a mean Kendall's &tau; of only <strong>0.23446</strong> across eight tasks for instruction-only optimization (Table 1) and <strong>0.36486</strong> across three public tasks for instruction-with-exemplars.</p>

<table>
  <thead>
    <tr><th>Dataset (Sadjoli et al., ACL 2025 Table 1)</th><th>Domain</th><th class="num">Instruction-Only Kendall's &tau;</th></tr>
  </thead>
  <tbody>
    __SADJOLI_ROWS__
    <tr class="highlight"><td>Mean across all 8 evaluated tasks</td><td>Combined</td><td class="num mono">+0.23446</td></tr>
  </tbody>
</table>

<p>Crucially, Sadjoli et al. highlighted limitations left open by their study: they did not run repeated optimization trials to quantify stochastic variance, per-model prompt search multiplies inference calls across training and validation sets, prompt optimization occasionally degrades performance when over-constraining strong models or confusing exemplar delimiters (their Appendix D), and anonymized closed models hinder reproducibility. Those gaps motivate the conceptual progression depicted in Figure 1: moving from static evaluation and prompt optimization to finite budgets, adaptive sequential policies, restricted model access, precomputed stochastic inventories, and exact adaptive replay. Sadjoli et al. motivated the starting problem; all replay theory, constructions, and protocols herein are independent work.</p>

<figure>
  __SVG_fig01_research_progression.svg__
  <figcaption><strong>Figure 1.</strong> Conceptual progression from static prompt evaluation (Sadjoli et al., 2025) to exact prepaid adaptive replay under finite model access.</figcaption>
</figure>

<h2>3. Related Work and Novelty Boundaries</h2>
<p><strong>Prompt optimization and adaptive evaluation.</strong> Automatic prompt optimization includes textual feedback descent (Pryzant et al., 2023; Yuksekgonul et al., 2025), LLM-as-optimizer search (Yang et al., 2024), and joint instruction/exemplar compilation (Khattab et al., 2024; Opsahl-Ong et al., 2024). Few-shot demonstration order strongly impacts accuracy (Lu et al., 2022), motivating our 20-label catalog of ordered demonstration pairs. Adaptive stopping (Aggarwal et al., 2023; Huang et al., 2026), active model ranking (Dossou &amp; Cheung, 2026), rare-error importance sampling (Kim et al., 2026), and linear feedback reduction (Zhang et al., 2026) optimize known scalar estimands or live policies rather than serving arbitrary unseen raw-text transcripts offline.</p>
<p><strong>Stochastic caching and off-policy replay.</strong> Slot-indexed caches such as Cache Saver (Potamitis et al., 2025), Mnimi (Dai et al., 2025), and Copula (Sun et al., 2026) preserve per-namespace freshness by advancing per-prompt cursors, calling the live backend on misses or failing offline; when label draws do not depend on inventory and misses are forbidden offline, every prompt requires 10 entries (200 total). Logged bandit replay (Li et al., 2011; Dud&iacute;k et al., 2012; Block et al., 2022) thins uniform logs at acceptance rate 1/2 here, leaving positive exhaustion probability for any finite i.i.d. log. Shared arm stacks (Meng et al., 2026), shared ranks (Sun &amp; Li, 2026), and tree-coupled sharing (Wen, 2026) coordinate known policies while the environment remains online.</p>
<p><strong>Channel simulation, transport, and priority collisions.</strong> The one-step hitting list of size 11 is established by Cubitt et al. (2011); the hypergeometric miss curve appears in Oufkir et al. (2024); and permutation-prefix list couplings appear in Ding et al. (2026). Composing these yields our <code>Cubitt&ndash;Ding List</code> reduction costing <code>8321/225 &approx; 36.9822</code> responses in <i>O(q)</i> per step. General adapted/multicausal transport (Eckstein &amp; Pammer, 2024; Acciaio et al., 2025), causal response trees (Maniches, 2026), stochastic relations (Leskel&auml;, 2010), and common-image couplings (Crane et al., 2026) establish the underlying mathematical tools. Notably, encoding all C(20,10)<sup>10</sup> menu strings into the latent-set LP of Exact Frontier Coupling (Anonymous, ICLR 2027 submission, Eq. 13) represents our exact optimum <i>V</i><sup>*</sup> abstractly, ruling out broad priority claims for LP formulation; however, that synthetic frontier has ~4.63 &times; 10<sup>62</sup> keys and cannot be executed, while imposing literal stepwise joint-history conditioning over rounds 1&ndash;2 forces &ge; 32.4561 purchases. Our narrowest defensible contribution is therefore the sharp (20, 10) characterization, the <i>h</i> = 9 obstruction and repair, the 157-table certified compiler, and the exact hard-budget frontier.</p>

<h2>4. Problem Formulation and Transformer Inference Economics</h2>
<p>Let <i>x</i> &sim; <i>D</i> be an input, <i>p</i> &isin; <i>P</i> a prompt configuration, <i>M</i> a fixed model and decoding rule, <i>Y</i> &sim; <i>P<sub>M</sub></i>(&middot; | <i>x</i>, <i>p</i>) a stochastic completion, and <i>r</i>(<i>x</i>, <i>Y</i>) a reward. True expected utility is <i>J</i>(<i>p</i>) = E<sub><i>x</i>,<i>Y</i></sub>[<i>r</i>(<i>x</i>, <i>Y</i>)], with objective <i>p</i><sup>*</sup> &isin; arg max<sub><i>p</i>&isin;<i>P</i></sub> <i>J</i>(<i>p</i>) subject to &Sigma;<sub><i>t</i>=1..<i>T</i></sub> <i>c</i>(<i>x<sub>t</sub></i>, <i>p<sub>t</sub></i>, <i>Y<sub>t</sub></i>) &le; <i>B</i>. Empirical averages <i>J&#770;</i>(<i>p</i>) mix between-question and within-prompt decoding variance, inducing adaptive selection bias (the winner's curse). We note explicitly that Bayesian optimization over <i>J</i>(<i>p</i>) is treated as related work and not implemented here; Bayesian conditioning inside our replay algorithm operates exclusively over the hidden prepaid inventory state.</p>
<p>Physically, transformer prefill processes <i>L</i><sub>in</sub> tokens in parallel (compute-bound, <i>O</i>(<i>L</i><sub>layers</sub> <i>L</i><sub>in</sub><sup>2</sup> <i>d</i><sub>model</sub>) attention plus weight projections), whereas autoregressive decoding streams <i>P b<sub>w</sub></i> + <i>B</i><sub>batch</sub> &middot; 2<i>L</i><sub>layers</sub> <i>n<sub>kv</sub></i> <i>d<sub>h</sub></i> (<i>L</i><sub>in</sub> + <i>t</i>) <i>b<sub>kv</sub></i> bytes per token from HBM (memory-bandwidth-bound). Even with shared prefix KV caching across repeated draws at a prompt, stochastic completions require separate decode passes once sampled tokens diverge. Crucially, reducing expected complete response counts does <em>not</em> guarantee proportional wall-clock or monetary savings when prompt output lengths vary strongly, when prefill dominates short-output tasks (since every prompt requires <i>C<sub>i</sub></i> &ge; 1 prefill), or when batch utilization changes.</p>

<figure>
  __SVG_fig02_prompt_opt_uncertainty.svg__
  <figcaption><strong>Figure 2.</strong> Published rank distortion after prompt optimization (Sadjoli et al., ACL 2025, left) and conceptual schematic of stochastic prompt estimation under finite evaluation budgets (right, illustrative only).</figcaption>
</figure>

<h2>5. Formal Replay Contract and Optimization Objectives</h2>
<p>Fix one question and <i>Q</i> = 20 fixed prompt labels [20] = {0, &hellip;, 19}, each specifying a black-box completion distribution <i>P<sub>i</sub></i> over strings. During the online acquisition window, an organizer draws a hidden capacity vector <i>C</i> = (<i>C</i><sub>0</sub>, &hellip;, <i>C</i><sub>19</sub>) from a public distribution &mu; and purchases <i>C<sub>i</sub></i> independent completions <i>Y</i><sub><i>i</i>,0</sub>, &hellip;, <i>Y</i><sub><i>i</i>,<i>C<sub>i</sub></i>&minus;1</sub> &sim; <i>P<sub>i</sub></i> without consulting response strings. Model access then terminates permanently.</p>
<p>Offline, an isolated adaptive client <i>A</i> makes up to <i>K</i> = 10 turns (or stops early). Given visible transcript history <i>H</i><sub><i>t</i>&minus;1</sub> = ((<i>I</i><sub>1</sub>, <i>Y</i><sub>1</sub>), &hellip;, (<i>I</i><sub><i>t</i>&minus;1</sub>, <i>Y</i><sub><i>t</i>&minus;1</sub>)), <i>A</i> submits any distribution <i>q<sub>t</sub></i>(&middot; | <i>H</i><sub><i>t</i>&minus;1</sub>) in the capped simplex:</p>
<div class="eq">
  <i>q<sub>t</sub></i>(<i>i</i> | <i>H</i><sub><i>t</i>&minus;1</sub>) &ge; 0, &nbsp;&nbsp;&nbsp; &Sigma;<sub><i>i</i>=0..19</sub> <i>q<sub>t</sub></i>(<i>i</i> | <i>H</i><sub><i>t</i>&minus;1</sub>) = 1, &nbsp;&nbsp;&nbsp; max<sub><i>i</i></sub> <i>q<sub>t</sub></i>(<i>i</i> | <i>H</i><sub><i>t</i>&minus;1</sub>) &le; 0.1.
</div>
<p>A causal reader <i>R</i>—seeing only <i>q<sub>t</sub></i>, its remaining private state, and fresh private coins &omega;<sub><i>R</i></sub>—selects a label <i>I<sub>t</sub></i> with prior trajectory usage <i>u<sub>t</sub></i>(<i>I<sub>t</sub></i>) &lt; <i>C<sub>I<sub>t</sub></sub></i> and emits (<i>I<sub>t</sub></i>, <i>Y</i><sub><i>I<sub>t</sub></i>, <i>u<sub>t</sub></i>(<i>I<sub>t</sub></i>)</sub>). Exactness requires full-transcript distributional equality for every black-box completion family {<i>P<sub>i</sub></i>} and every admissible adaptive client <i>A</i>:</p>
<div class="eq">
  <span class="rm">Law</span>(<i>T</i><sub>replay</sub>(<i>A</i>)) &nbsp;=&nbsp; <span class="rm">Law</span>(<i>T</i><sub>live</sub>(<i>A</i>)),
</div>
<p>averaged jointly over hidden archive capacities <i>C</i> &sim; &mu;, independent tapes, fresh reader coins, and client coins. Under equal unit response prices, we distinguish four separate objectives: unconstrained minimum expected stock <i>V</i><sup>*</sup> = inf E[&Sigma; <i>C<sub>i</sub></i>], minimum feasible hard cap <i>B</i><sub>min</sub> = min{<i>B</i> : &Sigma; <i>C<sub>i</sub></i> &le; <i>B</i> a.s.}, hard-cap constrained optimum <i>V</i><sup>*</sup>(<i>B</i>), and convex-order minimum dispersion (variance) among plans attaining <i>V</i><sup>*</sup>(<i>B</i>).</p>

<figure>
  __SVG_fig03_live_vs_replay.svg__
  <figcaption><strong>Figure 3.</strong> Direct live model interaction versus prepaid private archive replay across the irreversible model-access boundary.</figcaption>
</figure>

<h2>6. Causal Replay Algorithm</h2>
<p>At each turn, exact integer weights <i>w<sub>i</sub></i> (10 max <i>w<sub>i</sub></i> &le; <i>W</i> = &Sigma; <i>w<sub>i</sub></i>) are reduced to a 10-element subset <i>S</i> with inclusion probabilities 10<i>w<sub>i</sub></i>/<i>W</i> via a single uniform integer phase <i>z</i> &isin; {0, &hellip;, <i>W</i>&minus;1} stepped by <i>W</i> across contiguous intervals of length 10<i>w<sub>i</sub></i> on [0, 10<i>W</i>). Let <i>D</i> be the set of labels emitted so far, <i>h</i> the remaining turns, and <i>s</i> = 10 &minus; |<i>D</i>| the blank bins.</p>
<p>For every ordinary turn (<i>h</i> &le; 8), the reader preserves a clean posterior invariant over virtual remaining credits <i>z<sub>i</sub></i> &le; <i>C<sub>i</sub></i> &minus; <i>u<sub>i</sub></i>: (1) seen-label credits <i>z<sub>D</sub></i> follow the named-bin counts of <i>h</i> fair throws across |<i>D</i>| named bins and <i>s</i> blanks; (2) conditional on <i>a</i> = <i>h</i> &minus; &Sigma;<sub><i>i</i>&isin;<i>D</i></sub> <i>z<sub>i</sub></i>, the 10 + <i>s</i> unused labels follow a uniformly permuted histogram from certificate table (<i>s</i>, <i>a</i>). Seen labels in <i>P</i> = <i>D</i> &cap; <i>S</i> win with size-biased probabilities <i>z<sub>i</sub></i>/<i>h</i> (restoring the <i>h</i>&minus;1 invariant upon decrement). On the fresh branch (<i>m</i> = <i>h</i> &minus; &Sigma;<sub><i>i</i>&isin;<i>P</i></sub> <i>z<sub>i</sub></i> &ge; 2), the reader sorts omitted-old (<i>G</i>), fresh-menu (<i>F</i>), and outside-idle (<i>U</i>) credits ascending with fresh uniform tie-breaking and samples a coordinatewise nonincreasing tagged successor (<i>y</i>, tag) (<i>y</i> &le; <i>x</i>) from precompiled integer wheel <code>plan.tables[s, m, g][x]</code>.</p>
<p>At Turn 2 (<i>h</i> = 9), naive Bin(9, 0.1) reservation fails algebraically (Theorem 2). Instead, Turn 1 targets a special joint table <code>(&minus;1, 0)</code> reducing the mass at <i>x</i> = 0 from 0.387420489 to &approx; 0.350477138 (shifting ~0.03694 to <i>x</i> = 1), and Turn 2 jointly transports label <i>i</i><sub>1</sub> (kept in its own singleton group) together with the 19 unused labels across both <i>g</i> &isin; {0, 1} to restore the ordinary invariant at <i>h</i> = 8.</p>

<figure>
  __SVG_fig04_adaptive_decision_tree.svg__
  <figcaption><strong>Figure 4.</strong> Adaptive history-dependent branching and why naive Bin(9, 0.1) first-step reservation fails with probability &minus;19,360/9<sup>9</sup>, repaired by the special <i>h</i> = 9 joint transition.</figcaption>
</figure>

<figure>
  __SVG_fig06_mathematical_mechanism.svg__
  <figcaption><strong>Figure 6.</strong> Four-stage mathematical mechanism of exact causal replay: systematic 10-set projection, orbit symmetry with uniform tie-breaking, monotone integer flow, and posterior induction.</figcaption>
</figure>

<h2>7. Theoretical Analysis</h2>

<div class="theorem">
  <div class="theorem-title">Theorem 1 (Exact Minimum Expected Inventory, Q = 20, K = 10)</div>
  Under the isolated adaptive replay contract with equal unit prices and max<sub><i>i</i></sub> <i>q<sub>t</sub></i>(<i>i</i>) &le; 0.1, the minimum expected number of complete prepaid responses is
  <div class="eq">
    <i>V</i><sup>*</sup> &nbsp;=&nbsp; 20 + 7.995253376 + 1.695547384 &nbsp;=&nbsp; <sup>742,270,019</sup>&frasl;<sub>25,000,000</sub> &nbsp;=&nbsp; 29.69080076,
  </div>
  attained by the compiled Cap-35 and Cap-36 causal readers.
</div>
<p><span class="proof-label">Proof outline.</span> Clip capacities at 10 and let <i>R<sub>t</sub></i> = #{<i>i</i> : <i>C<sub>i</sub></i> &ge; <i>t</i>}. Intersecting the C(20, 10) constant-menu feasibility events forces &Sigma;<sub><i>i</i>&isin;<i>S</i></sub> <i>C<sub>i</sub></i> &ge; 10 a.s., whence &Sigma; <i>C<sub>i</sub></i> &ge; 20 + &Sigma;<sub><i>t</i>=2..10</sub> min(10, <i>R<sub>t</sub></i>). Averaging constant-menu tests over a uniform random 10-set gives E[<i>f</i>(<i>R</i><sub>2</sub>)] &ge; 1 &minus; 10!/10<sup>10</sup> for <i>f</i>(<i>j</i>) = 1 &minus; C(20&minus;<i>j</i>, 10)/C(20, 10); concavity supports min(10, <i>j</i>) by its secant through <i>j</i> &isin; {7, 8}, giving E[min(10, <i>R</i><sub>2</sub>)] &ge; 7.995253376. For <i>t</i> &ge; 3, conditional expected demand inside the menu is bounded by both <i>R<sub>t</sub></i>/2 and &lfloor;10/<i>t</i>&rfloor; &le; 3 &lt; 5, hence &le; min(<i>R<sub>t</sub></i>, 10)/2; summing 20 P(Bin(10, 0.1) &ge; <i>t</i>) over <i>t</i> &ge; 3 yields 1.695547384. Attainability follows by inductive orbit lifting and exact rational verification of all 157 transition tables. &#9633;</p>

<div class="theorem">
  <div class="theorem-title">Theorem 2 (First-Step Obstruction and First-Reservation Inequality)</div>
  Reserving exact virtual credit <i>Z</i> &sim; Bin(9, 0.1) after Turn 1 with exchangeable unused high-credit (&ge; 3) indicators on {<i>Z</i> = 0} forces the global zero-high probability among the 19 unused labels to equal <code>&minus;19,360 / 9<sup>9</sup> &approx; &minus;4.997 &times; 10<sup>&minus;5</sup> &lt; 0</code>. For any exact reader with excess zero-repeat reservation &epsilon; = P(<i>X</i> = 0, <i>Z</i> &gt; 0) and hypergeometric-mixture TV distance &rho; on {<i>Z</i> = 0},
  <div class="eq">
    (E[<i>T</i>] &minus; 29.69080076) / 2 &nbsp;+&nbsp; (6 / 19)&epsilon; &nbsp;+&nbsp; &rho; &nbsp;&ge;&nbsp; 693 / 296,875,000.
  </div>
</div>

<div class="theorem">
  <div class="theorem-title">Theorem 3 (Hard-Budget Frontier and Dispersion Optima)</div>
  Under an almost-sure hard cap <i>T</i> = &Sigma; <i>C<sub>i</sub></i> &le; <i>B</i>: (1) <i>B</i> &le; 30 is infeasible with worst-client TV error &ge; <code>154,314,013 / 2,011,225,000,000 &approx; 7.673 &times; 10<sup>&minus;5</sup></code>; (2) <i>B</i> = 31 is the minimum feasible cap with exact minimum mean 29.731622762 (+0.1375%); (3) <i>B</i> = 35 is the smallest cap preserving <i>V</i><sup>*</sup>, minimizing E[&phi;(<i>T</i>)] for every convex &phi; with sharp variance 0.5184605299834224 inside the sharp unrestricted mean-optimal variance range [0.5184605300, 0.5497203220].
</div>

<div class="theorem">
  <div class="theorem-title">Theorem 4 (Shared-Bank Cross-Client Dependence)</div>
  Running two isolated 10-turn reads on the same fixed 10-menu over one shared mean-optimal bank forces <code>TV &ge; 0.82643637</code> and <code>I(T<sub>1</sub>; T<sub>2</sub>) &ge; 4.1361 bits</code> relative to two independent live runs (and <code>TV &ge; 0.53041688</code> on independent random fixed 10-menus). Requiring two independently randomized reset sessions on one bank to yield product law unconditionally forces all 200 purchases.
</div>

<h2>8. Computational Verification and Quantitative Results</h2>
<p>Every certificate is verified independently of the integer-flow compiler in exact Python <code>Fraction</code> arithmetic (<code>verification/scripts/verify_theory.py</code>, <code>verify_hard_cap.py</code>, <code>verify_baselines.py</code>, and <code>verify_small_exhaustive.py</code>). Auditing Cap-35 (157 tables, 14,253 rows, 29,925 positive moves) takes 1.86&thinsp;s on CPU; Cap-36 (157 tables, 15,461 rows, 299,295,981 labelled source configurations, 32,193 moves) takes 2.19&thinsp;s. Exhaustive enumeration over every hidden stock and coin confirms exact trajectory-law equality on adaptive (4, 2, 2) and (6, 3, 3) instances.</p>

<figure>
  __SVG_fig05_response_inventory.svg__
  <figcaption><strong>Figure 5.</strong> Realized Cap-35 prepaid inventory (bank seed 11, T = 30 / 200) serving an adaptive 10-turn trajectory (session seed 17) with strictly unused slot consumption (including 3 distinct slots on label 11).</figcaption>
</figure>

<table>
  <thead>
    <tr><th class="num">Hard Cap <i>B</i></th><th class="num">Exact Minimum Mean <i>V</i><sup>*</sup>(<i>B</i>)</th><th class="num">Premium vs. <i>V</i><sup>*</sup></th><th class="num">Minimum Variance</th><th class="num">P(<i>T</i> = <i>B</i>)</th><th class="num">Checked Pairs</th></tr>
  </thead>
  <tbody>
    <tr><td class="num"><b>&le; 30</b></td><td class="num mono">Infeasible (TV &ge; 7.67e&minus;5)</td><td class="num mono">&mdash;</td><td class="num mono">&mdash;</td><td class="num mono">&mdash;</td><td class="num mono">148</td></tr>
    __FRONTIER_ROWS__
  </tbody>
</table>

<figure>
  __SVG_fig08_hard_budget_frontier.svg__
  <figcaption><strong>Figure 8.</strong> Exact discrete hard-budget Pareto frontier (left) and realized total PMFs comparing minimum-variance Cap-31 and Cap-35 plans (right).</figcaption>
</figure>

<h2>9. Honest Baseline Comparisons</h2>
<p>Comparing exclusively against exhaustive provisioning (200) masks the strength of published reductions and internal challengers. Table 3 and Figure 7 evaluate all 15 verified comparators on the same equal-price complete-response scale.</p>

<table>
  <thead>
    <tr><th>Method / Class</th><th class="num">Expected Responses</th><th class="num">Cap</th><th class="num">Ten Saving</th><th>Origin &amp; Scope</th></tr>
  </thead>
  <tbody>
    __BASELINE_ROWS__
  </tbody>
</table>

<figure>
  __SVG_fig07_baseline_comparison.svg__
  <figcaption><strong>Figure 7.</strong> Full-scale (0&ndash;200) and detailed competitive-regime (29&ndash;38) baseline comparisons. Post-lock <code>Wildcard</code> reduces Ten's equal-price margin to 2.01%, and <code>Independent Reconstruction</code> ties Ten at 29.6908 (0% gap).</figcaption>
</figure>

<h2>10. Systems Architecture and Prospective Experimental Study</h2>
<p>The reference package <code>prompt_replay</code> (<code>src/prompt_replay/</code>) uses exclusively Python 3.10+ standard-library modules, SHA-256-locked rational certificates, compile-once integer wheels, and an isolated operator callback <code>open_session</code> (Figure 9). To evaluate real-world sampled output-token costs and observable within-label textual diversity, a prospective local protocol (<code>isolated-replay-1</code>) locked three primary confirmation panels (C1&ndash;C3), three disjoint replication panels (R1&ndash;R3), and two paired transfer panels (C4, R4) with distribution-free without-replacement e-value tests (familywise error &alpha; = 0.046 + 0.002 + 0.002 = 0.05).</p>

<figure>
  __SVG_fig09_systems_architecture.svg__
  <figcaption><strong>Figure 9.</strong> Implemented software modules, SHA-256-locked certificates, and three independent verification layers.</figcaption>
</figure>

<table>
  <thead>
    <tr><th>Panel</th><th>Phase &amp; Role</th><th>Dataset</th><th>Model</th><th class="num">Collected / Planned</th><th>Verified Status</th></tr>
  </thead>
  <tbody>
    __PANEL_ROWS__
  </tbody>
</table>

<figure>
  __SVG_fig10_experimental_protocol.svg__
  <figcaption><strong>Figure 10.</strong> Frozen protocol architecture and verified operational collection status: 608 / 2,112 items collected under masking before campaign stop. Protected outcomes remain unopened.</figcaption>
</figure>

<h2>11. Negative Findings, Limitations, and Open Questions</h2>
<ol>
  <li><strong>Rejected speculative-decoding verifiers:</strong> Early multi-draft verification leads collided with existing constructions and lost margins under block verification and BF16 numerical drift, motivating the pivot to offline replay.</li>
  <li><strong>Root-only spread minimization failure:</strong> Pairing <i>R</i><sub>2</sub> = 7 with height-9 stocks while preserving the initial Turn-1 target produced an exact separating flow cut of <code>1 / 34,989,724,224</code>, proving root geometry and intermediate laws must be co-designed.</li>
  <li><strong>Defeat of blanket 5% claims:</strong> Post-lock <code>Wildcard</code> (30.2996, 2.01% gap) and <code>Independent Reconstruction</code> (29.6908, 0% tie) refute any universal 5% margin over distinct or reconstructed optimal causal readers.</li>
  <li><strong>Heterogeneous length limits:</strong> Symmetric allocation certifies &gt; 5% savings against the two-map shared-history class only for length ratios max &mu;<sub><i>i</i></sub> / min &mu;<sub><i>i</i></sub> &lt; 1.34339, with negative lower bounds on high-variance small-model pilots.</li>
  <li><strong>Score-only &amp; multi-session boundaries:</strong> For unknown-menu scalar mean estimation, simple balanced allocation with inverse-variance random-effects weights <i>f</i>(<i>c</i>) = <i>c</i>/(<i>W</i> + <i>Tc</i>) is exact minimax across all estimators, while repeated reads on one optimal bank violate independence (TV &ge; 0.8264).</li>
  <li><strong>Open questions:</strong> Scalable optimal compilation for arbitrary growing (<i>Q</i>, <i>K</i>), asymmetric heterogeneous-price replay, controlled &epsilon;-TV vs. budget frontiers, multi-client independent adaptive replay, and fresh empirical LLM validation.</li>
</ol>

<h2>12. Conclusion</h2>
<p>This report establishes the exact mathematical boundary of prepaid adaptive replay for 20 fixed prompt configurations and up to 10 adaptive turns under a 0.1 concentration cap: exact minimum expected inventory 29.69080076, proof of the Turn-1 algebraic obstruction (&minus;19,360/9<sup>9</sup>) and its joint <i>h</i> = 9 repair, a zero-dependency integer-certified compiler across 157 tables, sharp hard-budget thresholds at Cap 31 and Cap 35, and sharp cross-client dependence bounds (TV &ge; 0.8264). Honest disclosure of strong internal challengers (2.01% vs. <code>Wildcard</code>, 0% tie vs. <code>Independent Reconstruction</code>) and the halted, masked empirical campaign ensures that every conclusion remains strictly bounded by verified evidence.</p>

<h2>References</h2>
<ol class="refs">
  <li>Acciaio, B., Kr&scaron;ek, D., &amp; Pammer, G. (2025). Multicausal Transport: Barycenters and Dynamic Matching. <em>SIAM Journal on Financial Mathematics</em>.</li>
  <li>Aggarwal, P., Madaan, A., Yang, Y., &amp; Mausam. (2023). Let's Sample Step by Step: Adaptive-Consistency for Efficient Reasoning and Coding with LLMs. <em>EMNLP 2023</em>.</li>
  <li>Anonymous. (2026). Exact Frontier Coupling for Adaptive Language Model Policy Evaluation. <em>OpenReview (ICLR 2027 submission, October 2026 public text)</em>.</li>
  <li>Block, A., Dagan, Y., Golowich, N., &amp; Rakhlin, A. (2022). Smoothed Online Learning is as Easy as Statistical Learning. <em>COLT 2022, PMLR 178</em>.</li>
  <li>Corvelo Benz, N., et al. (2026). Evaluation of Large Language Models via Coupled Token Generation. <em>AISTATS 2026, PMLR 300</em>, 2215&ndash;2223.</li>
  <li>Crane, E., Holroyd, A. E., &amp; Russell, E. (2026). Coupling Markov Chains with a Common Image Chain. <em>arXiv:2604.12853</em>.</li>
  <li>Cubitt, T. S., Leung, D., Matthews, W., &amp; Winter, A. (2011). Zero-Error Channel Capacity and Simulation Assisted by Non-Local Correlations. <em>IEEE Trans. Inf. Theory</em>, 57(8), 5509&ndash;5523.</li>
  <li>Dai, et al. (2025). Mnimi: Reproducible and Cost-Efficient Caching for Stochastic LLM Workloads. <em>arXiv:2511.22118</em>.</li>
  <li>Ding, T., Liu, H., Yin, Y., &amp; Zhou, C. (2026). Tight Bounds for Sampling <i>q</i>-Colorings via Coupling from the Past. <em>ICALP 2026, LIPIcs</em>.</li>
  <li>Dossou, B. F. P., &amp; Cheung, J. C. K. (2026). Batch Active Evaluation for Reliable Model Ranking. <em>TMLR</em>.</li>
  <li>Dud&iacute;k, M., Erhan, D., Langford, J., &amp; Li, L. (2012). Sample-Efficient Nonstationary Policy Evaluation for Contextual Bandits. <em>UAI 2012</em>.</li>
  <li>Eckstein, S., &amp; Pammer, G. (2024). Computational Methods for Adapted Optimal Transport. <em>Annals of Applied Probability</em>, 34(1A), 328&ndash;389.</li>
  <li>Huang, J., Ma, W., &amp; Zhou, Z. (2026). Optimal Bayesian Stopping for Efficient Inference of Consistent LLM Answers. <em>ICML 2026</em>.</li>
  <li>Jiang, J., et al. (2025). Representation Consistency for Accurate and Coherent LLM Answer Aggregation. <em>NeurIPS 2025</em>.</li>
  <li>Khattab, O., et al. (2024). DSPy: Compiling Declarative Language Model Calls into State-of-the-Art Pipelines. <em>ICLR 2024</em>.</li>
  <li>Kim, E., Gu, C., Tiwari, V., &amp; Kolter, J. Z. (2026). Measuring Nines of Reliability: Sample-Efficient LLM Evaluation in Saturated GSM Benchmarks. <em>COLM 2026</em>.</li>
  <li>Leskel&auml;, L. (2010). Stochastic Relations of Random Variables and Processes. <em>Journal of Theoretical Probability</em>, 23, 523&ndash;546.</li>
  <li>Li, L., Chu, W., Langford, J., &amp; Wang, X. (2011). Unbiased Offline Evaluation of Contextual-Bandit-Based News Article Recommendation Algorithms. <em>WSDM 2011</em>, 297&ndash;306.</li>
  <li>Lior, G., Habba, E., Levy, S., Caciularu, A., &amp; Stanovsky, G. (2025). ReliableEval: A Recipe for Stochastic LLM Evaluation via Method of Moments. <em>Findings of EMNLP 2025</em>.</li>
  <li>Lu, Y., Bartolo, M., Moore, A., Riedel, S., &amp; Stenetorp, P. (2022). Fantastically Ordered Prompts and Where to Find Them. <em>ACL 2022</em>, 8086&ndash;8098.</li>
  <li>Maniches, S. (2026). The Seed Entropy of Exact Causal Channel Realizations. <em>arXiv:2612.27484</em>.</li>
  <li>Meng, H., Chen, N., &amp; Gao, X. (2026). Design Experiments to Compare Multi-Armed Bandit Algorithms. <em>arXiv:2603.05919</em>.</li>
  <li>Opsahl-Ong, K., et al. (2024). Optimizing Instructions and Demonstrations for Multi-Stage Language Model Programs. <em>EMNLP 2024</em>, 9340&ndash;9366.</li>
  <li>Oufkir, A., Fawzi, O., &amp; Berta, M. (2024). Optimality of Meta-Converse for Channel Simulation. <em>arXiv:2410.08140</em>.</li>
  <li>Potamitis, N., et al. (2025). Cache Saver: A Modular Framework for Efficient, Affordable, and Reproducible LLM Inference. <em>Findings of EMNLP 2025</em>.</li>
  <li>Pryzant, R., et al. (2023). Automatic Prompt Optimization with &ldquo;Gradient Descent&rdquo; and Beam Search. <em>EMNLP 2023</em>, 7957&ndash;7968.</li>
  <li><strong>Sadjoli, N., Siefken, T., Ghosh, A., Mai, Y., &amp; Dahlmeier, D. (2025). Optimization before Evaluation: Evaluation with Unoptimized Prompts Can be Misleading. <em>Proceedings of ACL 2025 (Volume 6: Industry Track)</em>, pp. 619&ndash;638. DOI: 10.18653/v1/2025.acl-industry.44 &middot; arXiv:2604.27637.</strong></li>
  <li>Sun, B., Zheng, H., Chen, B., &amp; Xiao, C. (2026). Copula: Sound Sharing of Stochastic Nodes Across Runs of Agentic Systems. <em>arXiv:2612.00629</em>.</li>
  <li>Sun, H., &amp; Li, G. (2026). Sharing Random Ranks for Label-Efficient Evaluation of Neural Networks. <em>arXiv:2612.20624</em>.</li>
  <li>Wen, Y. (2026). Fast A/B/n Testing: Exact Multi-Policy Comparison via Tree-Coupled Feedback Sharing. <em>arXiv:2608.12831</em>.</li>
  <li>Yang, C., et al. (2024). Large Language Models as Optimizers. <em>ICLR 2024</em>.</li>
  <li>Yuksekgonul, M., et al. (2025). Optimizing Generative AI by Backpropagating Language Model Feedback. <em>Nature</em>, 639, 609&ndash;616.</li>
  <li>Zhang, H., et al. (2026). Scoring What Matters: Exact Feedback Reduction for Language Model Comparison. <em>arXiv:2611.31931</em>.</li>
</ol>

<div class="page-break"></div>
<h2>Appendix A. Technical Proof Summary &amp; Reproducible Verification Commands</h2>
<p>All rational theorems in this report are independently reproducible on CPU with Python 3.10+ standard library only (no GPU, no API keys, no floating-point solvers):</p>
<pre># 1. Verify SHA-256 digests of all 7 rational certificates
(cd src/prompt_replay/certificates &amp;&amp; shasum -a 256 -c ../../../verification/certificates/SHA256SUMS.txt)

# 2. Labelled-mass proof audit (157 tables, 299.3M labelled source states on Cap-36; 14,253 rows on Cap-35)
python3 -B verification/scripts/verify_theory.py

# 3. Finite hard-budget converse (Cap &lt;= 30 infeasible; Caps 31..35 exact; sharp variance &amp; tail bounds)
python3 -B verification/scripts/verify_hard_cap.py

# 4. Exact rational baselines &amp; exhaustive small-horizon adaptive trajectory verification
python3 -B verification/scripts/verify_baselines.py
python3 -B verification/scripts/verify_small_exhaustive.py

# 5. Full unit, mathematical, and integration test suite (18 tests)
pytest -v tests</pre>

<h3>Appendix B. Statistical Analysis Plan Summary (Unopened Prospective Study)</h3>
<p>In <code>isolated-replay-1</code>, questions are the independent sampling units, split into strictly disjoint confirmation and replication halves via OS-entropy Fisher&ndash;Yates permutation after label-blind deduplication and quarantine filtering. For item <i>i</i>, linear candidate cost <i>a<sub>i</sub></i> = <i>A</i>(&mu;&#770;<sub><i>i</i></sub>) is unbiased, whereas concave comparator lower envelope <i>b<sub>i</sub></i> = <i>B</i>(&mu;&#770;<sub><i>i</i></sub>) satisfies E[<i>b<sub>i</sub></i> | <i>i</i>] &le; <i>B</i>(&mu;<sub><i>i</i></sub>) by Jensen's inequality. For margin <i>d</i> and box-corner loss ceiling <i>L<sub>d</sub></i>, the without-replacement betting martingale <i>E</i>(<i>d</i>) = &Pi;<sub><i>i</i>&isin;<i>S</i></sub> (1 + 0.55((1&minus;<i>d</i>)<i>b<sub>i</sub></i> &minus; <i>a<sub>i</sub></i>)/<i>L<sub>d</sub></i>) satisfies E[<i>E</i>(<i>d</i>)] &le; 1 under <i>H</i><sub>0</sub>(<i>d</i>) by Maclaurin's inequality. Total familywise error &alpha; = 0.05 is split as &alpha;<sub>1</sub> = 23/500 = 0.046 (six-panel primary conjunction on fixed-family price &gt; 5% and decoded-text diversity witness &gt; 10%) plus &alpha;<sub>2</sub> = &alpha;<sub>3</sub> = 1/500 = 0.002 for two sequential secondary gates. Because collection halted mid-study, none of these confirmatory tests has been executed on protected outcomes.</p>

</body>
</html>
"""
    html = html.replace("__SADJOLI_ROWS__", "".join(sadjoli_rows))
    html = html.replace("__FRONTIER_ROWS__", "".join(frontier_rows))
    html = html.replace("__BASELINE_ROWS__", "".join(baseline_rows))
    html = html.replace("__PANEL_ROWS__", "".join(panel_rows))
    html = html.replace("__SVG_fig01_research_progression.svg__", inline_svg("fig01_research_progression.svg"))
    html = html.replace("__SVG_fig02_prompt_opt_uncertainty.svg__", inline_svg("fig02_prompt_opt_uncertainty.svg"))
    html = html.replace("__SVG_fig03_live_vs_replay.svg__", inline_svg("fig03_live_vs_replay.svg"))
    html = html.replace("__SVG_fig04_adaptive_decision_tree.svg__", inline_svg("fig04_adaptive_decision_tree.svg"))
    html = html.replace("__SVG_fig06_mathematical_mechanism.svg__", inline_svg("fig06_mathematical_mechanism.svg"))
    html = html.replace("__SVG_fig05_response_inventory.svg__", inline_svg("fig05_response_inventory.svg"))
    html = html.replace("__SVG_fig08_hard_budget_frontier.svg__", inline_svg("fig08_hard_budget_frontier.svg"))
    html = html.replace("__SVG_fig07_baseline_comparison.svg__", inline_svg("fig07_baseline_comparison.svg"))
    html = html.replace("__SVG_fig09_systems_architecture.svg__", inline_svg("fig09_systems_architecture.svg"))
    html = html.replace("__SVG_fig10_experimental_protocol.svg__", inline_svg("fig10_experimental_protocol.svg"))
    return html


def main() -> None:
    data = json.loads((REPO / "figures" / "data" / "verified_metrics.json").read_text(encoding="utf-8"))
    html_path = HERE / "report_source.html"
    pdf_path = HERE / "technical_report.pdf"
    html_path.write_text(build_html(data), encoding="utf-8")

    chrome = find_chrome()
    subprocess.run(
        [
            chrome,
            "--headless=new",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--print-to-pdf={pdf_path}",
            html_path.as_uri(),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    print(f"Built {pdf_path.relative_to(REPO)} ({pdf_path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
