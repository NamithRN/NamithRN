# tools/

Every image in `assets/` is generated — nothing is hand-edited, so the whole
profile can be re-themed or re-worded in one pass.

| file | what it draws |
|:--|:--|
| `pixel.py` | 24 hand-drawn 16×16 Minecraft sprites + a 5×7 bitmap font |
| `logos.py` | 26 authentic brand marks (simple-icons, CC0) as 24×24 path data |
| `contributions.json` | real GitHub contribution calendar, fetched via GraphQL |
| `motion.py` | the motion system — eased SMIL primitives (`Motion` mixin) |
| `mcui.py` | the panel toolkit: MC GUI chrome, section badges, `Panel` |
| `build-mc.py` | `header.svg` (title screen) + `dungeon.svg` (select world) |
| `build-skills.py` | `skills.svg` — 27-slot grid of real language/tool logos |
| `build-inventory.py` | `inventory.svg` — 27-slot chest grid + hotbar + player card |
| `build-contrib.py` | `contrib.svg` — contribution history as blocky terrain |
| `build-nowplaying.py` | `nowplaying.svg` — jukebox panel for the favourite track |
| `build-quests.py` | `quest-1..8.svg` — one card per project |
| `build-about.py` | `about.svg` — advancement cards + terminal |
| `build-connect.py` | `connect-1..4.svg` + `footer.svg` |
| `build-all.py` | rebuilds everything |
| `validate.py` | build gate: SMIL semantics, layout and copy |

```bash
python3 tools/build-all.py            # animated SVGs, what the README ships
STATIC=1 python3 tools/build-all.py   # end-state stills, for layout proofs
python3 tools/validate.py             # must pass before committing
node .dev/proof.js                    # full-page composite, driven by README
```

Each builder parses its own output with `xml.etree` before returning, so a
malformed panel fails the build instead of shipping.

## motion.py

There is no JavaScript in this profile — all motion is SMIL. `motion.py` exists
so that motion is *designed* rather than copy-pasted: every primitive emits
`calcMode="spline"` with explicit `keySplines`, and every primitive is a no-op
that returns its end state when `STATIC=1`, so animated and static builds share
one source of truth.

### Curves

| name | cubic-bezier | feel |
|:--|:--|:--|
| `expo` | `0.16 1 0.30 1` | fast out, very long settle — the default entrance |
| `expo2` | `0.19 1 0.22 1` | snappier variant for small elements |
| `back` | `0.34 1.36 0.64 1` | overshoot, for things that "land" |
| `back2` | `0.22 1.28 0.36 1` | gentler overshoot |
| `soft` | `0.37 0 0.63 1` | symmetric ease-in-out, for loops |
| `soft2` | `0.25 0.46 0.45 0.94` | asymmetric, for irregular ambience |
| `anticip` | `0.60 0 0.35 1.4` | wind-up before travel |
| `lin` | `0 0 1 1` | only for fades that should not be noticed |

### Primitives

| call | what it does |
|:--|:--|
| `rise(inner, begin, dur, dist)` | fade + lift with an expo tail — the default entrance |
| `pop(inner, begin, dur, origin, overshoot)` | scale about a point (`translate`→`scale`→`translate`) |
| `wipe(inner, begin, dur, direction)` | clip reveal from any edge |
| `draw(d, begin, dur, stroke, width, length)` | self-drawing stroke via `stroke-dashoffset` |
| `type_on(x, y, text, width, begin, ...)` | discrete character reveal + soft caret |
| `float_y` / `drift_x` | endless eased translation (never settles) |
| `breathe(inner, begin, dur, lo, hi)` | opacity pulse for glows and status dots |
| `pulse_scale(inner, origin, ...)` | gentle scale loop about a pivot |
| `halo(cx, cy, r, color, ...)` | soft bloom that swells — torchlight, moon glow |
| `twinkle(x, y, ...)` | irregular 4-beat blink; uniform pulses read as mechanical |
| `sweep(x, y, w, h, begin, ...)` | raking light across a surface, clipped to it |
| `bob(inner, ...)` | character idle bob — "standing on a block, breathing" |
| `hop(inner, ..., height, origin)` | anticipation squash → eased arc → landing squash |
| `mote(x, y, ...)` | dust mote that lifts and fades |
| `bar_fill(x, y, w, h, frac, ...)` | XP/progress fill with gloss |
| `caret(x, y, w, h, ...)` | block caret with a soft decay instead of a hard cut |

Choreography rule of thumb: entrances are staggered by 60–110 ms, nothing
finishes before ~0.6 s, and every panel keeps at least one slow ambient loop so
it never looks frozen after the intro.

### Two traps worth remembering

* **Never hand-write a bare `<animateTransform type="scale">`.** SMIL scales
  about the SVG origin, so the element flies away. Use `pop()`/`pulse_scale()`,
  which bracket the scale in translates about a pivot.
* **A zero-width clip does not hide content in every renderer.** `type_on()`
  therefore gates its clip group with `visibility="hidden"` + a `<set>`, so
  nothing paints before its reveal time.

## logos.py

Brand marks are **not** hand-drawn. `logos.py` holds the official simple-icons
outlines (CC0-1.0) for all 26 skills, so a React slot is React's real glyph and a
Python slot is Python's. Draw one with:

```python
from logos import LOGOS
m = LOGOS["react"]          # {"title", "hex", "path"} on a 24×24 viewBox
# scale it: <g transform="translate(x y) scale(size/24)"><path d=... /></g>
```

## contributions.json

The contribution panel is real data, not a decorative mock. Refresh it with:

```bash
gh api graphql -f query='
query { user(login:"NamithRN") { contributionsCollection {
  contributionCalendar { totalContributions
    weeks { contributionDays { date contributionCount } } } } } }' \
  > tools/contributions.json
```

`build-contrib.py` scopes the terrain to the account's own lifetime
(`ACCOUNT_START`) rather than drawing a full year of unavoidable zeros.

## validate.py

Runs after a build and fails on anything that would break silently:

* `keyTimes`/`keySplines` length mismatches with `values`
* non-monotonic `keyTimes`, splines outside `[0,1]`, `NaN` values
* duplicate ids and dangling `url(#…)` references
* text wider than the panel (transform-aware, so nested `translate()` counts)
* copy defects — a string with no spaces, or a missing space after a full stop
  (catches the implicit-concatenation bug where two adjacent literals fuse into
  `"browser.no uploads"`)
