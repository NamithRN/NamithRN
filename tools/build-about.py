#!/usr/bin/env python3
"""tools/build-about.py — assets/about.svg

Minecraft "advancements" screen: four achievement cards on a branching line,
plus a terminal block stating current quests. Everything fades up in sequence.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from mcui import (Panel, W, STATIC, GREEN, GREEN_D, MINT, GRAY, MUTED, DIM,
                  CYAN, GOLD, AMBER, PINK, WHITE, SHADOW)          # noqa: E402
from pixel import sprite, text5x7                                  # noqa: E402
from motion import CURVE                                            # noqa: E402

ASSETS = os.path.join(os.path.dirname(HERE), "assets")

ADVANCEMENTS = [
    ("pickaxe", "TAKING INVENTORY", "Started with Python, then TypeScript, Java, "
     "Kotlin, C++ and Flutter. Ships web apps, mobile apps, and the occasional "
     "thing that blinks.", "first craft", GREEN),
    ("noteblock", "SINGER OF RAGAS", "Trained in Carnatic music, plays keyboards, "
     "produces. Built a raga detector so the machine can listen too.",
     "music + code", PINK),
    ("redstone", "REDSTONE ENGINEER", "Arduino, sensors and robotics in the same "
     "week as React hooks. Hardware taught me that bugs are physical.",
     "hardware", AMBER),
    ("diamond", "OPEN SOURCE", "Every project here is free to read, fork and "
     "argue with. Build in public, learn in public, keep the diffs small.",
     "shipped", CYAN),
]

TERMINAL = [
    ("$ whoami", GREEN, 1.0),
    ("namith rn · developer / singer / instrumentalist", MINT, 0.85),
    ("", None, 0),
    ("$ ./now --list", GREEN, 1.0),
    ("├─ building  paperflow, nexa, raga detector", MINT, 0.75),
    ("├─ learning  audio dsp, embedded c", MINT, 0.75),
    ("└─ open to   collaborations & internships", GOLD, 0.95),
]


def build():
    H = 496
    p = Panel(H, "about", "Advancements: taking inventory, singer of ragas, "
              "redstone engineer, open source. Current quests listed in a terminal.")
    p.bg_layer("stone")
    p.add(p.badge("05", "Advancements", 34))

    # ---- header line
    p.add(p.anim_in(
        p.mono(30, 66, "ADVANCEMENTS", MINT, 12, 0.9, extra=' letter-spacing="3"') +
        p.mono(158, 66, "4 / 24 UNLOCKED", GRAY, 10.5, 0.9,
               extra=' letter-spacing="1.4"'), 0.15, 0.4))
    p.add(p.anim_in(
        p.mono(W - 30, 66, "survival mode", GOLD, 10.5, 0.9, anchor="end",
               extra=' letter-spacing="1.8"'), 0.2, 0.4))

    # ---- advancement cards: 2 x 2 with a connecting rule
    cw, ch = 444, 118
    positions = [(30, 82), (486, 82), (30, 216), (486, 216)]

    # connector spine
    p.add(p.draw("M252 82 V200 H672 V216", 0.45, 1.5, GREEN_D, 1,
                 330, dash=4))

    for i, (item, title, body, kicker, col) in enumerate(ADVANCEMENTS):
        x, y = positions[i]
        card = []
        card.append(f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="3" '
                    'fill="#0B1214" fill-opacity="0.9" stroke="#2A3835"/>')
        card.append(f'<rect x="{x+1}" y="{y+1}" width="{cw-2}" height="2" fill="#4C5E5A" '
                    'fill-opacity="0.45"/>')
        # icon frame
        card.append(f'<rect x="{x+14}" y="{y+16}" width="48" height="48" fill="#070C0E" '
                    f'stroke="{col}" stroke-opacity="0.45"/>')
        card.append(sprite(item, x + 20, y + 22, 36))
        # check mark
        card.append(f'<rect x="{x+cw-30}" y="{y+14}" width="16" height="16" rx="8" '
                    f'fill="{col}" fill-opacity="0.14" stroke="{col}" stroke-opacity="0.6"/>')
        card.append(f'<path d="M{x+cw-26} {y+22} l3 3 l6 -7" fill="none" stroke="{col}" '
                    'stroke-width="1.8"/>')
        # text
        card.append('<text x="%.0f" y="%.0f">' % (x + 78, y + 0) if False else "")
        card.append(p.mono(x + 78, y + 30, title, WHITE, 12.5, 1.0, weight="700",
                           extra=' letter-spacing="1.4"'))
        card.append(p.mono(x + 78, y + 46, kicker.upper(), col, 9.5, 0.85,
                           extra=' letter-spacing="2"'))
        # body, 3 short lines
        words = body.split()
        lines, cur = [], ""
        for w in words:
            if len(cur) + len(w) + 1 > 50:
                lines.append(cur)
                cur = w
            else:
                cur = (cur + " " + w).strip()
        if cur:
            lines.append(cur)
        for j, ln in enumerate(lines[:3]):
            card.append(p.mono(x + 78, y + 66 + j * 17, ln, MINT, 11.5, 0.66))
        p.add(p.rise("".join(card), 0.30 + i * 0.16, 1.0, 20, ))
        # accent corner ticks draw themselves on
        tx0, ty0 = x, y
        p.add(p.draw(f"M{tx0} {ty0+14} V{ty0} H{tx0+14}", 0.55 + i * 0.16, 0.7,
                     col, 1.2, 20))
        p.add(p.draw(f"M{tx0+cw-14} {ty0+cw*0+ty0*0+ty0} H{tx0+cw} V{ty0+14}",
                     0.62 + i * 0.16, 0.7, col, 1.2, 20))

    # ---- terminal block
    ty = 352
    tw, th = 560, 124
    p.add(p.mc_panel(30, ty, tw, th, fill="#060A0B", border="#243230",
                     lt="#3C5250", dk="#040708"))
    x0 = 46
    yy = ty + 24
    for idx, (txt, col, op) in enumerate(TERMINAL):
        if not txt:
            yy += 8
            continue
        p.add(p.anim_in(p.mono(x0, yy, txt, col, 11.5, op), 1.15 + idx * 0.06, 0.3))
        yy += 16
    # blinking prompt on the last line
    p.add(p.caret(x0, yy - 8, 7, 11, 2.4, 1.15))

    # ---- right: "sign in" style card with the essentials
    rx = 606
    rw = W - rx - 30
    p.add(p.anim_in(
        f'<rect x="{rx}" y="{ty}" width="{rw}" height="{th}" rx="3" fill="#0B1214" '
        'fill-opacity="0.9" stroke="#2A3835"/>'
        + p.mono(rx + 16, ty + 22, "PLAYER", GRAY, 9.5, 0.9,
                 extra=' letter-spacing="2.2"')
        + p.mono(rx + 16, ty + 40, "Namith RN", WHITE, 13, 1.0, weight="600")
        + p.mono(rx + rw - 16, ty + 22, "KERALA · IN", GRAY, 9.5, 0.9,
                 anchor="end", extra=' letter-spacing="1.6"')
        + p.mono(rx + rw - 16, ty + 40, "10.85°N 76.27°E", MUTED, 10.5, 1.0,
                 anchor="end"), 1.0, 0.5))

    # ---- player card, lower half: currently-on-repeat + player stats
    # keeps the right column from going dead below the header row
    sy = ty + 52
    p.add(p.draw(f"M{rx + 16} {sy} H{rx + rw - 16}", 1.15, 0.9,
                 stroke="#22302D", width=1, length=rw - 32))
    p.add(p.rise(p.mono(rx + 16, sy + 18, "ON REPEAT", GRAY, 9, 0.9,
                        extra=' letter-spacing="2"'), 1.25, 0.6, 6))
    p.add(p.rise(p.mono(rx + 16, sy + 32, "Carnatic ragas · lo-fi edits", MINT,
                        10.5, 0.9), 1.32, 0.6, 6))
    # three eased EQ bars — the panel's only continuous motion down here
    for i in range(3):
        bh = [10, 16, 7][i]
        bx = rx + rw - 58 + i * 14
        base = sy + 32
        bar = (f'<rect x="0" y="{-bh}" width="5" height="{bh}" fill="{GREEN}" '
               f'fill-opacity="0.85"/>')
        if not STATIC:
            bar = (f'<rect x="0" y="{-bh}" width="5" height="{bh}" fill="{GREEN}" '
                   f'fill-opacity="0.85"><animateTransform attributeName="transform" '
                   f'type="scale" values="1 0.35;1 1;1 0.55;1 0.9;1 0.35" '
                   f'keyTimes="0;0.22;0.46;0.7;1" calcMode="spline" '
                   f'keySplines="{CURVE["soft"]};{CURVE["soft"]};{CURVE["soft"]};{CURVE["soft"]}" '
                   f'dur="{2.4 + i * 0.27:.2f}s" begin="{1.4 + i * 0.15:.2f}s" '
                   'repeatCount="indefinite"/></rect>')
        p.add(f'<g transform="translate({bx} {base})">{bar}</g>')

    stats = [("REPOS", "12"), ("STARS", "9"), ("YEARS", "4")]
    for i, (k, v) in enumerate(stats):
        cw = (rw - 32) / 3
        cx = rx + 16 + i * cw
        # single compact row: label left, value right, inside the card edge
        p.add(p.rise(p.mono(cx, sy + 62, k, MUTED, 8.5, 0.85,
                            extra=' letter-spacing="1.4"'), 1.45 + i * 0.07, 0.6, 5))
        p.add(p.rise(p.mono(cx + cw - 22, sy + 62, v, GREEN, 13, 1.0,
                            weight="700"), 1.5 + i * 0.07, 0.65, 5))

    p.add(f'<line x1="0" y1="{H-1}" x2="{W}" y2="{H-1}" stroke="#16211F"/>')
    p.add(p.sweep(0, 0, W, H, begin=2.8, dur=2.6, every=13.0, angle=-12,
                  opacity=0.06))
    p.scanlines(0.04)
    p.save(os.path.join(ASSETS, "about.svg"))


if __name__ == "__main__":
    build()
