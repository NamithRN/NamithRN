#!/usr/bin/env python3
"""Generates assets/btn-*.svg — terminal-chip link buttons for the profile README."""
import os

OUTDIR = "assets"
BG     = "#0B1012"
BORDER = "#223133"
GREEN  = "#3DE8A0"
MINT   = "#CFF7E8"
FONT = ("ui-monospace, 'SF Mono', SFMono-Regular, Menlo, Consolas, "
        "'Liberation Mono', monospace")

FS = 13.5
ADV = 0.6 * FS
H = 34
PADL = 15
PADR = 17
GAP = 9

BUTTONS = [
    ("portfolio", "↗", "btn-portfolio.svg", GREEN),
    ("github",    "↗", "btn-github.svg",    MINT),
    ("instagram", "◎", "btn-instagram.svg", "#6FE3F2"),
    ("mail",      "✉", "btn-mail.svg",      "#F2D06B"),
]


def width_of(label):
    # glyph + gap + label
    return PADL + 1 * ADV + GAP + len(label) * ADV + PADR


def build(label, glyph, color):
    w = width_of(label)
    o = []
    o.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" height="{H}" '
             f'viewBox="0 0 {w:.1f} {H}" role="img" aria-label="{label}">')
    o.append("<defs>")
    o.append('<linearGradient id="chip" x1="0" y1="0" x2="0" y2="1">'
             '<stop offset="0" stop-color="#101719"/><stop offset="1" stop-color="#0A0F11"/></linearGradient>')
    o.append("</defs>")
    o.append(f'<rect x="0.5" y="0.5" width="{w-1:.1f}" height="{H-1}" rx="8" fill="url(#chip)" '
             f'stroke="{BORDER}" stroke-width="1"/>')
    # left accent tick
    o.append(f'<rect x="0.5" y="9" width="2" height="{H-18}" rx="1" fill="{color}" fill-opacity="0.85"/>')
    x = PADL
    o.append(f'<text x="{x:.1f}" y="{H/2 + 4.8:.1f}" font-family="{FONT}" font-size="{FS}" '
             f'fill="{color}">{glyph}</text>')
    x += 1 * ADV + GAP
    o.append(f'<text x="{x:.1f}" y="{H/2 + 4.8:.1f}" font-family="{FONT}" font-size="{FS}" '
             f'fill="{MINT}" letter-spacing="0.2">{label}</text>')
    o.append("</svg>")
    return "\n".join(o) + "\n", w


if __name__ == "__main__":
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    total = 0
    for label, glyph, fn, color in BUTTONS:
        svg, w = build(label, glyph, color)
        open(os.path.join(root, OUTDIR, fn), "w", encoding="utf-8").write(svg)
        total += w
        print(f"{fn}: {w:.0f}x{H}")
    print(f"row width ≈ {total + GAP*20*(len(BUTTONS)-1):.0f}px")
