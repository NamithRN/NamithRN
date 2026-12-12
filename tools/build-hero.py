#!/usr/bin/env python3
"""
tools/build-hero.py — assets/hero.svg

A modern terminal window that ends in a Minecraft HUD: pixel-font identity,
monospace system readout, an inventory hotbar holding the projects, hearts as
"values still standing", an XP bar of shipped work, and two advancement toasts.
Pure SVG (CSS + SMIL), no external requests.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pixel import sprite, text5x7, text5x7_width          # noqa: E402

OUT = os.environ.get("OUT", "assets/hero.svg")
STATIC = os.environ.get("STATIC") == "1"

# ------------------------------------------------------------------ palette
INK      = "#070A0B"
CARD     = "#0A0F10"
CARD_HI  = "#0D1315"
EDGE     = "#1C2A2C"
CHROME   = "#0B1113"
GREEN    = "#3DE8A0"
GDIM     = "#1E7A5A"
MINT     = "#D3F8EA"
GRAY     = "#6C8884"
MUTED    = "#4A6360"
YELLOW   = "#FCEE4B"
CYAN     = "#6FE3F2"
PINK     = "#F08FC0"
MC_GRAY  = "#8B8B8B"
MC_DARK  = "#1E1E1E"
MC_SLOT  = "#2B2B2B"

W = 880
PAD = 26
FS = 14.0
ADV = 0.6 * FS
LH = 24.0

MONO = ("ui-monospace, 'SF Mono', SFMono-Regular, Menlo, Consolas, "
        "'Liberation Mono', monospace")

o = []
y = [0.0]           # running vertical cursor


def add(s):
    o.append(s)


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def mono(x, yy, text, fill=MINT, size=FS, op=1.0, weight=None, extra=""):
    w = f' font-weight="{weight}"' if weight else ""
    opa = f' fill-opacity="{op}"' if op != 1.0 else ""
    return (f'<text x="{x:.1f}" y="{yy:.1f}" font-family="{MONO}" font-size="{size}" '
            f'fill="{fill}"{opa}{w}{extra} xml:space="preserve">{esc(text)}</text>')


def prompt(yy, cmd):
    return mono(PAD, yy, f"namith@dev ~ $ {cmd}", MINT, FS)


PRE = '<g opacity="0">'
def reveal(delay, dur=0.42, pre=True):
    """Wrap helper: returns open/close strings for a fading-in group."""
    return (f'<g opacity="{1 if STATIC else 0}">',
            ("" if STATIC else
             f'<animate attributeName="opacity" from="0" to="1" dur="{dur}s" '
             f'begin="{delay:.2f}s" fill="freeze"/>') + "</g>")


# ------------------------------------------------------------------ layout
TITLEBAR_H = 46
HUD_TOP_GAP = 30

body = []           # drawn inside the card


def body_add(s):
    body.append(s)


def body_reveal(delay, inner, dur=0.42):
    op, an = reveal(delay, dur)
    body_add(op + inner + an)


yy = TITLEBAR_H + 34.0    # cursor inside card (below the chrome)

# ── whoami prompt
body_reveal(0.10, prompt(yy, "whoami"))
yy += 44

# ── identity: pixel wordmark + mono role, side by side
NAME_PX = 4
name_svg, name_w = text5x7("NAMITH RN", PAD, yy, px=NAME_PX,
                           fill="#FFFFFF", shadow="#39413F")
body_reveal(0.28, name_svg, 0.5)
name_h = 7 * NAME_PX
role_x = PAD + name_w + 26
body_reveal(0.42,
            mono(role_x, yy + 14, "developer / singer / instrumentalist", MINT, 15, 0.92) +
            mono(role_x, yy + 34, "code × music × machines", MUTED, 12.5, 0.95))
yy += name_h + 26

# ── one-line positioning statement
body_reveal(0.52, mono(PAD, yy, "creative technologist — open-source tools people "
                                 "actually use", MINT, FS, 0.72))
yy += 26
body_reveal(0.56, mono(PAD, yy, "thiruvananthapuram, kerala, india  ·  8.52°N 76.94°E",
                       MUTED, 13, 0.85))
yy += 30

# ── divider
body_add(f'<line x1="{PAD}" y1="{yy:.1f}" x2="{W-PAD}" y2="{yy:.1f}" '
         f'stroke="{EDGE}" stroke-width="1" stroke-dasharray="1 4"/>')
yy += 30

# ── system readout (mono, aligned keys)
META = [
    ("stack",    "TypeScript · Python · React · Node · Flutter · Java · Kotlin · C++"),
    ("hardware", "Arduino · sensors · robotics"),
    ("focus",    "open source products people can actually use"),
    ("status",   "open to collaboration"),
]
for i, (k, v) in enumerate(META):
    parts = mono(PAD, yy, f"{k:<8}", GREEN, FS, 0.85) + mono(PAD + 9 * ADV, yy, v, MINT, FS, 0.92)
    if k == "status":
        parts += (f'<circle cx="{PAD + 9*ADV + len(v)*ADV + 14:.1f}" cy="{yy - 4.5:.1f}" r="3.2" fill="{GREEN}">'
                  '<animate attributeName="opacity" values="1;0.2;1" dur="2.4s" repeatCount="indefinite"/></circle>')
        parts += mono(PAD + 9 * ADV + len(v) * ADV + 24, yy, "online", GDIM, FS)
    body_reveal(0.62 + i * 0.07, parts)
    yy += LH
yy += 16

# ── featured projects: icons from the inventory
body_reveal(0.95, prompt(yy, "ls featured/ --icons"))
yy += 30

FEATURED = [
    ("diamond",   "PaperFlow",    "PDF studio, 55+ templates", "react · ts"),
    ("noteblock", "RagaDetector", "carnatic raga ID in realtime", "python · dsp"),
    ("command",   "NEXA",         "AI assistant on NVIDIA NIM", "python · llm"),
    ("emerald",   "OpenVyapari",  "business suite, open to all", "react · node"),
]
ICON = 26
for i, (icon, name, desc, tags) in enumerate(FEATURED):
    parts = sprite(icon, PAD, yy - ICON + 6, ICON)
    parts += mono(PAD + ICON + 16, yy, f"{name:<14}", MINT, FS, 1.0, "600")
    parts += mono(PAD + ICON + 16 + 14 * ADV, yy, f"{desc:<28}", MINT, FS, 0.6)
    parts += mono(W - PAD, yy, tags, MUTED, 12.5, 0.9,
                  extra=' text-anchor="end"')
    body_reveal(1.10 + i * 0.10, parts)
    yy += 34
yy += 6
caret_x = PAD
body_reveal(1.55,
    mono(PAD, yy, "namith@dev ~ $ ", MINT, FS) +
    f'<rect x="{PAD + 15*ADV:.1f}" y="{yy-FS+3:.1f}" width="{ADV:.1f}" height="{FS+2:.1f}" '
    f'fill="{GREEN}" opacity="0.92">'
    '<animate attributeName="opacity" values="0.92;0.92;0;0" dur="1.1s" '
    'begin="1.7s" repeatCount="indefinite"/></rect>')

BODY_H = yy

# ------------------------------------------------------------------ layout: HUD
y_hud_label = TITLEBAR_H + BODY_H + 14
HUD_H = 126
y_hud = y_hud_label + 20

# hearts: 10 hearts, 18px each, centred over the hotbar
HEART = 18
hearts_n = 10
hotbar_slots = 9
SLOT = 34
HOTBAR_W = hotbar_slots * SLOT
HB_X = (W - HOTBAR_W) / 2.0
hearts_w = hearts_n * HEART
hearts_x = (W - hearts_w) / 2.0
y_hearts = y_hud
y_hotbar = y_hearts + HEART + 10
y_xp = y_hotbar + SLOT + 10

# ------------------------------------------------------------------ toasts
TOAST_W, TOAST_H = 306, 56
TOAST_Y = y_xp + 46
TOASTS = [
    ("grass",   "ADVANCEMENT MADE!", "BUILD IN PUBLIC"),
    ("redstone", "ADVANCEMENT MADE!", "SHIP SMALL, OFTEN"),
]

CARD_H = TOAST_Y + TOAST_H + 30

# ------------------------------------------------------------------ build svg
o.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{CARD_H:.0f}" '
         f'viewBox="0 0 {W} {CARD_H:.0f}" role="img" '
         'aria-label="Namith RN — a terminal session that ends in a Minecraft HUD: developer, singer and instrumentalist from Kerala, India">')
o.append("<title>Namith RN — namith@dev</title>")
o.append("<desc>Terminal readout for Namith RN with a Minecraft hotbar of featured "
         "projects, hearts, an XP bar and advancement toasts.</desc>")

o.append("<defs>")
o.append('<linearGradient id="card" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0" stop-color="{CARD_HI}"/><stop offset="1" stop-color="{CARD}"/></linearGradient>')
o.append('<linearGradient id="edge" x1="0" y1="0" x2="1" y2="1">'
         '<stop offset="0" stop-color="#3DE8A0" stop-opacity="0.45"/>'
         '<stop offset="0.35" stop-color="#1C2A2C" stop-opacity="0.6"/>'
         '<stop offset="1" stop-color="#6FE3F2" stop-opacity="0.35"/></linearGradient>')
o.append('<linearGradient id="rail" x1="0" y1="0" x2="0" y2="1">'
         '<stop offset="0" stop-color="#3DE8A0" stop-opacity="0.6"/>'
         '<stop offset="0.55" stop-color="#3DE8A0" stop-opacity="0.06"/>'
         '<stop offset="1" stop-color="#6FE3F2" stop-opacity="0.35"/></linearGradient>')
o.append('<linearGradient id="xp" x1="0" y1="0" x2="1" y2="0">'
         '<stop offset="0" stop-color="#17DD62"/><stop offset="1" stop-color="#FCEE4B"/></linearGradient>')
o.append('<radialGradient id="glow" cx="0.08" cy="0.0" r="0.9">'
         '<stop offset="0" stop-color="#3DE8A0" stop-opacity="0.12"/>'
         '<stop offset="1" stop-color="#3DE8A0" stop-opacity="0"/></radialGradient>')
o.append('<pattern id="scan" width="3" height="3" patternUnits="userSpaceOnUse">'
         '<rect width="3" height="1" fill="#FFFFFF" fill-opacity="0.012"/></pattern>')
o.append("</defs>")

# ---- card
o.append(f'<rect x="0.5" y="0.5" width="{W-1}" height="{CARD_H-1:.0f}" rx="14" fill="url(#card)" '
         'stroke="url(#edge)"/>')
o.append(f'<rect x="0.5" y="0.5" width="{W-1}" height="{CARD_H-1:.0f}" rx="14" fill="url(#glow)"/>')

# ---- title bar
o.append(f'<path d="M0.5 14.5 A14 14 0 0 1 14.5 0.5 H{W-14.5:.0f} A14 14 0 0 1 {W-0.5} 14.5 '
         f'V{TITLEBAR_H} H0.5 Z" fill="{CHROME}"/>')
o.append(f'<line x1="0.5" y1="{TITLEBAR_H}" x2="{W-0.5}" y2="{TITLEBAR_H}" stroke="{EDGE}"/>')
for i, c in enumerate(["#FF5F57", "#FEBC2E", "#28C840"]):
    o.append(f'<circle cx="{PAD + i * 19}" cy="{TITLEBAR_H/2}" r="5.2" fill="{c}" fill-opacity="0.85"/>')
o.append(mono(W / 2, TITLEBAR_H / 2 + 4.5, "namith@dev — zsh — 92×24", GRAY, 12,
              extra=' text-anchor="middle" letter-spacing="0.7"'))
PILL_W = 154
o.append(f'<rect x="{W-PAD-PILL_W}" y="{TITLEBAR_H/2-10}" width="{PILL_W}" height="20" rx="10" '
         f'fill="{GREEN}" fill-opacity="0.07" stroke="{GREEN}" stroke-opacity="0.25"/>')
o.append(f'<circle cx="{W-PAD-PILL_W+16}" cy="{TITLEBAR_H/2}" r="3.2" fill="{GREEN}">'
         '<animate attributeName="opacity" values="1;0.2;1" dur="2.4s" repeatCount="indefinite"/></circle>')
o.append(mono(W - PAD - PILL_W + 26, TITLEBAR_H / 2 + 4, "available for work", GREEN, 10.5,
              extra=' letter-spacing="0.4"'))

# ---- left accent rail
o.append(f'<rect x="14" y="{TITLEBAR_H+12}" width="2" height="{BODY_H-12:.0f}" rx="1" fill="url(#rail)"/>')

# ---- terminal body
o.extend(body)

# ------------------------------------------------------------------ HUD
o.append(f'<line x1="{PAD}" y1="{y_hud_label - 6:.1f}" x2="{W-PAD}" y2="{y_hud_label - 6:.1f}" '
         f'stroke="{EDGE}" stroke-width="1" stroke-dasharray="1 4"/>')
o.append(mono(PAD, y_hud_label + 8, "hud", GREEN, 10.5, 0.8, extra=' letter-spacing="2.4"'))
o.append(mono(PAD + 34, y_hud_label + 8, "— player state", MUTED, 10.5,
              extra=' letter-spacing="1.2"'))

# ---- hearts
HEARTS = ["heart"] * 6 + ["heart_half"] + ["heart_empty"] * 3
for i, h in enumerate(HEARTS):
    o.append(sprite(h, hearts_x + i * HEART, y_hearts, HEART))

lvl_x = hearts_x + hearts_w + 14
o.append(f'<rect x="{lvl_x}" y="{y_hearts+1}" width="26" height="16" rx="2" fill="#0F1A17" '
         f'stroke="{GREEN}" stroke-opacity="0.5"/>')
o.append(mono(lvl_x + 13, y_hearts + 13, "16", GREEN, 11,
              extra=' text-anchor="middle" font-weight="600"'))

# ---- hotbar
o.append(f'<rect x="{HB_X-4}" y="{y_hotbar-4}" width="{HOTBAR_W+8}" height="{SLOT+8}" rx="3" '
         f'fill="#0C0F10" fill-opacity="0.94" stroke="#2E2E2E"/>')
for i in range(hotbar_slots):
    sx = HB_X + i * SLOT
    o.append(f'<rect x="{sx}" y="{y_hotbar}" width="{SLOT-2}" height="{SLOT-2}" fill="{MC_SLOT}"/>')
    o.append(f'<rect x="{sx}" y="{y_hotbar}" width="{SLOT-2}" height="2" fill="#161616"/>')
    o.append(f'<rect x="{sx}" y="{y_hotbar}" width="2" height="{SLOT-2}" fill="#161616"/>')
    o.append(f'<rect x="{sx}" y="{y_hotbar+SLOT-4}" width="{SLOT-2}" height="2" fill="#585858"/>')
    o.append(f'<rect x="{sx+SLOT-4}" y="{y_hotbar}" width="2" height="{SLOT-2}" fill="#585858"/>')

ITEMS = ["diamond", "pickaxe", "book", "noteblock", "command", "eye",
         "emerald", "painting", "chest"]
COUNTS = {1: "8", 2: "55", 6: "1"}
for i, it in enumerate(ITEMS):
    sx = HB_X + i * SLOT
    o.append(sprite(it, sx + 3, y_hotbar + 3, SLOT - 8))
    if i in COUNTS:
        t, _tw = text5x7(COUNTS[i], 0, 0, px=1, fill="#FFFFFF", shadow="#3F3F3F",
                         right=sx + SLOT - 5, baseline=y_hotbar + SLOT - 8)
        o.append(t)

o.append(f'<rect x="{HB_X-2}" y="{y_hotbar-2}" width="{SLOT+1}" height="{SLOT+1}" rx="2" '
         f'fill="none" stroke="#FFFFFF" stroke-width="2" stroke-opacity="0.92">'
         '<animate attributeName="stroke-opacity" values="0.92;0.55;0.92" dur="2.8s" repeatCount="indefinite"/></rect>')

# ---- xp bar
xp_h = 9
fill_w = int(HOTBAR_W * 0.66)
o.append(f'<rect x="{HB_X}" y="{y_xp}" width="{HOTBAR_W}" height="{xp_h}" rx="1" fill="#101312" stroke="#242424"/>')
o.append(f'<rect x="{HB_X+1}" y="{y_xp+1}" width="{fill_w-2}" height="{xp_h-2}" fill="url(#xp)"/>')
o.append(f'<rect x="{HB_X+1}" y="{y_xp+1}" width="{fill_w-2}" height="2" fill="#FFFFFF" fill-opacity="0.25"/>')
for i in range(1, 9):
    tx = HB_X + i * (HOTBAR_W / 9.0)
    o.append(f'<rect x="{tx:.1f}" y="{y_xp}" width="1" height="{xp_h}" fill="#000000" fill-opacity="0.35"/>')

# ---- HUD gutters
o.append(mono(PAD, y_hotbar + 15, "mode", GREEN, 11.5, 0.85, extra=' letter-spacing="0.6"'))
o.append(mono(PAD, y_hotbar + 32, "survival  ·  open world", MINT, 11.5, 0.7,
              extra=' letter-spacing="0.4"'))
o.append(mono(PAD, y_xp + 7, "6.5 / 10 hearts", MUTED, 11, extra=' letter-spacing="0.4"'))
o.append(mono(W - PAD, y_hotbar + 15, "XYZ  8.52 / 76.94", MINT, 11.5, 0.85,
              extra=' text-anchor="end" letter-spacing="0.4"'))
o.append(mono(W - PAD, y_hotbar + 32, "THIRUVANANTHAPURAM · IN", MUTED, 10.5,
              extra=' text-anchor="end" letter-spacing="0.7"'))
o.append(mono(W - PAD, y_xp + 7, "xp 16 / 24  ·  shipped", GDIM, 11,
              extra=' text-anchor="end" letter-spacing="0.5"'))

# ------------------------------------------------------------------ toasts
for i, (icon, kicker, title) in enumerate(TOASTS):
    tx = PAD + i * (TOAST_W + 18)
    delay = 2.35 + i * 0.22
    o.append(f'<g opacity="{1 if STATIC else 0}">')
    o.append(f'<rect x="{tx}" y="{TOAST_Y}" width="{TOAST_W}" height="{TOAST_H}" '
             'fill="#212121" stroke="#000000"/>')
    o.append(f'<rect x="{tx}" y="{TOAST_Y}" width="{TOAST_W}" height="2" fill="#4A4A4A"/>')
    o.append(f'<rect x="{tx}" y="{TOAST_Y}" width="2" height="{TOAST_H}" fill="#4A4A4A"/>')
    o.append(f'<rect x="{tx}" y="{TOAST_Y+TOAST_H-2}" width="{TOAST_W}" height="2" fill="#0F0F0F"/>')
    o.append(f'<rect x="{tx+TOAST_W-2}" y="{TOAST_Y}" width="2" height="{TOAST_H}" fill="#0F0F0F"/>')
    o.append(f'<rect x="{tx+10}" y="{TOAST_Y+11}" width="34" height="34" fill="#1A1A1A" stroke="#5A5A5A"/>')
    o.append(sprite(icon, tx + 13, TOAST_Y + 14, 28))
    k, _ = text5x7(kicker, tx + 54, TOAST_Y + 14, px=1, fill="#FCEE4B", shadow="#3B3410")
    o.append(k)
    ti, _ = text5x7(title, tx + 54, TOAST_Y + 28, px=2, fill="#FFFFFF", shadow="#3C3C3C")
    o.append(ti)
    if not STATIC:
        o.append(f'<animate attributeName="opacity" from="0" to="1" dur="0.35s" '
                 f'begin="{delay:.2f}s" fill="freeze"/>')
        o.append(f'<animateTransform attributeName="transform" type="translate" '
                 f'from="-16 0" to="0 0" dur="0.4s" begin="{delay:.2f}s" fill="freeze"/>')
    o.append("</g>")

# ---- scanlines + close
o.append(f'<rect x="0.5" y="0.5" width="{W-1}" height="{CARD_H-1:.0f}" rx="14" fill="url(#scan)"/>')
o.append("</svg>")

path = OUT if os.path.isabs(OUT) else os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), OUT)
os.makedirs(os.path.dirname(path), exist_ok=True)
open(path, "w", encoding="utf-8").write("\n".join(o) + "\n")

import xml.etree.ElementTree as ET
ET.parse(path)                      # hard guarantee: never ship malformed SVG
print(f"wrote {OUT}: {W}x{CARD_H:.0f}  body_h={BODY_H:.0f}  nodes={len(o)}")
