"""Swiss editorial SVG design primitives for publication-grade scientific figures.

Design tokens derived from contemporary quantitative editorial graphics:
- Opaque cool alabaster-lavender paper ground (#EEEDF3) for crisp legibility on
  both GitHub light and dark themes.
- Carbon ink (#111116), architectural hairlines (#C4C4D2), indigo-periwinkle
  (#7666F5) with 45-degree diagonal hatch patterns, signal vermilion (#E34D2B),
  and muted orchid (#C256D4).
"""

from __future__ import annotations

from html import escape

PAPER = "#EEEDF3"
CARD = "#F7F7FB"
INK = "#111116"
SLATE = "#484858"
MUTED = "#727284"
RULE = "#C4C4D2"
CELL_STROKE = "#5B5B6B"
INDIGO = "#7666F5"
INDIGO_DARK = "#5040D4"
INDIGO_SOFT = "#E7E4FD"
VERMILION = "#E34D2B"
VERMILION_SOFT = "#FDEBE7"
ORCHID = "#C256D4"
ORCHID_SOFT = "#F7E7FA"
WHITE = "#FFFFFF"

SANS = "'Helvetica Neue', 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif"
MONO = "'SF Mono', 'JetBrains Mono', 'Menlo', 'Consolas', monospace"


class Canvas:
    """Declarative pure-Python vector SVG builder with consistent editorial chrome."""

    def __init__(self, width: int, height: int, title: str, desc: str = ""):
        self.w = width
        self.h = height
        self.title = title
        self.desc = desc or title
        self.elems: list[str] = []

    def raw(self, snippet: str) -> None:
        self.elems.append(snippet)

    def rect(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        fill: str = "none",
        stroke: str = "none",
        sw: float = 1.0,
        rx: float = 0.0,
        dash: str | None = None,
        opacity: float | None = None,
    ) -> None:
        attrs = [
            f'x="{x:.2f}"',
            f'y="{y:.2f}"',
            f'width="{w:.2f}"',
            f'height="{h:.2f}"',
            f'fill="{fill}"',
        ]
        if stroke != "none":
            attrs.append(f'stroke="{stroke}"')
            attrs.append(f'stroke-width="{sw:.2f}"')
        if rx > 0:
            attrs.append(f'rx="{rx:.2f}"')
        if dash:
            attrs.append(f'stroke-dasharray="{dash}"')
        if opacity is not None:
            attrs.append(f'opacity="{opacity:.3f}"')
        self.elems.append(f"<rect {' '.join(attrs)}/>")

    def line(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        stroke: str = RULE,
        sw: float = 1.0,
        dash: str | None = None,
        marker_end: str | None = None,
    ) -> None:
        attrs = [
            f'x1="{x1:.2f}"',
            f'y1="{y1:.2f}"',
            f'x2="{x2:.2f}"',
            f'y2="{y2:.2f}"',
            f'stroke="{stroke}"',
            f'stroke-width="{sw:.2f}"',
        ]
        if dash:
            attrs.append(f'stroke-dasharray="{dash}"')
        if marker_end:
            attrs.append(f'marker-end="url(#{marker_end})"')
        self.elems.append(f"<line {' '.join(attrs)}/>")

    def path(
        self,
        d: str,
        fill: str = "none",
        stroke: str = INK,
        sw: float = 1.4,
        dash: str | None = None,
        marker_end: str | None = None,
        opacity: float | None = None,
    ) -> None:
        attrs = [f'd="{d}"', f'fill="{fill}"', f'stroke="{stroke}"', f'stroke-width="{sw:.2f}"']
        if dash:
            attrs.append(f'stroke-dasharray="{dash}"')
        if marker_end:
            attrs.append(f'marker-end="url(#{marker_end})"')
        if opacity is not None:
            attrs.append(f'opacity="{opacity:.3f}"')
        self.elems.append(f"<path {' '.join(attrs)}/>")

    def circle(
        self,
        cx: float,
        cy: float,
        r: float,
        fill: str = INK,
        stroke: str = "none",
        sw: float = 1.0,
    ) -> None:
        attrs = [f'cx="{cx:.2f}"', f'cy="{cy:.2f}"', f'r="{r:.2f}"', f'fill="{fill}"']
        if stroke != "none":
            attrs.append(f'stroke="{stroke}"')
            attrs.append(f'stroke-width="{sw:.2f}"')
        self.elems.append(f"<circle {' '.join(attrs)}/>")

    def text(
        self,
        x: float,
        y: float,
        content: str,
        size: float = 13,
        fill: str = INK,
        weight: str | int = 400,
        anchor: str = "start",
        family: str = SANS,
        letter_spacing: float | None = None,
        rotate: float | None = None,
    ) -> None:
        attrs = [
            f'x="{x:.2f}"',
            f'y="{y:.2f}"',
            f'font-family="{family}"',
            f'font-size="{size:.1f}"',
            f'font-weight="{weight}"',
            f'fill="{fill}"',
            f'text-anchor="{anchor}"',
        ]
        if letter_spacing is not None:
            attrs.append(f'letter-spacing="{letter_spacing:.2f}"')
        if rotate is not None:
            attrs.append(f'transform="rotate({rotate:.1f} {x:.2f} {y:.2f})"')
        self.elems.append(f"<text {' '.join(attrs)}>{escape(content)}</text>")

    def pill_strip(
        self,
        x_right: float,
        y: float,
        items: list[tuple[str, bool]],
        h: float = 28,
        pad_x: float = 14,
        font_size: float = 11.5,
    ) -> float:
        """Draw an architectural segmented tab strip aligned to x_right (inspired by reference)."""
        widths = [max(56, len(lbl) * font_size * 0.62 + 2 * pad_x) for lbl, _ in items]
        total_w = sum(widths)
        x0 = x_right - total_w
        cx = x0
        for (lbl, active), w in zip(items, widths):
            self.rect(cx, y, w, h, fill=INK if active else PAPER, stroke=INK, sw=1.0)
            self.text(
                cx + w / 2,
                y + h * 0.65,
                lbl,
                size=font_size,
                fill=WHITE if active else INK,
                weight=600 if active else 500,
                anchor="middle",
                family=SANS,
            )
            cx += w
        return x0

    def header(
        self,
        title: str,
        subtitle: str,
        pills: list[tuple[str, bool]] | None = None,
        pad: float = 44,
    ) -> None:
        self.text(pad, 48, title, size=21, fill=INK, weight=700, family=SANS, letter_spacing=-0.3)
        self.text(pad, 70, subtitle, size=12.5, fill=SLATE, weight=400, family=SANS)
        if pills:
            self.pill_strip(self.w - pad, 30, pills)
        self.line(pad, 84, self.w - pad, 84, stroke=RULE, sw=1.0)

    def footer(
        self,
        fig_code: str,
        caption: str,
        source: str,
        pad: float = 44,
        y_rule: float | None = None,
    ) -> None:
        yr = y_rule if y_rule is not None else self.h - 72
        self.line(pad, yr, self.w - pad, yr, stroke=RULE, sw=1.0)
        self.text(pad, yr + 20, fig_code, size=10.5, fill=MUTED, weight=600, family=MONO, letter_spacing=0.6)
        self.text(pad, yr + 39, caption, size=12.0, fill=INK, weight=500, family=SANS)
        self.text(pad, yr + 56, f"Source: {source}", size=10.5, fill=SLATE, weight=400, family=MONO)

    def legend_swatch(
        self,
        x: float,
        y: float,
        label: str,
        fill: str,
        stroke: str = "none",
        sw: float = 1.0,
        size: float = 12,
    ) -> float:
        self.rect(x, y - size + 2, size, size, fill=fill, stroke=stroke, sw=sw)
        self.text(x + size + 7, y, label, size=11.5, fill=SLATE, weight=500, family=SANS)
        return x + size + 7 + len(label) * 6.5 + 18

    def render(self) -> str:
        defs = f"""<defs>
  <pattern id="hatch-indigo" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
    <rect width="6" height="6" fill="{CARD}"/>
    <line x1="0" y1="0" x2="0" y2="6" stroke="{INDIGO}" stroke-width="1.6"/>
  </pattern>
  <pattern id="hatch-vermilion" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
    <rect width="6" height="6" fill="{VERMILION_SOFT}"/>
    <line x1="0" y1="0" x2="0" y2="6" stroke="{VERMILION}" stroke-width="1.4"/>
  </pattern>
  <pattern id="hatch-orchid" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
    <rect width="6" height="6" fill="{ORCHID_SOFT}"/>
    <line x1="0" y1="0" x2="0" y2="6" stroke="{ORCHID}" stroke-width="1.4"/>
  </pattern>
  <pattern id="hatch-ink" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
    <rect width="6" height="6" fill="{PAPER}"/>
    <line x1="0" y1="0" x2="0" y2="6" stroke="{INK}" stroke-width="1.2"/>
  </pattern>
  <marker id="arrow-ink" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
    <path d="M 1 1.5 L 9 5 L 1 8.5 z" fill="{INK}"/>
  </marker>
  <marker id="arrow-indigo" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
    <path d="M 1 1.5 L 9 5 L 1 8.5 z" fill="{INDIGO}"/>
  </marker>
  <marker id="arrow-vermilion" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
    <path d="M 1 1.5 L 9 5 L 1 8.5 z" fill="{VERMILION}"/>
  </marker>
</defs>"""
        bg = f'<rect x="0.5" y="0.5" width="{self.w - 1}" height="{self.h - 1}" fill="{PAPER}" stroke="{RULE}" stroke-width="1"/>'
        body = "\n  ".join(self.elems)
        return (
            f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
            f'width="{self.w}" height="{self.h}" role="img" aria-label="{escape(self.title)}">\n'
            f"  <title>{escape(self.title)}</title>\n"
            f"  <desc>{escape(self.desc)}</desc>\n"
            f"  {defs}\n"
            f"  {bg}\n"
            f"  {body}\n"
            f"</svg>\n"
        )
