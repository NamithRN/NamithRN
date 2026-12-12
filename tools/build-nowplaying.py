#!/usr/bin/env python3
"""tools/build-nowplaying.py — assets/nowplaying.svg

A Minecraft jukebox panel for the favourite track. Real metadata, pulled from
the Spotify page: "Oru Kaathilola" — Berny-Ignatius, M. G. Sreekumar & Sujatha,
from Vettom (2004), 41.9M plays, 5:49.

The disc spins, the equaliser moves, and the progress bar creeps — three loops
at deliberately different periods so the panel never looks synchronised.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from mcui import (Panel, W, STATIC, GREEN, GREEN_D, MINT, GRAY, MUTED, DIM,
                  CYAN, GOLD, AMBER, PINK, WHITE, SHADOW)      # noqa: E402
from pixel import sprite, text5x7                              # noqa: E402
from motion import CURVE                                       # noqa: E402
from logos import LOGOS                                        # noqa: E402

ASSETS = os.path.join(os.path.dirname(HERE), "assets")
H = 168

TRACK = {
    "title": "Oru Kaathilola",
    "artist": "Berny-Ignatius · M. G. Sreekumar · Sujatha",
    "album": "Vettom (Original Motion Picture Soundtrack)",
    "year": "2004",
    "length": "5:49",
    "plays": "41.9M",
    "url": "https://open.spotify.com/track/46oB8t0ada0W87YyWfbSud",
}


def logo(key, x, y, size, fill="#FFFFFF", opacity=1.0):
    m = LOGOS[key]
    sc = size / 24.0
    op = f' fill-opacity="{opacity}"' if opacity != 1.0 else ""
    return (f'<g transform="translate({x:.1f} {y:.1f}) scale({sc:.4f})">'
            f'<path d="{m["path"]}" fill="{fill}"{op}/></g>')


def build():
    p = Panel(H, "nowplaying", "Now playing: Oru Kaathilola by Berny-Ignatius, "
              "M. G. Sreekumar and Sujatha, from Vettom (2004).")
    p.bg_layer("stone")

    p.add(p.badge("07", "Now playing", 34))

    # ---------------------------------------------------------------- record
    # A grooves-only vinyl: concentric rings, brighter towards the rim.
    cx, cy, R = 96, 96, 52
    disc = [f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="#0C1214" '
            f'stroke="#2E3B39"/>']
    for i in range(7):
        rr = R - 6 - i * 6
        if rr < 14:
            break
        disc.append(f'<circle cx="{cx}" cy="{cy}" r="{rr}" fill="none" '
                    f'stroke="#22302E" stroke-width="1" stroke-opacity="0.8"/>')
    disc.append(f'<circle cx="{cx}" cy="{cy}" r="16" fill="{GREEN}" '
                f'fill-opacity="0.16" stroke="{GREEN}" stroke-opacity="0.5"/>')
    disc.append(f'<circle cx="{cx}" cy="{cy}" r="3.5" fill="#0A1012"/>')
    # one bright arc so the rotation is actually legible
    disc.append(f'<path d="M{cx + 20} {cy} A20 20 0 0 1 {cx} {cy + 20}" '
                f'fill="none" stroke="{GREEN}" stroke-width="2" '
                f'stroke-opacity="0.65"/>')
    body = "".join(disc)
    if not STATIC:
        body = (f'<g>{body}<animateTransform attributeName="transform" '
                f'type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" '
                f'dur="9s" begin="0.6s" repeatCount="indefinite"/></g>')
    p.add(p.rise(body, 0.4, 0.9, 10))

    # ---------------------------------------------------------------- meta
    tx = 172
    p.add(p.rise(p.mono(tx, 76, "NOW PLAYING", MUTED, 8.5, 1.0,
                        extra=' letter-spacing="2.4"'), 0.5, 0.6, 6))
    p.add(p.rise(p.mono(tx, 100, TRACK["title"], WHITE, 20, 1.0, weight="600"),
                 0.58, 0.7, 8))
    p.add(p.rise(p.mono(tx, 120, TRACK["artist"], MINT, 10.5, 0.85),
                 0.66, 0.7, 7))
    p.add(p.rise(p.mono(tx, 136, f"{TRACK['album']} · {TRACK['year']}",
                        GRAY, 9.5, 0.9), 0.74, 0.7, 7))

    # ---------------------------------------------------------------- equaliser
    eq_l = 620
    for i in range(9):
        bh = [8, 15, 22, 12, 26, 17, 23, 10, 19][i]
        bx = eq_l + i * 11
        base = 132
        col = [GREEN, MINT, CYAN, GREEN, GOLD, CYAN, GREEN, MINT, CYAN][i]
        bar = (f'<rect x="0" y="{-bh}" width="4" height="{bh}" fill="{col}" '
               f'fill-opacity="0.85"/>')
        if not STATIC:
            bar = (f'<rect x="0" y="{-bh}" width="4" height="{bh}" fill="{col}" '
                   f'fill-opacity="0.85"><animateTransform attributeName="transform" '
                   f'type="scale" values="1 0.3;1 1;1 0.55;1 0.86;1 0.3" '
                   f'keyTimes="0;0.2;0.44;0.72;1" calcMode="spline" '
                   f'keySplines="{CURVE["soft"]};{CURVE["soft"]};'
                   f'{CURVE["soft"]};{CURVE["soft"]}" '
                   f'dur="{2.0 + (i % 5) * 0.23:.2f}s" '
                   f'begin="{1.0 + i * 0.11:.2f}s" repeatCount="indefinite"/></rect>')
        p.add(f'<g transform="translate({bx} {base})">{bar}</g>')

    # ---------------------------------------------------------------- progress
    bar_x, bar_y, bar_w = tx, 146, 430
    p.add(f'<rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="4" rx="2" '
          f'fill="#1B2528"/>')
    if STATIC:
        p.add(f'<rect x="{bar_x}" y="{bar_y}" width="{bar_w * 0.34:.0f}" '
              f'height="4" rx="2" fill="{GREEN}"/>')
    else:
        # slow creep, then a silent reset — mimics a loop, not a real timer
        p.add(f'<rect x="{bar_x}" y="{bar_y}" width="{bar_w * 0.34:.0f}" '
              f'height="4" rx="2" fill="{GREEN}" fill-opacity="0.9">'
              f'<animate attributeName="width" '
              f'values="{bar_w * 0.06:.0f};{bar_w * 0.95:.0f};{bar_w * 0.95:.0f}" '
              f'keyTimes="0;0.86;1" calcMode="spline" '
              f'keySplines="{CURVE["lin"]};{CURVE["lin"]}" '
              f'dur="29s" begin="0s" repeatCount="indefinite"/></rect>')
    p.add(p.mono(bar_x, bar_y + 18, "1:58", MUTED, 8.5, 0.9))
    p.add(p.mono(bar_x + bar_w, bar_y + 18, TRACK["length"], MUTED, 8.5, 0.9,
                 anchor="end"))

    # ---------------------------------------------------------------- actions
    ax = 762
    # open-in-spotify button
    act = [f'<rect x="{ax}" y="120" width="132" height="28" rx="2" '
           f'fill="{GREEN}" fill-opacity="0.08" stroke="{GREEN}" '
           f'stroke-opacity="0.45"/>',
           logo("spotify", ax + 10, 127, 14, fill=GREEN, opacity=0.95),
           p.mono(ax + 32, 139, "OPEN", GREEN, 9.5, 0.95,
                  extra=' letter-spacing="1.6"')]
    p.add(p.pop("".join(act), 0.9, 0.6, origin=(ax + 66, 134), overshoot=1.06))

    # plays counter, stated as a fact from the source page
    p.add(p.rise(p.mono(ax, 96, TRACK["plays"], GOLD, 15, 1.0, weight="700"),
                 1.05, 0.65, 6))
    p.add(p.rise(p.mono(ax, 108, "SPOTIFY PLAYS", MUTED, 8, 0.9,
                        extra=' letter-spacing="1.4"'), 1.1, 0.6, 5))

    p.add(p.draw(f"M0 {H-1} H{W}", 0.1, 1.0, stroke="#16211F", width=1, length=W))
    p.add(p.sweep(0, 0, W, H, begin=2.2, dur=2.2, every=11.0, angle=-10,
                  opacity=0.08))
    p.scanlines(0.04)
    p.save(os.path.join(ASSETS, "nowplaying.svg"))


if __name__ == "__main__":
    build()
