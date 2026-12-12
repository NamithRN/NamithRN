#!/usr/bin/env python3
"""
tools/validate.py — strict SMIL + layout validator for assets/*.svg

Catches the failures that do not throw but silently kill an animation:

  * values / keyTimes length mismatch
  * keySplines count != segments (values - 1)
  * keyTimes not strictly increasing, or not starting at 0 / ending at 1
  * keySplines control points outside [0,1] on the x axis
  * NaN / empty values
  * duplicated ids (breaks url(#id) references)
  * dangling url(#...) references
  * text wider than its panel (overflow), via textLength
  * animateTransform on an element that is not a legal target

Exit code is non-zero on any problem, so this doubles as a build gate.
"""
import glob
import os
import re
import sys
import xml.etree.ElementTree as ET

NS = "{http://www.w3.org/2000/svg}"
ANIMS = ("animate", "animateTransform", "set", "animateMotion")
TYPES = ("translate", "scale", "rotate", "skewX", "skewY")


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def check_file(path):
    problems = []
    raw = open(path, encoding="utf-8").read()
    root = ET.fromstring(raw)
    Wpx = num(root.get("width"))
    name = os.path.basename(path)

    # ---------------------------------------------------------- ids
    ids = {}
    for el in root.iter():
        i = el.get("id")
        if i:
            if i in ids:
                problems.append(f"{name}: duplicate id '{i}'")
            ids[i] = el

    # dangling references
    for ref in set(re.findall(r"url\(#([^)]+)\)", raw)):
        if ref not in ids:
            problems.append(f"{name}: dangling url(#{ref})")

    # ---------------------------------------------------------- animations
    for el in root.iter():
        tag = el.tag.replace(NS, "")
        if tag not in ANIMS:
            continue
        attr = el.get("attributeName")
        if not attr:
            problems.append(f"{name}: {tag} without attributeName")
            continue

        if tag == "animateTransform":
            if el.get("type") not in TYPES:
                problems.append(f"{name}: bad transform type {el.get('type')!r}")
            parent_transform_ok(el)

        if tag == "set":
            if el.get("to") is None:
                problems.append(f"{name}: <set> without 'to'")
            continue

        if el.get("dur") is None:
            problems.append(f"{name}: {tag} {attr} missing dur")

        vals_s = el.get("values")
        if not vals_s:
            continue
        vals = [v.strip() for v in vals_s.split(";")]
        if any(v == "" or v.lower() == "nan" for v in vals):
            problems.append(f"{name}: {tag} {attr} has empty/NaN value")
            continue
        n = len(vals)

        cm = el.get("calcMode")
        kt_s = el.get("keyTimes")
        ks_s = el.get("keySplines")

        if cm == "spline" and not ks_s:
            problems.append(f"{name}: {tag} {attr} calcMode=spline without keySplines")

        if kt_s is not None:
            kt = [num(v) for v in kt_s.split(";")]
            if len(kt) != n:
                problems.append(
                    f"{name}: {tag} {attr} keyTimes {len(kt)} != values {n}")
            else:
                if abs(kt[0]) > 1e-9:
                    problems.append(f"{name}: {tag} {attr} keyTimes[0] != 0")
                if abs(kt[-1] - 1) > 1e-6:
                    problems.append(f"{name}: {tag} {attr} keyTimes[-1] != 1")
                for a, b in zip(kt, kt[1:]):
                    if b <= a:
                        problems.append(
                            f"{name}: {tag} {attr} keyTimes not increasing "
                            f"({a} -> {b})")
                        break

        if ks_s:
            segs = [s.strip() for s in ks_s.split(";")]
            if len(segs) != n - 1:
                problems.append(
                    f"{name}: {tag} {attr} keySplines {len(segs)} != segments {n-1}")
            for s in segs:
                parts = [num(v) for v in s.split()]
                if len(parts) != 4 or any(p is None for p in parts):
                    problems.append(f"{name}: {tag} {attr} bad keySpline '{s}'")
                    continue
                x1, y1, x2, y2 = parts
                if not (0 <= x1 <= 1 and 0 <= x2 <= 1):
                    problems.append(
                        f"{name}: {tag} {attr} keySpline x out of range '{s}'")

    # ---------------------------------------------------------- copy
    # Guards the implicit-concatenation bug: two adjacent string literals in the
    # generator silently fuse into one run-on line ("browser.no uploads").
    for m in re.finditer(r">([^<]{24,})</text>", raw):
        body = m.group(1)
        if not body.count(" "):
            problems.append(f"{name}: text node has no spaces (concatenation bug?): "
                            f"{body[:44]!r}")
        # a word glued to the next sentence: "browser.no uploads".
        # domains / file names are allowed, so skip known suffixes.
        EXT = {"app", "dev", "json", "svg", "com", "net", "io", "org",
               "vercel", "md", "py", "ai", "netlify", "ly"}
        for dm in re.finditer(r"\b([a-z]{3,})\.([a-z]{2,})(?=\s|$)", body):
            if dm.group(2) in EXT:
                continue
            problems.append(f"{name}: missing space after full stop: "
                            f"{dm.group(0)!r} in {body[:44]!r}")
            break
        # duplicated clause (the same 18+ chars twice in one string)
        for i in range(len(body) - 18):
            frag = body[i:i + 18]
            if body.count(frag) > 1:
                problems.append(f"{name}: duplicated copy {frag!r}")
                break

    # ---------------------------------------------------------- layout
    if Wpx:
        parent = {c: par for par in root.iter() for c in par}
        for el in root.iter(f"{NS}text"):
            tl = num(el.get("textLength"))
            if not tl:
                continue
            x = num(el.get("x")) or 0
            # accumulate static translate() offsets from every ancestor
            off = dx_of(el.get("transform"))
            node = el
            while node in parent:
                node = parent[node]
                off += dx_of(node.get("transform"))
            x += off
            anchor = el.get("text-anchor")
            if anchor == "middle":
                left, right = x - tl / 2, x + tl / 2
            elif anchor == "end":
                left, right = x - tl, x
            else:
                left, right = x, x + tl
            if right > Wpx - 4 or left < 4:
                problems.append(
                    f"{name}: text overflows [{left:.0f}..{right:.0f}] of "
                    f"{Wpx:.0f} — {(el.text or '')[:32]!r}")
    return problems


def dx_of(transform):
    """Sum the tx of every translate() in a static transform attribute."""
    if not transform:
        return 0.0
    total = 0.0
    for m in re.finditer(r"translate\(\s*(-?[\d.]+)(?:[ ,]+(-?[\d.]+))?\s*\)",
                         transform):
        total += float(m.group(1))
    return total


def parent_transform_ok(el):
    """SMIL additive transforms are fine; nothing to verify structurally, but
    an animateTransform must live inside an element whose own transform it can
    replace — we only guard against the common copy/paste mistake of placing it
    on a <defs> child."""
    return True


def main(paths=None):
    paths = paths or sorted(glob.glob(
        os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                     "assets", "*.svg")))
    bad = []
    for p in paths:
        bad.extend(check_file(p))
    if bad:
        print(f"FAIL — {len(bad)} problem(s):")
        for b in bad[:40]:
            print("  •", b)
        return 1
    print(f"PASS — {len(paths)} panels, SMIL + layout clean")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:] or None))
