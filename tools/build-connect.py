#!/usr/bin/env python3
"""tools/build-connect2.py — assets/connect-1..4.svg + assets/footer.svg

Four Minecraft GUI buttons (one per channel) sized 240x96 so they tile 4-up
in the README, plus the sign-off panel.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from mcui import (Panel, STATIC, GREEN, GREEN_D, MINT, GRAY, MUTED, DIM,
                  CYAN, GOLD, AMBER, PINK, WHITE, SHADOW)          # noqa: E402
from pixel import sprite, text5x7                                  # noqa: E402
from motion import CURVE                                            # noqa: E402

ASSETS = os.path.join(os.path.dirname(HERE), "assets")

# (file, key letter, label, handle, accent, sprite)
CHANNELS = [
    ("connect-1.svg", "E", "EMAIL", "namithrn1980", GOLD, "bottle"),
    ("connect-2.svg", "G", "GITHUB", "NamithRN", MINT, "chest"),
    ("connect-3.svg", "W", "WEBSITE", "namithrn.vercel.app", CYAN, "compass"),
    ("connect-4.svg", "I", "INSTAGRAM", "namith_rn", PINK, "painting"),
]

BW, BH = 240, 96
_ORDER = {"connect-1.svg": 0, "connect-2.svg": 1,
          "connect-3.svg": 2, "connect-4.svg": 3}


def build_button(fn, key, label, handle, accent, item):
    p = Panel(BH, fn.replace(".svg", ""), f"{label}: {handle}",
              width=BW)
    p.bg_layer("stone", vignette=False)

    # Minecraft button: dark slate face, lighter top-left bevel, darker bottom
    x, y, w, h = 10, 18, BW - 20, 60
    p.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#0F1719" '
          'stroke="#0A0F10"/>')
    p.add(f'<rect x="{x+2}" y="{y+2}" width="{w-4}" height="{h-4}" fill="#182427"/>')
    p.add(f'<rect x="{x+2}" y="{y+2}" width="{w-4}" height="2" fill="#4F6460" '
          'fill-opacity="0.75"/>')
    p.add(f'<rect x="{x+2}" y="{y+2}" width="2" height="{h-4}" fill="#4F6460" '
          'fill-opacity="0.5"/>')
    p.add(f'<rect x="{x+2}" y="{y+h-4}" width="{w-4}" height="2" fill="#050809"/>')
    p.add(f'<rect x="{x+w-4}" y="{y+2}" width="2" height="{h-4}" fill="#050809"/>')

    # accent glow + breathing outline (eased, staggered per channel)
    off = _ORDER[fn] * 0.45
    if not STATIC:
        p.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{accent}" '
              f'fill-opacity="0.08"><animate attributeName="fill-opacity" '
              f'values="0.05;0.13;0.05" keyTimes="0;0.5;1" calcMode="spline" '
              f'keySplines="{CURVE["soft"]};{CURVE["soft"]}" dur="3.2s" '
              f'begin="{off:.2f}s" repeatCount="indefinite"/></rect>')
        p.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" '
              f'stroke="{accent}"><animate attributeName="stroke-opacity" '
              f'values="0.70;0.22;0.70" keyTimes="0;0.5;1" calcMode="spline" '
              f'keySplines="{CURVE["soft"]};{CURVE["soft"]}" dur="3.2s" '
              f'begin="{off:.2f}s" repeatCount="indefinite"/></rect>')
    else:
        p.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{accent}" '
              'fill-opacity="0.08"/>')
        p.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" '
              f'stroke="{accent}" stroke-opacity="0.55"/>')

    # key cap (MC inventory-style square key)
    kx, ky, ks = x + 12, y + 12, 34
    p.add(f'<rect x="{kx}" y="{ky}" width="{ks}" height="{ks}" fill="#0A1012" '
          f'stroke="{accent}" stroke-opacity="0.55"/>')
    p.add(f'<rect x="{kx+1}" y="{ky+1}" width="{ks-2}" height="2" fill="{accent}" '
          'fill-opacity="0.35"/>')
    glyph, gw = text5x7(key, -2.5, -9, px=3, fill=accent, shadow="#0A1A16")
    p.add(p.pop(f'<g transform="translate({kx + ks / 2} {ky + ks / 2})">'
                f'{glyph}</g>', 0.10, 0.55,
                origin=(kx + ks / 2, ky + ks / 2), overshoot=1.10))
    p.add(f'<rect x="{kx}" y="{ky+ks-4}" width="{ks}" height="4" fill="{accent}" '
          'fill-opacity="0.28"/>')

    # label (pixel) + handle beneath — anchored to the label's own origin
    p.add(p.rise(f'<g transform="translate({x + 58} {y + 12})">'
                 f'{px_text(label, 0, 0, 2, fill=WHITE)}</g>', 0.18, 0.6, 8))
    p.add(p.rise(f'<g transform="translate({x + 58} {y + 42})">'
                 f'{p.mono(0, 0, handle, MUTED, 9.5, 1.0)}</g>',
                 0.28, 0.6, 8))

    # open affordance, bottom-right
    open_el = p.mono(0, 0, "OPEN \u2192", accent, 9, 0.95, anchor="end",
                     extra=' letter-spacing="1.4"')
    p.add(p.rise(f'<g transform="translate({x + w - 12} {y + h - 12})">'
                 f'{open_el}</g>', 0.34, 0.55, 5))
    p.add(f'<rect x="{x + 12}" y="{y + h - 16}" width="22" height="3" fill="{accent}" '
          'fill-opacity="0.3"/>')

    p.add(p.sweep(0, 0, BW, BH, begin=1.4, dur=1.8, every=9.0, angle=-14,
                  opacity=0.09))
    p.scanlines(0.03)
    p.save(os.path.join(ASSETS, fn))


def px_text(text, x, y, px, fill=WHITE):
    return text5x7(text, x, y, px=px, fill=fill, shadow=SHADOW)[0]


# ------------------------------------------------------------------ footer
def build_footer():
    H = 136
    p = Panel(H, "footer", "Sign-off: always learning, always creating.")
    p.bg_layer("stone")

    # top hairline, then a self-drawing base rule (a hand that "closes" the page)
    p.add(p.draw("M0 0 H960", 0.05, 1.0, stroke="#16211F", width=1, length=960))
    p.add(p.pop(sprite("diamond", 472, 14, 16), 0.30, 0.65,
                origin=(480, 22), overshoot=1.12))

    # prompt types on
    _prompt = "namith@dev ~ $ echo $PHILOSOPHY"
    _pw = len(_prompt) * 9 * 0.6
    p.add(p.type_on((960 - _pw) / 2, 54, _prompt, _pw, 0.20,
                    dur=1.0, size=9, caret=True, fill=MINT))

    # two pixel lines, centred, rising in sequence
    l1, w1 = text5x7("ALWAYS LEARNING.", 0, 0, px=2, fill=WHITE, shadow=SHADOW)
    l2, w2 = text5x7("ALWAYS CREATING.", 0, 0, px=2, fill=GREEN, shadow="#0C3B2C")
    p.add(p.rise(_shift(l1, (960 - w1) / 2, 72), 0.70, 0.8, 10))
    p.add(p.rise(_shift(l2, (960 - w2) / 2, 92), 0.84, 0.8, 10))

    # exit pill: eased stroke breath instead of a linear blink
    pw = 116
    px_ = 960 - 30 - pw
    if STATIC:
        p.add(f'<rect x="{px_}" y="58" width="{pw}" height="22" rx="11" '
              f'fill="{GREEN}" fill-opacity="0.07" stroke="{GREEN}" '
              'stroke-opacity="0.35"/>')
        p.add(f'<circle cx="{px_+14}" cy="69" r="3" fill="{GREEN}"/>')
    else:
        p.add(f'<rect x="{px_}" y="58" width="{pw}" height="22" rx="11" '
              f'fill="{GREEN}" fill-opacity="0.07" stroke="{GREEN}">'
              f'<animate attributeName="stroke-opacity" '
              f'values="0.38;0.12;0.38" keyTimes="0;0.5;1" calcMode="spline" '
              f'keySplines="{CURVE["soft"]};{CURVE["soft"]}" dur="3.2s" '
              'begin="0.9s" repeatCount="indefinite"/></rect>')
        p.add(p.halo(px_ + 14, 69, 3, GREEN, 0.8, 3.2, lo=0.35, hi=1.0,
                     grow=1.0))
    p.add(p.mono(px_ + 24, 73, "exit code 0", GREEN, 10, 1.0,
                 extra=' letter-spacing="1"'))

    # left: session block, easing in
    p.add(p.rise(p.mono(30, 68, "PID 1337", GRAY, 10, 0.9,
                        extra=' letter-spacing="1.4"'), 0.45, 0.6, 8))
    p.add(p.rise(p.mono(30, 84, "SESSION ACTIVE", GREEN_D, 9.5, 1.0,
                        extra=' letter-spacing="1.2"'), 0.55, 0.6, 8))

    # dust motes drifting up off the base rule
    for i, (mx, mb) in enumerate([(180, 1.0), (520, 2.6), (700, 4.1), (860, 5.3)]):
        p.add(p.mote(mx, 112, 2 if i % 2 else 3, mb, 8.0 + i * 1.4,
                     18, color="#8FF3C6" if i % 2 else "#6FE3F2"))

    # base rule draws itself, then the colophon
    # dotted rule that lays itself down dot by dot
    dots = " M30 118 " + " ".join(["h5 m6"] * 82)
    p.add(p.draw(dots, 0.9, 1.35, stroke="#6E8783", width=1.6, length=902))
    p.add(p.rise(p.mono(30, 130, "made in kerala, india", MUTED, 9.5, 1.0,
                        extra=' letter-spacing="1.6"'), 1.10, 0.7, 6))
    p.add(p.rise(p.mono(930, 130, "2026 · always shipping", MUTED, 9.5, 1.0,
                        anchor="end", extra=' letter-spacing="1.6"'),
                 1.20, 0.7, 6))

    p.add(p.sweep(0, 0, 960, H, begin=1.6, dur=2.2, every=9.5, angle=-8,
                  opacity=0.10))
    p.scanlines(0.035)
    p.save(os.path.join(ASSETS, "footer.svg"))


def _shift(svg, dx, dy):
    return (f'<g transform="translate({dx:.1f} {dy:.1f})">' + svg + "</g>")


if __name__ == "__main__":
    for args in CHANNELS:
        build_button(*args)
    build_footer()
