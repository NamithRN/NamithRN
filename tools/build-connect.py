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

ASSETS = os.path.join(os.path.dirname(HERE), "assets")

# (file, key letter, label, handle, accent, sprite)
CHANNELS = [
    ("connect-1.svg", "E", "EMAIL", "namithrn1980", GOLD, "bottle"),
    ("connect-2.svg", "G", "GITHUB", "NamithRN", MINT, "chest"),
    ("connect-3.svg", "W", "WEBSITE", "namithrn.vercel.app", CYAN, "compass"),
    ("connect-4.svg", "I", "INSTAGRAM", "namith_rn", PINK, "painting"),
]

BW, BH = 240, 96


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

    # accent glow + pulsing outline on load
    p.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{accent}" '
          'fill-opacity="0.05">'
          '<animate attributeName="fill-opacity" values="0.05;0.12;0.05" dur="3.2s" '
          'repeatCount="indefinite"/></rect>')
    p.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{accent}">'
          '<animate attributeName="stroke-opacity" values="0.75;0.2;0.75" dur="3.2s" '
          'repeatCount="indefinite"/></rect>')

    # key cap (MC inventory-style square key)
    kx, ky, ks = x + 12, y + 12, 34
    p.add(f'<rect x="{kx}" y="{ky}" width="{ks}" height="{ks}" fill="#0A1012" '
          f'stroke="{accent}" stroke-opacity="0.55"/>')
    p.add(f'<rect x="{kx+1}" y="{ky+1}" width="{ks-2}" height="2" fill="{accent}" '
          'fill-opacity="0.35"/>')
    glyph, gw = text5x7(key, kx + (ks - 5 * 3) / 2, ky + 8, px=3,
                        fill=accent, shadow="#0A1A16")
    p.add(glyph)
    p.add(f'<rect x="{kx}" y="{ky+ks-4}" width="{ks}" height="4" fill="{accent}" '
          'fill-opacity="0.28"/>')

    # label (pixel, y = glyph top) + handle beneath
    p.add(p.anim_in(px_text(label, x + 58, y + 12, 2, fill=WHITE),
                    0.18, 0.4, "fade_up", 5))
    p.add(p.anim_in(p.mono(x + 58, y + 42, handle, MUTED, 9.5, 1.0),
                    0.28, 0.4))

    # open affordance, bottom-right
    p.add(p.anim_in(p.mono(x + w - 12, y + h - 12, "OPEN →", accent, 9, 0.95,
                           anchor="end", extra=' letter-spacing="1.4"'),
                    0.34, 0.35))
    p.add(f'<rect x="{x + 12}" y="{y + h - 16}" width="22" height="3" fill="{accent}" '
          'fill-opacity="0.3"/>')

    p.scanlines(0.03)
    p.save(os.path.join(ASSETS, fn))


def px_text(text, x, y, px, fill=WHITE):
    return text5x7(text, x, y, px=px, fill=fill, shadow=SHADOW)[0]


# ------------------------------------------------------------------ footer
def build_footer():
    H = 136
    p = Panel(H, "footer", "Sign-off: always learning, always creating.")
    p.bg_layer("stone")

    # top hairline + centre ornament
    p.add(f'<line x1="0" y1="0" x2="{960}" y2="0" stroke="#16211F"/>')
    p.add(sprite("diamond", 472, 14, 16))

    cx = 480
    p.add(p.anim_in(
        p.mono(cx, 54, "namith@dev ~ $ echo $PHILOSOPHY", MINT, 12, 0.85,
               anchor="middle"), 0.15, 0.4))
    # two pixel lines, centred
    l1, w1 = text5x7("ALWAYS LEARNING.", 0, 0, px=2, fill=WHITE, shadow=SHADOW)
    l2, w2 = text5x7("ALWAYS CREATING.", 0, 0, px=2, fill=GREEN, shadow="#0C3B2C")
    p.add(p.anim_in(_shift(l1, (960 - w1) / 2, 72), 0.5, 0.45, "fade_up", 6))
    p.add(p.anim_in(_shift(l2, (960 - w2) / 2, 92), 0.62, 0.45, "fade_up", 6))

    # exit pill
    pw = 116
    px_ = 960 - 30 - pw
    p.add(f'<rect x="{px_}" y="58" width="{pw}" height="22" rx="11" fill="{GREEN}" '
          'fill-opacity="0.07" stroke="{GREEN}" stroke-opacity="0.35"/>')
    p.add(f'<circle cx="{px_+14}" cy="69" r="3" fill="{GREEN}">'
          '<animate attributeName="opacity" values="1;0.25;1" dur="2.2s" '
          'repeatCount="indefinite"/></circle>')
    p.add(p.mono(px_ + 24, 73, "exit code 0", GREEN, 10, 1.0,
                 extra=' letter-spacing="1"'))

    # left: session line
    p.add(p.mono(30, 68, "PID 1337", GRAY, 10, 0.9, extra=' letter-spacing="1.4"'))
    p.add(p.mono(30, 84, "SESSION ACTIVE", GREEN_D, 9.5, 1.0,
                 extra=' letter-spacing="1.2"'))

    # base rule
    p.add(f'<line x1="30" y1="118" x2="930" y2="118" stroke="#16211F" '
          'stroke-dasharray="1 5"/>')
    p.add(p.mono(30, 130, "made in kerala, india", MUTED, 9.5, 1.0,
                 extra=' letter-spacing="1.6"'))
    p.add(p.mono(930, 130, "2026 · always shipping", MUTED, 9.5, 1.0, anchor="end",
                 extra=' letter-spacing="1.6"'))

    p.scanlines(0.035)
    p.save(os.path.join(ASSETS, "footer.svg"))


def _shift(svg, dx, dy):
    return (f'<g transform="translate({dx:.1f} {dy:.1f})">' + svg + "</g>")


if __name__ == "__main__":
    for args in CHANNELS:
        build_button(*args)
    build_footer()
