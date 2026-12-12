#!/usr/bin/env python3
"""tools/build-contrib.py — assets/contrib.svg

Real GitHub contribution history (tools/contributions.json, fetched via the
GraphQL API) rendered as a Minecraft adventure log: grass blocks that grow
taller and greener the more you shipped that day, with a character standing on
the "today" column.

Deliberately honest: this is the actual calendar, not an invented density map.
The account was opened in July 2026, so the panel frames the history as an
adventure that has just begun rather than hiding the quiet stretch.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from mcui import (Panel, W, STATIC, GREEN, GREEN_D, MINT, GRAY, MUTED, DIM,
                  CYAN, GOLD, AMBER, PINK, WHITE, SHADOW)      # noqa: E402
from pixel import sprite, text5x7                              # noqa: E402
from motion import CURVE                                       # noqa: E402

ASSETS = os.path.join(os.path.dirname(HERE), "assets")
H = 276

# block tiers: (min count, earnt colour, top colour, height)
TIERS = [
    (0,  "#171E20", "#1E2628", 7),    # empty: bare stone
    (1,  "#2F6B3A", "#5FB35C", 22),   # grass block
    (3,  "#3A8446", "#79D174", 34),   # lush grass
    (6,  "#48A052", "#96F08C", 46),   # emerald block
]
CROWN = (0.12, 0.62, 0.98)            # gradients for the hottest days


def tier_for(n):
    pick = TIERS[0]
    for t in TIERS:
        if n >= t[0]:
            pick = t
    return pick


ACCOUNT_START = "2026-07-28"   # account created; earlier days were never live


def load_days():
    raw = json.load(open(os.path.join(HERE, "contributions.json"), encoding="utf-8"))
    cal = raw["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    total = cal["totalContributions"]
    weeks = cal["weeks"]
    # Keep only the weeks since the account existed. A year-long calendar would
    # be 8 months of unavoidable zeros, which reads as a broken panel rather
    # than as an honest one.
    live = [w for w in weeks
            if w["contributionDays"][-1]["date"] >= ACCOUNT_START]
    return total, [d for w in live for d in w["contributionDays"]], live


def build():
    total, days, weeks = load_days()
    p = Panel(H, "contrib", "Contribution history as an adventure log: 32 "
              "contributions across the year, 9 active days.")
    p.bg_layer("stone")

    p.add(p.badge("06", "Adventure log", 34))
    active = [d for d in days if d["contributionCount"] > 0]
    best = max(days, key=lambda d: d["contributionCount"])
    p.add(p.mono(W - 34, 51, f"{total} CONTRIBUTIONS · {len(active)} ACTIVE DAYS",
                 MUTED, 9.5, 1.0, anchor="end", extra=' letter-spacing="1.4"'))

    # ------------------------------------------------------------ the terrain
    # 53 weeks x 7 days, drawn as block columns. Only ~9 columns carry height,
    # so the panel reads as an honest landscape rather than a wall of noise.
    cols = len(days) // 7
    bx0, by0 = 30, 74
    cell, gap = 15, 4
    ground = by0 + 86                    # shared soil line
    p.add(f'<rect x="{bx0}" y="{ground}" width="{cols * (cell + gap) - gap}" '
          f'height="3" fill="#16241F" fill-opacity="0.85"/>')

    for w in range(cols):
        for d in range(7):
            rec = days[w * 7 + d]
            n = rec["contributionCount"]
            lo, hi, h = tier_for(n)[1:]
            x = bx0 + w * (cell + gap)
            top = ground - h
            # block body + highlight cap
            body = (f'<rect x="{x}" y="{top}" width="{cell}" height="{h}" '
                    f'fill="{lo}"/>'
                    f'<rect x="{x}" y="{top}" width="{cell}" height="2" '
                    f'fill="{hi}"/>')
            if n == 0:
                body = (f'<rect x="{x}" y="{top}" width="{cell}" height="{h}" '
                        f'fill="#1B2224"/>')
            p.add(body)

    # the player stands on today's block, idling (the 'playing' beat)
    last = days[-1]
    tb = tier_for(last["contributionCount"])[3]
    tcx = bx0 + (cols - 1) * (cell + gap) + cell / 2
    p.add(p.bob(sprite("face", tcx - 8, ground - tb - 20, 17), 1.4, 2.8, 2))

    # heat: the best day gets a small beacon so the eye lands somewhere
    bw = days.index(best) // 7
    bx = bx0 + bw * (cell + gap) + cell / 2
    bh = tier_for(best["contributionCount"])[3]
    top = ground - bh
    p.add(p.rise(sprite("torch", bx - 6, top - 26, 13), 1.7, 0.7, 8))
    p.add(p.halo(bx, top - 20, 9, AMBER, 1.8, 2.6, lo=0.05, hi=0.15, grow=1.3))

    # month labels, placed at the first week of each new month
    NAMES = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL",
             "AUG", "SEP", "OCT", "NOV", "DEC"]
    marks = []                       # (x, label) for the first week of each month
    seen = set()
    for w, week in enumerate(weeks):
        mon = week["contributionDays"][0]["date"][:7]
        if mon in seen:
            continue
        seen.add(mon)
        marks.append((bx0 + w * (cell + gap), NAMES[int(mon[5:7]) - 1]))
    # drop labels that would collide with their neighbour
    kept = []
    for x, lab in marks:
        if kept and x - kept[-1][0] < 26:
            kept[-1] = (kept[-1][0], kept[-1][1] + "/" + lab)
        else:
            kept.append((x, lab))
    for i, (x, lab) in enumerate(kept):
        p.add(p.rise(p.mono(x, by0 - 8, lab, DIM, 8, 0.85,
                            extra=' letter-spacing="1"'), 0.6 + i * 0.05, 0.6, 4))

    # ------------------------------------------------------------ legend
    ly = ground + 26
    p.add(p.mono(bx0, ly, "LESS", DIM, 8, 0.9, extra=' letter-spacing="1.4"'))
    for i, (mn, lo, hi, h) in enumerate(TIERS):
        lx = bx0 + 34 + i * (cell + 4)
        p.add(f'<rect x="{lx}" y="{ly - 8}" width="{cell}" height="9" fill="{lo}"/>'
              f'<rect x="{lx}" y="{ly - 8}" width="{cell}" height="2" fill="{hi}"/>')
    p.add(p.mono(bx0 + 34 + 4 * (cell + 4) + 4, ly, "MORE", DIM, 8, 0.9,
                 extra=' letter-spacing="1.4"'))

    # ------------------------------------------------------------ right rail
    rx = 806
    p.add(p.draw(f"M{rx} 66 V{ground + 8}", 0.9, 1.2, stroke="#22302D", width=1,
                 length=ground - 58))
    # longest consecutive run of active days, computed from the calendar
    streak = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] > 0 else 0
        streak = max(streak, run)
    stats = [("BEST DAY", f"{best['contributionCount']} commits", GREEN),
             ("ACTIVE DAYS", f"{len(active)}", MINT),
             ("STARTED", "JUL 2026", AMBER),
             ("BEST STREAK", f"{streak} day" + ("s" if streak != 1 else ""), CYAN)]
    for i, (k, v, col) in enumerate(stats):
        yy = 84 + i * 46
        p.add(p.rise(p.mono(rx, yy, k, GRAY, 8, 0.95,
                            extra=' letter-spacing="1.6"'), 1.0 + i * 0.09, 0.6, 5))
        p.add(p.rise(p.mono(rx, yy + 18, v, col, 13, 1.0, weight="700"),
                     1.06 + i * 0.09, 0.65, 6))

    # closing line — honest about the shape of the data
    p.add(p.rise(p.mono(30, H - 16, "// the adventure just started", GREEN_D,
                        10, 0.9), 2.2, 0.6, 5))
    p.add(p.caret(226, H - 24, 6, 10, 2.6, 1.15))

    p.add(p.sweep(0, 0, W, H, begin=2.6, dur=2.4, every=12.0, angle=-10,
                  opacity=0.07))
    p.scanlines(0.04)
    p.save(os.path.join(ASSETS, "contrib.svg"))


if __name__ == "__main__":
    build()
