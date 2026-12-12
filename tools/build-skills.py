#!/usr/bin/env python3
"""tools/build-skills.py — assets/skills.svg

A 27-slot chest grid where every slot holds a real brand mark (simple-icons
vector outlines, not approximations), framed like an MC inventory screen but
sitting inside a hacked-terminal header. Skill level drives the slot fill and
the star pips, so the grid is a genuine read of proficiency rather than
decoration.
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

H = 428
SLOT, GAP, COLS = 44, 5, 9

# (logo key, label, level 0..1, accent) — level drives glow + pips
SKILLS = [
    ("typescript", "TS",      0.92, CYAN),
    ("python",     "PY",      0.94, GOLD),
    ("javascript", "JS",      0.90, GOLD),
    ("react",      "REACT",   0.92, CYAN),
    ("node",       "NODE",    0.84, GREEN),
    ("cpp",        "C++",     0.80, PINK),
    ("git",        "GIT",     0.86, AMBER),
    ("vite",       "VITE",    0.78, PINK),
    ("html5",      "HTML",    0.88, AMBER),
    ("tailwind",   "TW",      0.82, CYAN),
    ("nextjs",     "NEXT",    0.74, MINT),
    ("fastapi",    "API",     0.72, GREEN),
    ("opencv",     "CV",      0.70, CYAN),
    ("flutter",    "FLUT",    0.66, CYAN),
    ("kotlin",     "KT",      0.62, PINK),
    ("java",       "JAVA",    0.60, AMBER),
    ("arduino",    "HW",      0.64, GREEN),
    ("docker",     "DOCKER",  0.58, CYAN),
    ("postgres",   "PG",      0.66, CYAN),
    ("mysql",      "SQL",     0.62, AMBER),
    ("linux",      "LINUX",   0.74, GOLD),
    ("neovim",     "NVIM",    0.68, GREEN),
    ("figma",      "FIGMA",   0.76, PINK),
    ("blender",    "BLEND",   0.47, AMBER),
    ("spotify",    "AUDIO",   0.80, GREEN),
    ("github",     "GIT",     0.90, MINT),
]



def logo(key, x, y, size, fill="#FFFFFF", opacity=1.0):
    """An authentic brand glyph, scaled from its 24x24 viewBox."""
    m = LOGOS[key]
    sc = size / 24.0
    op = f' fill-opacity="{opacity}"' if opacity != 1.0 else ""
    return (f'<g transform="translate({x:.1f} {y:.1f}) scale({sc:.4f})">'
            f'<path d="{m["path"]}" fill="{fill}"{op}/></g>')


def build():
    p = Panel(H, "skills", "Skills: TypeScript, Python, JavaScript, React, "
              "Node, C++, Git and more, shown as an inventory grid of brand logos.")
    p.bg_layer("stone")

    p.add(p.badge("02", "Skills", 34))
    # renumber later panels' badges are independent; here keep the count
    p.add(p.mono(W - 34, 51, "26 / 27 SLOTS", MUTED, 9.5, 1.0, anchor="end",
                 extra=' letter-spacing="1.6"'))

    # ---------------------------------------------------------------- grid
    gx0, gy0 = 30, 72
    grid_w = COLS * SLOT + (COLS - 1) * GAP
    grid_h = 3 * SLOT + 2 * GAP
    p.add(f'<rect x="{gx0-4}" y="{gy0-4}" width="{grid_w+8}" height="{grid_h+8}" '
          f'rx="2" fill="#111719" fill-opacity="0.92" stroke="#3A4644"/>')
    p.add(f'<rect x="{gx0-3}" y="{gy0-3}" width="{grid_w+6}" height="{grid_h+6}" '
          f'rx="2" fill="none" stroke="#080C0E" stroke-opacity="0.9"/>')

    for i, (key, label, lvl, accent) in enumerate(SKILLS[:27]):
        col, row = i % COLS, i // COLS
        x = gx0 + col * (SLOT + GAP)
        y = gy0 + row * (SLOT + GAP)

        # slot body: beveled MC slot
        cell = (f'<rect x="{x}" y="{y}" width="{SLOT}" height="{SLOT}" fill="#2B2B2B"/>'
                f'<rect x="{x+1}" y="{y+1}" width="{SLOT-2}" height="{SLOT-2}" '
                f'fill="#1B2123"/>'
                f'<rect x="{x+1}" y="{y+1}" width="{SLOT-2}" height="1" '
                f'fill="#3C4A48" fill-opacity="0.55"/>')
        # proficiency as a faint accent wash + a level pip row
        cell += (f'<rect x="{x+2}" y="{y+SLOT-6}" width="{(SLOT-4) * lvl:.1f}" '
                 f'height="2" fill="{accent}" fill-opacity="0.55"/>')
        # the glyph itself
        sz = 26
        cell += logo(key, x + (SLOT - sz) / 2, y + 7, sz, fill=WHITE, opacity=0.95)
        p.add(p.pop(cell, 0.30 + i * 0.028, 0.55,
                    origin=(x + SLOT / 2, y + SLOT / 2), overshoot=1.10))

        # label under the slot
        p.add(p.rise(p.mono(x + SLOT / 2, y + SLOT + 12, label, accent, 8, 0.8,
                            anchor="middle", extra=' letter-spacing="0.8"'),
                     0.42 + i * 0.028, 0.5, 4))

    # ---------------------------------------------------------------- right rail
    rx = gx0 + grid_w + 26
    rw = W - rx - 30

    # core stack, as a hacker would print it
    core = [("LANGUAGES", "TypeScript · Python · JavaScript · C++", CYAN),
            ("FRONTEND", "React · Next.js · Tailwind · Vite", MINT),
            ("BACKEND", "Node · FastAPI · SQL", GREEN),
            ("TOOLING", "Git · Docker · Linux · Neovim", AMBER),
            ("CREATIVE", "Figma · Blender · Web Audio", PINK)]
    p.add(p.draw(f"M{rx} 74 V{74 + len(core) * 38}", 0.5, 1.2, stroke="#22302D",
                 width=1, length=len(core) * 38))
    for i, (head, body, col) in enumerate(core):
        yy = 86 + i * 38
        p.add(p.rise(f'<circle cx="{rx - 6}" cy="{yy - 4}" r="3" fill="{col}"/>',
                     0.7 + i * 0.1, 0.5, 4))
        p.add(p.rise(p.mono(rx + 8, yy, head, GRAY, 8.5, 0.95,
                            extra=' letter-spacing="1.8"'), 0.72 + i * 0.1, 0.6, 6))
        p.add(p.rise(p.mono(rx + 8, yy + 14, body, MINT, 10.5, 0.9),
                     0.78 + i * 0.1, 0.6, 6))

    # proficiency readout, numbers not adjectives
    by = 74 + len(core) * 38 + 14
    p.add(p.draw(f"M{rx} {by} H{rx + rw}", 1.3, 0.9, stroke="#22302D", width=1,
                 length=rw))
    bars = [("SHIP IT", 0.88, GREEN), ("DEPTH", 0.86, CYAN),
            ("BREADTH", 0.79, AMBER)]
    for i, (name, val, col) in enumerate(bars):
        yy = by + 20 + i * 24
        p.add(p.rise(p.mono(rx, yy, name, GRAY, 8.5, 0.9,
                            extra=' letter-spacing="1.6"'), 1.4 + i * 0.08, 0.6, 5))
        p.add(p.rise(p.mono(rx + rw, yy, f"{int(val * 100)}", col, 8.5, 1.0,
                            anchor="end"), 1.4 + i * 0.08, 0.6, 5))
        p.add(p.bar_fill(rx, yy + 6, rw, 6, val, 1.5 + i * 0.1, 0.9, fill=col))

    # ---- equipped hotbar under the grid: the daily drivers
    hy = gy0 + grid_h + 44
    p.add(p.rise(p.mono(gx0, hy - 10, "EQUIPPED", GRAY, 8.5, 0.95,
                        extra=' letter-spacing="2"'), 1.05, 0.6, 6))
    hbar = [("typescript", GREEN), ("python", GOLD), ("react", CYAN),
            ("node", GREEN), ("git", AMBER), ("neovim", GREEN),
            ("figma", PINK), ("spotify", GREEN)]
    for i, (key, col) in enumerate(hbar):
        x = gx0 + i * (SLOT + GAP)
        y = hy
        cell = (f'<rect x="{x}" y="{y}" width="{SLOT}" height="{SLOT}" '
                f'fill="#2B2B2B"/>'
                f'<rect x="{x+1}" y="{y+1}" width="{SLOT-2}" height="{SLOT-2}" '
                f'fill="#161C1E"/>'
                f'<rect x="{x}" y="{y+SLOT-2}" width="{SLOT}" height="2" '
                f'fill="{col}" fill-opacity="0.6"/>'
                + logo(key, x + 9, y + 7, 26))
        p.add(p.pop(cell, 1.1 + i * 0.07, 0.55,
                    origin=(x + SLOT / 2, y + SLOT / 2), overshoot=1.12))

    # hacker stamp
    sy = by + 96
    p.add(p.rise(p.mono(rx, sy, "// no framework cargo cult", GREEN_D, 10, 0.9),
                 1.9, 0.6, 6))
    p.add(p.rise(p.mono(rx, sy + 16, "// ship, then refactor", GREEN_D, 10, 0.9),
                 1.98, 0.6, 6))
    p.add(p.caret(rx + 168, sy + 8, 6, 10, 2.3, 1.15))


    p.add(p.draw(f"M0 {H-1} H{W}", 0.1, 1.0, stroke="#16211F", width=1, length=W))
    p.add(p.sweep(0, 0, W, H, begin=2.4, dur=2.4, every=12.0, angle=-12,
                  opacity=0.07))
    p.scanlines(0.04)
    p.save(os.path.join(ASSETS, "skills.svg"))


if __name__ == "__main__":
    build()
