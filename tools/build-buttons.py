#!/usr/bin/env python3
"""tools/build-buttons.py — assets/btn-*.svg, terminal-pill link buttons."""
import os

FONT = ("ui-monospace, 'SF Mono', SFMono-Regular, Menlo, Consolas, "
        "'Liberation Mono', monospace")
FS, ADV = 13.0, 0.6 * 13.0
H = 32
PL, PR, GAP = 14, 16, 8
MINT = "#D3F8EA"

BUTTONS = [
    ("portfolio", "↗", "btn-portfolio.svg", "#3DE8A0"),
    ("github",    "↗", "btn-github.svg",    "#D3F8EA"),
    ("instagram", "◎", "btn-instagram.svg", "#6FE3F2"),
    ("mail",      "✉", "btn-mail.svg",      "#FCEE4B"),
]


def build(label, glyph, color):
    w = PL + ADV + GAP + len(label) * ADV + PR
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" height="{H}" viewBox="0 0 {w:.1f} {H}" role="img" aria-label="{label}">
<defs><linearGradient id="p" x1="0" y1="0" x2="0" y2="1">
<stop offset="0" stop-color="#101A1B"/><stop offset="1" stop-color="#0A0F10"/></linearGradient></defs>
<rect x="0.5" y="0.5" width="{w-1:.1f}" height="{H-1}" rx="{H/2:.0f}" fill="url(#p)" stroke="#223133"/>
<rect x="5.5" y="8" width="2" height="{H-16}" rx="1" fill="{color}" fill-opacity="0.9"/>
<text x="{PL:.1f}" y="{H/2+4.4:.1f}" font-family="{FONT}" font-size="{FS}" fill="{color}">{glyph}</text>
<text x="{PL+ADV+GAP:.1f}" y="{H/2+4.4:.1f}" font-family="{FONT}" font-size="{FS}" fill="{MINT}" letter-spacing="0.2">{label}</text>
</svg>
''', w


if __name__ == "__main__":
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    total = 0
    for label, glyph, fn, color in BUTTONS:
        svg, w = build(label, glyph, color)
        open(os.path.join(root, "assets", fn), "w", encoding="utf-8").write(svg)
        total += w
        print(f"{fn}: {w:.0f}x{H}")
    print(f"row ≈ {total + 14*(len(BUTTONS)-1):.0f}px")
