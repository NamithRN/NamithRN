#!/usr/bin/env python3
"""tools/build-quests.py — assets/quest-1..8.svg

Eight quest cards (2-up in the README) in Minecraft advancement language:
icon frame, quest name in pixel type, one-line brief, tags, stars, progress
bar that fills on load, and a hover-mimicking button.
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

PROJECTS = [
    dict(n="PaperFlow", host="VERCEL", item="book", cat="PDF STUDIO", prog=0.86, stars=1,
         desc="55+ PDF templates for resumes, invoices and posters — all in "
               "the browser. No uploads, no watermarks.",
         tags=["React", "TypeScript", "Vercel"], accent=GOLD),
    dict(n="RagaDetector", host="NETLIFY", item="noteblock", cat="MUSIC AI", prog=0.74, stars=2,
         desc="Names the Carnatic raga from a live microphone. The build that "
               "made code and music the same thing.",
         tags=["Python", "DSP", "Web Audio"], accent=PINK),
    dict(n="NEXA", host="GITHUB", item="command", cat="AI ASSISTANT", prog=0.92, stars=2,
         desc="A chat UI on NVIDIA NIM that gets things done, not just talks.",
         tags=["Python", "LLM", "NIM"], accent=GREEN),
    dict(n="OpenVyapari", host="VERCEL", item="emerald", cat="BUSINESS", prog=0.68, stars=2,
         desc="A free business suite for anyone who sells anything. Inventory, "
               "invoices, and the boring parts handled.",
         tags=["React", "Node", "Vercel"], accent=GREEN),
    dict(n="Folio", host="VERCEL", item="painting", cat="PORTCRAFT", prog=0.81, stars=1,
         desc="A portfolio generator with a live visual editor and one-click "
               "export. Your identity, beautifully built.",
         tags=["React", "TypeScript"], accent=CYAN),
    dict(n="AttendX", host="GITHUB", item="eye", cat="COMPUTER VISION", prog=0.77, stars=1,
         desc="Face-recognition attendance that never leaves your machine. "
               "Privacy first, always.",
         tags=["FastAPI", "OpenCV", "React"], accent=CYAN),
    dict(n="StackSpace", host="VERCEL", item="chest", cat="TOOLING", prog=0.55, stars=1,
         desc="Every build in one chest, finally sorted. Built for people who "
               "start more things than they finish.",
         tags=["React", "Vercel"], accent=AMBER),
    dict(n="KeyStudio", host="VERCEL", item="quill", cat="MUSIC TOOLS", prog=0.63, stars=1,
         desc="MIDI recorder for catching a melody before it leaves. Open the "
               "tab, hit record, keep it.",
         tags=["Web MIDI", "React"], accent=PINK),
]

CW, CH = 480, 262


def build_one(i, pr):
    p = Panel(CH, f"quest-{i+1}",
              f"Quest {i+1:02d}: {pr['n']} — {pr['cat']}. {pr['desc']}",
              width=CW)
    # cards sit side by side, so only the outer edges get the page gutter
    p.bg_layer("stone", vignette=False)

    x0, y0 = 10, 10
    w, h = CW - 20, CH - 20
    p.add(f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="3" fill="#0B1214" '
          'fill-opacity="0.92" stroke="#2A3835"/>')
    p.add(f'<rect x="{x0+1}" y="{y0+1}" width="{w-2}" height="2" fill="#4C5E5A" '
          'fill-opacity="0.4"/>')
    # corner ticks in the accent colour
    for cx, cy, sx, sy in ((x0, y0, 1, 1), (x0 + w, y0, -1, 1),
                           (x0, y0 + h, 1, -1), (x0 + w, y0 + h, -1, -1)):
        p.add(f'<path d="M{cx} {cy + 12*sy} V{cy} H{cx + 12*sx}" fill="none" '
              f'stroke="{pr["accent"]}" stroke-opacity="0.55"/>')

    # ---- quest label + stars
    p.add(p.anim_in(
        p.mono(x0 + 18, y0 + 26, f"QUEST {i+1:02d}", GRAY, 9.5, 0.9,
               extra=' letter-spacing="2.4"') +
        p.mono(x0 + 100, y0 + 26, pr["cat"], pr["accent"], 9.5, 0.9,
               extra=' letter-spacing="2"'), 0.10, 0.35))
    stars = "★" * pr["stars"] + "☆" * (3 - pr["stars"])
    p.add(p.anim_in(p.mono(x0 + w - 18, y0 + 26, stars, GOLD, 11, 0.95, anchor="end"),
                    0.18, 0.35))

    # ---- icon frame
    fx, fy = x0 + 18, y0 + 40
    p.add(f'<rect x="{fx}" y="{fy}" width="52" height="52" fill="#070C0E" '
          f'stroke="{pr["accent"]}" stroke-opacity="0.5"/>')
    p.add(p.pop(sprite(pr["item"], fx + 6, fy + 6, 40), 0.26, 0.66,
                origin=(fx + 26, fy + 26), overshoot=1.14))

    # ---- name (pixel) + brief
    npx = 2 if len(pr["n"]) >= 9 else 3
    name_svg, name_w = text5x7(pr["n"].upper(), fx + 66, fy + 2 + 8 * npx, px=npx,
                               fill=WHITE, shadow=SHADOW)
    p.add(p.rise(name_svg, 0.34, 0.8, 12))

    # ---- description: greedy wrap on real monospace metrics.
    # mono() pins textLength = len * size * 0.6 with lengthAdjust="spacingAndGlyphs",
    # so the advance per glyph — SPACE INCLUDED — is exactly size * 0.6. Wrapping on
    # character count alone silently re-flowed long copy (and dropped a line).
    dsize = 11.5
    adv = dsize * 0.6
    # NOTE: use the card width (CW=480), not the global W=960
    maxw = (CW - 24) - (fx + 66) - 10          # right margin minus the text origin
    maxch = int(maxw // adv)
    lines, cur = [], ""
    for wd in pr["desc"].split():
        cand = (cur + " " + wd).strip()
        if len(cand) * adv > maxw and cur:
            lines.append(cur)
            cur = wd
        else:
            cur = cand
    if cur:
        lines.append(cur)
    assert len(lines) <= 3, f"{pr['n']}: description needs {len(lines)} lines, max 3"
    desc_y = fy + 34 + 8 * npx
    shown = lines
    for j, ln in enumerate(shown):
        p.add(p.rise(p.mono(fx + 66, desc_y + j * 15, ln, MINT, dsize, 0.68),
                     0.46 + j * 0.06, 0.6, 7))

    # ---- tags (placed under the measured description)
    tx = x0 + 18
    ty = desc_y + len(shown) * 15 + 10
    for k, t in enumerate(pr["tags"]):
        tw = 18 + len(t) * 6.6
        p.add(p.anim_in(
            f'<rect x="{tx}" y="{ty}" width="{tw:.0f}" height="20" rx="2" '
            'fill="#0E1A1C" stroke="#2E3E3C"/>'
            + p.mono(tx + tw / 2, ty + 14, t, CYAN, 10, 0.95, anchor="middle"),
            0.60 + k * 0.06, 0.3, "pop", origin=(tx + tw / 2, ty + 10)))
        tx += tw + 7

    # ---- progress ("quest progress")
    py = ty + 34
    p.add(p.mono(x0 + 18, py + 9, "PROGRESS", GRAY, 9.5, 0.85,
                 extra=' letter-spacing="2"'))
    bx = x0 + 92
    bw = w - 92 - 88
    p.add(f'<rect x="{bx}" y="{py}" width="{bw}" height="10" fill="#0A1012" '
          'stroke="#243230"/>')
    p.add(p.bar_fill(bx, py, bw, 10, pr["prog"], begin=0.7, dur=1.35,
                     fill=pr["accent"]))
    p.add(p.mono(x0 + w - 18, py + 9, f"{int(pr['prog']*100)}%", pr["accent"], 10,
                 0.95, anchor="end"))

    # ---- footer: repo line + open button
    fy2 = y0 + h - 34
    p.add(p.mono(x0 + 18, fy2 + 14,
                 f"OPEN SOURCE  ·  ★ {pr['stars']}  ·  {pr['host']}",
                 MUTED, 9.5, 1.0, extra=' letter-spacing="1.4"'))
    bwx, bwy, bww, bwh = x0 + w - 128, fy2 + 1, 110, 26
    p.add(p.anim_in(
        f'<rect x="{bwx}" y="{bwy}" width="{bww}" height="{bwh}" fill="#14452F" '
        'stroke="#0A2418"/>'
        f'<rect x="{bwx+1}" y="{bwy+1}" width="{bww-2}" height="2" fill="#8FF3C6" '
        'fill-opacity="0.4"/>'
        + p.mono(bwx + bww / 2, bwy + 17, "PLAY WORLD", WHITE, 10, 1.0,
                 anchor="middle", extra=' letter-spacing="1.2"'),
        0.85, 0.4, "pop", origin=(bwx + bww / 2, bwy + bwh / 2)))
    p.add(f'<rect x="{bwx}" y="{bwy}" width="{bww}" height="{bwh}" fill="none" '
          f'stroke="{GREEN}">'
          '<animate attributeName="stroke-opacity" values="0.55;0.08;0.55" '
          'keyTimes="0;0.5;1" calcMode="spline" '
          'keySplines="0.37 0 0.63 1;0.37 0 0.63 1" dur="3.2s" begin="1.4s" '
          'repeatCount="indefinite"/></rect>')

    p.add(p.sweep(0, 0, CW, CH, begin=2.0, dur=2.2, every=11.0, angle=-16,
                  opacity=0.07))
    p.scanlines(0.035)
    p.save(os.path.join(ASSETS, f"quest-{i+1}.svg"))


if __name__ == "__main__":
    for i, pr in enumerate(PROJECTS):
        build_one(i, pr)
