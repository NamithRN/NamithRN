"""The CRT frame is split across separate, independently clickable README images."""
from hashlib import sha256
from html import escape
import os

WIDTH = 960
GREEN = '#00ff00'
INK = '#001a06'
LINE = '#00a83a'
BODY = '#00bd43'
LABEL = '#44a85b'
WHITE = '#eaffea'
GOLD = '#ffd84d'
GLOW = 'url(#glow)'
STATIC = os.environ.get('STATIC') == '1'

DEFS = '''<filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
  <feGaussianBlur stdDeviation="2"/><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">
  <path d="M0 40V0H40" fill="none" stroke="#00ff00" opacity=".07"/>
</pattern>
<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse">
  <rect width="4" height="2" opacity=".28"/>
</pattern>'''

MOTION = '''.crt { animation: flicker 7s infinite }
@keyframes flicker { 0%,95%,98%,100% {opacity:1} 96% {opacity:.62} }
.pulse { animation: pulse 1.6s ease-in-out infinite }
@keyframes pulse { 0%,100% {opacity:.35} 50% {opacity:1} }
.blink { animation: blink 1s step-end infinite }
@keyframes blink { 50% {opacity:0} }'''


def attrs(options):
    return ''.join(f' {key.rstrip("_").replace("_", "-")}="{escape(str(value))}"'
                   for key, value in options.items() if value is not None)


def rect(x, y, w, h, fill, **options):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"'
            f'{attrs(options)}/>')


def text(x, y, value, fill=GREEN, size=13, *, glow=False, anchor='start', spacing=0, **options):
    # Lock the advance even on clients without Courier. This also keeps the
    # typewriter, progress bars and the right edges of cards on the same grid.
    advance = size * .6 + spacing
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
            f'textLength="{len(str(value)) * advance:g}" lengthAdjust="spacingAndGlyphs"'
            f'{attrs(dict(filter=GLOW if glow else None, letter_spacing=spacing or None, **options))}>'
            f'{escape(str(value))}</text>')


def box(x, y, w, h):
    return rect(x, y, w, h, INK, rx=4, stroke=LINE, stroke_opacity=.75)


def section(number, title, y):
    w = 72 + len(title) * 8
    return '\n'.join([
        rect(40, y - 11, w, 22, INK, rx=3, stroke=LINE),
        text(50, y + 4, f'[ {number:02} ]', size=12, glow=True),
        text(101, y + 4, title, WHITE, 12, glow=True),
        f'<path d="M{48 + w} {y}H908" stroke="{LINE}" stroke-dasharray="6 4" opacity=".55"/>',
        f'<path d="M917 {y-5}l5 5-5 5-5-5Z" fill="{GREEN}" filter="{GLOW}"/>',
    ])


class Panel:
    def __init__(self, name, height, alt, *, link=None, columns=1, column=0):
        self.name, self.height, self.alt = name, height, alt
        self.link, self.columns = link, columns
        self.width = WIDTH // columns
        self.left, self.right = column == 0, column == columns - 1
        self.defs = [DEFS]
        self.animations = [MOTION]
        self.body = []

    def add(self, *elements):
        self.body.extend(elements)

    def frame(self):
        w, h = self.width, self.height
        x = 12 if self.left else 0
        y = 12 if self.name == 'header' else 0
        grid_h = h - y - (12 if self.name == 'footer' else 0)
        layers = [rect(0, 0, w, h, '#000'),
                  rect(x, y, w - x - (12 if self.right else 0), grid_h, 'url(#grid)')]
        if self.columns == 1:
            if self.name == 'header':
                edge = f'M14 {h}V22Q14 14 22 14H938Q946 14 946 22V{h}'
            elif self.name == 'footer':
                edge = f'M14 0V{h-22}Q14 {h-14} 22 {h-14}H938Q946 {h-14} 946 {h-22}V0'
            else:
                edge = f'M14 0V{h}M946 0V{h}'
            rail = f'<path d="{edge}" stroke="{GREEN}" stroke-width="3" fill="none"/>'
        elif self.left or self.right:
            # A lone vertical path has a zero-width filter box. A rect keeps
            # the glow visible on the outer edges of partial-width links.
            rail = rect(12.5 if self.left else w - 15.5, 0, 3, h, GREEN)
        else:
            rail = None
        if rail:
            layers.append(f'<g class="crt" filter="{GLOW}">{rail}</g>')
        return '\n'.join(layers)

    def render(self):
        w, h = self.width, self.height
        # The underlying drawing is the finished, readable still. Only enable
        # animation in capable browsers whose users allow motion.
        motion = '' if STATIC else ('@media (prefers-reduced-motion: no-preference) {\n'
                                    + '\n'.join(self.animations) + '\n}')
        return '\n'.join([
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" aria-labelledby="title">',
            f'<title id="title">{escape(self.alt)}</title>', '<defs>', *self.defs, '</defs>',
            '<style>', 'text { font-family:"Courier New",Consolas,"DejaVu Sans Mono",monospace; '
            'font-weight:700; white-space:pre }', motion, '</style>',
            self.frame(), *self.body, rect(0, 0, w, h, 'url(#scan)'), '</svg>', '',
        ])

    def image(self, svg):
        version = sha256(svg.encode()).hexdigest()[:8]
        tag = (f'<img src="./assets/{self.name}.svg?v={version}" width="{100 // self.columns}%" '
               f'align="top" alt="{escape(self.alt)}">')
        return f'<a href="{escape(self.link)}">{tag}</a>' if self.link else tag
