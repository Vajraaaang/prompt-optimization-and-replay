"""Generate Hero illustration and architectural/mathematical figures (Figs. 1, 3, 4, 6, 9)."""

from __future__ import annotations

import json
from pathlib import Path

from svg_kit import (
    CARD,
    CELL_STROKE,
    INDIGO,
    INDIGO_DARK,
    INDIGO_SOFT,
    INK,
    MONO,
    MUTED,
    ORCHID,
    ORCHID_SOFT,
    PAPER,
    RULE,
    SANS,
    SLATE,
    VERMILION,
    VERMILION_SOFT,
    WHITE,
    Canvas,
)


def build_hero(data: dict, out_dir: Path) -> None:
    """Hero illustration: Swiss editorial 20x10 slot lattice + oversized 29.69 anchor + bar block."""
    c = Canvas(
        1200,
        590,
        "Prompt Optimization Under Limited Model Access — Exact Adaptive Replay Overview",
        "20x10 response slot lattice showing 29.69 expected prepaid responses vs 200 exhaustive slots.",
    )
    c.pill_strip(
        1156,
        28,
        [("Q = 20", False), ("K = 10", False), ("max p_i <= 0.1", False), ("Cap 35 Optimum", True)],
    )
    c.text(44, 48, "EXACT ADAPTIVE REPLAY", size=11.5, fill=MUTED, weight=700, family=MONO, letter_spacing=1.6)
    c.text(44, 76, "Prepaid Stochastic Inventories Under Finite Model Access", size=22, fill=INK, weight=700)
    c.line(44, 92, 1156, 92, stroke=RULE, sw=1.0)

    # Left panel: 20x10 discrete waffle lattice representing 200 exhaustive slots
    # 20 rows (labels) x 10 cols (response slots) -> actually 10 rows x 20 cols fits cleanly!
    # Wait: 20 cols (prompts 0..19) x 10 rows (slots 1..10, bottom-up or top-down) directly mirrors
    # the 20-prompt x 10-slot capacity matrix AND the square waffle lattice from the reference!
    gx, gy = 48, 128
    cell = 18.5
    gap = 3.5
    sample_caps = data["verified_sample_inventory"]["capacities"]
    # Sort descending purely for clean hero visual readability (exact Cap-35 realization T=30)
    sorted_caps = sorted(sample_caps, reverse=True)
    # Show 20 columns (prompt labels) x 10 rows (slots 1..10 from bottom up)
    c.text(gx, gy - 10, "200-SLOT EXHAUSTIVE MATRIX vs. REALIZED CAP-35 PREPAID INVENTORY (T = 30)", size=10.2, fill=SLATE, weight=600, family=MONO)
    for col, cap in enumerate(sorted_caps):
        for row_idx in range(10):
            slot_num = 10 - row_idx  # top = slot 10, bottom = slot 1
            x = gx + col * (cell + gap)
            y = gy + row_idx * (cell + gap)
            if slot_num == 1:
                # Base layer (guaranteed 20 slots)
                c.rect(x, y, cell, cell, fill=INDIGO, stroke=INDIGO, sw=0.8)
            elif slot_num <= cap:
                # Layer 2+ randomized prepaid slots (hatched indigo, directly echoing reference!)
                c.rect(x, y, cell, cell, fill="url(#hatch-indigo)", stroke=INDIGO, sw=1.0)
            else:
                # Unpurchased slot avoided by exact replay
                c.rect(x, y, cell, cell, fill=PAPER, stroke=CELL_STROKE, sw=0.85)

    # Legend below waffle lattice
    ly = gy + 10 * (cell + gap) + 24
    nx = c.legend_swatch(gx, ly, "Base layer (20)", INDIGO, INDIGO)
    nx = c.legend_swatch(nx, ly, "Layer 2+ (9.69 mean)", "url(#hatch-indigo)", INDIGO)
    c.legend_swatch(nx, ly, "Avoided (170.31 mean)", PAPER, CELL_STROKE)

    # Center architectural oversized display numeral (directly inspired by reference's vertical/bold numeral)
    cx = 635
    c.text(cx, 246, "29.69", size=84, fill=INK, weight=700, anchor="middle", letter_spacing=-3.0)
    c.text(cx, 280, "742,270,019 / 25,000,000", size=12.0, fill=INDIGO_DARK, weight=600, anchor="middle", family=MONO)
    c.text(cx, 308, "exact minimum expected responses", size=12.5, fill=SLATE, weight=500, anchor="middle")
    c.text(cx, 326, "out of 200 exhaustive completions", size=12.5, fill=SLATE, weight=500, anchor="middle")
    c.text(cx, 354, "157 integer transport tables", size=10.5, fill=MUTED, weight=600, anchor="middle", family=MONO)
    c.text(cx, 370, "0 live refills after cutoff", size=10.5, fill=MUTED, weight=500, anchor="middle", family=MONO)

    # Right panel: Compact architectural comparison block (echoing reference's right-side dot strip + bold vertical-label bars!)
    rx = 785
    # Mini discrete strip: Layer decomposition (20 + 8.00 + 1.70 = 29.69)
    c.text(rx, 118, "EXACT LAYER DECOMPOSITION · 29.6908", size=10.5, fill=SLATE, weight=600, family=MONO)
    sq, sgap = 12, 3
    # 20 indigo squares (Layer 1), 8 vermilion squares (Layer 2 = 7.9953), 2 orchid squares (Layer 3+ = 1.6955)
    for idx in range(30):
        bx = rx + (idx % 15) * (sq + sgap)
        by = 130 + (idx // 15) * (sq + sgap)
        if idx < 20:
            fill = INDIGO
        elif idx < 28:
            fill = VERMILION
        else:
            fill = ORCHID
        c.rect(bx, by, sq, sq, fill=fill)
    c.text(rx + 235, 141, "L1 = 20.0000", size=10.5, fill=INDIGO_DARK, weight=600, family=MONO)
    c.text(rx + 235, 157, "L2 =  7.9953", size=10.5, fill=VERMILION, weight=600, family=MONO)
    c.text(rx + 235, 173, "L3+ = 1.6955", size=10.5, fill=ORCHID, weight=600, family=MONO)

    # Right bottom: 4 architectural vertical bars with bold typography (Full vs Cubitt-Ding vs Wildcard vs Ten)
    c.text(rx, 212, "HONEST COMPARATOR LANDSCAPE (MEAN CALLS)", size=10.5, fill=SLATE, weight=600, family=MONO)
    bar_base_y = 430
    bar_max_h = 195
    bars = [
        ("Full", 200.0, VERMILION, WHITE, "200", "-85.2%"),
        ("List*", 36.98, INK, WHITE, "37.0", "-19.7%"),
        ("Wildcard", 30.30, ORCHID, WHITE, "30.3", "-2.0%"),
        ("Ten / Rec.", 29.69, INDIGO, WHITE, "29.7", "0.0%"),
    ]
    # Use piecewise/log-like honest height? NO! Section 20: "No misleading chart scaling."
    # Use true linear scale on 0..200 with clean direct callouts so proportions are 100% faithful!
    bw = 82
    bgap = 12
    for idx, (lbl, val, col, tcol, short_v, sav) in enumerate(bars):
        bx = rx + idx * (bw + bgap)
        bh = max(24, (val / 200.0) * bar_max_h)
        by = bar_base_y - bh
        c.rect(bx, by, bw, bh, fill=col)
        if bh >= 70:
            c.text(bx + bw / 2, by + 30, short_v, size=22, fill=tcol, weight=700, anchor="middle")
            c.text(bx + bw / 2, by + 48, sav, size=10.5, fill=tcol, weight=600, anchor="middle", family=MONO)
        else:
            c.text(bx + bw / 2, by - 22, short_v, size=16, fill=INK, weight=700, anchor="middle")
            c.text(bx + bw / 2, by - 7, sav, size=10, fill=SLATE, weight=600, anchor="middle", family=MONO)
        c.text(bx + bw / 2, bar_base_y + 18, lbl, size=11, fill=INK, weight=600, anchor="middle")
    c.line(rx - 4, bar_base_y, rx + 4 * bw + 3 * bgap + 4, bar_base_y, stroke=INK, sw=1.2)
    c.text(rx, bar_base_y + 38, "*Cubitt-Ding reduction (36.98); Rec. = Indep. Reconstruction (tie)", size=9.8, fill=MUTED, family=MONO)

    c.footer(
        "HERO · OVERVIEW",
        "Exact adaptive replay preserves the full live transcript law over 20 prompts and 10 adaptive turns with 29.69 expected prepaid responses.",
        "Verified Cap-35 rational certificate (SHA-256 4fa77ba5...2357); empirical LLM campaign stopped with protected outcomes masked.",
        y_rule=506,
    )
    (out_dir / "hero_overview.svg").write_text(c.render(), encoding="utf-8")


def build_fig01_progression(data: dict, out_dir: Path) -> None:
    """Figure 1: Research overview — 7-stage conceptual progression from static prompts to exact replay."""
    c = Canvas(
        1200,
        540,
        "Figure 1 — Conceptual Progression from Static Prompt Evaluation to Exact Adaptive Replay",
        "Seven-stage research progression linking Sadjoli et al. (2025) to prepaid exact adaptive replay.",
    )
    c.header(
        "From Static Prompt Evaluation to Exact Adaptive Replay",
        "Conceptual progression linking prompt optimization sensitivity to finite-budget causal replay",
        pills=[("Prior Motivation", False), ("Core Problem", True), ("Mathematical Solution", False)],
    )

    stages = [
        ("01", "Static Prompt\nEvaluation", "Single template across\nmodels distorts ranks", VERMILION, VERMILION_SOFT),
        ("02", "Prompt\nOptimization", "Per-model PO alters\nleaderboards (τ=0.23)", VERMILION, VERMILION_SOFT),
        ("03", "Finite Eval\nBudgets", "Autoregressive decode\ncaps candidate sweeps", SLATE, CARD),
        ("04", "Adaptive\nDecisions", "Next prompt policy\ndepends on replies", SLATE, CARD),
        ("05", "Restricted\nModel Access", "Temporary API/GPU\nwindows close", INK, CARD),
        ("06", "Precomputed\nResponses", "Randomized private\nsupply acquired once", INDIGO, INDIGO_SOFT),
        ("07", "Exact Adaptive\nReplay", "Causal reader matches\nlive transcript law", INDIGO_DARK, INDIGO_SOFT),
    ]

    # Top provenance brackets
    c.rect(44, 108, 302, 24, fill=VERMILION_SOFT, stroke=VERMILION, sw=0.9)
    c.text(195, 124, "MOTIVATED BY SADJOLI ET AL. (ACL 2025)", size=10, fill=VERMILION, weight=700, anchor="middle", family=MONO)
    c.rect(362, 108, 466, 24, fill=CARD, stroke=SLATE, sw=0.9)
    c.text(595, 124, "SYSTEMS & STATISTICAL CONSTRAINTS", size=10, fill=SLATE, weight=700, anchor="middle", family=MONO)
    c.rect(844, 108, 312, 24, fill=INDIGO_SOFT, stroke=INDIGO, sw=0.9)
    c.text(1000, 124, "INDEPENDENT MATHEMATICAL CONTRIBUTION", size=10, fill=INDIGO_DARK, weight=700, anchor="middle", family=MONO)

    bw = 144
    gap = 17
    start_x = 44
    box_y = 152
    box_h = 186

    for idx, (num, title, desc, accent, bg) in enumerate(stages):
        x = start_x + idx * (bw + gap)
        c.rect(x, box_y, bw, box_h, fill=bg, stroke=accent, sw=1.3)
        c.rect(x, box_y, bw, 28, fill=accent)
        c.text(x + 10, box_y + 18, f"STAGE {num}", size=10, fill=WHITE, weight=700, family=MONO)
        tlines = title.split("\n")
        for li, ln in enumerate(tlines):
            c.text(x + 12, box_y + 56 + li * 19, ln, size=14, fill=INK, weight=700)
        c.line(x + 12, box_y + 104, x + bw - 12, box_y + 104, stroke=RULE, sw=0.9)
        dlines = desc.split("\n")
        for li, ln in enumerate(dlines):
            c.text(x + 12, box_y + 128 + li * 17, ln, size=11, fill=SLATE, weight=400)
        if idx < len(stages) - 1:
            ax1 = x + bw + 2
            ax2 = x + bw + gap - 3
            ay = box_y + box_h / 2
            c.line(ax1, ay, ax2, ay, stroke=INK, sw=1.4, marker_end="arrow-ink")

    # Bottom technical constraint strip explaining why naive solutions fail at the jump 05->07
    cy = 362
    c.rect(44, cy, 1112, 74, fill=CARD, stroke=RULE, sw=1.0)
    cols = [
        ("STOCHASTICITY", "Y ~ Pₘ(· | x, p) requires fresh\nindependent draws per slot"),
        ("CAUSALITY", "qₜ(· | Hₜ₋₁) adapts to raw text;\nfuture requests unknown at purchase"),
        ("HARD ACCESS CUTOFF", "Zero live calls, logits, or cross-label\nsynthesis after window closes"),
        ("DIST. EXACTNESS", "Law(T_replay(A)) = Law(T_live(A))\nfor every admissible adaptive A"),
    ]
    cw = 1112 / 4
    for i, (head, body) in enumerate(cols):
        cx = 44 + i * cw
        if i > 0:
            c.line(cx, cy + 12, cx, cy + 62, stroke=RULE, sw=0.9)
        c.text(cx + 16, cy + 25, head, size=10.5, fill=INDIGO_DARK, weight=700, family=MONO)
        for li, ln in enumerate(body.split("\n")):
            c.text(cx + 16, cy + 44 + li * 15, ln, size=11, fill=SLATE)

    c.footer(
        "FIG. 01",
        "Conceptual research lineage separating prior prompt-optimization motivation (Stages 01-02) from exact prepaid adaptive replay (Stages 06-07).",
        "Conceptual progression; Sadjoli et al. (ACL 2025, arXiv:2604.27637) motivated Stages 01-02 and did not develop Stages 06-07.",
        y_rule=458,
    )
    (out_dir / "fig01_research_progression.svg").write_text(c.render(), encoding="utf-8")


def build_fig03_live_vs_replay(data: dict, out_dir: Path) -> None:
    """Figure 3: Side-by-side Live Evaluation vs. Prepaid Private Archive Replay with access boundary."""
    c = Canvas(
        1200,
        620,
        "Figure 3 — Live Model Evaluation versus Prepaid Adaptive Replay",
        "Side-by-side systems architecture showing live online inference versus finite-window prepaid replay.",
    )
    c.header(
        "Live Evaluation vs. Prepaid Private Archive Replay",
        "Preserving Law(T_replay(A)) = Law(T_live(A)) across an irreversible model-access cutoff",
        pills=[("Live Oracle", False), ("Access Boundary", False), ("Private Replay", True)],
    )

    # LEFT PANEL: Live Evaluation
    lx, ly, lw, lh = 44, 108, 490, 412
    c.rect(lx, ly, lw, lh, fill=CARD, stroke=RULE, sw=1.1)
    c.rect(lx, ly, lw, 32, fill=INK)
    c.text(lx + 16, ly + 21, "A. DIRECT LIVE INTERACTION  ·  T_live(A)", size=11.5, fill=WHITE, weight=700, family=MONO)

    # Live Client box
    c.rect(lx + 24, ly + 56, 184, 114, fill=PAPER, stroke=INK, sw=1.2)
    c.text(lx + 38, ly + 80, "Adaptive Client A", size=14, fill=INK, weight=700)
    c.text(lx + 38, ly + 100, "Maintains history Hₜ₋₁", size=11.5, fill=SLATE)
    c.text(lx + 38, ly + 118, "Emits qₜ(· | Hₜ₋₁)", size=11.5, fill=SLATE, family=MONO)
    c.text(lx + 38, ly + 138, "maxᵢ qₜ(i) ≤ 0.1", size=11, fill=INDIGO_DARK, weight=600, family=MONO)
    c.text(lx + 38, ly + 156, "May stop at any t ≤ 10", size=11, fill=MUTED)

    # Live Model box
    c.rect(lx + 282, ly + 56, 186, 114, fill=VERMILION_SOFT, stroke=VERMILION, sw=1.3)
    c.text(lx + 296, ly + 80, "Live Model M", size=14, fill=VERMILION, weight=700)
    c.text(lx + 296, ly + 100, "Online GPU / API access", size=11.5, fill=SLATE)
    c.text(lx + 296, ly + 118, "Draw iₜ ~ qₜ", size=11.5, fill=INK, family=MONO)
    c.text(lx + 296, ly + 138, "Yₜ ~ Pₘ(· | x, pᵢ)", size=11.0, fill=INK, family=MONO)
    c.text(lx + 296, ly + 156, "Fresh draw each turn", size=11, fill=SLATE)

    # Bidirectional arrows
    c.line(lx + 208, ly + 92, lx + 280, ly + 92, stroke=INK, sw=1.4, marker_end="arrow-ink")
    c.text(lx + 245, ly + 84, "qₜ", size=11.5, fill=INK, weight=700, anchor="middle", family=MONO)
    c.line(lx + 282, ly + 134, lx + 210, ly + 134, stroke=VERMILION, sw=1.4, marker_end="arrow-vermilion")
    c.text(lx + 245, ly + 152, "(iₜ, Yₜ)", size=10.8, fill=VERMILION, weight=700, anchor="middle", family=MONO)

    # Live properties card
    c.rect(lx + 32, ly + 196, 428, 192, fill=PAPER, stroke=RULE, sw=1.0)
    c.text(lx + 48, ly + 220, "OPERATING REQUIREMENTS & COST", size=10.5, fill=SLATE, weight=700, family=MONO)
    bullets_l = [
        "1. Requires live model access at evaluation time.",
        "2. Costs <= 10 calls for a single known policy.",
        "3. Must re-query model for each new unseen policy",
        "   once access expires or snapshot is deprecated.",
        "4. Naive offline alternative (exhaustive bank):",
        "   20 prompts x 10 slots = 200 prepaid responses.",
    ]
    for idx, b in enumerate(bullets_l):
        c.text(lx + 48, ly + 246 + idx * 22, b, size=12, fill=INK if idx in (0, 4, 5) else SLATE, weight=600 if idx == 5 else 400)

    # RIGHT PANEL: Prepaid Archive Replay
    rx, ry, rw, rh = 562, 108, 594, 412
    c.rect(rx, ry, rw, rh, fill=CARD, stroke=INDIGO, sw=1.2)
    c.rect(rx, ry, rw, 32, fill=INDIGO)
    c.text(rx + 16, ry + 21, "B. PREPAID PRIVATE ARCHIVE REPLAY  ·  T_replay(A)", size=11.5, fill=WHITE, weight=700, family=MONO)

    # Phase 1: Acquisition Window (top band inside right panel)
    c.rect(rx + 22, ry + 48, 550, 114, fill=VERMILION_SOFT, stroke=VERMILION, sw=1.0)
    c.text(rx + 36, ry + 68, "PHASE 1 · MODEL ACQUISITION WINDOW (BEFORE CLIENT IS KNOWN)", size=10, fill=VERMILION, weight=700, family=MONO)

    c.rect(rx + 36, ry + 80, 146, 68, fill=WHITE, stroke=INK, sw=1.0)
    c.text(rx + 46, ry + 100, "Root Profile Law", size=12, fill=INK, weight=700)
    c.text(rx + 46, ry + 117, "Permute C ~ pi_root", size=10.5, fill=SLATE, family=MONO)
    c.text(rx + 46, ry + 134, "E[sum C_i] = 29.69", size=10.5, fill=INDIGO_DARK, weight=700, family=MONO)

    c.line(rx + 182, ry + 114, rx + 214, ry + 114, stroke=INK, sw=1.3, marker_end="arrow-ink")

    c.rect(rx + 216, ry + 80, 152, 68, fill=WHITE, stroke=VERMILION, sw=1.1)
    c.text(rx + 226, ry + 100, "Live Model M", size=12, fill=VERMILION, weight=700)
    c.text(rx + 226, ry + 117, "Buy C_i iid replies", size=10.5, fill=SLATE)
    c.text(rx + 226, ry + 134, "for each prompt i", size=10.5, fill=SLATE)

    c.line(rx + 368, ry + 114, rx + 400, ry + 114, stroke=INK, sw=1.3, marker_end="arrow-ink")

    c.rect(rx + 402, ry + 80, 156, 68, fill=INDIGO_SOFT, stroke=INDIGO, sw=1.1)
    c.text(rx + 412, ry + 100, "Private Archive", size=12, fill=INDIGO_DARK, weight=700)
    c.text(rx + 412, ry + 117, "Hidden capacities C", size=10.5, fill=SLATE)
    c.text(rx + 412, ry + 134, "Sealed raw tapes", size=10.5, fill=SLATE)

    # HARD MODEL-ACCESS BOUNDARY LINE
    by = ry + 186
    c.line(rx + 14, by, rx + rw - 14, by, stroke=VERMILION, sw=2.0, dash="7 5")
    c.rect(rx + 126, by - 12, 342, 24, fill=VERMILION)
    c.text(rx + 297, by + 4, "MODEL-ACCESS BOUNDARY · ZERO CALLS BELOW", size=10, fill=WHITE, weight=700, anchor="middle", family=MONO)

    # Phase 2: Offline Replay (bottom band inside right panel)
    c.rect(rx + 22, ry + 208, 550, 186, fill=PAPER, stroke=INDIGO, sw=1.0)
    c.text(rx + 36, ry + 228, "PHASE 2 · OFFLINE ISOLATED EVALUATION (NO MODEL / NO LOGITS)", size=10, fill=INDIGO_DARK, weight=700, family=MONO)

    c.rect(rx + 32, ry + 244, 150, 108, fill=WHITE, stroke=INK, sw=1.1)
    c.text(rx + 44, ry + 266, "Isolated Client A", size=12.5, fill=INK, weight=700)
    c.text(rx + 44, ry + 286, "Sees ONLY (iₜ, Yₜ)", size=10.8, fill=SLATE)
    c.text(rx + 44, ry + 304, "No archive size,", size=10.8, fill=MUTED)
    c.text(rx + 44, ry + 320, "slot index, timing,", size=10.8, fill=MUTED)
    c.text(rx + 44, ry + 336, "or other sessions", size=10.8, fill=MUTED)

    c.rect(rx + 246, ry + 244, 176, 108, fill=INDIGO_SOFT, stroke=INDIGO, sw=1.2)
    c.text(rx + 258, ry + 266, "Causal Reader R", size=12.5, fill=INDIGO_DARK, weight=700)
    c.text(rx + 258, ry + 286, "1. Systematic 10-set S", size=10.5, fill=INK)
    c.text(rx + 258, ry + 304, "2. 157 transport wheels", size=10.5, fill=INK)
    c.text(rx + 258, ry + 322, "3. Decrement z, used[i]", size=10.5, fill=INK)
    c.text(rx + 258, ry + 340, "Fresh private coins", size=10.5, fill=INDIGO_DARK, weight=600)

    c.rect(rx + 448, ry + 244, 112, 108, fill=WHITE, stroke=CELL_STROKE, sw=1.0)
    c.text(rx + 458, ry + 266, "Unused", size=12, fill=INK, weight=700)
    c.text(rx + 458, ry + 282, "Tape Slot", size=12, fill=INK, weight=700)
    c.text(rx + 458, ry + 304, "reply[i, h]", size=10.5, fill=INDIGO_DARK, family=MONO)
    c.text(rx + 458, ry + 322, "h < Cᵢ", size=10.5, fill=SLATE, family=MONO)
    c.text(rx + 458, ry + 340, "strictly fresh", size=10, fill=MUTED)

    # Arrows inside Phase 2
    c.line(rx + 182, ry + 278, rx + 244, ry + 278, stroke=INK, sw=1.3, marker_end="arrow-ink")
    c.text(rx + 214, ry + 271, "qₜ", size=11.0, fill=INK, weight=700, anchor="middle", family=MONO)
    c.line(rx + 246, ry + 318, rx + 184, ry + 318, stroke=INDIGO, sw=1.3, marker_end="arrow-indigo")
    c.text(rx + 214, ry + 335, "(iₜ, Yₜ)", size=10.5, fill=INDIGO_DARK, weight=700, anchor="middle", family=MONO)
    c.line(rx + 422, ry + 298, rx + 446, ry + 298, stroke=INK, sw=1.2, marker_end="arrow-ink")

    c.text(
        rx + 297,
        ry + 378,
        "Theorem: Averaging over private archive & reader coins, Law(T_replay(A)) = Law(T_live(A))",
        size=11.5,
        fill=INK,
        weight=700,
        anchor="middle",
    )

    c.footer(
        "FIG. 03",
        "Side-by-side architecture comparing direct live model evaluation against prepaid private archive replay across the model-access cutoff.",
        "Formal contract specification (src/prompt_replay/replay.py); exactness holds per isolated session, not jointly across sessions.",
        y_rule=536,
    )
    (out_dir / "fig03_live_vs_replay.svg").write_text(c.render(), encoding="utf-8")


def build_fig04_adaptive_tree(data: dict, out_dir: Path) -> None:
    """Figure 4: Adaptive decision tree & why single-step marginals / naive Binomial reservation fail."""
    c = Canvas(
        1200,
        620,
        "Figure 4 — Adaptive Decision Tree and the First-Step Posterior Obstruction",
        "Illustrates history-dependent menu adaptation and why naive marginal reservation fails at -19360/9^9.",
    )
    c.header(
        "Adaptive Decision Paths & Why Single-Step Marginals Fail",
        "History-dependent requests couple hidden inventory layers; naive Binomial(9, 0.1) reservation is algebraically impossible",
        pills=[("History H_{t-1}", False), ("Obstruction -19360/9^9", True), ("Joint h=9 Fix", False)],
    )

    # LEFT PANEL: Adaptive Decision Tree
    lx, ly, lw, lh = 44, 106, 610, 418
    c.rect(lx, ly, lw, lh, fill=CARD, stroke=RULE, sw=1.0)
    c.text(lx + 18, ly + 26, "A. RESPONSE-DEPENDENT ADAPTIVE TRAJECTORY", size=11, fill=INK, weight=700, family=MONO)

    # Turn 1 node
    c.rect(lx + 24, ly + 178, 128, 72, fill=INDIGO, stroke=INDIGO)
    c.text(lx + 88, ly + 202, "Turn t = 1", size=12, fill=WHITE, weight=700, anchor="middle", family=MONO)
    c.text(lx + 88, ly + 221, "q_1 = Unif(S_1)", size=11, fill=WHITE, anchor="middle", family=MONO)
    c.text(lx + 88, ly + 239, "10 prompts", size=10.5, fill=INDIGO_SOFT, anchor="middle")

    # Branch 1A (top) & 1B (bottom)
    c.path(f"M {lx+152} {ly+200} C {lx+188} {ly+200}, {lx+188} {ly+112}, {lx+224} {ly+112}", stroke=INK, sw=1.4, marker_end="arrow-ink")
    c.path(f"M {lx+152} {ly+228} C {lx+188} {ly+228}, {lx+188} {ly+312}, {lx+224} {ly+312}", stroke=INK, sw=1.4, marker_end="arrow-ink")

    c.text(lx + 158, ly + 110, "Y₁ = 'A'", size=10.5, fill=INDIGO_DARK, weight=700, anchor="start", family=MONO)
    c.text(lx + 158, ly + 322, "Y₁ = 'C'", size=10.5, fill=ORCHID, weight=700, anchor="start", family=MONO)

    # Turn 2A: keeps i_1 in menu (g=0)
    c.rect(lx + 228, ly + 66, 166, 92, fill=INDIGO_SOFT, stroke=INDIGO, sw=1.2)
    c.text(lx + 240, ly + 87, "Turn t = 2  (g = 0)", size=11, fill=INDIGO_DARK, weight=700, family=MONO)
    c.text(lx + 240, ly + 106, "i_1 retained in S_2", size=11.5, fill=INK, weight=600)
    c.text(lx + 240, ly + 124, "Repeat prob = 1/10", size=11, fill=SLATE)
    c.text(lx + 240, ly + 142, "Fresh prob  = 9/10", size=11, fill=SLATE)

    # Turn 2B: drops i_1 from menu (g=1)
    c.rect(lx + 228, ly + 266, 166, 92, fill=ORCHID_SOFT, stroke=ORCHID, sw=1.2)
    c.text(lx + 240, ly + 287, "Turn t = 2  (g = 1)", size=11, fill=ORCHID, weight=700, family=MONO)
    c.text(lx + 240, ly + 306, "i_1 omitted from S_2", size=11.5, fill=INK, weight=600)
    c.text(lx + 240, ly + 324, "Repeat prob = 0", size=11, fill=SLATE)
    c.text(lx + 240, ly + 342, "Fresh prob  = 1", size=11, fill=SLATE)

    # Turn 3 continuations
    for base_y, col, labels_t3 in [
        (ly + 112, INDIGO, [("t=3..10: (s=9, h=8)", "repeat i_1"), ("t=3..10: (s=8, h=8)", "fresh i_2")]),
        (ly + 312, ORCHID, [("t=3..10: (s=8, h=8)", "fresh i_2, i_1 kept"), ("May return to i_1", "at any t >= 3!")]),
    ]:
        c.path(f"M {lx+394} {base_y-16} L {lx+430} {base_y-34}", stroke=col, sw=1.2, marker_end="arrow-ink")
        c.path(f"M {lx+394} {base_y+16} L {lx+430} {base_y+34}", stroke=col, sw=1.2, marker_end="arrow-ink")
        c.rect(lx + 434, base_y - 58, 156, 48, fill=WHITE, stroke=col, sw=1.0)
        c.text(lx + 444, base_y - 38, labels_t3[0][0], size=10.5, fill=INK, weight=700, family=MONO)
        c.text(lx + 444, base_y - 21, labels_t3[0][1], size=10.5, fill=SLATE)
        c.rect(lx + 434, base_y + 10, 156, 48, fill=WHITE, stroke=col, sw=1.0)
        c.text(lx + 444, base_y + 30, labels_t3[1][0], size=10.5, fill=INK, weight=700, family=MONO)
        c.text(lx + 444, base_y + 47, labels_t3[1][1], size=10.5, fill=SLATE)

    c.text(lx + 24, ly + 394, "Key insight: Both branches (g=0 and g=1) must be served from the SAME post-t=1 hidden stock!", size=11, fill=INK, weight=600)

    # RIGHT PANEL: Why Naive Reservation Fails vs. Special h=9 Fix
    rx, ry, rw, rh = 674, 106, 482, 418
    c.rect(rx, ry, rw, rh, fill=CARD, stroke=RULE, sw=1.0)
    c.text(rx + 18, ry + 26, "B. ALGEBRAIC OBSTRUCTION AT h = 9 & REPAIR", size=11, fill=INK, weight=700, family=MONO)

    # Failure Box
    c.rect(rx + 18, ry + 44, rw - 36, 174, fill=VERMILION_SOFT, stroke=VERMILION, sw=1.2)
    c.text(rx + 32, ry + 66, "NAIVE MARGINAL RESERVATION  (FAILS)", size=11, fill=VERMILION, weight=700, family=MONO)
    c.text(rx + 32, ry + 88, "Assume first winner i_1 keeps exact Bin(9, 0.1) credit x.", size=11.5, fill=INK, weight=500)
    c.text(rx + 32, ry + 107, "On x = 0 (mass 0.387420489), the other 9 menu labels", size=11.5, fill=SLATE)
    c.text(rx + 32, ry + 124, "must absorb all 9 remaining draws with tight high layer.", size=11.5, fill=SLATE)
    c.text(rx + 32, ry + 144, "Inclusion-exclusion over 19 exchangeable unused labels:", size=11, fill=SLATE)
    c.rect(rx + 30, ry + 154, rw - 60, 50, fill=WHITE, stroke=VERMILION, sw=1.0)
    c.text(rx + 40, ry + 174, "P(no high | x=0) = Σ_{j=0..3} (-1)ʲ C(19,j) P(X₁..Xⱼ ≥ 3)", size=9.8, fill=INK, family=MONO)
    c.text(rx + 40, ry + 194, "= -19,360 / 9⁹ = -0.00004997... < 0   (IMPOSSIBLE)", size=10.5, fill=VERMILION, weight=700, family=MONO)

    # Arrow down
    c.line(rx + rw / 2, ry + 218, rx + rw / 2, ry + 244, stroke=INDIGO, sw=1.8, marker_end="arrow-indigo")

    # Repair Box
    c.rect(rx + 18, ry + 248, rw - 36, 152, fill=INDIGO_SOFT, stroke=INDIGO, sw=1.2)
    c.text(rx + 32, ry + 270, "SPECIAL h = 9 JOINT TRANSITION  (EXACT REPAIR)", size=11, fill=INDIGO_DARK, weight=700, family=MONO)
    c.text(rx + 32, ry + 292, "Shift mass from x = 0 to x = 1 in table (-1, 0):", size=11.5, fill=INK, weight=600)

    # Compact mass-shift graphic inside repair box
    bx = rx + 32
    c.text(bx, ry + 318, "Bin(9,0.1) x=0:", size=10.2, fill=SLATE, family=MONO)
    c.rect(bx + 126, ry + 306, 118, 14, fill=VERMILION)
    c.text(bx + 252, ry + 318, "0.387420", size=10.2, fill=VERMILION, weight=700, family=MONO)

    c.text(bx, ry + 340, "Special x=0:", size=10.2, fill=SLATE, family=MONO)
    c.rect(bx + 126, ry + 328, 106, 14, fill=INDIGO)
    c.rect(bx + 232, ry + 328, 12, 14, fill="url(#hatch-indigo)", stroke=INDIGO, sw=0.8)
    c.text(bx + 252, ry + 340, "0.350477 (+0.0369 → x=1)", size=9.8, fill=INDIGO_DARK, weight=700, family=MONO)

    c.text(rx + 32, ry + 368, "At t = 2, couple (i_1 + 19 unused) jointly across g = 0, 1", size=11.5, fill=INK)
    c.text(rx + 32, ry + 386, "to restore exact ordinary multinomial invariant at h = 8.", size=11.5, fill=INK, weight=600)

    c.footer(
        "FIG. 04",
        "Matching single-step marginals cannot guarantee full adaptive transcripts; reserving exact Bin(9,0.1) after turn 1 yields negative probability -19360/9^9.",
        "Proof in research/proofs.md and research/ten_replay.md; first-reservation quantitative floor b = 693/296,875,000.",
        y_rule=538,
    )
    (out_dir / "fig04_adaptive_decision_tree.svg").write_text(c.render(), encoding="utf-8")


def build_fig06_mechanism(data: dict, out_dir: Path) -> None:
    """Figure 6: Four-stage mathematical mechanism of exact causal replay."""
    c = Canvas(
        1200,
        620,
        "Figure 6 — Mathematical Mechanism of Exact Causal Replay",
        "Four-stage mathematical pipeline: systematic 10-set projection, symmetry grouping, size-bias/special transport, and integer flow.",
    )
    c.header(
        "Mathematical Mechanism: Projection, Symmetry & Monotone Transport",
        "How 157 finite rational tables cover all C(20,10)^10 adaptive histories without ever increasing prepaid stock",
        pills=[("1. Project", False), ("2. Symmetrize", False), ("3. Transport", True), ("4. Emit", False)],
    )

    # 2x2 Architectural Grid
    pw, ph = 544, 200
    panels = [
        (44, 104),
        (612, 104),
        (44, 322),
        (612, 322),
    ]

    # PANEL 1: Systematic 10-set projection on [0, 10W)
    x0, y0 = panels[0]
    c.rect(x0, y0, pw, ph, fill=CARD, stroke=RULE, sw=1.0)
    c.rect(x0, y0, 30, ph, fill=INK)
    c.text(x0 + 19, y0 + ph / 2, "01", size=14, fill=WHITE, weight=700, anchor="middle", family=MONO, rotate=-90)
    c.text(x0 + 46, y0 + 26, "SYSTEMATIC 10-SET PROJECTION", size=12, fill=INK, weight=700, family=MONO)
    c.text(x0 + 46, y0 + 46, "Given weights w_i with 10 w_i <= W, draw uniform phase z in [0, W).", size=11.5, fill=SLATE)
    c.text(x0 + 46, y0 + 63, "Lay 10 ticks z + rW across adjacent intervals of length 10 w_i:", size=11.5, fill=SLATE)
    # Visual interval strip
    sx, sy, sw = x0 + 46, y0 + 86, 474
    widths = [46, 30, 50, 38, 22, 48, 42, 34, 48, 36, 40, 40]
    cx = sx
    colors_seg = [INDIGO_SOFT, WHITE]
    for i, seg_w in enumerate(widths):
        c.rect(cx, sy, seg_w, 34, fill=colors_seg[i % 2], stroke=INK, sw=0.9)
        cx += seg_w
    # 10 equally spaced ticks
    phase = 14
    step = sw / 10.0
    for r in range(10):
        tx = sx + phase + r * step
        if tx < sx + sw:
            c.line(tx, sy - 8, tx, sy + 42, stroke=VERMILION, sw=1.8)
            c.circle(tx, sy - 8, 3.2, fill=VERMILION)
    c.text(sx, sy + 64, "Inclusion prob: P(i in S) = 10 w_i / W   ->   Uniform draw on S yields q_t(i)", size=10.8, fill=INDIGO_DARK, weight=600, family=MONO)
    c.text(sx, sy + 84, "Exact integer arithmetic; eliminates continuous rounding error.", size=11, fill=MUTED)

    # PANEL 2: Three/Four-Group Symmetry & Uniform Tie-Breaking
    x0, y0 = panels[1]
    c.rect(x0, y0, pw, ph, fill=CARD, stroke=RULE, sw=1.0)
    c.rect(x0, y0, 30, ph, fill=INDIGO)
    c.text(x0 + 19, y0 + ph / 2, "02", size=14, fill=WHITE, weight=700, anchor="middle", family=MONO, rotate=-90)
    c.text(x0 + 46, y0 + 26, "GROUP EXCHANGEABILITY & UNIFORM TIE-BREAKING", size=12, fill=INK, weight=700, family=MONO)
    c.text(x0 + 46, y0 + 46, "Partition 20 labels by (seen D, active menu S); sort within each group:", size=11.5, fill=SLATE)
    groups = [
        ("P = D ∩ S", "Size-bias zᵢ / h", INDIGO, WHITE, 108),
        ("G = D \\ S", "Omitted old (g)", ORCHID, WHITE, 110),
        ("F = S \\ D", "Fresh menu (s+g)", INDIGO_SOFT, INDIGO_DARK, 122),
        ("U = (D ∪ S)ᶜ", "Outside idle", PAPER, SLATE, 112),
    ]
    gx = x0 + 46
    for title_g, sub_g, bg, fg, gw in groups:
        c.rect(gx, y0 + 66, gw, 56, fill=bg, stroke=INK, sw=1.0)
        c.text(gx + gw / 2, y0 + 89, title_g, size=11, fill=fg, weight=700, anchor="middle", family=MONO)
        c.text(gx + gw / 2, y0 + 109, sub_g, size=10, fill=fg, anchor="middle")
        gx += gw + 8
    c.text(x0 + 46, y0 + 148, "Break equal-credit ties uniformly within each block before lookup.", size=11.5, fill=INK, weight=600)
    c.text(x0 + 46, y0 + 168, "Orbit symmetry lifts sorted-vector moves back to exact labelled laws", size=11, fill=SLATE)
    c.text(x0 + 46, y0 + 184, "covering 299,295,981 labelled source states in 14,253 Cap-35 rows.", size=11, fill=SLATE)

    # PANEL 3: Monotone Integer Network Flow
    x0, y0 = panels[2]
    c.rect(x0, y0, pw, ph, fill=CARD, stroke=RULE, sw=1.0)
    c.rect(x0, y0, 30, ph, fill=ORCHID)
    c.text(x0 + 19, y0 + ph / 2, "03", size=14, fill=WHITE, weight=700, anchor="middle", family=MONO, rotate=-90)
    c.text(x0 + 46, y0 + 26, "MONOTONE INTEGER TRANSPORT (z' <= z)", size=12, fill=INK, weight=700, family=MONO)
    c.text(x0 + 46, y0 + 46, "Partition by active heights >= 3; solve exact integer bipartite max-flow:", size=11.5, fill=SLATE)

    # Mini bipartite flow graph
    src_nodes = ["x_1: (..., 2, 2, 3)", "x_2: (..., 1, 2, 3)", "x_3: (..., 1, 1, 3)"]
    dst_nodes = ["(y_1, tag): (..., 1, 2, 3)", "(y_2, tag): (..., 1, 1, 3)"]
    for i, s_lbl in enumerate(src_nodes):
        sy = y0 + 70 + i * 36
        c.rect(x0 + 46, sy, 160, 26, fill=WHITE, stroke=INK, sw=1.0)
        c.text(x0 + 56, sy + 17, s_lbl, size=10, fill=INK, family=MONO)
    for j, d_lbl in enumerate(dst_nodes):
        dy = y0 + 84 + j * 44
        c.rect(x0 + 324, dy, 194, 28, fill=INDIGO_SOFT, stroke=INDIGO, sw=1.1)
        c.text(x0 + 334, dy + 18, d_lbl, size=10, fill=INDIGO_DARK, weight=600, family=MONO)
    # Edges only when x >= y coordinatewise
    c.line(x0 + 206, y0 + 83, x0 + 322, y0 + 96, stroke=INDIGO, sw=1.8, marker_end="arrow-indigo")
    c.line(x0 + 206, y0 + 83, x0 + 322, y0 + 138, stroke=MUTED, sw=1.1, dash="3 2", marker_end="arrow-ink")
    c.line(x0 + 206, y0 + 119, x0 + 322, y0 + 100, stroke=INDIGO, sw=1.5, marker_end="arrow-indigo")
    c.line(x0 + 206, y0 + 119, x0 + 322, y0 + 140, stroke=INDIGO, sw=1.3, marker_end="arrow-indigo")
    c.line(x0 + 206, y0 + 155, x0 + 322, y0 + 144, stroke=INDIGO, sw=1.8, marker_end="arrow-indigo")
    c.text(x0 + 264, y0 + 72, "x >= y only", size=10, fill=INDIGO_DARK, weight=700, anchor="middle", family=MONO)
    c.text(x0 + 46, y0 + 186, "Credits may be discarded, NEVER created. Stored as integer wheels.", size=11, fill=INK, weight=600)

    # PANEL 4: Posterior Invariant & Induction
    x0, y0 = panels[3]
    c.rect(x0, y0, pw, ph, fill=CARD, stroke=RULE, sw=1.0)
    c.rect(x0, y0, 30, ph, fill=VERMILION)
    c.text(x0 + 19, y0 + ph / 2, "04", size=14, fill=WHITE, weight=700, anchor="middle", family=MONO, rotate=-90)
    c.text(x0 + 46, y0 + 26, "POSTERIOR INVARIANT & INDUCTIVE EXACTNESS", size=12, fill=INK, weight=700, family=MONO)
    c.text(x0 + 46, y0 + 48, "For h <= 8 remaining turns and s = 10 - |D| blank bins:", size=11.5, fill=SLATE)
    c.rect(x0 + 46, y0 + 62, 474, 52, fill=WHITE, stroke=RULE, sw=1.0)
    c.text(x0 + 58, y0 + 82, "1. Seen labels z_D ~ Multinomial(h throws on |D| named + s blanks)", size=10.5, fill=INK, family=MONO)
    c.text(x0 + 58, y0 + 102, "2. Unused (10+s) labels | a = h - sum(z_D) ~ Table(s, a) permuted", size=10.5, fill=INDIGO_DARK, family=MONO)
    c.text(x0 + 46, y0 + 136, "Tag winner i* -> decrement z[i*], return reply[i*, used[i*]], increment used[i*].", size=11.2, fill=INK, weight=600)
    c.text(x0 + 46, y0 + 157, "Query complexity: O(Q log Q) sort + O(log d) binary search per turn.", size=11, fill=SLATE)
    c.text(x0 + 46, y0 + 177, "Compile once (~1.9s CPU): 157 tables, 29,925 positive edges (Cap-35).", size=10.8, fill=MUTED, family=MONO)

    c.footer(
        "FIG. 06",
        "Four-stage mechanism implementing exact adaptive replay via systematic projection, orbit symmetry, monotone integer flows, and posterior induction.",
        "Implemented in src/prompt_replay/{projection,transport,allocation,replay}.py; verified in verification/scripts/verify_theory.py.",
        y_rule=542,
    )
    (out_dir / "fig06_mathematical_mechanism.svg").write_text(c.render(), encoding="utf-8")


def build_fig09_architecture(data: dict, out_dir: Path) -> None:
    """Figure 9: Systems architecture of prompt_replay modules, certificates, and verification."""
    c = Canvas(
        1200,
        610,
        "Figure 9 — Software Modules and Verification Architecture",
        "Implemented Python standard-library architecture of prompt_replay showing compile-time, query-time, and verification layers.",
    )
    c.header(
        "Implemented Software & Verification Architecture",
        "Zero-dependency Python standard-library package separating offline compilation, private runtime replay, and rational proof audits",
        pills=[("Stdlib Only", True), ("SHA-256 Locked", False), ("3 Audit Layers", False)],
    )

    # Column 1: Static Rational Certificates (Input)
    c.rect(44, 112, 232, 392, fill=CARD, stroke=INK, sw=1.1)
    c.rect(44, 112, 232, 30, fill=INK)
    c.text(56, 131, "1. RATIONAL CERTIFICATES", size=10.5, fill=WHITE, weight=700, family=MONO)
    certs = [
        ("hard_cap_35.json", "Study opt · Cap 35 · 14 KB"),
        ("hard_cap_31..34.json", "Frontier caps 31-34"),
        ("hard_cap_tails.json", "Sharp P(T > b) profiles"),
        ("adaptive_general_ten...", "Initial opt · Cap 36"),
    ]
    for i, (fn, desc) in enumerate(certs):
        cy = 158 + i * 74
        c.rect(58, cy, 204, 58, fill=WHITE, stroke=INDIGO if i == 0 else RULE, sw=1.2 if i == 0 else 1.0)
        c.text(68, cy + 23, fn, size=10.5, fill=INDIGO_DARK if i == 0 else INK, weight=700, family=MONO)
        c.text(68, cy + 43, desc, size=10.5, fill=SLATE)
    c.text(58, 466, "SHA-256 checked on load.", size=10.5, fill=INDIGO_DARK, weight=600, family=MONO)
    c.text(58, 484, "Exact Fractions; zero floats.", size=10.5, fill=MUTED, family=MONO)

    # Arrow col 1 -> col 2
    c.line(276, 250, 316, 250, stroke=INK, sw=1.6, marker_end="arrow-ink")

    # Column 2: Core Package (src/prompt_replay/)
    c.rect(320, 112, 424, 392, fill=CARD, stroke=INDIGO, sw=1.2)
    c.rect(320, 112, 424, 30, fill=INDIGO)
    c.text(334, 131, "2. CORE PACKAGE  ·  src/prompt_replay/", size=10.5, fill=WHITE, weight=700, family=MONO)

    # Compile-time sub-block
    c.rect(336, 156, 392, 134, fill=INDIGO_SOFT, stroke=INDIGO, sw=1.0)
    c.text(348, 175, "OFFLINE COMPILATION (ONCE PER PROCESS · ~1.9s)", size=10, fill=INDIGO_DARK, weight=700, family=MONO)
    c.rect(348, 188, 178, 86, fill=WHITE, stroke=INK, sw=1.0)
    c.text(358, 208, "allocation.py", size=11.5, fill=INK, weight=700, family=MONO)
    c.text(358, 226, "unpack(), marks(),", size=10, fill=SLATE, family=MONO)
    c.text(358, 242, "initial/second/ordinary,", size=10, fill=SLATE, family=MONO)
    c.text(358, 258, "Plan, Archive", size=10, fill=INDIGO_DARK, weight=600, family=MONO)

    c.rect(538, 188, 178, 86, fill=WHITE, stroke=INK, sw=1.0)
    c.text(548, 208, "transport.py", size=11.5, fill=INK, weight=700, family=MONO)
    c.text(548, 226, "masses(), split(),", size=10, fill=SLATE, family=MONO)
    c.text(548, 242, "flow() max-flow + cut,", size=10, fill=SLATE, family=MONO)
    c.text(548, 258, "wheel(), pick(), Urn", size=10, fill=INDIGO_DARK, weight=600, family=MONO)

    # Runtime sub-block
    c.rect(336, 304, 392, 184, fill=PAPER, stroke=INK, sw=1.0)
    c.text(348, 323, "PRIVATE RUNTIME & BASELINES (O(Q log Q) PER TURN)", size=10, fill=INK, weight=700, family=MONO)
    c.rect(348, 336, 178, 70, fill=WHITE, stroke=INK, sw=1.0)
    c.text(358, 355, "projection.py", size=11.5, fill=INK, weight=700, family=MONO)
    c.text(358, 373, "project() 10-set phase", size=10, fill=SLATE, family=MONO)
    c.text(358, 390, "RankPlan, max_cdf()", size=10, fill=SLATE, family=MONO)

    c.rect(538, 336, 178, 70, fill=WHITE, stroke=INDIGO, sw=1.1)
    c.text(548, 355, "replay.py", size=11.5, fill=INDIGO_DARK, weight=700, family=MONO)
    c.text(548, 373, "Reader, purchase(),", size=10, fill=SLATE, family=MONO)
    c.text(548, 390, "seal(), open_session()", size=10, fill=SLATE, family=MONO)

    c.rect(348, 414, 368, 64, fill=WHITE, stroke=ORCHID, sw=1.0)
    c.text(358, 433, "baselines.py", size=11.5, fill=ORCHID, weight=700, family=MONO)
    c.text(358, 450, "ListArchive (Cubitt-Ding), Switch dual cert,", size=10, fill=SLATE, family=MONO)
    c.text(358, 466, "independent-stock floors, baseline_table()", size=10, fill=SLATE, family=MONO)

    # Arrows col 2 -> col 3
    c.line(744, 224, 784, 224, stroke=INDIGO, sw=1.6, marker_end="arrow-indigo")
    c.line(744, 396, 784, 396, stroke=INK, sw=1.6, marker_end="arrow-ink")

    # Column 3: Verification & Outputs
    c.rect(788, 112, 368, 392, fill=CARD, stroke=VERMILION, sw=1.1)
    c.rect(788, 112, 368, 30, fill=VERMILION)
    c.text(802, 131, "3. INDEPENDENT AUDIT & OUTPUTS", size=10.5, fill=WHITE, weight=700, family=MONO)

    layers = [
        ("LAYER A · EXACT RATIONAL AUDIT", "verification.py + verify_theory.py", "Checks all 157 tables, labelled masses,\nmonotonicity & hard-cap converse (30..35).", INDIGO_SOFT, INDIGO),
        ("LAYER B · EXHAUSTIVE SMALL CASES", "verify_small_exhaustive.py", "Enumerates 100% of hidden stocks & coins\non small adaptive (q,k,n) policies.", ORCHID_SOFT, ORCHID),
        ("LAYER C · SEEDED INTEGRATION & MC", "tests/ + examples/", "Tests slot uniqueness, invalid weights,\nearly stop, cap compliance & MC sanity.", PAPER, INK),
        ("MACHINE-READABLE OUTPUTS", "figures/data/verified_metrics.json", "Drives all quantitative plots & audit logs\nwithout manual transcription.", WHITE, SLATE),
    ]
    for i, (h, mod, desc, bg, st) in enumerate(layers):
        ly = 154 + i * 84
        c.rect(802, ly, 340, 74, fill=bg, stroke=st, sw=1.0)
        c.text(814, ly + 19, h, size=10, fill=st if st != PAPER else INK, weight=700, family=MONO)
        c.text(814, ly + 35, mod, size=10.5, fill=INK, weight=600, family=MONO)
        for li, ln in enumerate(desc.split("\n")):
            c.text(814, ly + 51 + li * 14, ln, size=10.3, fill=SLATE)

    c.footer(
        "FIG. 09",
        "End-to-end software architecture linking SHA-256-locked rational certificates, compilation, private replay, and three independent verification layers.",
        "Repository implementation under src/prompt_replay/, verification/scripts/, tests/, and figures/source/.",
        y_rule=532,
    )
    (out_dir / "fig09_systems_architecture.svg").write_text(c.render(), encoding="utf-8")


def generate_all(data: dict, out_dir: Path) -> None:
    build_hero(data, out_dir)
    build_fig01_progression(data, out_dir)
    build_fig03_live_vs_replay(data, out_dir)
    build_fig04_adaptive_tree(data, out_dir)
    build_fig06_mechanism(data, out_dir)
    build_fig09_architecture(data, out_dir)
