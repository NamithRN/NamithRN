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
from motion import CURVE, STATIC                                    # noqa: E402

CURVE_EXPO = CURVE["expo"]
CURVE_BACK = CURVE["back"]
CURVE_SOFT = CURVE["soft"]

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
    """Letters land one at a time, each with a small overshoot."""
    out = []
    adv = 6 * px
    for i, ch in enumerate(text):
        if ch == " ":
            continue
        gx = x + i * adv
        g = text5x7(ch, gx, y, px=px, fill=fill, shadow=shadow)[0]
        out.append(p.pop(g, delay + i * step, 0.58,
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

    # stars — irregular eased twinkles (uniform pulses read as mechanical)
    seed = 11
    for i in range(34):
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        sx = x + seed % w
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        sy = y + (seed % int(h * 0.55))
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        d = 2.0 + (seed % 44) / 14.0
        p.add(p.twinkle(sx, sy, 2, (seed % 100) / 40.0, d,
                        lo=0.10 + (i % 3) * 0.04,
                        hi=0.95 - (i % 4) * 0.10))

    # moon
    mcx, mcy = x + w * 0.78, y + h * 0.26
    p.add(p.halo(mcx, mcy, 27, "#9FE8FF", 0.6, 6.0, lo=0.04, hi=0.10, grow=1.14))
    p.add(f'<circle cx="{mcx:.0f}" cy="{mcy:.0f}" r="16" fill="#E7F6FF" '
          'fill-opacity="0.9"/>')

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
        drift = w / 2.2
        p.add('<g>' + "".join(g) +
              f'<animateTransform attributeName="transform" type="translate" '
              f'values="0 0; {drift:.0f} 0; 0 0" keyTimes="0;0.5;1" '
              f'calcMode="spline" keySplines="{CURVE["soft"]};{CURVE["soft"]}" '
              f'dur="{sp * 2}s" repeatCount="indefinite"/>'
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
              f'values="0 0; {-12 * amp:.0f} 0; 0 0" keyTimes="0;0.5;1" '
              f'calcMode="spline" keySplines="{CURVE["soft"]};{CURVE["soft"]}" '
              f'dur="{16 / amp:.0f}s" '
              f'begin="{t0:.2f}s" repeatCount="indefinite"/>'
              + "".join(rects) + '</g>')

    # grass lip on the front band
    p.add(f'<rect x="{x}" y="{y + h * 0.86 - 3:.0f}" width="{w}" height="3" fill="#2F6B3A" '
          'fill-opacity="0.85"/>')

    # a couple of torches on the front band
    for tx in (0.18, 0.52, 0.86):
        cx = x + w * tx
        p.add(sprite("torch", cx - 7, y + h * 0.86 - 26, 14))
        p.add(p.halo(cx, y + h * 0.86 - 20, 10, AMBER, 1.2 + tx * 1.7, 2.4,
                     lo=0.05, hi=0.16, grow=1.35))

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

    # ---------------------------------------------------------- ambience
    # floating blocks on long, offset drifts
    for px, py, sz, item, dur, dy, dly in [
            (862, 96, 30, "grass", 7.4, -9, 0.2),
            (918, 210, 22, "diamond", 9.2, -7, 0.9),
            (884, 300, 20, "amethyst", 8.1, -8, 1.4),
            (30, 150, 18, "slime", 10.4, -6, 0.6),
            (52, 250, 16, "redstone", 8.6, -5, 1.1)]:
        p.add(p.float_y(sprite(item, px, py, sz), dly, dur, -dy))

    # dust motes drifting up through the whole panel
    for i, (mx, my) in enumerate([(210, 300), (330, 340), (470, 320), (620, 350),
                                  (760, 330), (150, 355), (700, 250), (540, 260)]):
        p.add(p.mote(mx, my, 2 if i % 2 else 3, begin=i * 0.9, dur=8 + i * 0.6,
                     rise=44 + i * 5))

    # ---------------------------------------------------------- top bar
    p.add(f'<rect x="0" y="0" width="{W}" height="34" fill="#060A0C"/>')
    p.add(p.draw(f"M0 34 H{W}", 0.05, 1.0, "#1B2A2E", 1, W))
    for i, c in enumerate(["#FF5F57", "#FEBC2E", "#28C840"]):
        p.add(p.pop(f'<circle cx="{30 + i * 18}" cy="17" r="5" fill="{c}" '
                    'fill-opacity="0.85"/>', 0.12 + i * 0.07, 0.5,
                    origin=(30 + i * 18, 17)))
    p.add(p.rise(p.mono(112, 21, "namith@dev", GREEN, 12, 0.95, weight="600"),
                 0.20, 0.7, 12))
    p.add(p.rise(p.mono(112 + 11 * 7.2, 21, "·  profile.json  ·  v2026.1",
                        GRAY, 12, 0.8), 0.28, 0.7, 12))
    p.add(p.rise(p.mono(W - 30, 21, "ONLINE", GREEN, 10.5, 0.9, anchor="end",
                        extra=' letter-spacing="2"'), 0.34, 0.7, 12))
    p.add(p.breathe(f'<circle cx="{W - 96}" cy="17" r="3.2" fill="{GREEN}"/>',
                    0.5, 2.6, 0.25, 1.0))

    # ---------------------------------------------------------- wordmark
    wx, wy, wpx = 64, 104, 7
    mark, mark_w = pixel_wordmark(p, NAME, wx, wy, wpx, delay=0.42, step=0.075)
    p.add(mark)

    # splash: drops in, rotates gently, and never quite settles
    spl = "SINGER OF RAGAS!"
    spl_w = text5x7_width(spl, px=1)
    sx = wx + mark_w - spl_w - 8
    sy = wy - 40
    cxr = sx + spl_w / 2
    p.add(f'<g opacity="0">'
          f'<set attributeName="opacity" to="1" begin="1.45s" fill="freeze"/>'
          f'<animateTransform attributeName="transform" type="rotate" '
          f'values="-22 {cxr} {sy}; -13 {cxr} {sy}; -10 {cxr} {sy}; '
          f'-13 {cxr} {sy}" keyTimes="0;0.55;0.78;1" calcMode="spline" '
          f'keySplines="{CURVE_BACK};{CURVE_SOFT};{CURVE_SOFT}" '
          f'dur="1.1s" begin="1.45s" fill="freeze"/>'
          f'<g transform="rotate(-13 {cxr} {sy})">'
          + text5x7(spl, sx, sy, px=1, fill=GOLD, shadow="#5A4A05")[0] + "</g></g>")
    # idle wobble once it has landed
    p.add(f'<g transform="rotate(-13 {cxr} {sy})" opacity="0">'
          '<set attributeName="opacity" to="1" begin="2.6s" fill="freeze"/>'
          '<animateTransform attributeName="transform" type="rotate" '
          f'values="-13 {cxr} {sy}; -10 {cxr} {sy}; -13 {cxr} {sy}" '
          'keyTimes="0;0.5;1" calcMode="spline" '
          f'keySplines="{CURVE_SOFT};{CURVE_SOFT}" dur="3.4s" begin="2.6s" '
          'repeatCount="indefinite"/></g>')

    # ---------------------------------------------------------- role
    p.add(p.type_on(64, 192, TAGLINE, 372, 1.62, fill=MINT, size=17))
    p.add(p.rise(
        p.mono(64, 220, PLACE, GRAY, 13, 0.95) +
        p.mono(64 + len(PLACE) * 7.8 + 14, 220, "10.85°N 76.27°E", MUTED, 13, 0.9),
        2.15, 0.8, 14))

    # hairline that draws itself under the identity block
    p.add(p.draw(f"M64 234 H{64 + 470}", 2.05, 1.25, GREEN_D, 1,
                 470, opacity_attr=None) if False else
          p.draw(f"M64 234 H534", 2.05, 1.25, GREEN_D, 1, 470))

    # ---------------------------------------------------------- chips
    chips = [("survival", GREEN), ("open source", CYAN), ("open to work", GOLD)]
    cx = 64
    for i, (label, col) in enumerate(chips):
        wch = 24 + len(label) * 7.2
        chip = (f'<rect x="{cx}" y="246" width="{wch:.0f}" height="24" rx="2" '
                f'fill="{col}" fill-opacity="0.07" stroke="{col}" '
                'stroke-opacity="0.4"/>'
                f'<circle cx="{cx + 12}" cy="258" r="2.6" fill="{col}"/>'
                + p.mono(cx + 21, 262, label, col, 11, 0.95,
                         extra=' letter-spacing="0.6"'))
        p.add(p.pop(chip, 2.28 + i * 0.11, 0.6, origin=(cx + wch / 2, 258)))
        cx += wch + 10

    # ---------------------------------------------------------- xp + level
    xp_x, xp_y, xp_w, xp_h = 64, 288, 448, 12
    p.add(f'<rect x="{xp_x}" y="{xp_y}" width="{xp_w}" height="{xp_h}" '
          'fill="#0A0F10" stroke="#2A3634"/>')
    xg = p.uid("xpg")
    p.defn(f'<linearGradient id="{xg}" x1="0" y1="0" x2="1" y2="0">'
           f'<stop offset="0" stop-color="{GREEN_D}"/>'
           f'<stop offset="0.6" stop-color="{GREEN}"/>'
           f'<stop offset="1" stop-color="{GOLD}"/></linearGradient>')
    cid = p.uid("xpc")
    if STATIC:
        p.add(f'<rect x="{xp_x+1}" y="{xp_y+1}" width="{xp_w*0.68}" '
              f'height="{xp_h-2}" fill="url(#{xg})"/>')
    else:
        p.defn(f'<clipPath id="{cid}"><rect x="{xp_x}" y="{xp_y}" width="0" '
               f'height="{xp_h}">'
               f'<animate attributeName="width" values="0;{int(xp_w*0.68)}" '
               'keyTimes="0;1" calcMode="spline" '
               f'keySplines="{CURVE_EXPO}" dur="1.5s" begin="2.5s" '
               'fill="freeze"/></rect></clipPath>')
        p.add(f'<g clip-path="url(#{cid})">'
              f'<rect x="{xp_x+1}" y="{xp_y+1}" width="{xp_w-2}" '
              f'height="{xp_h-2}" fill="url(#{xg})"/>'
              f'<rect x="{xp_x+1}" y="{xp_y+1}" width="{xp_w-2}" height="3" '
              'fill="#FFFFFF" fill-opacity="0.3"/></g>')
    for i in range(1, 18):
        p.add(f'<rect x="{xp_x + i * (xp_w / 18):.1f}" y="{xp_y}" width="1" '
              f'height="{xp_h}" fill="#000" fill-opacity="0.4"/>')
    # travelling highlight once the bar is full
    if not STATIC:
        p.add(f'<rect x="{xp_x}" y="{xp_y}" width="46" height="{xp_h}" '
              'fill="#FFFFFF" fill-opacity="0.18" opacity="0">'
              f'<animate attributeName="opacity" values="0;0.22;0.22;0" '
              f'keyTimes="0;0.1;0.85;1" calcMode="spline" '
              f'keySplines="{CURVE["soft"]};{CURVE["lin"]};{CURVE["soft"]}" '
              f'dur="2.6s" begin="3.9s" repeatCount="indefinite"/>'
              f'<animate attributeName="x" values="{xp_x};{xp_x + int(xp_w*0.68) - 46}" '
              'keyTimes="0;1" calcMode="spline" '
              f'keySplines="{CURVE_SOFT}" dur="2.6s" begin="3.9s" '
              'repeatCount="indefinite"/></rect>')
    p.add(p.pop(
        f'<rect x="{xp_x + xp_w + 14}" y="{xp_y - 8}" width="40" height="28" '
        f'rx="2" fill="{GREEN}" fill-opacity="0.1" stroke="{GREEN}" '
        'stroke-opacity="0.55"/>'
        + p.mono(xp_x + xp_w + 34, xp_y + 12, "16", GREEN, 13, 1.0,
                 extra=' text-anchor="middle" font-weight="700"'),
        2.85, 0.62, origin=(xp_x + xp_w + 34, xp_y + 6)))
    p.add(p.rise(p.mono(xp_x + xp_w + 84, xp_y + 12, "LEVEL", MUTED, 10, 1.0,
                        extra=' letter-spacing="2"'), 2.95, 0.7, 10))

    # ---------------------------------------------------------- now playing
    # fills the dead top-right quadrant; equaliser bars ease on a fixed baseline
    np_l, np_t, np_w, np_h = 588, 176, 308, 36
    widget = [f'<rect x="{np_l}" y="{np_t}" width="{np_w}" height="{np_h}" rx="2" '
              f'fill="#0A1012" stroke="#1E2B2C"/>',
              f'<rect x="{np_l + 1}" y="{np_t + 1}" width="{np_w - 2}" height="2" '
              f'fill="#4C5C58" fill-opacity="0.35"/>',
              sprite("noteblock", np_l + 10, np_t + 10, 18),
              p.mono(np_l + 36, np_t + 13, "NOW PLAYING", MUTED, 8.5, 1.0,
                     extra=' letter-spacing="2"'),
              p.mono(np_l + 36, np_t + 27, "raga practice \u00b7 take 03", MINT,
                     10.5, 0.95, extra=' letter-spacing="0.3"')]
    for i in range(6):
        bx = np_l + 216 + i * 13
        bar = (f'<rect x="0" y="-19" width="5" height="19" '
               f'fill="{GOLD if i == 3 else GREEN}" fill-opacity="0.9"/>')
        if not STATIC:
            bar = (f'<rect x="0" y="-19" width="5" height="19" '
                   f'fill="{GOLD if i == 3 else GREEN}" fill-opacity="0.9">'
                   f'<animateTransform attributeName="transform" type="scale" '
                   f'values="1 0.28;1 1;1 0.5;1 0.84;1 0.28" '
                   f'keyTimes="0;0.24;0.48;0.72;1" calcMode="spline" '
                   f'keySplines="{CURVE_SOFT};{CURVE_SOFT};{CURVE_SOFT};{CURVE_SOFT}" '
                   f'dur="{2.2 + i * 0.19:.2f}s" begin="{3.1 + i * 0.13:.2f}s" '
                   'repeatCount="indefinite"/></rect>')
        widget.append(f'<g transform="translate({bx} {np_t + 30})">{bar}</g>')
    p.add(p.rise("".join(widget), 3.05, 0.85, 14))

    # ---------------------------------------------------------- hearts
    hx = W - 64 - 10 * 20
    for i in range(10):
        kind = "heart" if i < 6 else ("heart_half" if i == 6 else "heart_empty")
        p.add(p.pop(sprite(kind, hx + i * 20, 242, 20), 2.35 + i * 0.06, 0.52,
                    origin=(hx + i * 20 + 10, 252)))
    p.add(p.rise(p.mono(W - 64, 284, "6.5 / 10  HEARTS", MUTED, 10.5, 0.9,
                        anchor="end", extra=' letter-spacing="1.2"'), 2.85, 0.7, 10))
    p.add(p.rise(p.mono(W - 64, 302, "XP 16 / 24  ·  8 WORLDS", GRAY, 10.5, 0.9,
                        anchor="end", extra=' letter-spacing="1.2"'), 2.95, 0.7, 10))

    # ---------------------------------------------------------- footer strip
    p.add(p.draw(f"M64 344 H{W - 64}", 2.6, 1.4, "#16211F", 1, 840,
                 dash=2) if False else
          f'<line x1="64" y1="344" x2="{W - 64}" y2="344" stroke="#16211F" '
          'stroke-dasharray="1 5"/>')
    p.add(p.rise(
        f'<rect x="64" y="360" width="188" height="30" rx="2" fill="#0C1416" '
        'stroke="#2C3A38"/>'
        f'<rect x="66" y="362" width="184" height="2" fill="#4C5C58" '
        'fill-opacity="0.5"/>'
        + p.mono(158, 379, "SCROLL TO PLAY", MINT, 10.5, 0.9, anchor="middle",
                 extra=' letter-spacing="2.2"'), 3.0, 0.8, 12))
    p.add(f'<rect x="64" y="360" width="188" height="30" rx="2" fill="none" '
          f'stroke="{GREEN}">'
          '<animate attributeName="stroke-opacity" values="0.55;0.12;0.55" '
          'keyTimes="0;0.5;1" calcMode="spline" '
          'keySplines="0.37 0 0.63 1;0.37 0 0.63 1" dur="3.2s" begin="1.2s" '
          'repeatCount="indefinite"/></rect>')
    p.add(p.rise(p.mono(W - 64, 375, "always learning. always creating.",
                        MUTED, 12, 1.0, anchor="end",
                        extra=' letter-spacing="0.4"'), 3.1, 0.8, 12))
    p.add(p.rise(p.mono(W - 64, 390, "kerala, india  ·  utc+5:30", DIM, 10.5,
                        1.0, anchor="end", extra=' letter-spacing="1"'), 3.2, 0.8, 12))

    # a light sweep across the whole panel, then rest
    p.add(p.sweep(0, 0, W, H, begin=4.2, dur=2.6, every=13.0, angle=-16,
                  opacity=0.10))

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
    # raking light across the world preview, then rest
    p.add(p.sweep(lx, ly, lw, lh, begin=2.2, dur=2.4, every=11.0, angle=-14,
                  opacity=0.09))

    # "WORLD 01" plaque
    p.add(f'<rect x="{lx + 12}" y="{ly + 12}" width="86" height="20" rx="2" fill="#04080A" '
          'fill-opacity="0.8" stroke="#3E4A47"/>')
    p.add(p.mono(lx + 22, ly + 26, "WORLD 01", GREEN, 10.5, 0.95,
                 extra=' letter-spacing="1.6"'))

    # ---- right: world details
    rx = 508
    p.add(p.pop(px_line("PAPERFLOW", rx, 52, 4, fill=WHITE)[0], 0.30, 0.62,
                origin=(rx + 4.5 * 4 * 6, 66), overshoot=1.05))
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
                    1.05, 0.75, 10))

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
    p.add(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="none" '
          f'stroke="{GREEN}">'
          '<animate attributeName="stroke-opacity" values="0.85;0.15;0.85" '
          'keyTimes="0;0.5;1" calcMode="spline" '
          'keySplines="0.37 0 0.63 1;0.37 0 0.63 1" dur="2.8s" begin="1.6s" '
          'repeatCount="indefinite"/></rect>')
    # subtle press: 1 -> 0.985 -> 1, about the button's centre
    p.add(f'<g transform="translate({bx + bw / 2:.1f} {by + bh / 2:.1f})">'
          '<animateTransform attributeName="transform" type="scale" '
          'values="1 1;0.986 0.986;1 1" keyTimes="0;0.5;1" calcMode="spline" '
          'keySplines="0.37 0 0.63 1;0.37 0 0.63 1" dur="3.6s" begin="2.4s" '
          'repeatCount="indefinite" additive="sum"/>'
          f'<g transform="translate({-(bx + bw / 2):.1f} {-(by + bh / 2):.1f})"/></g>')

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
