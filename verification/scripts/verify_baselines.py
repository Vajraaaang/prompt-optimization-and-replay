#!/usr/bin/env python3
"""Recompute and display the verified equal-price baseline comparison table (Q=20, K=10)."""

from __future__ import annotations

from prompt_replay import baseline_table, switch_certificate


def main() -> None:
    if not __debug__:
        raise RuntimeError("Run without -O so assertions remain active.")

    sw = switch_certificate()
    print(
        f"Verified Switch dual certificate: support={sw['support']}, "
        f"minimum={float(sw['minimum']):.10f}, tail_start={sw['tail_start']}"
    )
    print()
    print(
        f"{'Method / Class':<32} {'Mean':>14} {'Cap':>6} {'Ten Saving':>11} {'Category':<18}"
    )
    print("-" * 88)
    for row in baseline_table():
        prefix = ">=" if row.is_lower_bound else "  "
        cap_str = str(row.hard_cap) if row.hard_cap is not None else "—"
        sav_str = f">={row.ten_saving_pct:6.2f}%" if row.is_lower_bound else f"  {row.ten_saving_pct:6.2f}%"
        print(
            f"{row.name:<32} {prefix}{row.expected_purchases:12.6f} {cap_str:>6} "
            f"{sav_str:>11} {row.category:<18}"
        )


if __name__ == "__main__":
    main()
