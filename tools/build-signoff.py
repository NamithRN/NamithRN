#!/usr/bin/env python3
"""
tools/build-signoff.py — assets/signoff.svg

The last thing on the page: a terminal prompt, a Minecraft-style sign line in
the pixel font, and an "exit code 0" pill. Deliberately quiet.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pixel import text5x7                              # noqa: E402

OUT = os.environ.get("OUT", "assets/signoff.svg")
STATIC = os.environ.get("STATIC") == "1"

CARD    = "#0A0F10"
EDGE    = "#1C2A2C"
GREEN   = "#3DE8A0"
GDIM    = "#1E7A5A"
MINT    = "#D3F8EA"
GRAY    = "#6C8884"
MUTED   = "#4A6360"

W, H = 880, 104
PAD = 26
FS = 13.5
ADV = 0.6 * FS
MONO = ("ui-monospace, 'SF Mono', SFMono-Regular, Menlo, Consolas, "
        "'Liberation Mono', monospace")

o = []


def reveal(delay, inner, dur=0.4):
    return (f'<g opacity="{1 if STATIC else 0}">' + inner +
            ("" if STATIC else
             f'<animate attributeName="opacity" from="0" to="1" dur="{dur}s" '
             f'begin="{delay:.2f}s" fill="freeze"/>') + "</g>")


o.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
         f'viewBox="0 0 {W} {H}" role="img" '
         'aria-label="Sign-off: always learning, always creating — exit code 0">')
o.append("<defs>")
o.append('<linearGradient id="c3" x1="0" y1="0" x2="0" y2="1">'
         '<stop offset="0" stop-color="#0D1315"/><stop offset="1" stop-color="#0A0F10"/></linearGradient>')
o.append('<linearGradient id="e3" x1="0" y1="0" x2="1" y2="1">'
         '<stop offset="0" stop-color="#3DE8A0" stop-opacity="0.4"/>'
         '<stop offset="0.45" stop-color="#1C2A2C" stop-opacity="0.6"/>'
         '<stop offset="1" stop-color="#6FE3F2" stop-opacity="0.32"/></linearGradient>')
o.append('<linearGradient id="r3" x1="0" y1="0" x2="0" y2="1">'
         '<stop offset="0" stop-color="#3DE8A0" stop-opacity="0.5"/>'
         '<stop offset="1" stop-color="#6FE3F2" stop-opacity="0.3"/></linearGradient>')
o.append("</defs>")

o.append(f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="14" fill="url(#c3)" stroke="url(#e3)"/>')
o.append(f'<rect x="14" y="18" width="2" height="{H-36}" rx="1" fill="url(#r3)"/>')

# prompt line
prompt = (f'<text x="{PAD}" y="40" font-family="{MONO}" font-size="{FS}" xml:space="preserve">'
          f'<tspan fill="{GREEN}" font-weight="600">namith@dev</tspan>'
          f'<tspan fill="{GRAY}"> ~ $ </tspan>'
          f'<tspan fill="{MINT}">echo $PHILOSOPHY</tspan></text>')
o.append(reveal(0.10, prompt))

# pixel sign line
sign, sign_w = text5x7("ALWAYS LEARNING. ALWAYS CREATING.", PAD, 62, px=2,
                       fill="#FFFFFF", shadow="#39413F")
o.append(reveal(0.45, sign))

# exit pill
pill_w = 122
px_ = W - PAD - pill_w
o.append(f'<rect x="{px_}" y="60" width="{pill_w}" height="24" rx="12" fill="{GREEN}" '
         'fill-opacity="0.08" stroke="#3DE8A0" stroke-opacity="0.3"/>')
o.append(f'<circle cx="{px_+15}" cy="72" r="3" fill="{GREEN}">'
         '<animate attributeName="opacity" values="1;0.25;1" dur="2.2s" repeatCount="indefinite"/></circle>')
o.append(f'<text x="{px_+26}" y="76.5" font-family="{MONO}" font-size="11" fill="{GREEN}" '
         'letter-spacing="0.9">exit code 0</text>')

o.append("</svg>")

path = OUT if os.path.isabs(OUT) else os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), OUT)
os.makedirs(os.path.dirname(path), exist_ok=True)
open(path, "w", encoding="utf-8").write("\n".join(o) + "\n")

import xml.etree.ElementTree as ET
ET.parse(path)
print(f"wrote {OUT}: {W}x{H}")
