"""Generate quantitative data-driven scientific figures (Figs. 2, 5, 7, 8, 10).

Every quantitative coordinate is read directly from figures/data/verified_metrics.json.
Conceptual illustrations (Figure 2 right panel) are explicitly labeled as conceptual.
"""

from __future__ import annotations

import math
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


def build_fig02_prompt_opt_uncertainty(data: dict, out_dir: Path) -> None:
    """Figure 2: Published rank shifts (Sadjoli et al., 2025) + Conceptual stochastic optimization diagram."""
    c = Canvas(
        1200,
        620,
        "Figure 2 — Prompt Optimization Sensitivity and Stochastic Evaluation Budgets",
        "Left: Verified Kendall's tau rank correlation from Sadjoli et al. (2025). Right: Conceptual illustration of stochastic prompt utility under finite budgets.",
    )
    c.header(
        "Prompt Optimization Under Uncertainty & Finite Budgets",
        "Published model rank instability after prompt optimization (left) and the resulting stochastic evaluation problem (right)",
        pills=[("Prior Evidence", True), ("Conceptual Model", False)],
    )

    # LEFT PANEL: Measured Kendall's tau from Sadjoli et al. (ACL 2025, Table 1)
    lx, ly, lw, lh = 44, 106, 560, 416
    c.rect(lx, ly, lw, lh, fill=CARD, stroke=RULE, sw=1.0)
    c.text(lx + 18, ly + 26, "A. PUBLISHED RANK SHIFTS · SADJOLI ET AL. (ACL 2025)", size=10.8, fill=INK, weight=700, family=MONO)
    c.text(lx + 18, ly + 44, "Kendall's tau between baseline static-prompt and post-PO model ranks", size=11.5, fill=SLATE)

    rows = data["sadjoli_2025"]["instruction_only_tau"]
    mean_tau = data["sadjoli_2025"]["instruction_only_mean_tau"]

    # Axis range [-0.55, 1.0] so negative label -0.40 sits with ample clearance from dataset names
    plot_x0 = lx + 188
    plot_x1 = lx + 518
    def x_tau(t: float) -> float:
        return plot_x0 + (t + 0.55) / 1.55 * (plot_x1 - plot_x0)

    x_zero = x_tau(0.0)
    top_y = ly + 74
    row_h = 34

    # Grid lines at -0.4, 0, 0.4, 0.8, 1.0
    for tick in (-0.4, 0.0, 0.4, 0.8, 1.0):
        tx = x_tau(tick)
        c.line(tx, top_y - 10, tx, top_y + len(rows) * row_h + 6, stroke=INK if tick == 0 else RULE, sw=1.2 if tick == 0 else 0.8, dash=None if tick == 0 else "3 3")
        c.text(tx, top_y + len(rows) * row_h + 22, f"{tick:+.1f}" if tick != 0 else "0.0", size=10, fill=SLATE, anchor="middle", family=MONO)

    # Mean tau vertical reference line
    xm = x_tau(mean_tau)
    c.line(xm, top_y - 10, xm, top_y + len(rows) * row_h + 6, stroke=INDIGO_DARK, sw=1.6, dash="5 3")
    c.text(xm + 5, top_y - 12, f"Mean τ = {mean_tau:.3f}", size=10, fill=INDIGO_DARK, weight=700, family=MONO)

    for i, item in enumerate(rows):
        ry = top_y + i * row_h
        tau = item["tau"]
        c.text(plot_x0 - 16, ry + 16, item["dataset"], size=11.3, fill=INK, weight=500, anchor="end")
        if abs(tau) < 1e-6:
            c.circle(x_zero, ry + 12, 4.5, fill=VERMILION)
            c.text(x_zero + 10, ry + 16, "0.00", size=10.5, fill=VERMILION, weight=700, family=MONO)
        elif tau < 0:
            bx = x_tau(tau)
            bw_neg = x_zero - bx
            c.rect(bx, ry + 3, bw_neg, 18, fill=VERMILION)
            if bw_neg >= 44:
                c.text(bx + bw_neg / 2, ry + 16, f"{tau:.2f}", size=10.0, fill=WHITE, weight=700, anchor="middle", family=MONO)
            else:
                c.text(bx - 6, ry + 16, f"{tau:.2f}", size=10.2, fill=VERMILION, weight=700, anchor="end", family=MONO)
        else:
            bx1 = x_tau(tau)
            col = INDIGO if item["domain"] == "Open-Source" else SLATE
            c.rect(x_zero, ry + 3, bx1 - x_zero, 18, fill=col)
            c.rect(bx1 + 3, ry + 4, 42, 16, fill=CARD)
            c.text(bx1 + 6, ry + 16, f"+{tau:.2f}", size=10.2, fill=col, weight=700, family=MONO)

    # Legend inside panel A
    c.legend_swatch(lx + 18, ly + 398, "Rank reversal (tau <= 0)", VERMILION, VERMILION, size=10)
    c.legend_swatch(lx + 206, ly + 398, "Open-source (tau > 0)", INDIGO, INDIGO, size=10)
    c.legend_swatch(lx + 382, ly + 398, "Internal (tau > 0)", SLATE, SLATE, size=10)

    # RIGHT PANEL: Explicitly labeled CONCEPTUAL ILLUSTRATION
    rx, ry, rw, rh = 626, 106, 530, 416
    c.rect(rx, ry, rw, rh, fill=CARD, stroke=RULE, sw=1.0)
    c.text(rx + 18, ry + 26, "B. CONCEPTUAL ILLUSTRATION · STOCHASTIC PROMPT SEARCH", size=10.8, fill=INDIGO_DARK, weight=700, family=MONO)
    c.text(rx + 18, ry + 44, "Illustrative utility estimates J_hat(p) under finite budget B (not measured data)", size=11, fill=MUTED)

    # Plot area for 5 candidate prompt configs with true J(p) vs noisy finite-sample intervals
    px0, py0, pw, ph = rx + 68, ry + 78, 430, 212
    c.line(px0, py0, px0, py0 + ph, stroke=INK, sw=1.1)
    c.line(px0, py0 + ph, px0 + pw, py0 + ph, stroke=INK, sw=1.1)
    c.text(px0 - 44, py0 + ph / 2, "Prompt Utility J(p)", size=11, fill=SLATE, weight=600, anchor="middle", rotate=-90)

    # Horizontal subtle grid
    for frac, lbl in [(0.2, "0.50"), (0.5, "0.65"), (0.8, "0.80")]:
        gy = py0 + ph * (1 - frac)
        c.line(px0, gy, px0 + pw, gy, stroke=RULE, sw=0.8, dash="3 3")
        c.text(px0 - 8, gy + 4, lbl, size=10, fill=MUTED, anchor="end", family=MONO)

    # Illustrative candidates: (label, true_y_frac, est_y_frac, ci_half_frac, samples, highlight)
    cands = [
        ("p₀\n(static)", 0.34, 0.32, 0.08, "n=10", VERMILION),
        ("p₁", 0.54, 0.62, 0.14, "n=4", SLATE),
        ("p₂", 0.60, 0.53, 0.13, "n=5", SLATE),
        ("p₃\n(noisy)", 0.64, 0.74, 0.15, "n=3", ORCHID),
        ("p*\n(best)", 0.74, 0.71, 0.07, "n=16", INDIGO),
    ]
    step_x = pw / (len(cands) + 0.4)
    for i, (lbl, true_f, est_f, half_f, n_lbl, col) in enumerate(cands):
        cx = px0 + (i + 0.7) * step_x
        y_true = py0 + ph * (1 - true_f)
        y_est = py0 + ph * (1 - est_f)
        y_hi = py0 + ph * (1 - min(0.92, est_f + half_f))
        y_lo = py0 + ph * (1 - max(0.06, est_f - half_f))
        # Uncertainty bar
        c.line(cx, y_hi, cx, y_lo, stroke=col, sw=2.2)
        c.line(cx - 7, y_hi, cx + 7, y_hi, stroke=col, sw=1.8)
        c.line(cx - 7, y_lo, cx + 7, y_lo, stroke=col, sw=1.8)
        # True J(p) square outline
        c.rect(cx - 5.5, y_true - 5.5, 11, 11, fill=WHITE, stroke=INK, sw=1.4)
        # Empirical J_hat(p) filled dot
        c.circle(cx, y_est, 5.2, fill=col)
        c.text(cx, py0 + ph + 16, lbl.split("\n")[0], size=11, fill=INK, weight=700, anchor="middle", family=MONO)
        if "\n" in lbl:
            c.text(cx, py0 + ph + 30, lbl.split("\n")[1], size=9.8, fill=MUTED, anchor="middle")
        c.text(cx, y_hi - 8, n_lbl, size=9.5, fill=col, weight=600, anchor="middle", family=MONO)

    # Clean non-overlapping callout for Winner's Curse placed left of p_3
    p3x = px0 + 3.7 * step_x
    c.text(p3x - 90, py0 + 18, "Winner's curse", size=10, fill=ORCHID, weight=700, anchor="middle")
    c.text(p3x - 90, py0 + 31, "(high variance)", size=9.5, fill=MUTED, anchor="middle")
    c.line(p3x - 42, py0 + 24, p3x - 10, py0 + 46, stroke=ORCHID, sw=1.1, marker_end="arrow-ink")

    # Budget constraint summary box inside right panel
    c.rect(rx + 22, ry + 332, rw - 44, 68, fill=PAPER, stroke=RULE, sw=1.0)
    c.text(rx + 36, ry + 353, "BUDGET CONSTRAINT:  sum_{t=1..T} c(x_t, p_t, Y_t) <= B", size=10.5, fill=INK, weight=700, family=MONO)
    c.text(rx + 36, ry + 373, "Square = latent E[r(x,Y)]   ·   Circle = empirical J_hat(p)   ·   Bars = sampling uncertainty", size=10.5, fill=SLATE)
    c.text(rx + 36, ry + 390, "Adaptive allocation concentrates budget on promising prompts, coupling histories.", size=10.5, fill=INDIGO_DARK, weight=600)

    c.footer(
        "FIG. 02",
        "Static prompt rankings correlate weakly with post-PO rankings (mean tau = 0.234 across 8 tasks), motivating budget-constrained adaptive evaluation.",
        "Panel A: Sadjoli et al., ACL 2025 Industry Track (Table 1; DOI 10.18653/v1/2025.acl-industry.44). Panel B: Conceptual schematic (illustrative only).",
        y_rule=538,
    )
    (out_dir / "fig02_prompt_opt_uncertainty.svg").write_text(c.render(), encoding="utf-8")


def build_fig05_response_inventory(data: dict, out_dir: Path) -> None:
    """Figure 5: Verified 20-label x 10-slot Cap-35 realization + actual 10-turn adaptive consumption."""
    c = Canvas(
        1200,
        640,
        "Figure 5 — Prepaid 20-Label Response Inventory and Adaptive Slot Consumption",
        "Verified Cap-35 prepaid allocation (T=30) with 10-turn adaptive trajectory consuming strictly distinct slots.",
    )
    inv = data["verified_sample_inventory"]
    caps = inv["capacities"]
    traj = inv["trajectory"]
    consumed = {(step["label"], step["slot"]): step["turn"] for step in traj}
    layers = inv["layer_counts"]

    c.header(
        "20-Label Prepaid Response Inventory & Trajectory Consumption",
        f"Exact Cap-35 draw (bank seed={inv['bank_seed']}, total T={inv['total']}/200) serving an adaptive 10-turn client (session seed={inv['session_seed']})",
        pills=[("Base R₁ = 20", False), (f"Layer 2 R₂ = {layers['R2']}", False), (f"T = {inv['total']} / 200", True)],
    )

    # Main 20x10 Grid: columns = prompt labels 0..19, rows = slot index 0..9 (bottom-up: slot 0 at bottom!)
    gx, gy = 98, 128
    cw, ch = 36, 28
    gap_x, gap_y = 6, 5

    c.text(gx, gy - 12, "PROMPT LABEL i  (0 .. 19)  ·  NUMBERS INSIDE BLACK CELLS INDICATE ADAPTIVE TURN t IN 1..10", size=10.5, fill=SLATE, weight=600, family=MONO)

    # Row labels (Slot index 0..9, slot 9 at top, slot 0 at bottom)
    for row_idx in range(10):
        slot_idx = 9 - row_idx
        ry = gy + row_idx * (ch + gap_y)
        c.text(gx - 12, ry + 18, f"slot {slot_idx}", size=10.5, fill=SLATE, anchor="end", family=MONO)

    # Draw 20 x 10 lattice
    for label in range(20):
        cap = caps[label]
        cx = gx + label * (cw + gap_x)
        # Column header at bottom
        c.text(cx + cw / 2, gy + 10 * (ch + gap_y) + 16, f"{label:02d}", size=10.5, fill=INK, weight=700, anchor="middle", family=MONO)
        c.text(cx + cw / 2, gy + 10 * (ch + gap_y) + 32, f"C={cap}", size=9.2, fill=INDIGO_DARK if cap >= 2 else MUTED, weight=600, anchor="middle", family=MONO)
        for row_idx in range(10):
            slot_idx = 9 - row_idx
            ry = gy + row_idx * (ch + gap_y)
            if (label, slot_idx) in consumed:
                turn_no = consumed[(label, slot_idx)]
                c.rect(cx, ry, cw, ch, fill=INK, stroke=INK, sw=1.1)
                c.text(cx + cw / 2, ry + 19, f"t{turn_no}", size=11, fill=WHITE, weight=700, anchor="middle", family=MONO)
            elif slot_idx == 0:
                c.rect(cx, ry, cw, ch, fill=INDIGO, stroke=INDIGO, sw=1.0)
            elif slot_idx < cap:
                c.rect(cx, ry, cw, ch, fill="url(#hatch-indigo)", stroke=INDIGO, sw=1.0)
            else:
                c.rect(cx, ry, cw, ch, fill=PAPER, stroke=RULE, sw=0.8)

    # Right-side summary column
    sx = gx + 20 * (cw + gap_x) + 26
    sw = 1156 - sx
    c.rect(sx, gy, sw, 326, fill=CARD, stroke=RULE, sw=1.0)
    c.text(sx + 16, gy + 24, "REALIZED SUMMARY", size=10.5, fill=INK, weight=700, family=MONO)
    c.text(sx + 16, gy + 72, str(inv["total"]), size=48, fill=INK, weight=700)
    c.text(sx + 82, gy + 58, "/ 200", size=16, fill=MUTED, weight=600, family=MONO)
    c.text(sx + 82, gy + 74, "bought", size=11, fill=SLATE)
    c.line(sx + 16, gy + 88, sx + sw - 16, gy + 88, stroke=RULE, sw=0.9)

    stats = [
        ("Layer 1 (Cᵢ ≥ 1)", f"{layers['R1']}"),
        ("Layer 2 (Cᵢ ≥ 2)", f"{layers['R2']}"),
        ("Layer 3 (Cᵢ ≥ 3)", f"{layers['R3']}"),
        ("Consumed turns", "10"),
        ("Repeated label", "i=11 (3x)"),
        ("Slot reuse", "0 (exact)"),
    ]
    for i, (k, v) in enumerate(stats):
        sy = gy + 112 + i * 27
        c.text(sx + 16, sy, k, size=11, fill=SLATE)
        c.text(sx + sw - 16, sy, v, size=11, fill=INK if i < 4 else INDIGO_DARK, weight=700, anchor="end", family=MONO)

    c.line(sx + 16, gy + 272, sx + sw - 16, gy + 272, stroke=RULE, sw=0.9)
    c.text(sx + 16, gy + 292, "Notice label 11:", size=10.5, fill=INK, weight=700)
    c.text(sx + 16, gy + 308, "Slots 0,1,2 used at t1,t5,t6.", size=10, fill=SLATE)

    # Legend bar below grid
    ly = 516
    nx = c.legend_swatch(gx, ly, "Consumed in trajectory (10)", INK, INK)
    nx = c.legend_swatch(nx, ly, "Unused base slot (12)", INDIGO, INDIGO)
    nx = c.legend_swatch(nx, ly, "Unused layer 2+ slot (8)", "url(#hatch-indigo)", INDIGO)
    c.legend_swatch(nx, ly, "Unpurchased slot (170)", PAPER, RULE)

    c.footer(
        "FIG. 05",
        "Realized Cap-35 prepaid inventory (T = 30 responses across 20 prompt labels) serving an adaptive 10-turn trajectory with zero slot reuse.",
        "Generated directly from prompt_replay.Archive (hard_cap_35.json, bank seed=11, session seed=17, synthetic replies seed=83).",
        y_rule=548,
    )
    (out_dir / "fig05_response_inventory.svg").write_text(c.render(), encoding="utf-8")


def build_fig07_baselines(data: dict, out_dir: Path) -> None:
    """Figure 7: Expected prepaid inventory across ALL verified baselines (Full scale + 29..38 detail)."""
    c = Canvas(
        1200,
        700,
        "Figure 7 — Expected Prepaid Inventory Across Verified Baselines and Challengers",
        "Two-panel quantitative chart comparing Full, Dedicated Rounds, RankMax, Rank, Cubitt-Ding List, Switch, Return, Wildcard, Cap-31, Ten Cap-35, and Independent Reconstruction.",
    )
    c.header(
        "Expected Prepaid Inventory: All Verified Baselines & Ties",
        "Complete equal-price responses per question (Q=20, K=10, max pᵢ ≤ 0.1); full scale (left) and 29–38 close-up (right)",
        pills=[("Naive: -85.2%", False), ("vs Return: -6.49%", False), ("vs Wildcard: -2.01%", True), ("vs Recon: 0%", False)],
    )

    baselines = data["baselines"]

    # LEFT PANEL: Full-scale horizontal bars (0 to 200) for major structural tiers
    lx, ly, lw, lh = 44, 104, 464, 502
    c.rect(lx, ly, lw, lh, fill=CARD, stroke=RULE, sw=1.0)
    c.text(lx + 18, ly + 25, "A. FULL SCALE (0 TO 200 PREPAID RESPONSES)", size=10.5, fill=INK, weight=700, family=MONO)

    full_subset = [
        b for b in baselines
        if b["name"] in (
            "Exhaustive Full",
            "Dedicated Rounds",
            "RankMax",
            "Rank",
            "Cubitt-Ding List",
            "Switch (pre-lock)",
            "Return (pre-lock)",
            "Wildcard (post-lock)",
            "Ten Cap-35 (study optimum)",
        )
    ]

    px0, px1 = lx + 162, lx + 402
    def x_full(v: float) -> float:
        return px0 + (v / 200.0) * (px1 - px0)

    top_y = ly + 52
    row_h = 44
    for tick in (0, 50, 100, 150, 200):
        tx = x_full(tick)
        c.line(tx, top_y - 8, tx, top_y + len(full_subset) * row_h + 2, stroke=RULE, sw=0.8, dash="3 3")
        c.text(tx, top_y + len(full_subset) * row_h + 18, str(tick), size=10, fill=MUTED, anchor="middle", family=MONO)

    cat_colors = {
        "naive": VERMILION,
        "baseline": SLATE,
        "published_reduction": INK,
        "internal_prelock": SLATE,
        "lower_bound": "url(#hatch-ink)",
        "internal_postlock": ORCHID,
        "optimal_capped": "url(#hatch-indigo)",
        "optimal": INDIGO,
    }

    short_names = {
        "Exhaustive Full": "Exhaustive Full",
        "Dedicated Rounds": "Dedicated Rounds (≥)",
        "RankMax": "RankMax",
        "Rank": "Rank",
        "Cubitt-Ding List": "Cubitt-Ding List",
        "Switch (pre-lock)": "Switch (pre-lock)",
        "Return (pre-lock)": "Return (pre-lock)",
        "Wildcard (post-lock)": "Wildcard (post-lock)",
        "Ten Cap-35 (study optimum)": "Ten Cap-35 (Opt.)",
    }

    for i, b in enumerate(full_subset):
        ry = top_y + i * row_h
        val = b["expected_purchases"]
        col = cat_colors[b["category"]]
        c.text(px0 - 10, ry + 16, short_names[b["name"]], size=11, fill=INK if b["category"] in ("optimal", "naive", "internal_postlock") else SLATE, weight=700 if b["category"] == "optimal" else 500, anchor="end")
        bar_w = x_full(val) - px0
        stroke = INK if "hatch" in col else col
        c.rect(px0, ry + 3, bar_w, 20, fill=col, stroke=stroke, sw=0.9)
        lbl_v = f"≥{val:.0f}" if b["is_lower_bound"] else f"{val:.2f}"
        c.text(px0 + bar_w + 6, ry + 17, lbl_v, size=10.5, fill=INK, weight=700 if b["category"] == "optimal" else 500, family=MONO)

    # Zoom indicator bracket on Panel A
    zx = x_full(38.0)
    c.rect(px0, top_y + 3 * row_h - 4, zx - px0, 6 * row_h + 4, fill="none", stroke=INDIGO, sw=1.1, dash="4 3")
    c.text(zx + 8, top_y + 8.6 * row_h + 4, "Zoomed in Panel B →", size=9.8, fill=INDIGO_DARK, weight=700, family=MONO)
    c.text((px0 + px1) / 2, ly + lh - 18, "Expected Prepaid Complete Responses", size=10.2, fill=SLATE, anchor="middle")

    # RIGHT PANEL: Detailed Zoomed Comparison (29.0 to 38.0) — ALL strong baselines, floors & ties!
    rx, ry, rw, rh = 526, 104, 630, 502
    c.rect(rx, ry, rw, rh, fill=CARD, stroke=INDIGO, sw=1.1)
    c.text(rx + 18, ry + 25, "B. COMPETITIVE REGIME DETAIL (29.0 TO 38.0 RESPONSES · LINEAR SCALE)", size=10.5, fill=INDIGO_DARK, weight=700, family=MONO)

    detail_rows = [b for b in baselines if b["expected_purchases"] <= 38.0]
    dx0, dx1 = rx + 214, rx + 476
    vmin, vmax = 29.0, 38.0
    def x_det(v: float) -> float:
        return dx0 + (v - vmin) / (vmax - vmin) * (dx1 - dx0)

    dtop = ry + 48
    drow = 31
    for tick in (29, 30, 31, 32, 33, 34, 35, 36, 37, 38):
        tx = x_det(tick)
        c.line(tx, dtop - 6, tx, dtop + len(detail_rows) * drow + 2, stroke=RULE, sw=0.75, dash="3 3")
        c.text(tx, dtop + len(detail_rows) * drow + 18, str(tick), size=10, fill=MUTED, anchor="middle", family=MONO)

    # Optimal vertical reference line at 29.6908
    x_opt = x_det(data["theorem"]["optimal_mean"])
    c.line(x_opt, dtop - 8, x_opt, dtop + len(detail_rows) * drow + 4, stroke=INDIGO_DARK, sw=1.5)

    for i, b in enumerate(detail_rows):
        y = dtop + i * drow
        val = b["expected_purchases"]
        col = cat_colors[b["category"]]
        is_opt = b["category"] == "optimal" or b["name"] == "Independent Reconstruction"
        c.text(dx0 - 10, y + 15, b["name"], size=10.6, fill=INK if is_opt or b["name"].startswith("Wildcard") or b["name"].startswith("Return") else SLATE, weight=700 if is_opt else 500, anchor="end")
        bar_w = max(2.0, x_det(val) - dx0)
        stroke = INDIGO if col == "url(#hatch-indigo)" else (INK if "hatch" in col else col)
        c.rect(dx0, y + 3, bar_w, 17, fill=col, stroke=stroke, sw=1.0)
        pref = "≥" if b["is_lower_bound"] else ""
        sav_txt = "0.00% tie" if b["name"] == "Independent Reconstruction" else ("OPT" if b["category"] == "optimal" else f"-{b['ten_saving_pct']:.2f}%")
        c.text(dx1 + 10, y + 15, f"{pref}{val:5.2f} ({sav_txt})", size=9.8, fill=INDIGO_DARK if is_opt else (ORCHID if "Wildcard" in b["name"] else SLATE), weight=700 if is_opt or "Wildcard" in b["name"] else 500, family=MONO)

    # Clean non-overlapping axis title + bottom note
    c.text((dx0 + dx1) / 2, dtop + len(detail_rows) * drow + 38, "Expected Prepaid Complete Responses (axis begins at 29.0)", size=10.2, fill=SLATE, anchor="middle")
    c.text(rx + 18, ry + rh - 14, "Hatched black = analytical floor for restricted class · Independent Reconstruction ties Ten at 29.6908.", size=9.5, fill=MUTED, family=MONO)

    c.footer(
        "FIG. 07",
        "Comparing all verified baselines on equal-price complete responses: -85.15% vs Full, -19.72% vs Cubitt-Ding, -6.49% vs Return, -2.01% vs Wildcard, 0% tie vs Reconstruction.",
        "Computed directly from figures/data/verified_metrics.json via prompt_replay.baseline_table(). Counts complete responses, not GPU time or dollars.",
        y_rule=624,
    )
    (out_dir / "fig07_baseline_comparison.svg").write_text(c.render(), encoding="utf-8")


def build_fig08_hard_budget(data: dict, out_dir: Path) -> None:
    """Figure 8: Hard-budget frontier (Cap <= 30 infeasible, Caps 31..35 exact) + PMF & tail bands."""
    c = Canvas(
        1200,
        630,
        "Figure 8 — Hard-Budget Feasibility Frontier and Inventory Dispersion",
        "Left: Minimum expected inventory as a function of hard cap B (infeasible for B<=30, discrete verified points at B=31..35). Right: Realized total PMFs for Cap-31 vs Cap-35.",
    )
    c.header(
        "Hard-Budget Frontier & Realized Inventory Dispersion",
        "Cap <= 30 is provably infeasible; Cap 31 costs +0.1375% above optimum; Cap 35 is the smallest cap preserving exact minimum mean",
        pills=[("Cap <= 30: Infeasible", False), ("Cap 31: +0.1375%", False), ("Cap 35: Exact Opt", True)],
    )

    frontier = data["frontier"]
    opt_mean = data["theorem"]["optimal_mean"]

    # LEFT PANEL: Hard-budget frontier (discrete points ONLY — no unsupported interpolation!)
    lx, ly, lw, lh = 44, 106, 566, 428
    c.rect(lx, ly, lw, lh, fill=CARD, stroke=RULE, sw=1.0)
    c.text(lx + 18, ly + 26, "A. HARD-BUDGET PARETO FRONTIER (EXACT DISCRETE VALUES)", size=10.5, fill=INK, weight=700, family=MONO)
    c.text(lx + 18, ly + 44, "Excess expected responses above unrestricted optimum 29.69080076 (log scale)", size=11, fill=SLATE)

    px0, py0, pw, ph = lx + 78, ly + 74, 456, 266

    # x-axis: caps 29, 30, 31, 32, 33, 34, 35, 36
    caps_x = [29, 30, 31, 32, 33, 34, 35, 36]
    def x_cap(b: float) -> float:
        return px0 + (b - 28.5) / 8.0 * pw

    # Infeasible shaded zone for B <= 30.5 with crisp opaque callout plate
    inf_w = x_cap(30.45) - px0
    c.rect(px0, py0, inf_w, ph, fill="url(#hatch-vermilion)", stroke=VERMILION, sw=1.0)
    c.rect(px0 + 8, py0 + 68, inf_w - 16, 86, fill=VERMILION_SOFT, stroke=VERMILION, sw=1.0)
    c.text(px0 + inf_w / 2, py0 + 90, "INFEASIBLE", size=11.5, fill=VERMILION, weight=700, anchor="middle", family=MONO)
    c.text(px0 + inf_w / 2, py0 + 109, "B ≤ 30", size=11, fill=INK, weight=700, anchor="middle", family=MONO)
    c.text(px0 + inf_w / 2, py0 + 128, "TV gap ≥", size=9.5, fill=SLATE, anchor="middle", family=MONO)
    c.text(px0 + inf_w / 2, py0 + 143, "7.67e-5", size=10.2, fill=VERMILION, weight=700, anchor="middle", family=MONO)

    # y-axis: log10(excess) from 1e-10 (exact 0 band at bottom) up to 1e-1
    # Bottom band reserved explicitly for exact zero excess (B = 35, 36)
    y_zero_band = py0 + ph - 22
    def y_exc(exc: float) -> float:
        if exc <= 0:
            return y_zero_band
        # Map log10(exc) in [-9.5, -1.0] to [py0 + ph - 52, py0 + 20]
        lv = math.log10(exc)
        t = (lv - (-9.5)) / (-1.0 - (-9.5))
        return (py0 + ph - 52) - t * (ph - 72)

    # Horizontal grid lines
    for exp_v in (-9, -7, -5, -3, -1):
        gy = y_exc(10.0**exp_v)
        c.line(px0, gy, px0 + pw, gy, stroke=RULE, sw=0.8, dash="3 3")
        c.text(px0 - 8, gy + 4, f"1e{exp_v}", size=10, fill=MUTED, anchor="end", family=MONO)

    # Zero-excess baseline band
    c.line(px0, y_zero_band, px0 + pw, y_zero_band, stroke=INDIGO, sw=1.2, dash="5 3")
    c.text(px0 - 8, y_zero_band + 4, "0 (exact)", size=9.8, fill=INDIGO_DARK, weight=700, anchor="end", family=MONO)

    # Axes
    c.line(px0, py0, px0, py0 + ph, stroke=INK, sw=1.2)
    c.line(px0, py0 + ph, px0 + pw, py0 + ph, stroke=INK, sw=1.2)
    for b in caps_x:
        tx = x_cap(b)
        c.line(tx, py0 + ph, tx, py0 + ph + 5, stroke=INK, sw=1.0)
        c.text(tx, py0 + ph + 20, str(b), size=10.5, fill=VERMILION if b <= 30 else INK, weight=700 if b in (31, 35) else 500, anchor="middle", family=MONO)
    c.text(px0 + pw / 2, py0 + ph + 40, "Maximum Permitted Prepaid Responses (Hard Cap B)", size=11, fill=SLATE, anchor="middle")
    c.text(lx + 18, py0 + ph / 2, "Mean Premium E[T] - 29.69080076", size=10.5, fill=SLATE, weight=600, anchor="middle", rotate=-90)

    # Plot discrete verified points (NO continuous curve interpolation!)
    point_labels = {
        31: ("+0.04082", (+4, -12)),
        32: ("+5.73e-5", (+6, -12)),
        33: ("+4.26e-7", (+6, -12)),
        34: ("+4.5e-9", (+6, -12)),
        35: ("Exact 0 (min cap)", (-8, -14)),
    }
    for item in frontier:
        b = item["cap"]
        exc = max(0.0, item["mean"] - opt_mean)
        cx = x_cap(b)
        cy = y_exc(exc)
        col = ORCHID if b == 31 else INDIGO
        c.circle(cx, cy, 6.0, fill=col, stroke=WHITE, sw=1.5)
        lbl, (dx, dy) = point_labels[b]
        c.text(cx + dx, cy + dy, lbl, size=10, fill=col if b != 35 else INDIGO_DARK, weight=700, anchor="middle" if b != 35 else "end", family=MONO)

    # Also plot Cap-36 (initial certificate, exact 0 excess)
    c.circle(x_cap(36), y_exc(0.0), 5.0, fill=WHITE, stroke=INDIGO, sw=1.8)
    c.text(x_cap(36), y_exc(0.0) - 12, "Cap 36", size=9.5, fill=SLATE, anchor="middle", family=MONO)

    c.text(lx + 18, ly + lh - 14, "Discrete integer budgets only (no unsupported interpolation between integer caps).", size=9.8, fill=MUTED, family=MONO)

    # RIGHT PANEL: Realized Total PMF P(T = t) comparing Cap-31 vs Cap-35 (minimum variance)
    rx, ry, rw, rh = 626, 106, 530, 428
    c.rect(rx, ry, rw, rh, fill=CARD, stroke=RULE, sw=1.0)
    c.text(rx + 18, ry + 26, "B. REALIZED TOTAL INVENTORY PMF  ·  CAP-31 vs. CAP-35", size=10.5, fill=INK, weight=700, family=MONO)
    c.text(rx + 18, ry + 44, "Exact probability mass P(T = t); convex-order minimum-variance plans", size=11, fill=SLATE)

    pmf31 = {int(k): v for k, v in frontier[0]["pmf"].items()}
    pmf35 = {int(k): v for k, v in frontier[4]["pmf"].items()}

    qx0, qy0, qw, qh = rx + 62, ry + 78, 438, 224
    totals = [28, 29, 30, 31, 32, 33, 34, 35]
    ymax = 0.52

    for tick in (0.0, 0.1, 0.2, 0.3, 0.4, 0.5):
        gy = qy0 + qh * (1 - tick / ymax)
        c.line(qx0, gy, qx0 + qw, gy, stroke=RULE, sw=0.8, dash="3 3")
        c.text(qx0 - 8, gy + 4, f"{tick:.1f}", size=10, fill=MUTED, anchor="end", family=MONO)

    c.line(qx0, qy0, qx0, qy0 + qh, stroke=INK, sw=1.2)
    c.line(qx0, qy0 + qh, qx0 + qw, qy0 + qh, stroke=INK, sw=1.2)

    grp_w = qw / len(totals)
    bw = 18
    for i, t in enumerate(totals):
        gx_center = qx0 + (i + 0.5) * grp_w
        p31 = pmf31.get(t, 0.0)
        p35 = pmf35.get(t, 0.0)
        if p31 > 0:
            h31 = max(2.0, (p31 / ymax) * qh)
            c.rect(gx_center - bw - 1.5, qy0 + qh - h31, bw, h31, fill=ORCHID)
            if p31 >= 0.05:
                c.text(gx_center - bw / 2 - 4.0, qy0 + qh - h31 - 5, f"{p31:.2f}", size=9.0, fill=ORCHID, weight=700, anchor="middle", family=MONO)
        if p35 > 0:
            h35 = max(2.0, (p35 / ymax) * qh)
            c.rect(gx_center + 1.5, qy0 + qh - h35, bw, h35, fill=INDIGO)
            if p35 >= 0.05:
                c.text(gx_center + bw / 2 + 4.0, qy0 + qh - h35 - 5, f"{p35:.2f}", size=9.0, fill=INDIGO_DARK, weight=700, anchor="middle", family=MONO)
        c.text(gx_center, qy0 + qh + 17, str(t), size=10.5, fill=INK, weight=600, anchor="middle", family=MONO)

    c.text(qx0 + qw / 2, qy0 + qh + 36, "Realized Total Prepaid Responses T", size=11, fill=SLATE, anchor="middle")
    c.legend_swatch(qx0, ry + 360, "Cap-31 (Var = 0.4568, max 31)", ORCHID, ORCHID, size=11)
    c.legend_swatch(qx0 + 232, ry + 360, "Cap-35 (Var = 0.5185, max 35)", INDIGO, INDIGO, size=11)

    # Rare tail note box
    c.rect(rx + 22, ry + 374, rw - 44, 42, fill=PAPER, stroke=RULE, sw=0.9)
    c.text(rx + 32, ry + 391, "Cap-35 tails: P(32)=1.09e-2 · P(33)=2.46e-5 · P(34)=1.80e-7 · P(35)=2.0e-9", size=8.9, fill=SLATE, family=MONO)
    c.text(rx + 32, ry + 407, "Sharp variance range across all unrestricted mean-opt plans: [0.518461, 0.549720]", size=8.9, fill=INDIGO_DARK, weight=600, family=MONO)

    c.footer(
        "FIG. 08",
        "Exact hard-budget frontier establishing Cap 31 as minimum feasible budget and Cap 35 as minimum budget preserving the exact 29.69080076 expectation.",
        "Verified via prompt_replay.verify_hard_cap() and verify_tail_bounds(); figures/data/verified_metrics.json.",
        y_rule=552,
    )
    (out_dir / "fig08_hard_budget_frontier.svg").write_text(c.render(), encoding="utf-8")


def build_fig10_protocol(data: dict, out_dir: Path) -> None:
    """Figure 10: Experimental protocol separation & exact operational collection status (outcomes masked)."""
    c = Canvas(
        1200,
        640,
        "Figure 10 — Frozen Experimental Protocol and Verified Collection Status",
        "Illustrates separation of development, confirmation, replication, and transfer panels with exact C1/C2 operational collection status under masking.",
    )
    c.header(
        "Frozen Experimental Protocol & Verified Collection Status",
        "Study isolated-replay-1: operational collection progress only; protected scientific outcomes remain masked and unopened",
        pills=[("Campaign Stopped", False), ("C1 Complete", False), ("C2 Midpoint", False), ("Outcomes Masked", True)],
    )

    # Top workflow strip: Development -> Design & Inputs Lock -> Masked Collection -> Sealed Analysis (Not Executed)
    stages = [
        ("1. DEVELOPMENT", "Separate training pilots\n(ARC, CSQA, GSM8K)\nPower & protocol design", CARD, SLATE),
        ("2. FROZEN LOCKS", "design_lock.json before test\ninputs_lock.json before GPU\nDisjoint C & R halves", INDIGO_SOFT, INDIGO),
        ("3. MASKED COLLECTION", "Stopped by owner:\nC1 480/480 · C2 128/256\nC3, R1-R3, C4, R4 unrun", ORCHID_SOFT, ORCHID),
        ("4. SEALED ANALYSIS", "NOT EXECUTED\nProtected outcomes masked\nZero confirmatory claims", VERMILION_SOFT, VERMILION),
    ]
    sw = 264
    sgap = 18
    for i, (h, body, bg, st) in enumerate(stages):
        sx = 44 + i * (sw + sgap)
        c.rect(sx, 102, sw, 92, fill=bg, stroke=st, sw=1.2)
        c.text(sx + 14, 123, h, size=10.5, fill=st if st != SLATE else INK, weight=700, family=MONO)
        for li, ln in enumerate(body.split("\n")):
            c.text(sx + 14, 143 + li * 16, ln, size=11, fill=INK if li == 0 and i == 3 else SLATE, weight=700 if li == 0 and i == 3 else 400)
        if i < 3:
            c.line(sx + sw + 2, 148, sx + sw + sgap - 2, 148, stroke=INK, sw=1.4, marker_end="arrow-ink")

    # Panel Grid: 8 study panels using discrete 16-question block waffle strips!
    # Each small square = 16 questions (so 480 = 30 squares, 256 = 16 squares, 192 = 12 squares, 128 = 8 squares!)
    panels = data["collection_status"]["panels"]
    c.rect(44, 212, 1112, 314, fill=CARD, stroke=RULE, sw=1.0)
    c.text(62, 236, "PANEL-BY-PANEL OPERATIONAL COLLECTION STATUS (EACH SQUARE = 16 QUESTIONS · OUTCOMES MASKED)", size=10.5, fill=INK, weight=700, family=MONO)

    # Columns: Panel | Task & Model | Role | Discrete Waffle Progress | Count & Status
    headers = [(62, "PANEL"), (126, "TASK & MODEL"), (354, "ROLE"), (466, "COLLECTED BLOCKS (1 SQ = 16 ITEMS)"), (884, "OPERATIONAL STATUS")]
    for hx, htxt in headers:
        c.text(hx, 260, htxt, size=9.8, fill=MUTED, weight=700, family=MONO)
    c.line(60, 268, 1140, 268, stroke=RULE, sw=0.9)

    sq = 10.8
    gap = 2.6
    for i, p in enumerate(panels):
        ry = 278 + i * 28
        code = p["code"]
        planned_sq = p["planned_n"] // 16
        done_sq = p["collected_n"] // 16
        # Highlight row subtly for C1 / C2
        if p["collected_n"] > 0:
            c.rect(60, ry - 4, 1080, 24, fill=INDIGO_SOFT if done_sq == planned_sq else PAPER, opacity=0.65)
        c.text(62, ry + 12, code, size=11.5, fill=INK, weight=700, family=MONO)
        c.text(126, ry + 12, f"{p['task']} · {p['model']}", size=11.5, fill=INK if p["collected_n"] > 0 else SLATE, weight=600 if p["collected_n"] > 0 else 400)
        c.text(354, ry + 12, p["role"], size=10.8, fill=MUTED)

        for b_idx in range(planned_sq):
            bx = 466 + b_idx * (sq + gap)
            by = ry + 2.0
            if b_idx < done_sq:
                if done_sq == planned_sq:
                    c.rect(bx, by, sq, sq, fill=INDIGO, stroke=INDIGO, sw=0.8)
                else:
                    c.rect(bx, by, sq, sq, fill="url(#hatch-indigo)", stroke=INDIGO, sw=0.9)
            else:
                c.rect(bx, by, sq, sq, fill=WHITE, stroke=CELL_STROKE, sw=0.8)

        status_col = INDIGO_DARK if done_sq == planned_sq else (ORCHID if done_sq > 0 else MUTED)
        c.text(884, ry + 12, f"{p['collected_n']:3d}/{p['planned_n']:3d}  {p['status']}", size=10.3, fill=status_col, weight=700 if done_sq > 0 else 500, family=MONO)

    # Bottom disclaimer banner inside panel card
    c.rect(60, 504, 1080, 16, fill="none")
    nx = c.legend_swatch(62, 514, "Complete & masked (C1: 480/480)", INDIGO, INDIGO, size=10)
    nx = c.legend_swatch(nx, 514, "Verified midpoint & masked (C2: 128/256)", "url(#hatch-indigo)", INDIGO, size=10)
    c.legend_swatch(nx, 514, "Not collected (1,504 planned items remaining)", WHITE, CELL_STROKE, size=10)

    c.footer(
        "FIG. 10",
        "Prospective protocol architecture and verified operational collection status: 608 of 2,112 planned items collected under masking before campaign stop.",
        "Authorized operational metadata (protocols/study_design.json, RESEARCH_STATE.md). Collection progress implies zero empirical performance claims.",
        y_rule=556,
    )
    (out_dir / "fig10_experimental_protocol.svg").write_text(c.render(), encoding="utf-8")


def generate_all(data: dict, out_dir: Path) -> None:
    build_fig02_prompt_opt_uncertainty(data, out_dir)
    build_fig05_response_inventory(data, out_dir)
    build_fig07_baselines(data, out_dir)
    build_fig08_hard_budget(data, out_dir)
    build_fig10_protocol(data, out_dir)
