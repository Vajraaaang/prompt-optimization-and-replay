#!/usr/bin/env python3
"""Reproducibly rebuild all 11 vector SVG figures (and optional 2x PNG exports).

Usage:
    python figures/source/build_figures.py [--refresh-data] [--png]
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "src"))

import build_charts  # noqa: E402
import build_diagrams  # noqa: E402
import export_verified_data  # noqa: E402


CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    shutil.which("google-chrome") or "",
    shutil.which("chromium") or "",
    shutil.which("chromium-browser") or "",
]


def find_chrome() -> str | None:
    for cand in CHROME_CANDIDATES:
        if cand and Path(cand).is_file():
            return cand
    return None


def render_pngs_with_chrome(svg_dir: Path, png_dir: Path) -> None:
    chrome = find_chrome()
    if chrome is None:
        print("Warning: Chrome/Chromium not found; skipping PNG rasterization (SVGs built cleanly).")
        return
    png_dir.mkdir(parents=True, exist_ok=True)
    for svg_path in sorted(svg_dir.glob("*.svg")):
        text = svg_path.read_text(encoding="utf-8")
        m = re.search(r'width="(\d+)"\s+height="(\d+)"', text)
        w, h = (int(m.group(1)), int(m.group(2))) if m else (1200, 620)
        out_png = png_dir / f"{svg_path.stem}.png"
        html_wrapper = png_dir / f"._{svg_path.stem}.html"
        html_wrapper.write_text(
            f'<!doctype html><html><head><meta charset="utf-8">'
            f'<style>html,body{{margin:0;padding:0;background:transparent;overflow:hidden;}}'
            f'svg{{display:block;width:{w}px;height:{h}px;}}</style></head>'
            f'<body>{text}</body></html>',
            encoding="utf-8",
        )
        try:
            subprocess.run(
                [
                    chrome,
                    "--headless=new",
                    "--disable-gpu",
                    "--hide-scrollbars",
                    "--force-device-scale-factor=2",
                    f"--window-size={w},{h}",
                    f"--screenshot={out_png}",
                    html_wrapper.as_uri(),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            print(f"Rendered {out_png.relative_to(REPO)} ({w*2}x{h*2})")
        finally:
            html_wrapper.unlink(missing_ok=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build publication-quality vector SVG figures.")
    parser.add_argument("--refresh-data", action="store_true", help="Re-export verified_metrics.json first.")
    parser.add_argument("--png", action="store_true", help="Also rasterize 2x PNG previews via headless Chrome.")
    args = parser.parse_args()

    data_path = REPO / "figures" / "data" / "verified_metrics.json"
    if args.refresh_data or not data_path.is_file():
        export_verified_data.main()

    data = json.loads(data_path.read_text(encoding="utf-8"))
    out_dir = REPO / "figures" / "rendered"
    out_dir.mkdir(parents=True, exist_ok=True)

    build_diagrams.generate_all(data, out_dir)
    build_charts.generate_all(data, out_dir)

    svgs = sorted(out_dir.glob("*.svg"))
    print(f"Generated {len(svgs)} vector SVG figures in {out_dir.relative_to(REPO)}/")
    for p in svgs:
        print(f"  - {p.name}")

    if args.png:
        render_pngs_with_chrome(out_dir, out_dir / "png")


if __name__ == "__main__":
    main()
