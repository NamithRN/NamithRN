#!/usr/bin/env python3
"""Generates assets/signoff.svg — a slim terminal sign-off used at the end of the profile README."""
import os

OUT = os.environ.get("OUT", "assets/signoff.svg")
STATIC = os.environ.get("STATIC") == "1"

BG_DEEP = "#050708"
BORDER  = "#1E2A2C"
GREEN   = "#3DE8A0"
GDIM    = "#1F7F5C"
MINT    = "#CFF7E8"
GRAY    = "#6B8580"
CHROME  = "#0E1416"

W, H = 900, 88
PAD = 34
FS = 14.5
ADV = 0.6 * FS
FONT = ("ui-monospace, 'SF Mono', SFMono-Regular, Menlo, Consolas, "
        "'Liberation Mono', monospace")

o = []
o.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
         'role="img" aria-label="Terminal sign-off: always learning, always creating, exit 0">')
o.append("<defs>")
o.append('<linearGradient id="edge2" x1="0" y1="0" x2="1" y2="1">'
         '<stop offset="0" stop-color="#3DE8A0" stop-opacity="0.5"/>'
         '<stop offset="0.45" stop-color="#1E2A2C" stop-opacity="0.5"/>'
         '<stop offset="1" stop-color="#6FE3F2" stop-opacity="0.4"/></linearGradient>')
o.append('<linearGradient id="rail2" x1="0" y1="0" x2="0" y2="1">'
         '<stop offset="0" stop-color="#3DE8A0" stop-opacity="0.5"/>'
         '<stop offset="1" stop-color="#6FE3F2" stop-opacity="0.3"/></linearGradient>')
o.append("</defs>")

o.append(f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="14" fill="{BG_DEEP}" '
         'stroke="url(#edge2)" stroke-width="1"/>')
o.append(f'<rect x="14" y="10" width="2" height="{H-20}" rx="1" fill="url(#rail2)"/>')

rows = [
    ([("namith@dev", GREEN, 1, True), (" ~ $ ", GRAY, 1, False), ('echo "always learning. always creating."', MINT, 1, False)], 176),
    ([("always learning. always creating.", MINT, 0.95, False)], 172),
]

def y_of(i):
    return 34 + i * 27

y0, y1 = 32, 59

def line(y, parts, delay):
    spans = ""
    for (s, c, op, b) in parts:
        a = f'fill="{c}"'
        if op != 1.0:
            a += f' fill-opacity="{op}"'
        if b:
            a += ' font-weight="600"'
        spans += f'<tspan {a}>{s}</tspan>'
    o.append(f'<g opacity="{1 if STATIC else 0}">')
    o.append(f'<text x="{PAD}" y="{y}" font-family="{FONT}" font-size="{FS}" xml:space="preserve">{spans}</text>')
    if not STATIC:
        o.append(f'<animate attributeName="opacity" from="0" to="1" dur="0.4s" begin="{delay}s" fill="freeze"/>')
    o.append("</g>")

line(y0, rows[0][0], 0.15)
line(y1, rows[1][0], 0.8)

# blinking cursor after the echo output
cx = PAD + len("always learning. always creating.") * ADV + 6
o.append("<g>")
o.append(f'<rect x="{cx:.1f}" y="{y1 - FS + 2:.1f}" width="{ADV:.1f}" height="{FS + 2:.1f}" fill="{GREEN}" opacity="0.9"/>')
if not STATIC:
    o.append('<animate attributeName="opacity" values="0.9;0.9;0;0" dur="1.1s" begin="1.3s" repeatCount="indefinite"/>')
o.append("</g>")

# exit pill on the right
o.append(f'<rect x="{W-176}" y="{y1-17}" width="142" height="24" rx="12" fill="{GREEN}" fill-opacity="0.07" '
         f'stroke="{GREEN}" stroke-opacity="0.26"/>')
o.append(f'<text x="{W-105}" y="{y1-0.5}" text-anchor="middle" font-family="{FONT}" font-size="11.5" '
         f'fill="{GREEN}" letter-spacing="0.8">exit code 0</text>')

o.append("</svg>")

path = OUT if os.path.isabs(OUT) else os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), OUT)
os.makedirs(os.path.dirname(path), exist_ok=True)
open(path, "w", encoding="utf-8").write("\n".join(o) + "\n")
print("wrote", OUT)
