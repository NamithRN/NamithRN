#!/usr/bin/env python3
"""
Generates assets/terminal.svg — a self-contained animated terminal window for the
NamithRN profile README. Pure SVG + CSS/SMIL, zero external requests, ~900px wide.

Everything is laid out on a fixed character grid (monospace advance = 0.6em) so
columns line up in every browser, and link labels are right-aligned to a fixed
column so the project table reads like real `ls -l` output.
"""
import os

OUT = os.environ.get("OUT", "assets/terminal.svg")
STATIC = os.environ.get("STATIC") == "1"   # render a still frame for visual QA

# ------------------------------------------------------------------ palette
BG      = "#080B0C"
BG_DEEP = "#050708"
CHROME  = "#0E1416"
BORDER  = "#1E2A2C"
GREEN   = "#3DE8A0"
GDIM    = "#1F7F5C"
MINT    = "#CFF7E8"
GRAY    = "#6B8580"
YELLOW  = "#F2D06B"
CYAN    = "#6FE3F2"
PINK    = "#F08FC0"

W       = 900
PAD_X   = 34
FS      = 14.5
ADV     = 0.6 * FS          # monospace advance width
LH      = 23.5              # line height
COLS    = int((W - 2 * PAD_X) // ADV)   # usable character cells (92)

FONT = ("ui-monospace, 'SF Mono', SFMono-Regular, Menlo, Consolas, "
        "'Liberation Mono', monospace")


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class Row:
    def __init__(self, parts=None, delay=None, kind="text"):
        self.parts = parts or []
        self.delay = delay
        self.kind = kind


rows = []


def P(text, color=MINT, op=1.0, bold=False, italic=False):
    return (text, color, op, bold, italic)


def row(*parts, delay=None, kind="text"):
    rows.append(Row(parts, delay, kind))


def blank():
    rows.append(Row([], None, "blank"))


# ------------------------------------------------------------------ content
DIM = GRAY

# 1 ── whoami
row(P("namith@dev", GREEN, bold=True), P(" ~ $ ", GRAY), P("whoami", MINT))
row(P("Namith RN", MINT, bold=True), P("  ·  ", GRAY),
    P("developer  /  singer  /  instrumentalist", MINT, op=0.82))
blank()

# 2 ── metadata block (tree)
META = [
    ("role",     "creative technologist — code × music × machines"),
    ("stack",    "TypeScript · Python · React · Node · Flutter · Java · Kotlin · C++"),
    ("hardware", "Arduino · sensors · robotics"),
    ("based",    "Thiruvananthapuram, Kerala, India"),
    ("status",   "open to collaboration"),
]
for i, (k, v) in enumerate(META):
    branch = "└─" if i == len(META) - 1 else "├─"
    last_row = (i == len(META) - 1)
    parts = [
        P(branch + " ", GDIM),
        P(k.ljust(10), GREEN, op=0.85),
        P(v, MINT),
    ]
    if k == "based":
        parts.append(P("   10.85°N  76.27°E", GRAY, op=0.65))
    if k == "status":
        parts.append(P("   ◉", GREEN))
        parts.append(P(" online", GDIM))
    row(*parts)
blank()

# 3 ── selected work (kept short: the clickable list lives in the README table)
row(P("namith@dev", GREEN, bold=True), P(" ~ $ ", GRAY), P("ls projects/ --featured", MINT))

FEATURED = [
    ("NEXA",         "AI assistant · NVIDIA NIM",  PINK),
    ("RagaDetector", "real-time Carnatic raga ID", PINK),
    ("OpenVyapari",  "universal business suite",   YELLOW),
    ("PaperFlow",    "PDF studio · 55+ templates", CYAN),
]
NAME_W, DESC_W = 13, 27
for i, (name, desc, color) in enumerate(FEATURED):
    branch = "└─" if i == len(FEATURED) - 1 else "├─"
    row(P("  " + branch + " ", GDIM),
        P(name.ljust(NAME_W), MINT, bold=True),
        P(desc.ljust(DESC_W), MINT, op=0.6),
        P("  ↗", color, op=0.9))
blank()

# 4 ── now playing
row(P("namith@dev", GREEN, bold=True), P(" ~ $ ", GRAY), P("./now --playing", MINT))
row(P("  ", GRAY), P("♫ ", PINK),
    P("Carnatic ragas on keys", MINT, op=0.9), P("   ×   ", GRAY),
    P("shipping open source", MINT, op=0.9))

blank()
CURSOR_ROW = len(rows)
row(P("namith@dev", GREEN, bold=True), P(" ~ $ ", GRAY))

# ------------------------------------------------------------------ geometry
SCREEN_TOP = 84          # y of the inner screen's top edge
SCREEN_H   = len(rows) * LH + 26
SCREEN_BOT = 20
H          = SCREEN_TOP + SCREEN_H + SCREEN_BOT
TEXT_BASE  = SCREEN_TOP + 22


def y_of(i):
    return TEXT_BASE + i * LH


# ------------------------------------------------------------------ svg build
o = []
o.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H:.0f}" '
         f'viewBox="0 0 {W} {H:.0f}" role="img" '
         'aria-label="Terminal session for Namith RN — developer, singer and instrumentalist from Kerala, India">')
o.append('<title>Namith RN — namith@dev</title>')
o.append('<desc>A terminal window listing Namith RN\'s role, stack, selected open-source projects and contact links.</desc>')

o.append("<defs>")
o.append('<linearGradient id="glass" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0" stop-color="#0C1214"/><stop offset="1" stop-color="{BG}"/></linearGradient>')
o.append('<linearGradient id="edge" x1="0" y1="0" x2="1" y2="1">'
         '<stop offset="0" stop-color="#3DE8A0" stop-opacity="0.5"/>'
         '<stop offset="0.4" stop-color="#1E2A2C" stop-opacity="0.5"/>'
         '<stop offset="1" stop-color="#6FE3F2" stop-opacity="0.42"/></linearGradient>')
o.append('<radialGradient id="glow" cx="0.1" cy="0.0" r="0.9">'
         '<stop offset="0" stop-color="#3DE8A0" stop-opacity="0.13"/>'
         '<stop offset="0.5" stop-color="#3DE8A0" stop-opacity="0.025"/>'
         '<stop offset="1" stop-color="#3DE8A0" stop-opacity="0"/></radialGradient>')
o.append('<linearGradient id="rail" x1="0" y1="0" x2="0" y2="1">'
         '<stop offset="0" stop-color="#3DE8A0" stop-opacity="0.55"/>'
         '<stop offset="0.5" stop-color="#3DE8A0" stop-opacity="0.05"/>'
         '<stop offset="1" stop-color="#6FE3F2" stop-opacity="0.35"/></linearGradient>')
o.append('<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse">'
         '<rect width="4" height="1" fill="#FFFFFF" fill-opacity="0.013"/></pattern>')
o.append("</defs>")

# card
o.append(f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1:.0f}" rx="16" fill="url(#glass)" '
         f'stroke="url(#edge)" stroke-width="1"/>')
o.append(f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1:.0f}" rx="16" fill="url(#glow)"/>')

# title bar
o.append(f'<path d="M0.5 16.5 A16 16 0 0 1 16.5 0.5 H{W-16.5:.0f} A16 16 0 0 1 {W-0.5} 16.5 '
         f'V{SCREEN_TOP-14} H0.5 Z" fill="{CHROME}" fill-opacity="0.9"/>')
o.append(f'<line x1="0.5" y1="{SCREEN_TOP-14}" x2="{W-0.5}" y2="{SCREEN_TOP-14}" '
         f'stroke="{BORDER}" stroke-width="1"/>')

for i, c in enumerate(["#FF6B6B", "#F2D06B", "#3DE8A0"]):
    o.append(f'<circle cx="{30 + i * 21}" cy="26" r="6" fill="{c}" fill-opacity="0.9"/>')

o.append(f'<text x="{W/2:.0f}" y="30.5" text-anchor="middle" font-family="{FONT}" '
         f'font-size="12.5" fill="{GRAY}" letter-spacing="0.6">namith@dev — ~/profile — zsh</text>')

o.append(f'<rect x="{W-148}" y="16" width="114" height="20" rx="10" fill="{GREEN}" fill-opacity="0.07" '
         f'stroke="{GREEN}" stroke-opacity="0.26"/>')
o.append(f'<circle cx="{W-132}" cy="26" r="3.3" fill="{GREEN}">'
         '<animate attributeName="opacity" values="1;0.2;1" dur="2.4s" repeatCount="indefinite"/></circle>')
o.append(f'<text x="{W-122}" y="30.5" font-family="{FONT}" font-size="11" fill="{GREEN}" '
         'letter-spacing="0.7">available</text>')

# screen
o.append(f'<rect x="14" y="{SCREEN_TOP-14}" width="{W-28}" height="{SCREEN_H+14}" rx="9" fill="{BG_DEEP}"/>')
o.append(f'<rect x="14" y="{SCREEN_TOP-14}" width="2" height="{SCREEN_H+14}" rx="1" fill="url(#rail)"/>')

# ------------------------------------------------------------------ rows
def spans_for(parts):
    out = []
    for (s, c, op, bold, italic) in parts:
        if s == "":
            continue
        a = f'fill="{c}"'
        if op != 1.0:
            a += f' fill-opacity="{op}"'
        if bold:
            a += ' font-weight="600"'
        if italic:
            a += ' font-style="italic"'
        out.append(f'<tspan {a}>{esc(s)}</tspan>')
    return "".join(out)


for i, r in enumerate(rows):
    if not r.parts:
        continue
    body = spans_for(r.parts)
    if not body:
        continue
    y = y_of(i)
    if r.kind == "stagger":
        delay = 1.75 + sum(1 for k in rows[:i] if k.kind == "stagger") * 0.085
        dur = 0.34
    else:
        delay = 0.12 + i * 0.062
        dur = 0.40
    o.append(f'<g opacity="{1 if STATIC else 0}">')
    o.append(f'<text x="{PAD_X}" y="{y:.1f}" font-family="{FONT}" font-size="{FS}" '
             'xml:space="preserve">')
    o.append(body)
    o.append("</text>")
    if not STATIC:
        o.append(f'<animate attributeName="opacity" from="0" to="1" dur="{dur}s" '
                 f'begin="{delay:.2f}s" fill="freeze"/>')
    o.append("</g>")

# ------------------------------------------------------------------ cursor
cy = y_of(CURSOR_ROW)
cx = PAD_X + len("namith@dev ~ $ ") * ADV
t0 = 2.45   # after the last staggered project row has landed
o.append('<g opacity="0">')
o.append(f'<rect x="{cx:.1f}" y="{cy - FS + 1.5:.1f}" width="{ADV:.1f}" height="{FS + 3:.1f}" '
         f'fill="{GREEN}" opacity="0.92"/>')
if not STATIC:
    o.append(f'<animate attributeName="opacity" values="0;1" dur="0.2s" begin="{t0}s" fill="freeze"/>')
else:
    o.append('<animate attributeName="opacity" values="1;1" dur="1s"/>')
o.append("</g>")
o.append("<g>")
o.append(f'<rect x="{cx:.1f}" y="{cy - FS + 1.5:.1f}" width="{ADV:.1f}" height="{FS + 3:.1f}" '
         f'fill="{GREEN}" opacity="0.92"/>')
if not STATIC:
    o.append(f'<animate attributeName="opacity" values="0.92;0.92;0;0" dur="1.1s" '
             f'begin="{t0 + 0.02:.2f}s" repeatCount="indefinite"/>')
o.append("</g>")

# scanlines
o.append(f'<rect x="14" y="{SCREEN_TOP-14}" width="{W-28}" height="{SCREEN_H+14}" rx="9" fill="url(#scan)"/>')

o.append("</svg>")

path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), OUT) \
    if not os.path.isabs(OUT) else OUT
os.makedirs(os.path.dirname(path), exist_ok=True)
with open(path, "w", encoding="utf-8") as f:
    f.write("\n".join(o) + "\n")
print(f"wrote {OUT}: {W}x{H:.0f}px  rows={len(rows)}  cols={COLS}")
