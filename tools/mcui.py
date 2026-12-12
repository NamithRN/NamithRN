#!/usr/bin/env python3
"""
tools/mcui.py — shared toolkit for the Minecraft-UI profile panels.

Every panel is edge-to-edge 960px wide so they stack seamlessly in the README.
This module owns:

  * the palette
  * authentic Minecraft GUI chrome (bevelled panels, slots, buttons, tooltips)
  * the `[ 01 ] SECTION` badge + dashed rail used by every panel
  * an animation library: block-pop, type-on, fade-up, float, pulse, blink,
    sweep, press, twinkle, parallax-drift

Nothing here talks to the network: output is one self-contained SVG per panel.
"""
import os
import xml.etree.ElementTree as ET

# When STATIC=1 every builder emits the *end state* of each animation, so a
# rasterised proof shows the finished layout instead of frame 0.
STATIC = os.environ.get("STATIC") == "1"

# --------------------------------------------------------------------- palette
INK      = "#05080A"   # page edge
BG       = "#080C0E"   # panel base
BG2      = "#0B1113"   # raised
GUI_LT   = "#C6C6C6"   # mc gui light bevel
GUI_MID  = "#8B8B8B"   # mc gui mid
GUI_DK   = "#373737"   # mc gui shadow
GUI_DDK  = "#1E1E1E"   # mc gui deep
SLOT     = "#2B2B2B"
GREEN    = "#3DE8A0"   # signature mint
GREEN_D  = "#1E7A5A"
MINT     = "#D3F8EA"
GRAY     = "#6C8884"
MUTED    = "#455B58"
DIM      = "#31433F"
CYAN     = "#6FE3F2"
GOLD     = "#FCEE4B"
AMBER    = "#F4A33B"
PINK     = "#F08FC0"
RED      = "#FF5B5B"
WHITE    = "#FFFFFF"
SHADOW   = "#3A423F"   # text shadow for pixel type

MONO = ("ui-monospace, 'SF Mono', SFMono-Regular, Menlo, Consolas, "
        "'Liberation Mono', monospace")

W = 960


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
             .replace('"', "&quot;"))


class Panel:
    """Builds one SVG panel, collecting <defs> and deduplicating ids."""

    def __init__(self, height, name, aria, bg=BG, width=W):
        self.h = height
        self.w = width
        self.name = name
        self.aria = aria
        self.bg = bg
        self.defs = []
        self.body = []
        self._ids = set()
        self.t = 0.0          # animation clock (seconds)

    # ---------------------------------------------------------- utilities
    def uid(self, base):
        n, i = base, 2
        while n in self._ids:
            n = f"{base}{i}"
            i += 1
        self._ids.add(n)
        return n

    def add(self, s):
        self.body.append(s)
        return self

    def defn(self, s):
        self.defs.append(s)
        return self

    def raw(self, s):
        return s

    # ---------------------------------------------------------- text
    def mono(self, x, y, text, fill=MINT, size=14, op=1.0, weight=None,
             extra="", anchor=None):
        wt = f' font-weight="{weight}"' if weight else ""
        opa = f' fill-opacity="{op}"' if op != 1.0 else ""
        anc = f' text-anchor="{anchor}"' if anchor else ""
        # explicit metrics keep every browser on the same monospace grid
        return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{MONO}" '
                f'font-size="{size}" fill="{fill}"{opa}{wt}{anc} '
                f'textLength="{len(text) * size * 0.6:.1f}" lengthAdjust="spacingAndGlyphs"'
                f'{extra} xml:space="preserve">{esc(text)}</text>')

    def px_text(self, text, x, y, px=2, fill=WHITE, shadow=SHADOW, anchor="start",
                extra=""):
        from pixel import text5x7
        svg, w = text5x7(text, x, y, px=px, fill=fill, shadow=shadow, anchor=anchor)
        return svg

    def px_width(self, text, px=2, spacing=1):
        from pixel import text5x7_width
        return text5x7_width(text, px=px, spacing=spacing)

    # ---------------------------------------------------------- chrome
    def bg_layer(self, texture="stone", vignette=True):
        """Dark base + faint pixel texture + optional vignette + scanlines."""
        h = self.h
        self.add(f'<rect width="{self.w}" height="{h}" fill="{self.bg}"/>')
        if texture:
            pat = self.uid("tex")
            if texture == "stone":
                dots = []
                # deterministic pseudo-random stone speckle
                seed = 7
                for i in range(int(self.w * h / 900)):
                    seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
                    x = seed % self.w
                    seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
                    yy = seed % h
                    seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
                    a = 0.012 + (seed % 22) / 2600.0
                    dots.append(f'<rect x="{x}" y="{yy}" width="2" height="2" '
                                f'fill="#FFFFFF" fill-opacity="{a:.3f}"/>')
                self.defn(f'<pattern id="{pat}" width="{self.w}" height="{h}" '
                          f'patternUnits="userSpaceOnUse">{"".join(dots)}</pattern>')
            elif texture == "grid":
                self.defn(f'<pattern id="{pat}" width="32" height="32" '
                          f'patternUnits="userSpaceOnUse">'
                          f'<path d="M32 0H0V32" fill="none" stroke="{GREEN}" '
                          f'stroke-opacity="0.05"/></pattern>')
            self.add(f'<rect width="{self.w}" height="{h}" fill="url(#{pat})"/>')
        if vignette:
            gid = self.uid("vig")
            self.defn(f'<radialGradient id="{gid}" cx="0.5" cy="0.36" r="0.78">'
                      f'<stop offset="0" stop-color="#000" stop-opacity="0"/>'
                      f'<stop offset="0.72" stop-color="#000" stop-opacity="0.18"/>'
                      f'<stop offset="1" stop-color="#000" stop-opacity="0.55"/>'
                      f'</radialGradient>')
            self.add(f'<rect width="{self.w}" height="{h}" fill="url(#{gid})"/>')

    def scanlines(self, op=0.05, step=3):
        sid = self.uid("scan")
        self.defn(f'<pattern id="{sid}" width="{step}" height="{step}" '
                  'patternUnits="userSpaceOnUse">'
                  f'<rect width="{step}" height="1" fill="#FFFFFF" '
                  f'fill-opacity="{op}"/></pattern>')
        self.add(f'<rect width="{self.w}" height="{self.h}" fill="url(#{sid})" '
                 'pointer-events="none"/>')

    def glow_filter(self, std=2.0, name="glow"):
        fid = self.uid(name)
        self.defn(f'<filter id="{fid}" x="-30%" y="-60%" width="160%" height="220%">'
                  f'<feGaussianBlur stdDeviation="{std}" result="b"/>'
                  '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/>'
                  '</feMerge></filter>')
        return fid

    def mc_panel(self, x, y, w, h, fill=BG2, border="#3E4A47", lt="#5A6A66",
                 dk="#0C0C0C", radius=0, inner=True):
        """Minecraft GUI box: flat fill, 1px border, light top/left bevel and
        dark bottom/right bevel. Square corners, like the real thing."""
        r = f' rx="{radius}"' if radius else ""
        out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}"{r} fill="{fill}" '
               f'stroke="{border}" stroke-width="1"/>']
        out.append(f'<rect x="{x+1}" y="{y+1}" width="{w-2}" height="2" fill="{lt}" '
                   'fill-opacity="0.5"/>')
        out.append(f'<rect x="{x+1}" y="{y+1}" width="2" height="{h-2}" fill="{lt}" '
                   'fill-opacity="0.35"/>')
        out.append(f'<rect x="{x+1}" y="{y+h-3}" width="{w-2}" height="2" fill="{dk}"/>')
        out.append(f'<rect x="{x+w-3}" y="{y+1}" width="2" height="{h-2}" fill="{dk}"/>')
        if inner:
            out.append(f'<rect x="{x+3}" y="{y+3}" width="{w-6}" height="{h-6}" '
                       'fill="none" stroke="#000000" stroke-opacity="0.35"/>')
        return "".join(out)

    def mc_slot(self, x, y, s=34, item_svg=None, count=None, selected=False,
                float_anim=None, delay=0.0):
        """A 3D inventory slot. `item_svg` is drawn inset."""
        parts = [f'<rect x="{x}" y="{y}" width="{s}" height="{s}" fill="{SLOT}"/>',
                 f'<rect x="{x}" y="{y}" width="{s}" height="2" fill="#141414"/>',
                 f'<rect x="{x}" y="{y}" width="2" height="{s}" fill="#141414"/>',
                 f'<rect x="{x}" y="{y+s-2}" width="{s}" height="2" fill="#5E5E5E"/>',
                 f'<rect x="{x+s-2}" y="{y}" width="2" height="{s}" fill="#5E5E5E"/>']
        if item_svg:
            parts.append(item_svg)
        if count:
            txt, _ = _px(count, 1, fill=WHITE, shadow="#3F3F3F",
                         right=x + s - 3, baseline=y + s - 4)
            parts.append(txt)
        if selected:
            parts.append(f'<rect x="{x-2}" y="{y-2}" width="{s+3}" height="{s+3}" '
                         'fill="none" stroke="#FFFFFF" stroke-width="2" '
                         'stroke-opacity="0.95"/>')
        return "".join(parts)

    def badge(self, num, label, y=22, accent=GREEN):
        """`[ 01 ] SECTION` pill + dashed rail to the panel edge."""
        pill_w = 66 + len(label) * 7.9
        out = [f'<rect x="{30}" y="{y-14}" width="{pill_w:.0f}" height="20" rx="2" '
               f'fill="{accent}" fill-opacity="0.06" stroke="{accent}" '
               'stroke-opacity="0.42"/>',
               self.mono(40, y, f"[ {num} ]", accent, 10.5, 0.95,
                         weight="600", extra=' letter-spacing="1.2"'),
               self.mono(40 + 50, y, label.upper(), MINT, 10.5, 0.72,
                         extra=' letter-spacing="2.2"')]
        rail_start = 30 + pill_w + 14
        out.append(f'<line x1="{rail_start:.0f}" y1="{y-4}" x2="{self.w-52}" y2="{y-4}" '
                   f'stroke="{accent}" stroke-opacity="0.3" stroke-dasharray="5 4"/>')
        out.append(f'<rect x="{self.w-46}" y="{y-8}" width="6" height="6" '
                   f'transform="rotate(45 {self.w-43} {y-5})" fill="{accent}">'
                   '<animate attributeName="opacity" values="1;0.35;1" dur="2.6s" '
                   'repeatCount="indefinite"/></rect>')
        return "".join(out)

    # ---------------------------------------------------------- animation
    def anim_in(self, inner, begin=0.0, dur=0.5, kind="fade_up", dist=14, origin=None):
        """Wrap content in a reveal animation. Returns svg string."""
        if STATIC:
            return inner
        if kind == "fade_up":
            return (f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" '
                    f'dur="{dur}s" begin="{begin:.2f}s" fill="freeze"/>'
                    f'<animateTransform attributeName="transform" type="translate" '
                    f'from="0 {dist}" to="0 0" dur="{dur}s" begin="{begin:.2f}s" '
                    f'fill="freeze"/>{inner}</g>')
        if kind == "fade":
            return (f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" '
                    f'dur="{dur}s" begin="{begin:.2f}s" fill="freeze"/>{inner}</g>')
        if kind == "pop":
            # Scale must happen about the element's own centre, not the SVG
            # origin: translate -> scale -> untranslate.
            if origin is None:
                return (f'<g opacity="0"><animate attributeName="opacity" from="0" '
                        f'to="1" dur="{dur:.2f}s" begin="{begin:.2f}s" fill="freeze"/>'
                        + inner + "</g>")
            ox, oy = origin
            return (f'<g transform="translate({ox:.1f} {oy:.1f})">'
                    f'<g opacity="0">'
                    f'<animate attributeName="opacity" from="0" to="1" '
                    f'dur="{dur * 0.55:.2f}s" begin="{begin:.2f}s" fill="freeze"/>'
                    f'<animateTransform attributeName="transform" type="scale" '
                    f'values="0.72;1.06;1" dur="{dur}s" begin="{begin:.2f}s" '
                    f'fill="freeze"/>'
                    f'<g transform="translate({-ox:.1f} {-oy:.1f})">{inner}</g>'
                    "</g></g>")
        if kind == "slide_left":
            return (f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" '
                    f'dur="{dur*.7:.2f}s" begin="{begin:.2f}s" fill="freeze"/>'
                    f'<animateTransform attributeName="transform" type="translate" '
                    f'from="{dist} 0" to="0 0" dur="{dur}s" begin="{begin:.2f}s" '
                    f'fill="freeze"/>{inner}</g>')
        if kind == "wipe":
            cid = self.uid("wipe")
            self.defn(f'<clipPath id="{cid}"><rect x="0" y="0" width="0" height="{self.h}">'
                      f'<animate attributeName="width" values="0;{self.w}" '
                      f'dur="{dur}s" begin="{begin:.2f}s" fill="freeze"/></rect></clipPath>')
            return f'<g clip-path="url(#{cid})">{inner}</g>'
        return inner

    def type_on(self, x, y, text, width, begin, dur=None, fill=MINT, size=14,
                steps=None, caret=True):
        """Character-by-character reveal using a discrete clip width."""
        if STATIC:
            return (self.mono(x, y, text, fill, size) +
                    f'<rect x="{x + width + 2:.1f}" y="{y - size + 2:.1f}" '
                    f'width="{size * 0.48:.1f}" height="{size - 2:.1f}" '
                    f'fill="{GREEN}" opacity="0.9"/>')
        cid = self.uid("type")
        n = max(6, len(text))
        steps = steps or min(n, 30)
        dur = dur if dur is not None else max(0.30, n * 0.026)
        vals = ";".join(str(round(width * i / steps, 1)) for i in range(steps + 1))
        self.defn(f'<clipPath id="{cid}"><rect x="{x-2:.1f}" y="{y-size-4:.1f}" '
                  f'width="0" height="{size+12:.1f}">'
                  f'<animate attributeName="width" values="{vals}" '
                  f'calcMode="discrete" dur="{dur:.2f}s" begin="{begin:.2f}s" '
                  'fill="freeze"/></rect></clipPath>')
        body = (f'<g clip-path="url(#{cid})">'
                + self.mono(x, y, text, fill, size) + "</g>")
        if caret:
            body += (f'<rect x="{x + width + 2:.1f}" y="{y - size + 2:.1f}" '
                     f'width="{size * 0.48:.1f}" height="{size - 2:.1f}" '
                     f'fill="{GREEN}" opacity="0">'
                     f'<set attributeName="opacity" to="1" '
                     f'begin="{begin + dur:.2f}s" fill="freeze"/>'
                     '<animate attributeName="opacity" values="1;1;0;0" dur="1.05s" '
                     f'begin="{begin + dur:.2f}s" repeatCount="indefinite"/></rect>')
        return body

    # ---------------------------------------------------------- output
    def render(self):
        out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" '
               f'height="{self.h}" viewBox="0 0 {self.w} {self.h}" role="img" '
               f'aria-label="{esc(self.aria)}">']
        if self.defs:
            out.append("<defs>" + "".join(self.defs) + "</defs>")
        out.extend(self.body)
        out.append("</svg>")
        svg = "\n".join(out)
        if STATIC:
            # proof mode: hand-written reveal groups start at opacity 0, so
            # force them (and only them) to their finished state.
            import re as _re
            svg = _re.sub(r'opacity="0"', 'opacity="1"', svg)

            # clip rects that grow from 0: jump straight to their final width
            def _final_width(m):
                head, values = m.group(1), m.group(3)
                last = values.split(";")[-1]
                return f'{head}width="{last}"{m.group(2)}>'
            svg = _re.sub(
                r'(<rect[^>]*?)width="0"([^>]*?>)<animate attributeName="width" '
                r'values="([^"]*)"', _final_width, svg)
        return svg

    def save(self, path):
        svg = self.render()
        with open(path, "w", encoding="utf-8") as f:
            f.write(svg + "\n")
        ET.fromstring(svg)          # hard gate: never ship malformed SVG
        print(f"wrote {path}: {self.w}x{self.h} ({len(svg)//1024} KB)")
        return svg


# ---------------------------------------------------------------- px helper
def _px(text, px, fill=WHITE, shadow=SHADOW, right=None, baseline=None, anchor="start"):
    from pixel import text5x7
    return text5x7(text, 0, 0, px=px, fill=fill, shadow=shadow,
                   right=right, baseline=baseline, anchor=anchor)
