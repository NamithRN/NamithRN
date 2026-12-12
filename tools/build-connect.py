#!/usr/bin/env python3
"""
tools/build-connect.py — assets/connect.svg

A Minecraft multiplayer "server list" entry rendered as a terminal card: the
server slot holds the identity, the MOTD holds the tagline, and the ping bars
are real contact channels. Underneath, a mono readout of every way to reach
Namith, and a prompt waiting for input.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pixel import sprite, text5x7                     # noqa: E402

OUT = os.environ.get("OUT", "assets/connect.svg")
STATIC = os.environ.get("STATIC") == "1"

CARD     = "#0A0F10"
CARD_HI  = "#0D1315"
EDGE     = "#1C2A2C"
GREEN    = "#3DE8A0"
GDIM     = "#1E7A5A"
MINT     = "#D3F8EA"
GRAY     = "#6C8884"
MUTED    = "#4A6360"
CYAN     = "#6FE3F2"
YELLOW   = "#FCEE4B"

W = 880
PAD = 26
FS = 13.5
ADV = 0.6 * FS
MONO = ("ui-monospace, 'SF Mono', SFMono-Regular, Menlo, Consolas, "
        "'Liberation Mono', monospace")

o = []


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def mono(x, y, text, fill=MINT, size=FS, op=1.0, weight=None, extra=""):
    wt = f' font-weight="{weight}"' if weight else ""
    opa = f' fill-opacity="{op}"' if op != 1.0 else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{MONO}" font-size="{size}" '
            f'fill="{fill}"{opa}{wt}{extra} xml:space="preserve">{esc(text)}</text>')


def reveal(delay, inner, dur=0.42):
    return (f'<g opacity="{1 if STATIC else 0}">' + inner +
            ("" if STATIC else
             f'<animate attributeName="opacity" from="0" to="1" dur="{dur}s" '
             f'begin="{delay:.2f}s" fill="freeze"/>') + "</g>")


CONNECT = [
    ("mail",      "namithrn1980@gmail.com"),
    ("github",    "github.com/NamithRN"),
    ("web",       "namithrn.vercel.app"),
    ("instagram", "instagram.com/namith_rn"),
]

# ------------------------------------------------------------------ geometry
SERVER_H = 74
server_y = 26
list_y = server_y + SERVER_H + 30
row_h = 25.0
H = list_y + len(CONNECT) * row_h + 54

o.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H:.0f}" '
         f'viewBox="0 0 {W} {H:.0f}" role="img" '
         'aria-label="Connect with Namith RN — Minecraft server list card with email, GitHub, website and Instagram">')
o.append("<title>namith.dev — join the server</title>")

o.append("<defs>")
o.append('<linearGradient id="c2" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0" stop-color="{CARD_HI}"/><stop offset="1" stop-color="{CARD}"/></linearGradient>')
o.append('<linearGradient id="e2" x1="0" y1="0" x2="1" y2="1">'
         '<stop offset="0" stop-color="#3DE8A0" stop-opacity="0.4"/>'
         '<stop offset="0.4" stop-color="#1C2A2C" stop-opacity="0.6"/>'
         '<stop offset="1" stop-color="#6FE3F2" stop-opacity="0.32"/></linearGradient>')
o.append('<pattern id="s2" width="3" height="3" patternUnits="userSpaceOnUse">'
         '<rect width="3" height="1" fill="#FFFFFF" fill-opacity="0.012"/></pattern>')
o.append("</defs>")

o.append(f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1:.0f}" rx="14" fill="url(#c2)" stroke="url(#e2)"/>')

# section label
o.append(mono(PAD, 18, "multiplayer", GREEN, 10, 0.8, extra=' letter-spacing="2.4"'))
o.append(mono(PAD + 138, 18, "— add this server", MUTED, 10, extra=' letter-spacing="1.2"'))

# ------------------------------------------------------------------ server slot
sx, sy = PAD, server_y
sw = W - PAD * 2
o.append(f'<rect x="{sx}" y="{sy}" width="{sw}" height="{SERVER_H}" rx="2" fill="#0B0F10" '
         'fill-opacity="0.75" stroke="#3A3A3A"/>')
# selected highlight
o.append(f'<rect x="{sx}" y="{sy}" width="{sw}" height="{SERVER_H}" rx="2" fill="none" '
         'stroke="#FFFFFF" stroke-opacity="0.5">'
         '<animate attributeName="stroke-opacity" values="0.5;0.26;0.5" dur="3.2s" repeatCount="indefinite"/></rect>')

# server icon (grass block, beveled like MC's 64px icon)
icon = 46
ix, iy = sx + 13, sy + (SERVER_H - icon) / 2
o.append(f'<rect x="{ix-2}" y="{iy-2}" width="{icon+4}" height="{icon+4}" fill="#0F0F0F" stroke="#000"/>')
o.append(sprite("grass", ix, iy, icon))

# name + MOTD (pixel font for the name = Minecraft server list feel)
name_svg, _ = text5x7("NAMITH.DEV", sx + 78, sy + 12, px=2, fill="#FFFFFF", shadow="#3A3A3A")
o.append(reveal(0.12, name_svg))
o.append(reveal(0.20,
    mono(sx + 78, sy + 43, "kerala, india  ·  always learning", MINT, 12, 0.62) +
    mono(sx + 78, sy + 59, "always creating  ·  open source", MINT, 12, 0.4)))

# ping bars (right)
bars_x = sx + sw - 96
bar_w = 4
for i, hpx in enumerate([5, 8, 11, 14, 17]):
    bx = bars_x + i * (bar_w + 2)
    by = sy + SERVER_H / 2 + 8 - hpx
    pulse = ('<animate attributeName="fill-opacity" values="0.9;0.45;0.9" dur="2.6s" '
             f'begin="{i * 0.12:.2f}s" repeatCount="indefinite"/>')
    o.append(f'<rect x="{bx}" y="{by:.1f}" width="{bar_w}" height="{hpx}" fill="{GREEN}" '
             f'fill-opacity="0.9">{pulse}</rect>')
o.append(mono(sx + sw - 20, sy + SERVER_H / 2 + 6, "online", GREEN, 10.5,
              extra=' text-anchor="end" letter-spacing="0.8"'))
o.append(mono(sx + sw - 20, sy + SERVER_H / 2 + 20, "1 / 1", MUTED, 10.5,
              extra=' text-anchor="end" letter-spacing="0.8"'))

# ------------------------------------------------------------------ contact readout
o.append(reveal(0.30, mono(PAD, list_y - 12, "namith@dev ~ $ whois --contact", MINT, FS)))

for i, (k, v) in enumerate(CONNECT):
    y = list_y + i * row_h + 8
    body = (mono(PAD, y, f"{i+1:02d}", GDIM, FS, 0.9) +
            mono(PAD + 34, y, f"{k:<10}", GREEN, FS, 0.85) +
            mono(PAD + 34 + 11 * ADV, y, v, MINT, FS, 0.92))
    o.append(reveal(0.42 + i * 0.09, body))

# prompt with caret
py = list_y + len(CONNECT) * row_h + 20
caret = (
    mono(PAD, py, "namith@dev ~ $ ", MINT, FS) +
    f'<rect x="{PAD + 15*ADV:.1f}" y="{py-FS+2:.1f}" width="{ADV:.1f}" height="{FS+2:.1f}" '
    f'fill="{GREEN}" opacity="0.9">'
    '<animate attributeName="opacity" values="0.9;0.9;0;0" dur="1.1s" '
    'begin="1.6s" repeatCount="indefinite"/></rect>'
)
o.append(reveal(0.85, caret))

o.append(f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1:.0f}" rx="14" fill="url(#s2)"/>')
o.append("</svg>")

path = OUT if os.path.isabs(OUT) else os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), OUT)
os.makedirs(os.path.dirname(path), exist_ok=True)
open(path, "w", encoding="utf-8").write("\n".join(o) + "\n")

import xml.etree.ElementTree as ET
ET.parse(path)
print(f"wrote {OUT}: {W}x{H:.0f}")
