#!/usr/bin/env python3
"""
tools/build-mc.py — generates every SVG panel of the Minecraft-UI profile.

  assets/header.svg       title screen   (wordmark, splash, parallax blocks)
  assets/dungeon.svg      world preview  (select world, parallax landscape)
  assets/inventory.svg    inventory      (27-slot chest GUI + player card)
  assets/about.svg        advancements   (achievement cards + terminal)
  assets/quest-*.svg      quests         (one card per project)
  assets/connect-*.svg    party          (MC buttons)
  assets/footer.svg       sign-off

Run:  python3 tools/build-mc.py            (animated)
      STATIC=1 python3 tools/build-mc.py   (end-state stills, for proofs)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from mcui import (Panel, W, INK, BG, BG2, GUI_LT, GUI_MID, GUI_DK, GUI_DDK,
                  SLOT, GREEN, GREEN_D, MINT, GRAY, MUTED, DIM, CYAN, GOLD,
                  AMBER, PINK, RED, WHITE, SHADOW, MONO, esc)          # noqa: E402
from pixel import sprite, text5x7, text5x7_width                      # noqa: E402

ASSETS = os.path.join(ROOT, "assets")
os.makedirs(ASSETS, exist_ok=True)

# ------------------------------------------------------------------ content
PROJECTS = [
    dict(n="PaperFlow",   item="book",      cat="PDF STUDIO",   desc="55+ templates, no sign-ups, no watermarks",
         tags=["React", "TypeScript"],    stars=1,  prog=0.86, url="paperfloww.vercel.app"),
    dict(n="RagaDetector", item="noteblock", cat="MUSIC AI",    desc="names the Carnatic raga from a live mic",
         tags=["Python", "DSP"],          stars=2,  prog=0.74, url="raagamdetector.netlify.app"),
    dict(n="NEXA",        item="command",   cat="AI ASSISTANT", desc="chat UI on NVIDIA NIM, built to do things",
         tags=["Python", "LLM"],          stars=2,  prog=0.92, url="github.com/NamithRN/NEXA-ASSISTANT"),
    dict(n="OpenVyapari", item="emerald",   cat="BUSINESS",     desc="universal business suite, free and open",
         tags=["React", "Node"],          stars=2,  prog=0.68, url="openvyapari.vercel.app"),
    dict(n="Folio",       item="painting",  cat="PORTCRAFT",    desc="portfolio generator with a visual editor",
         tags=["React", "TypeScript"],    stars=1,  prog=0.81, url="folio-two-beige.vercel.app"),
    dict(n="AttendX",     item="eye",       cat="COMPUTER VISION", desc="face-recognition attendance, local-first",
         tags=["FastAPI", "OpenCV"],      stars=1,  prog=0.77, url="github.com/NamithRN/AttendX"),
    dict(n="StackSpace",  item="chest",     cat="TOOLING",      desc="a chest for every build, kept sorted",
         tags=["React"],                  stars=1,  prog=0.55, url="codehub-alpha-seven.vercel.app"),
    dict(n="KeyStudio",   item="quill",     cat="MUSIC TOOLS",  desc="MIDI note recorder for catching ideas fast",
         tags=["Web MIDI"],               stars=1,  prog=0.63, url="keystudio-inky.vercel.app"),
]

CONNECT = [
    ("E", "EMAIL", "MAIL", "namithrn1980@gmail.com"),
    ("G", "GITHUB", "REPO", "github.com/NamithRN"),
    ("W", "WEBSITE", "WWW", "namithrn.vercel.app"),
    ("I", "INSTAGRAM", "IG", "instagram.com/namith_rn"),
]

NAME = "NAMITH RN"
TAGLINE = "developer / singer / instrumentalist"
PLACE = "Thiruvananthapuram, Kerala, India"


# ------------------------------------------------------------------ helpers
def floating_block(px, py, size, item, dur, dx=0, dy=-10, begin=0.0, rot=0):
    """A sprite that bobs forever (translate keyframes)."""
    return (f'<g opacity="0.9">'
            f'<animateTransform attributeName="transform" type="translate" '
            f'values="0 0; {dx} {dy}; 0 0" dur="{dur}s" begin="{begin:.2f}s" '
            f'repeatCount="indefinite"/>'
            f'{sprite(item, px, py, size)}</g>')


def px_line(text, x, y, px, fill=WHITE, shadow=SHADOW, anchor="start"):
    svg, w = text5x7(text, x, y, px=px, fill=fill, shadow=shadow, anchor=anchor)
    return svg, w


def pixel_wordmark(p, text, x, y, px, delay=0.0, step=0.055, fill=WHITE,
                   shadow=SHADOW, pop=True):
    """One group per letter so the name lands letter by letter."""
    out = []
    adv = 6 * px
    for i, ch in enumerate(text):
        if ch == " ":
            continue
        gx = x + i * adv
        g = text5x7(ch, gx, y, px=px, fill=fill, shadow=shadow)[0]
        out.append(p.anim_in(g, delay + i * step, 0.42, "pop" if pop else "fade",
                             origin=(gx + 2.5 * px, y + 3.5 * px)))
    return "".join(out), len(text) * adv - px


def landscape(p, x, y, w, h, t0=0.0):
    """Blocky side-scroller landscape with parallax clouds + twinkling sky."""
    sky = p.uid("sky")
    p.defn(f'<linearGradient id="{sky}" x1="0" y1="0" x2="0" y2="1">'
           '<stop offset="0" stop-color="#0B1A24"/>'
           '<stop offset="0.55" stop-color="#0E2430"/>'
           '<stop offset="1" stop-color="#071116"/></linearGradient>')
    p.add(f'<g clip-path="url(#{p.clip(x, y, w, h)})">')
    p.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#{sky})"/>')

    # stars
    seed = 11
    for i in range(34):
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        sx = x + seed % w
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        sy = y + (seed % int(h * 0.55))
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        d = 1.8 + (seed % 40) / 18.0
        p.add(f'<rect x="{sx}" y="{sy}" width="2" height="2" fill="#CFEFFF">'
              f'<animate attributeName="opacity" values="0.15;0.9;0.15" '
              f'dur="{d:.1f}s" begin="{(seed % 100) / 40.0:.2f}s" '
              'repeatCount="indefinite"/></rect>')

    # moon
    p.add(f'<circle cx="{x + w * 0.78:.0f}" cy="{y + h * 0.26:.0f}" r="16" fill="#E7F6FF" '
          'fill-opacity="0.9"/>')
    p.add(f'<circle cx="{x + w * 0.78:.0f}" cy="{y + h * 0.26:.0f}" r="26" fill="#9FE8FF" '
          'fill-opacity="0.08">'
          '<animate attributeName="r" values="24;30;24" dur="6s" repeatCount="indefinite"/>'
          '<animate attributeName="fill-opacity" values="0.1;0.04;0.1" dur="6s" '
          'repeatCount="indefinite"/></circle>')

    # clouds (3 strips drifting at different speeds)
    for i, (cy, cw, sp, op) in enumerate([(0.18, 70, 34, 0.10), (0.30, 46, 26, 0.07),
                                          (0.10, 92, 46, 0.05)]):
        yy = y + h * cy
        g = []
        for k in range(3):
            bx = x + k * (w / 2.2) + i * 30
            g.append(f'<rect x="{bx:.0f}" y="{yy:.0f}" width="{cw}" height="7" fill="#BFE9F5" '
                     f'fill-opacity="{op}"/>')
            g.append(f'<rect x="{bx + 12:.0f}" y="{yy - 5:.0f}" width="{cw - 24}" height="5" '
                     f'fill="#BFE9F5" fill-opacity="{op}"/>')
        p.add('<g>' + "".join(g) +
              f'<animateTransform attributeName="transform" type="translate" '
              f'values="0 0; {w / 2.2:.0f} 0" dur="{sp}s" repeatCount="indefinite"/>'
              '</g>')

    # hills: three parallax bands of blocky ground
    bands = [
        (0.62, "#12303A", 0.7, 8),
        (0.74, "#0E2129", 1.0, 10),
        (0.86, "#091317", 1.4, 12),
    ]
    for bi, (rel, col, amp, cols) in enumerate(bands):
        base = y + h * rel
        rects = []
        for c in range(cols):
            seed = (bi * 31 + c * 17 + 5) * 2654435761 % 97
            hh = 8 + (seed % 34) * (1 + bi * 0.4)
            ww = w / cols
            rects.append(f'<rect x="{x + c * ww:.0f}" y="{base - hh:.0f}" width="{ww + 1:.0f}" '
                         f'height="{hh + (h - (base - y)) + 4:.0f}" fill="{col}"/>')
        p.add('<g opacity="0">'
              f'<animate attributeName="opacity" from="0" to="1" dur="0.8s" '
              f'begin="{t0 + bi * 0.14:.2f}s" fill="freeze"/>'
              f'<animateTransform attributeName="transform" type="translate" '
              f'values="0 0; {-12 * amp:.0f} 0; 0 0" dur="{16 / amp:.0f}s" '
              f'begin="{t0:.2f}s" repeatCount="indefinite"/>'
              + "".join(rects) + '</g>')

    # grass lip on the front band
    p.add(f'<rect x="{x}" y="{y + h * 0.86 - 3:.0f}" width="{w}" height="3" fill="#2F6B3A" '
          'fill-opacity="0.85"/>')

    # a couple of torches on the front band
    for tx in (0.18, 0.52, 0.86):
        cx = x + w * tx
        p.add(sprite("torch", cx - 7, y + h * 0.86 - 26, 14))
        p.add(f'<circle cx="{cx:.0f}" cy="{y + h * 0.86 - 20:.0f}" r="10" fill="{AMBER}" '
              'fill-opacity="0.12">'
              '<animate attributeName="fill-opacity" values="0.14;0.05;0.14" dur="2.4s" '
              'repeatCount="indefinite"/></circle>')

    p.add("</g>")


def clip(self, x, y, w, h, rx=0):
    cid = self.uid("clip")
    r = f' rx="{rx}"' if rx else ""
    self.defn(f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}"{r}/>'
              '</clipPath>')
    return cid


Panel.clip = clip


# ================================================================== HEADER
def build_header():
    H = 408
    p = Panel(H, "header", "Namith RN — developer, singer and instrumentalist from "
              "Kerala, India. Minecraft title screen.")
    p.bg_layer("stone")

    # drifting blocks behind everything
    p.add(floating_block(862, 96, 30, "grass", 7.4, dy=-9, begin=0.2))
    p.add(floating_block(918, 210, 22, "diamond", 6.2, dx=6, dy=-7, begin=0.9))
    p.add(floating_block(884, 300, 20, "amethyst", 8.1, dy=-8, begin=1.4))
    p.add(floating_block(30, 150, 18, "slime", 9.0, dx=-5, dy=-6, begin=0.6))
    p.add(floating_block(52, 250, 16, "redstone", 7.0, dy=-5, begin=1.1))

    # ---- top bar
    p.add(f'<rect x="0" y="0" width="{W}" height="34" fill="#060A0C"/>')
    p.add(f'<line x1="0" y1="34" x2="{W}" y2="34" stroke="#1B2A2E"/>')
    for i, c in enumerate(["#FF5F57", "#FEBC2E", "#28C840"]):
        p.add(f'<circle cx="{30 + i * 18}" cy="17" r="5" fill="{c}" fill-opacity="0.8"/>')
    p.add(p.mono(112, 21, "namith@dev", GREEN, 12, 0.95, weight="600"))
    p.add(p.mono(112 + 11 * 7.2, 21, "·  profile.json  ·  v2026.1", GRAY, 12, 0.8))
    p.add(p.mono(W - 30, 21, "ONLINE", GREEN, 10.5, 0.9, anchor="end",
                 extra=' letter-spacing="2"'))
    p.add(f'<circle cx="{W - 96}" cy="17" r="3.2" fill="{GREEN}">'
          '<animate attributeName="opacity" values="1;0.2;1" dur="2.2s" '
          'repeatCount="indefinite"/></circle>')

    # ---- wordmark (letters pop in), splash riding the last letters
    wx, wy, wpx = 64, 104, 7
    mark, mark_w = pixel_wordmark(p, NAME, wx, wy, wpx, delay=0.20, step=0.055)
    p.add(mark)

    spl = "SINGER OF RAGAS!"
    spl_w = text5x7_width(spl, px=1)
    sx = wx + mark_w - spl_w - 8
    sy = wy - 40
    p.add(f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" '
          'dur="0.3s" begin="1.05s" fill="freeze"/>'
          f'<animateTransform attributeName="transform" type="rotate" '
          f'values="-14 {sx + spl_w / 2} {sy}; -10 {sx + spl_w / 2} {sy}; '
          f'-14 {sx + spl_w / 2} {sy}" dur="2.6s" begin="1.05s" '
          'repeatCount="indefinite"/>'
          f'<g transform="rotate(-13 {sx + spl_w / 2} {sy})">'
          + text5x7(spl, sx, sy, px=1, fill=GOLD, shadow="#5A4A05")[0] + "</g></g>")

    # ---- role line (typed) + location
    p.add(p.type_on(64, 192, TAGLINE, 372, 1.85, fill=MINT, size=17))
    p.add(p.anim_in(
        p.mono(64, 220, PLACE, GRAY, 13, 0.95) +
        p.mono(64 + len(PLACE) * 7.8 + 14, 220, "10.85°N 76.27°E", MUTED, 13, 0.9),
        2.4, 0.5, "fade_up", 8))

    # ---- status chips
    chips = [("survival", GREEN), ("open source", CYAN), ("open to work", GOLD)]
    cx = 64
    for i, (label, col) in enumerate(chips):
        wch = 24 + len(label) * 7.2
        chip = (f'<rect x="{cx}" y="238" width="{wch:.0f}" height="24" rx="2" fill="{col}" '
                f'fill-opacity="0.07" stroke="{col}" stroke-opacity="0.4"/>'
                f'<circle cx="{cx + 12}" cy="250" r="2.6" fill="{col}"/>'
                + p.mono(cx + 21, 254, label, col, 11, 0.95,
                         extra=' letter-spacing="0.6"'))
        p.add(p.anim_in(chip, 2.65 + i * 0.1, 0.4, "pop", origin=(cx + wch / 2, 250)))
        cx += wch + 10

    # ---- XP bar + level bubble
    xp_x, xp_y, xp_w, xp_h = 64, 286, 448, 12
    p.add(f'<rect x="{xp_x}" y="{xp_y}" width="{xp_w}" height="{xp_h}" fill="#0A0F10" '
          'stroke="#2A3634"/>')
    fid = p.uid("xpc")
    p.defn(f'<clipPath id="{fid}"><rect x="{xp_x}" y="{xp_y}" width="0" height="{xp_h}">'
           f'<animate attributeName="width" values="0;{int(xp_w * 0.68)}" '
           'dur="1.5s" begin="2.95s" fill="freeze"/></rect></clipPath>')
    xg = p.uid("xpg")
    p.defn(f'<linearGradient id="{xg}" x1="0" y1="0" x2="1" y2="0">'
           f'<stop offset="0" stop-color="{GREEN_D}"/><stop offset="0.6" stop-color="{GREEN}"/>'
           f'<stop offset="1" stop-color="{GOLD}"/></linearGradient>')
    p.add(f'<g clip-path="url(#{fid})">'
          f'<rect x="{xp_x + 1}" y="{xp_y + 1}" width="{xp_w - 2}" height="{xp_h - 2}" '
          f'fill="url(#{xg})"/>'
          f'<rect x="{xp_x + 1}" y="{xp_y + 1}" width="{xp_w - 2}" height="3" fill="#FFFFFF" '
          'fill-opacity="0.3"/></g>')
    for i in range(1, 18):
        p.add(f'<rect x="{xp_x + i * (xp_w / 18):.1f}" y="{xp_y}" width="1" height="{xp_h}" '
              'fill="#000" fill-opacity="0.4"/>')
    p.add(p.anim_in(
        f'<rect x="{xp_x + xp_w + 14}" y="{xp_y - 8}" width="40" height="28" rx="2" '
        f'fill="{GREEN}" fill-opacity="0.1" stroke="{GREEN}" stroke-opacity="0.55"/>'
        + p.mono(xp_x + xp_w + 34, xp_y + 12, "16", GREEN, 13, 1.0,
                 extra=' text-anchor="middle" font-weight="700"'),
        3.15, 0.4, "pop", origin=(xp_x + xp_w + 34, xp_y + 6)))
    p.add(p.mono(xp_x + xp_w + 84, xp_y + 12, "LEVEL", MUTED, 10, 1.0,
                 extra=' letter-spacing="2"'))

    # ---- hearts, right column
    hx = W - 64 - 10 * 20
    for i in range(10):
        kind = "heart" if i < 6 else ("heart_half" if i == 6 else "heart_empty")
        p.add(p.anim_in(sprite(kind, hx + i * 20, 240, 20), 3.0 + i * 0.05, 0.3,
                        "pop", origin=(hx + i * 20 + 10, 250)))
    p.add(p.mono(W - 64, 284, "6.5 / 10  HEARTS", MUTED, 10.5, 0.9, anchor="end",
                 extra=' letter-spacing="1.2"'))
    p.add(p.mono(W - 64, 302, "XP 16 / 24  ·  8 WORLDS", GRAY, 10.5, 0.9,
                 anchor="end", extra=' letter-spacing="1.2"'))

    # ---- bottom strip
    p.add(f'<line x1="64" y1="342" x2="{W - 64}" y2="342" stroke="#16211F" '
          'stroke-dasharray="1 5"/>')
    p.add(p.anim_in(
        f'<rect x="64" y="358" width="188" height="30" rx="2" fill="#0C1416" '
        'stroke="#2C3A38"/>'
        f'<rect x="66" y="360" width="184" height="2" fill="#4C5C58" fill-opacity="0.5"/>'
        + p.mono(158, 377, "SCROLL TO PLAY", MINT, 10.5, 0.9, anchor="middle",
                 extra=' letter-spacing="2.2"'), 3.3, 0.5, "fade_up", 6))
    p.add(f'<rect x="64" y="358" width="188" height="30" rx="2" fill="none" stroke="{GREEN}">'
          '<animate attributeName="stroke-opacity" values="0.55;0.1;0.55" dur="2.4s" '
          'begin="1s" repeatCount="indefinite"/></rect>')
    p.add(p.anim_in(p.mono(W - 64, 373, "always learning. always creating.",
                           MUTED, 12, 1.0, anchor="end",
                           extra=' letter-spacing="0.4"'), 3.5, 0.5))
    p.add(p.anim_in(p.mono(W - 64, 388, "kerala, india  ·  utc+5:30", DIM, 10.5, 1.0,
                           anchor="end", extra=' letter-spacing="1"'), 3.6, 0.5))

    p.add(f'<line x1="0" y1="{H - 1}" x2="{W}" y2="{H - 1}" stroke="#16211F"/>')
    p.scanlines(0.04)
    p.save(os.path.join(ASSETS, "header.svg"))


# ================================================================== DUNGEON
def build_dungeon():
    H = 268
    p = Panel(H, "dungeon", "Featured world: PaperFlow — a PDF studio with 55+ "
              "templates. Select world screen.")
    p.bg_layer("stone")

    p.add(p.badge("01", "Select world", 34))

    # landscape preview on the left
    lx, ly, lw, lh = 30, 56, 452, 186
    landscape(p, lx, ly, lw, lh, t0=0.15)
    p.add(f'<rect x="{lx}" y="{ly}" width="{lw}" height="{lh}" fill="none" stroke="#3E4A47"/>')

    # "WORLD 01" plaque
    p.add(f'<rect x="{lx + 12}" y="{ly + 12}" width="86" height="20" rx="2" fill="#04080A" '
          'fill-opacity="0.8" stroke="#3E4A47"/>')
    p.add(p.mono(lx + 22, ly + 26, "WORLD 01", GREEN, 10.5, 0.95,
                 extra=' letter-spacing="1.6"'))

    # ---- right: world details
    rx = 508
    p.add(p.anim_in(px_line("PAPERFLOW", rx, 52, 4, fill=WHITE)[0], 0.35, 0.45, "pop",
                    origin=(rx + 4.5 * 4 * 6, 66)))
    p.add(p.anim_in(p.mono(rx, 104, "PDF STUDIO", GOLD, 11, 1.0,
                           extra=' letter-spacing="2.6"'), 0.55, 0.4))
    p.add(p.anim_in(
        p.mono(rx, 132, "55+ designed templates for resumes, invoices,", MINT, 13, 0.72) +
        p.mono(rx, 151, "certificates and posters. No sign-ups, no", MINT, 13, 0.72) +
        p.mono(rx, 170, "uploads, no watermarks. Runs in the browser.", MINT, 13, 0.72),
        0.7, 0.5))

    # tags
    tx = rx
    for i, t in enumerate(["React", "TypeScript", "Vercel"]):
        tw = 20 + len(t) * 7.4
        p.add(p.anim_in(
            f'<rect x="{tx}" y="188" width="{tw:.0f}" height="22" rx="2" fill="#0E1A1C" '
            'stroke="#2E3E3C"/>'
            + p.mono(tx + tw / 2, 203, t, CYAN, 11, 0.95, anchor="middle"),
            0.95 + i * 0.08, 0.35, "pop", origin=(tx + tw / 2, 199)))
        tx += tw + 8

    # stars
    p.add(p.anim_in(p.mono(rx, 232, "★ 1   ·   forks 0   ·   pushed 2d ago", GRAY, 11.5, 0.9),
                    1.15, 0.4))

    # PLAY button (Minecraft beveled button, pulsing)
    bx, by, bw, bh = rx + 300, 186, 128, 40
    p.defn(f'<linearGradient id="{p.uid("btn")}" x1="0" y1="0" x2="0" y2="1">'
           '<stop offset="0" stop-color="#2E7D5B"/><stop offset="1" stop-color="#17563E"/>'
           '</linearGradient>')
    btn_grad = [d for d in p.defs if 'linearGradient' in d][-1].split('id="')[1].split('"')[0]
    p.add(p.anim_in(
        f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="url(#{btn_grad})" '
        'stroke="#0A2418" stroke-width="2"/>'
        f'<rect x="{bx + 2}" y="{by + 2}" width="{bw - 4}" height="2" fill="#8FF3C6" '
        'fill-opacity="0.45"/>'
        f'<rect x="{bx + 2}" y="{by + bh - 4}" width="{bw - 4}" height="2" fill="#0A2A1C"/>'
        + p.mono(bx + bw / 2, by + 26, "PLAY WORLD", WHITE, 12, 1.0, anchor="middle",
                 extra=' letter-spacing="1.6" font-weight="600"'),
        1.3, 0.45, "pop", origin=(bx + bw / 2, by + bh / 2)))
    p.add(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="none" stroke="{GREEN}">'
          '<animate attributeName="stroke-opacity" values="0.9;0.15;0.9" dur="2.2s" '
          'begin="1.8s" repeatCount="indefinite"/></rect>')

    # tooltip (MC style) sits inside the world preview, bottom-right
    tx0 = lx + lw - 200
    ttip_y = ly + lh - 46
    tip = ("<g opacity=\"0\">"
           '<animate attributeName="opacity" from="0" to="1" dur="0.35s" begin="2.0s" '
           'fill="freeze"/>'
           '<animateTransform attributeName="transform" type="translate" '
           'from="0 6" to="0 0" dur="0.4s" begin="2.0s" fill="freeze"/>'
           f'<rect x="{tx0}" y="{ttip_y}" width="188" height="38" rx="2" '
           'fill="#100010" fill-opacity="0.95" stroke="#2B0B4A"/>'
           f'<rect x="{tx0 + 1}" y="{ttip_y + 1}" width="186" height="36" rx="2" '
           'fill="none" stroke="#5B2D8E" stroke-opacity="0.9"/>'
           + p.mono(tx0 + 10, ttip_y + 16, "paperfloww.vercel.app", MINT, 10.5, 1.0) +
           p.mono(tx0 + 10, ttip_y + 30, "click to open world", GRAY, 9.5, 0.9) +
           "</g>")
    p.add(tip)

    p.add(f'<line x1="0" y1="{H - 1}" x2="{W}" y2="{H - 1}" stroke="#16211F"/>')
    p.scanlines(0.04)
    p.save(os.path.join(ASSETS, "dungeon.svg"))


if __name__ == "__main__":
    build_header()
    build_dungeon()
