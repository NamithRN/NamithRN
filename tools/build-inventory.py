#!/usr/bin/env python3
"""tools/build-inventory.py — assets/inventory.svg

A real Minecraft inventory screen: 27-slot chest grid + 9-slot hotbar, a
player card with stat bars, and a mouse-over detail strip. Items pop in on
load; bars fill; the hovered slot pulses.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from mcui import (Panel, W, STATIC, GREEN, GREEN_D, MINT, GRAY, MUTED, DIM,
                  CYAN, GOLD, AMBER, PINK, WHITE, SHADOW)          # noqa: E402
from pixel import sprite, text5x7                                  # noqa: E402

ASSETS = os.path.join(os.path.dirname(HERE), "assets")

GRID = [
    ("noteblock", "TypeScript", None, CYAN),  ("book", "React", None, CYAN),
    ("quill", "Next.js", None, CYAN),         ("torch", "Python", None, GOLD),
    ("command", "FastAPI", None, GOLD),       ("emerald", "Node.js", None, GREEN),
    ("slime", "Java", None, PINK),            ("amethyst", "Kotlin", None, PINK),
    ("shelf", "C++", None, PINK),

    ("compass", "Flutter", None, CYAN),       ("chest", "Git", None, AMBER),
    ("painting", "Figma", None, AMBER),       ("diamond", "OpenCV", None, GREEN),
    ("eye", "Speech", None, GREEN),           ("bottle", "Audio DSP", None, GREEN),
    ("redstone", "Arduino", "64", AMBER),     ("pickaxe", "Electronics", None, AMBER),
    ("grass", "Robotics", None, GREEN),

    ("grass", "Kerala", None, GREEN),         ("heart", "Carnatic music", None, PINK),
    ("ingot", "Vercel", None, CYAN),          ("book", "Docs", None, GRAY),
    ("diamond", "Open source", None, GREEN),  (None, None, None, None),
    (None, None, None, None),                 (None, None, None, None),
    (None, None, None, None),
]
HOTBAR = ["diamond", "torch", "compass", "bottle", "pickaxe", "noteblock",
          "face", "grass", "chest"]

SLOT, GAP, COLS = 40, 4, 9
TITLE_H = 20
TOP_PAD = 16
PAD = 16


def draw_slot(p, x, y, item, count, accent=None, delay=0.0, selected=False):
    """One beveled inventory slot with optional item."""
    p.add(f'<rect x="{x}" y="{y}" width="{SLOT}" height="{SLOT}" fill="#8B8B8B"/>')
    p.add(f'<rect x="{x+1}" y="{y+1}" width="{SLOT-2}" height="{SLOT-2}" fill="#373737"/>')
    p.add(f'<rect x="{x+2}" y="{y+2}" width="{SLOT-4}" height="{SLOT-4}" fill="#2B2B2B"/>')
    p.add(f'<rect x="{x+2}" y="{y+2}" width="{SLOT-4}" height="2" fill="#232323"/>')
    p.add(f'<rect x="{x+2}" y="{y+2}" width="2" height="{SLOT-4}" fill="#232323"/>')
    p.add(f'<rect x="{x+2}" y="{y+SLOT-4}" width="{SLOT-4}" height="2" fill="#6E6E6E"/>')
    p.add(f'<rect x="{x+SLOT-4}" y="{y+2}" width="2" height="{SLOT-4}" fill="#6E6E6E"/>')
    if item:
        p.add(p.anim_in(sprite(item, x + 6, y + 6, SLOT - 12), delay, 0.32, "pop",
                        origin=(x + SLOT / 2, y + SLOT / 2)))
    if count:
        t, _ = text5x7(count, 0, 0, px=1, fill=WHITE, shadow="#3F3F3F",
                       right=x + SLOT - 4, baseline=y + SLOT - 4)
        p.add(t)
    if selected:
        p.add(f'<rect x="{x-2}" y="{y-2}" width="{SLOT+4}" height="{SLOT+4}" fill="none" '
              'stroke="#FFFFFF" stroke-width="2" stroke-opacity="0.92"/>')
        p.add(f'<rect x="{x-2}" y="{y-2}" width="{SLOT+4}" height="{SLOT+4}" '
              'fill="#FFFFFF" fill-opacity="0.06">'
              '<animate attributeName="fill-opacity" values="0.10;0.01;0.10" dur="2.6s" '
              'repeatCount="indefinite"/></rect>')


def build():
    grid_w = COLS * SLOT + (COLS - 1) * GAP          # 392
    grid_h = 3 * SLOT + 2 * GAP                       # 128
    panel_w = grid_w + PAD * 2
    panel_h = TOP_PAD + TITLE_H + grid_h + 14 + SLOT + 16 + 26 + PAD

    H = 62 + panel_h + 30
    p = Panel(H, "inventory", "Inventory: TypeScript, React, Next.js, Python, "
              "FastAPI, Node.js, Java, Kotlin, C++, Flutter, Git, Figma, OpenCV, "
              "speech, audio DSP, Arduino, electronics, robotics, music.")

    p.bg_layer("stone")
    p.add(p.badge("02", "Inventory", 34))

    # ============================================================ chest GUI
    gx, gy = 30, 62
    p.add(p.mc_panel(gx, gy, panel_w, panel_h, fill="#141414", border="#3A3A3A",
                     lt="#5E5E5E", dk="#080808"))
    p.add(p.mono(gx + PAD, gy + TOP_PAD + 14, "INVENTORY", "#C6C6C6", 11.5, 0.92,
                 extra=' letter-spacing="2"'))
    p.add(p.mono(gx + panel_w - PAD, gy + TOP_PAD + 14, "27 SLOTS + HOTBAR",
                 "#6E6E6E", 10.5, 0.9, anchor="end", extra=' letter-spacing="1.2"'))

    gx0 = gx + PAD
    gy0 = gy + TOP_PAD + TITLE_H
    for i, (item, label, count, accent) in enumerate(GRID):
        col, row = i % COLS, i // COLS
        draw_slot(p, gx0 + col * (SLOT + GAP), gy0 + row * (SLOT + GAP),
                  item, count, accent, 0.45 + i * 0.035)

    # hovered slot: the Python torch (index 3)
    hov = 3
    hx = gx0 + (hov % COLS) * (SLOT + GAP)
    hy = gy0 + (hov // COLS) * (SLOT + GAP)
    p.add(f'<rect x="{hx-2}" y="{hy-2}" width="{SLOT+4}" height="{SLOT+4}" fill="none" '
          'stroke="#FFFFFF" stroke-width="2" stroke-opacity="0.92"/>')
    p.add(f'<rect x="{hx-2}" y="{hy-2}" width="{SLOT+4}" height="{SLOT+4}" '
          'fill="#FFFFFF" fill-opacity="0.07">'
          '<animate attributeName="fill-opacity" values="0.11;0.02;0.11" dur="2.6s" '
          'repeatCount="indefinite"/></rect>')

    # hotbar
    hy0 = gy0 + grid_h + 14
    p.add(f'<rect x="{gx0-3}" y="{hy0-3}" width="{grid_w+6}" height="{SLOT+6}" rx="2" '
          'fill="#0C0C0C" fill-opacity="0.55"/>')
    for i, item in enumerate(HOTBAR):
        draw_slot(p, gx0 + i * (SLOT + GAP), hy0, item, None, None, 1.25 + i * 0.05,
                  selected=(i == 0))

    # mouse-over detail strip (MC tooltip language, no overlap)
    ty = hy0 + SLOT + 14
    label, sub = "Python", "primary language · used daily"
    tw = 34 + len(label) * 7.6 + len(sub) * 6.0
    p.add(f'<rect x="{gx0}" y="{ty}" width="{tw:.0f}" height="28" rx="2" '
          'fill="#100010" fill-opacity="0.96" stroke="#2B0B4A"/>')
    p.add(f'<rect x="{gx0+1}" y="{ty+1}" width="{tw-2:.0f}" height="26" rx="2" fill="none" '
          'stroke="#5B2D8E" stroke-opacity="0.9"/>')
    p.add(p.mono(gx0 + 12, ty + 18, label, "#C9A6FF", 11.5, 1.0, weight="600"))
    p.add(p.mono(gx0 + 24 + len(label) * 7.6, ty + 18, sub, GRAY, 10.5, 1.0))


    # ============================================================ player card
    cx = gx + panel_w + 26
    cw = W - cx - 30
    p.add(p.mc_panel(cx, gy, cw, panel_h, fill="#0D1315", border="#2E3E3C",
                     lt="#4A615D", dk="#070D0E"))

    av = 64
    ax, ay = cx + 20, gy + TOP_PAD + 2
    p.add(f'<rect x="{ax-2}" y="{ay-2}" width="{av+4}" height="{av+4}" fill="#05080A" '
          'stroke="#3E4A47"/>')
    p.add(p.anim_in(sprite("face", ax, ay, av), 0.85, 0.5, "pop",
                    origin=(ax + av / 2, ay + av / 2)))
    p.add(f'<circle cx="{ax+av-1}" cy="{ay+av-1}" r="7" fill="#0D1315"/>')
    p.add(f'<circle cx="{ax+av-1}" cy="{ay+av-1}" r="4" fill="{GREEN}">'
          '<animate attributeName="opacity" values="1;0.3;1" dur="2.2s" '
          'repeatCount="indefinite"/></circle>')

    nx = ax + av + 18
    name, nw = text5x7("NAMITH", nx, ay + 4, px=3, fill=WHITE, shadow=SHADOW)
    p.add(p.anim_in(name, 1.0, 0.4, "fade_up", 8))
    name2, _ = text5x7("RN", nx, ay + 26, px=3, fill=GREEN, shadow="#0C3B2C")
    p.add(p.anim_in(name2, 1.12, 0.4, "fade_up", 8))
    p.add(p.anim_in(
        p.mono(nx + nw + 12, ay + 18, "developer", MINT, 11.5, 0.9) +
        p.mono(nx + nw + 12, ay + 34, "singer", MINT, 11.5, 0.9) +
        p.mono(nx + nw + 12, ay + 50, "instrumentalist", MINT, 11.5, 0.9) +
        p.mono(cx + cw - 20, ay + 18, "lvl 16", GOLD, 10.5, 0.9, anchor="end") +
        p.mono(cx + cw - 20, ay + 34, "kerala, in", GRAY, 10.5, 0.9, anchor="end") +
        p.mono(cx + cw - 20, ay + 50, "utc +5:30", GRAY, 10.5, 0.9, anchor="end"),
        1.2, 0.45))
    p.add(p.mono(nx + nw + 12, ay + 66, "survival mode · open world",
                 MUTED, 10.5, 1.0, extra=' letter-spacing="0.6"'))

    # stat bars
    stats = [("BUILD", 0.86, GREEN), ("MUSIC", 0.78, PINK),
             ("HARDWARE", 0.64, AMBER), ("SHIPPING", 0.81, CYAN)]
    sy = gy + 116
    for i, (label, val, col) in enumerate(stats):
        yy = sy + i * 25
        p.add(p.mono(cx + 20, yy + 9, label, GRAY, 10, 0.95,
                     extra=' letter-spacing="1.6"'))
        bx, bw = cx + 106, cw - 164
        p.add(f'<rect x="{bx}" y="{yy}" width="{bw}" height="9" fill="#0A1012" '
              'stroke="#243230"/>')
        fw = bw * val
        if STATIC:
            p.add(f'<rect x="{bx+1}" y="{yy+1}" width="{fw:.0f}" height="7" fill="{col}" '
                  'fill-opacity="0.85"/>')
            p.add(f'<rect x="{bx+1}" y="{yy+1}" width="{fw:.0f}" height="2" fill="#FFFFFF" '
                  'fill-opacity="0.28"/>')
        else:
            fid = p.uid("bar")
            p.defn(f'<clipPath id="{fid}"><rect x="{bx}" y="{yy}" width="0" height="9">'
                   f'<animate attributeName="width" values="0;{fw:.0f}" dur="0.9s" '
                   f'begin="{1.35 + i * 0.12:.2f}s" fill="freeze"/></rect></clipPath>')
            p.add(f'<g clip-path="url(#{fid})">'
                  f'<rect x="{bx+1}" y="{yy+1}" width="{bw-2}" height="7" fill="{col}" '
                  'fill-opacity="0.85"/>'
                  f'<rect x="{bx+1}" y="{yy+1}" width="{bw-2}" height="2" fill="#FFFFFF" '
                  'fill-opacity="0.28"/></g>')
        p.add(p.mono(cx + cw - 20, yy + 9, str(int(val * 100)), col, 10, 0.9,
                     anchor="end"))

    # equipped row
    ey = sy + 4 * 25 + 14
    p.add(p.mono(cx + 20, ey + 15, "EQUIPPED", GRAY, 10, 0.95,
                 extra=' letter-spacing="1.8"'))
    tipx = cx + 106
    for label, col in [("MOUSE", MINT), ("KEYS", MINT), ("SOLDER", AMBER),
                       ("VOICE", PINK)]:
        tw2 = 18 + len(label) * 6.8
        p.add(f'<rect x="{tipx}" y="{ey}" width="{tw2:.0f}" height="22" rx="2" '
              'fill="#0E1A1C" stroke="#2E3E3C"/>')
        p.add(p.mono(tipx + tw2 / 2, ey + 15, label, col, 9.5, 0.95, anchor="middle"))
        tipx += tw2 + 7

    p.add(f'<line x1="0" y1="{H-1}" x2="{W}" y2="{H-1}" stroke="#16211F"/>')
    p.scanlines(0.04)
    p.save(os.path.join(ASSETS, "inventory.svg"))


if __name__ == "__main__":
    build()
