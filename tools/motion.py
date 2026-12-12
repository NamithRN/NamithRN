#!/usr/bin/env python3
"""
tools/motion.py — the motion system.

Award-grade motion is not "more animations", it is *easing*: nothing in the
real world starts or stops instantly. Every helper here emits SMIL with
`calcMode="spline"` + `keySplines`, i.e. real cubic-bezier curves, so the
profile moves like a designed product instead of a slide deck.

Curves are named after the motion language used on award-show sites:

    EXPO      fast out, long settle        (entrances, wipes)
    BACK      overshoot then settle        (cards, slots, letters)
    SOFT      gentle in/out               (idle drifting, breathing)
    ANTICIP   tiny anticipation           (buttons, presses)
    LIN       linear                      (scrubs, sweeps)

All helpers no-op into their finished state when STATIC=1 so layout proofs
stay honest.
"""
import os

STATIC = os.environ.get("STATIC") == "1"

# --------------------------------------------------------------------- curves
# each entry is the `keySplines` value for a single segment (x1 y1 x2 y2)
CURVE = {
    "expo":   "0.16 1 0.30 1",       # expo-out
    "expo2":  "0.19 1 0.22 1",
    "back":   "0.34 1.36 0.64 1",    # overshoot
    "back2":  "0.22 1.28 0.36 1",
    "soft":   "0.37 0 0.63 1",       # ease-in-out
    "soft2":  "0.25 0.46 0.45 0.94",
    "anticip": "0.60 0 0.35 1.4",
    "lin":    "0 0 1 1",
}


def _fmt(v):
    return f"{v:.3f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)


def splines(*names):
    return ";".join(CURVE[n] for n in names)


class Motion:
    """Mixin providing the animation primitives to a Panel."""

    # ------------------------------------------------------------ primitives
    def _a(self, attr, values, times, dur, begin, curves, extra=""):
        """One eased <animate>. `values` / `times` are equal-length lists."""
        assert len(values) == len(times)
        n_seg = len(values) - 1
        if n_seg < 1:
            return ""
        ks = splines(*curves) if len(curves) == n_seg else splines(
            *(list(curves) + [curves[-1]] * (n_seg - len(curves))))
        return (f'<animate attributeName="{attr}" '
                f'values="{";".join(str(v) for v in values)}" '
                f'keyTimes="{";".join(_fmt(t) for t in times)}" '
                f'calcMode="spline" keySplines="{ks}" '
                f'dur="{dur:.2f}s" begin="{begin:.2f}s" fill="freeze"{extra}/>')

    def _at(self, kind, values, times, dur, begin, curves, extra=""):
        n_seg = len(values) - 1
        ks = splines(*curves) if len(curves) == n_seg else splines(
            *(list(curves) + [curves[-1]] * (n_seg - len(curves))))
        return (f'<animateTransform attributeName="transform" type="{kind}" '
                f'values="{";".join(str(v) for v in values)}" '
                f'keyTimes="{";".join(_fmt(t) for t in times)}" '
                f'calcMode="spline" keySplines="{ks}" '
                f'dur="{dur:.2f}s" begin="{begin:.2f}s" fill="freeze"{extra}/>')

    # ------------------------------------------------------------ entrances
    def rise(self, inner, begin=0.0, dur=0.85, dist=26, snap=False,
             curve="expo"):
        """Fade + lift, settling with a long expo tail."""
        if STATIC:
            return inner
        anim = (self._a("opacity", [0, 1], [0, 1], dur * 0.55, begin,
                        ["expo"]) +
                self._at("translate", [f"0 {dist}", f"0 {-2 if snap else 0}"],
                         [0, 1], dur, begin, [curve]))
        return f"<g opacity=\"0\">{inner}{anim}</g>"

    def pop(self, inner, begin=0.0, dur=0.62, origin=(0, 0), overshoot=1.08,
            fade=True):
        """Scale in about `origin` with an overshoot — the signature
        'materialise' used for items, chips and letters."""
        if STATIC:
            return inner
        ox, oy = origin
        vals = [f"{0.86:g} {0.86:g}", f"{overshoot:g} {overshoot:g}", "1 1"]
        anim = self._at("scale", vals, [0, 0.62, 1], dur, begin,
                        ["expo", "soft"])
        opa = self._a("opacity", [0, 1], [0, 1], dur * 0.45, begin, ["expo"]) if fade else ""
        return (f'<g transform="translate({ox:.2f} {oy:.2f})">'
                f'<g opacity="{0 if fade else 1}">'
                f'{anim}{opa}'
                f'<g transform="translate({-ox:.2f} {-oy:.2f})">{inner}</g>'
                "</g></g>")

    def wipe(self, inner, begin=0.0, dur=0.9, w=None, h=None, direction="l",
             start=0.0, end=None):
        """Clip-reveal. `direction` l/r/u/d. Returns svg."""
        if STATIC:
            return inner
        w = self.w if w is None else w
        h = self.h if h is None else h
        end = start + 1.0 if end is None else end
        cid = self.uid("wipe")
        if direction == "l":
            self.defn(f'<clipPath id="{cid}"><rect x="0" y="0" width="0" '
                      f'height="{h}">'
                      f'<animate attributeName="width" values="0;{w}" '
                      f'keyTimes="0;1" calcMode="spline" '
                      f'keySplines="{CURVE["expo"]}" dur="{dur:.2f}s" '
                      f'begin="{begin:.2f}s" fill="freeze"/></rect></clipPath>')
        elif direction == "r":
            self.defn(f'<clipPath id="{cid}"><rect x="{w}" y="0" width="0" '
                      f'height="{h}">'
                      f'<animate attributeName="x" values="{w};0" '
                      f'keyTimes="0;1" calcMode="spline" '
                      f'keySplines="{CURVE["expo"]}" dur="{dur:.2f}s" '
                      f'begin="{begin:.2f}s" fill="freeze"/>'
                      f'<animate attributeName="width" values="0;{w}" '
                      f'keyTimes="0;1" calcMode="spline" '
                      f'keySplines="{CURVE["expo"]}" dur="{dur:.2f}s" '
                      f'begin="{begin:.2f}s" fill="freeze"/></rect></clipPath>')
        elif direction == "u":
            self.defn(f'<clipPath id="{cid}"><rect x="0" y="0" width="{w}" '
                      f'height="0">'
                      f'<animate attributeName="height" values="0;{h}" '
                      f'keyTimes="0;1" calcMode="spline" '
                      f'keySplines="{CURVE["expo"]}" dur="{dur:.2f}s" '
                      f'begin="{begin:.2f}s" fill="freeze"/></rect></clipPath>')
        else:  # d
            self.defn(f'<clipPath id="{cid}"><rect x="0" y="{h}" width="{w}" '
                      f'height="0">'
                      f'<animate attributeName="y" values="{h};0" keyTimes="0;1" '
                      f'calcMode="spline" keySplines="{CURVE["expo"]}" '
                      f'dur="{dur:.2f}s" begin="{begin:.2f}s" fill="freeze"/>'
                      f'<animate attributeName="height" values="0;{h}" '
                      f'keyTimes="0;1" calcMode="spline" '
                      f'keySplines="{CURVE["expo"]}" dur="{dur:.2f}s" '
                      f'begin="{begin:.2f}s" fill="freeze"/></rect></clipPath>')
        return f'<g clip-path="url(#{cid})">{inner}</g>'

    def draw(self, path_d, begin=0.0, dur=1.1, stroke="#3DE8A0", width=1.5,
             length=400, curve="expo", dash=None, extra=""):
        """Stroke-draw (the 'self-drawing line' used on award sites)."""
        if STATIC:
            return (f'<path d="{path_d}" fill="none" stroke="{stroke}" '
                    f'stroke-width="{width}"{extra}/>')
        dash = length if dash is None else dash
        return (f'<path d="{path_d}" fill="none" stroke="{stroke}" '
                f'stroke-width="{width}" stroke-linecap="round" '
                f'stroke-dasharray="{dash}" stroke-dashoffset="{dash}"{extra}>'
                f'<animate attributeName="stroke-dashoffset" values="{dash};0" '
                f'keyTimes="0;1" calcMode="spline" '
                f'keySplines="{CURVE[curve]}" dur="{dur:.2f}s" '
                f'begin="{begin:.2f}s" fill="freeze"/></path>')

    def type_on(self, x, y, text, width, begin, dur=None, fill="#D3F8EA",
                size=14, caret=True, steps=None):
        """Character reveal with an eased clip and a soft blinking caret."""
        if STATIC:
            return (self.mono(x, y, text, fill, size) +
                    f'<rect x="{x + width + 2:.1f}" y="{y - size + 2:.1f}" '
                    f'width="{size * 0.48:.1f}" height="{size - 2:.1f}" '
                    f'fill="{fill}" opacity="0.85"/>')
        cid = self.uid("type")
        n = max(8, len(text))
        steps = steps or min(n * 2, 44)
        dur = dur if dur is not None else max(0.45, n * 0.032)
        vals = ";".join(str(round(width * i / steps, 2)) for i in range(steps + 1))
        # slight ease-in so typing accelerates a touch like a real keyboard
        self.defn(f'<clipPath id="{cid}"><rect x="{x - 2:.1f}" '
                  f'y="{y - size - 5:.1f}" width="0" height="{size + 14:.1f}">'
                  f'<animate attributeName="width" values="{vals}" '
                  f'calcMode="discrete" dur="{dur:.2f}s" '
                  f'begin="{begin:.2f}s" fill="freeze"/></rect></clipPath>')
        # visibility gate: a zero-width clip is not honoured by every renderer,
        # so nothing may be painted before the reveal begins
        body = (f'<g visibility="hidden">'
                f'<set attributeName="visibility" to="visible" '
                f'begin="{begin:.2f}s" fill="freeze"/>'
                f'<g clip-path="url(#{cid})">'
                + self.mono(x, y, text, fill, size) + "</g></g>")
        if caret:
            body += self.caret(x + width + 2, y - size + 2, size * 0.48,
                               size - 2, begin + dur, 1.15)
        return body

    # ------------------------------------------------------------ ambience
    def float_y(self, inner, begin=0.0, dur=7.0, dist=10, curve="soft"):
        """Endless vertical drift (never settles)."""
        if STATIC:
            return inner
        return (f"<g>{inner}"
                f'<animateTransform attributeName="transform" type="translate" '
                f'values="0 0; 0 {-dist}; 0 0" keyTimes="0;0.5;1" '
                f'calcMode="spline" keySplines="{CURVE[curve]};{CURVE[curve]}" '
                f'dur="{dur:.1f}s" begin="{begin:.2f}s" '
                'repeatCount="indefinite"/></g>')

    def drift_x(self, inner, begin=0.0, dur=18.0, dist=40, curve="soft"):
        if STATIC:
            return inner
        return (f"<g>{inner}"
                f'<animateTransform attributeName="transform" type="translate" '
                f'values="0 0; {dist} 0; 0 0" keyTimes="0;0.5;1" '
                f'calcMode="spline" keySplines="{CURVE[curve]};{CURVE[curve]}" '
                f'dur="{dur:.1f}s" begin="{begin:.2f}s" '
                'repeatCount="indefinite"/></g>')

    def breathe(self, inner, begin=0.0, dur=4.4, lo=0.55, hi=1.0):
        """Soft opacity pulse for glows and status dots."""
        if STATIC:
            return inner
        return (f"<g>{inner}"
                f'<animate attributeName="opacity" values="{lo};{hi};{lo}" '
                f'keyTimes="0;0.5;1" calcMode="spline" '
                f'keySplines="{CURVE["soft"]};{CURVE["soft"]}" '
                f'dur="{dur:.1f}s" begin="{begin:.2f}s" '
                'repeatCount="indefinite"/></g>')

    def pulse_scale(self, inner, origin, begin=0.0, dur=3.6, amount=1.035):
        if STATIC:
            return inner
        ox, oy = origin
        return (f'<g transform="translate({ox:.1f} {oy:.1f})">'
                f"<g>{inner}"
                f'<animateTransform attributeName="transform" type="scale" '
                f'values="1 1; {amount:g} {amount:g}; 1 1" keyTimes="0;0.5;1" '
                f'calcMode="spline" keySplines="{CURVE["soft"]};{CURVE["soft"]}" '
                f'dur="{dur:.1f}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
                f'<g transform="translate({-ox:.1f} {-oy:.1f})"/></g></g>')

    def sweep(self, x, y, w, h, begin=0.0, dur=6.0, every=None, angle=-18,
              opacity=0.16, color="#FFFFFF"):
        """A raking light that crosses a surface, then rests. The single most
        'expensive looking' trick available in pure SVG."""
        if STATIC:
            return ""
        sid = self.uid("sweep")
        band = max(40, int(w * 0.22))
        self.defn(f'<linearGradient id="{sid}" x1="0" y1="0" x2="1" y2="0">'
                  f'<stop offset="0" stop-color="{color}" stop-opacity="0"/>'
                  f'<stop offset="0.5" stop-color="{color}" '
                  f'stop-opacity="{opacity}"/>'
                  f'<stop offset="1" stop-color="{color}" stop-opacity="0"/>'
                  "</linearGradient>")
        gap = every if every is not None else dur + 3.5
        # travel: enter from the left edge, exit past the right, then rest
        travel = w + band * 2
        # clip to the surface so the light never spills outside the panel
        cid = self.uid("swc")
        self.defn(f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" '
                  f'height="{h}"/></clipPath>')
        return (f'<g clip-path="url(#{cid})" pointer-events="none">'
                f'<g transform="rotate({angle} {x + w / 2} {y + h / 2})">'
                f'<rect x="{x - band:.0f}" y="{y - h}" width="{band}" '
                f'height="{h * 3}" fill="url(#{sid})">'
                f'<animateTransform attributeName="transform" type="translate" '
                f'values="-{travel:.0f} 0; {travel:.0f} 0; {travel:.0f} 0" '
                f'keyTimes="0;{dur / gap:.3f};1" '
                f'calcMode="spline" '
                f'keySplines="{CURVE["soft"]};{CURVE["lin"]}" '
                f'dur="{gap:.1f}s" begin="{begin:.2f}s" '
                'repeatCount="indefinite"/></rect></g></g>')

    def mote(self, x, y, size=2, begin=0.0, dur=9.0, rise=26, color="#8FF3C6"):
        """A dust mote that lifts and fades — cheap, gorgeous ambience."""
        if STATIC:
            return ""
        return (f'<rect x="{x}" y="{y}" width="{size}" height="{size}" '
                f'fill="{color}" opacity="0">'
                f'<animate attributeName="opacity" values="0;0.55;0" '
                f'keyTimes="0;0.35;1" calcMode="spline" '
                f'keySplines="{CURVE["soft"]};{CURVE["soft"]}" '
                f'dur="{dur:.1f}s" begin="{begin:.2f}s" '
                'repeatCount="indefinite"/>'
                f'<animateTransform attributeName="transform" type="translate" '
                f'values="0 0; {-rise * 0.3:.0f} -{rise}" keyTimes="0;1" '
                f'calcMode="spline" keySplines="{CURVE["soft"]}" '
                f'dur="{dur:.1f}s" begin="{begin:.2f}s" '
                'repeatCount="indefinite"/></rect>')

    def halo(self, cx, cy, r, color, begin=0.0, dur=3.2, lo=0.05, hi=0.16,
             grow=1.18, curve="soft"):
        """A soft bloom that swells and settles — torchlight, moon halo.
        Returns the complete <circle>."""
        if STATIC:
            return (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.0f}" '
                    f'fill="{color}" fill-opacity="{(lo + hi) / 2:.3f}"/>')
        m = (lo + hi) / 2
        return (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.0f}" fill="{color}" '
                f'fill-opacity="{m:.3f}">'
                f'<animate attributeName="fill-opacity" '
                f'values="{lo};{hi};{lo}" keyTimes="0;0.5;1" calcMode="spline" '
                f'keySplines="{CURVE[curve]};{CURVE[curve]}" '
                f'dur="{dur:.1f}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
                f'<animate attributeName="r" '
                f'values="{r:.0f};{r * grow:.0f};{r:.0f}" keyTimes="0;0.5;1" '
                f'calcMode="spline" '
                f'keySplines="{CURVE[curve]};{CURVE[curve]}" '
                f'dur="{dur:.1f}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
                "</circle>")

    def twinkle(self, x, y, size=2, begin=0.0, dur=3.0, color="#CFEFFF",
                lo=0.10, hi=0.90, mid=0.42):
        """An irregular eased blink. Uniform sine pulses read as mechanical;
        four uneven beats with alternating curves read as 'alive'."""
        if STATIC:
            return (f'<rect x="{x}" y="{y}" width="{size}" height="{size}" '
                    f'fill="{color}" opacity="{mid:.2f}"/>')
        return (f'<rect x="{x}" y="{y}" width="{size}" height="{size}" '
                f'fill="{color}" opacity="{mid:.2f}">'
                f'<animate attributeName="opacity" '
                f'values="{lo};{hi};{mid};{hi * 0.72:.2f};{lo}" '
                f'keyTimes="0;0.26;0.48;0.71;1" calcMode="spline" '
                f'keySplines="{CURVE["soft"]};{CURVE["soft2"]};'
                f'{CURVE["soft"]};{CURVE["soft"]}" '
                f'dur="{dur:.1f}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
                "</rect>")

    def caret(self, x, y, w, h, begin=0.0, dur=1.15, color="#3DE8A0"):
        """A block caret with a soft decay instead of a hard on/off cut."""
        if STATIC:
            return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{color}" opacity="0.85"/>'
        return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
                f'fill="{color}" opacity="0">'
                f'<set attributeName="opacity" to="1" begin="{begin:.2f}s" fill="freeze"/>'
                f'<animate attributeName="opacity" values="1;1;0.12;0" '
                f'keyTimes="0;0.46;0.5;1" calcMode="spline" '
                f'keySplines="{CURVE["lin"]};{CURVE["soft"]};{CURVE["soft"]}" '
                f'dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
                "</rect>")

    def bob(self, inner, begin=0.0, dur=2.6, dist=3, curve="soft"):
        """Character-idle bob, as if standing on a block and breathing."""
        if STATIC:
            return inner
        return (f"<g>{inner}"
                f'<animateTransform attributeName="transform" type="translate" '
                f'values="0 0; 0 {-dist}; 0 0" keyTimes="0;0.5;1" '
                f'calcMode="spline" keySplines="{CURVE[curve]};{CURVE[curve]}" '
                f'dur="{dur:.2f}s" begin="{begin:.2f}s" '
                'repeatCount="indefinite"/></g>')

    def hop(self, inner, begin=0.0, dur=3.2, height=10, origin=(0, 0), squash=0.86):
        """A jump: anticipation squash, eased arc up, land with a squash.
        Reads as 'playing' rather than 'drifting in place'."""
        if STATIC:
            return inner
        ox, oy = origin
        return (f'<g transform="translate({ox:.1f} {oy:.1f})"><g>{inner}'
                f'<animateTransform attributeName="transform" type="translate" '
                f'values="0 0; 0 0; 0 {-height}; 0 0; 0 0" '
                f'keyTimes="0;0.18;0.46;0.74;1" calcMode="spline" '
                f'keySplines="{CURVE["soft"]};{CURVE["expo"]};'
                f'{CURVE["expo2"]};{CURVE["soft"]}" '
                f'dur="{dur:.2f}s" begin="{begin:.2f}s" '
                'repeatCount="indefinite"/>'
                f'<animateTransform attributeName="transform" type="scale" '
                f'values="1 1;1 {squash};1 1.06;1 1;1 1" '
                f'keyTimes="0;0.18;0.30;0.78;1" calcMode="spline" '
                f'keySplines="{CURVE["soft"]};{CURVE["back"]};'
                f'{CURVE["soft"]};{CURVE["soft"]}" '
                f'additive="sum" dur="{dur:.2f}s" begin="{begin:.2f}s" '
                'repeatCount="indefinite"/>'
                f'<g transform="translate({-ox:.1f} {-oy:.1f})"/></g></g>')

    def bar_fill(self, x, y, w, h, frac, begin=0.0, dur=1.0, fill="#3DE8A0",
                 gloss=True, curve="expo"):
        """A bar that fills with an expo tail and a light gloss on top."""
        fw = w * frac
        if STATIC:
            out = (f'<rect x="{x + 1}" y="{y + 1}" width="{fw:.1f}" '
                   f'height="{h - 2}" fill="{fill}" fill-opacity="0.9"/>')
            if gloss:
                out += (f'<rect x="{x + 1}" y="{y + 1}" width="{fw:.1f}" '
                        f'height="2" fill="#FFFFFF" fill-opacity="0.35"/>')
            return out
        cid = self.uid("bar")
        self.defn(f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="0" '
                  f'height="{h}">'
                  f'<animate attributeName="width" values="0;{fw:.1f}" '
                  f'keyTimes="0;1" calcMode="spline" '
                  f'keySplines="{CURVE[curve]}" dur="{dur:.2f}s" '
                  f'begin="{begin:.2f}s" fill="freeze"/></rect></clipPath>')
        out = (f'<g clip-path="url(#{cid})">'
               f'<rect x="{x + 1}" y="{y + 1}" width="{w - 2}" height="{h - 2}" '
               f'fill="{fill}" fill-opacity="0.9"/>')
        if gloss:
            out += (f'<rect x="{x + 1}" y="{y + 1}" width="{w - 2}" height="2" '
                    'fill="#FFFFFF" fill-opacity="0.35"/>')
        out += "</g>"
        return out
