"""Final terminal row: animate the hand-drawn Creeper face from pixel.py."""
from math import cos, pi, sin
from random import Random

from pixel import sprite
from terminal import BODY, GOLD, WHITE, Panel, rect, text

# All effects share a single clock. The sprite vanishes at 70%, exactly when
# the impact and particles appear. No animation support => a centered still.
FINALE = '''.scene { --loop: 6.4s }
.approach { animation:approach var(--loop) linear infinite }
@keyframes approach {
  0% { opacity:0; transform:translate(-119px,12px) scale(.5) }
  5% { opacity:1; transform:translateX(-119px); animation-timing-function:steps(17) }
  39%,69.9% { opacity:1; transform:translateX(0) }
  70%,100% { opacity:0 }
}
.foot { animation:step .32s step-end infinite }
.foot.right { animation-delay:-.16s }
@keyframes step { 50% {transform:translateY(-1px)} }
.charge { animation:charge var(--loop) ease-in-out infinite }
@keyframes charge {
  0%,42% { transform:scale(1); filter:brightness(1) }
  49%,59% { transform:scale(1.08); filter:brightness(1.7) }
  54%,63% { transform:scale(1.03); filter:brightness(1) }
  69%,70% { transform:scale(1.19); filter:brightness(3) saturate(.2) }
}
.hiss { animation:hiss var(--loop) linear infinite }
@keyframes hiss { 0%,44%,70%,100% {opacity:0} 48%,69% {opacity:1} }
.impact { animation:impact var(--loop) ease-out infinite }
@keyframes impact {
  0%,70% { opacity:0; transform:scale(.1) }
  71% { opacity:1; transform:scale(.7) }
  75% { opacity:.9; transform:scale(1.2,1) }
  82%,100% { opacity:0; transform:scale(2.2,1.25) }
}
.debris { animation:scatter var(--loop) ease-out infinite }
@keyframes scatter {
  0%,70% { opacity:0; transform:scale(.1) }
  71% { opacity:1; transform:scale(1) }
  79% { opacity:1; transform:translate(var(--x),var(--y)) }
  94%,100% { opacity:0; transform:translate(var(--end-x),var(--end-y)) scale(.35) }
}'''


def footer():
    p = Panel('footer', 120, 'Final battle: a pixel Creeper charges a skeleton beneath falling sakura petals, then respawns.')
    p.animations.append(FINALE)
    p.add(text(40, 65, 'PID 1337 · SESSION ACTIVE', BODY, 14, glow=True),
          text(920, 65, 'press any key to continue_', BODY, 14, glow=True, anchor='end'),
          '<g class="scene" transform="translate(480 52)" shape-rendering="crispEdges">',
          '<g class="approach">', rect(-23, 36, 46, 3, '#005721'),
          '<g class="charge"><g transform="scale(3)">',
          # The negative coordinates put the face above the origin, leaving
          # the middle of the character as the pivot for the charge-up.
          sprite('creeper', -8, -14, 16, palette={'1': '#68e64d', 'k': '#020902'}),
          '<path fill="#acff79" d="M-4-13h8v1h-8ZM-6-11h3v1h-3ZM1-12h2v1H1Z"/>',
          '<path fill="#32b436" d="M5-11h1v8H5ZM-5-4h1v2h-1ZM2-3h3v1H2ZM-4-1h8v1h-8Z"/>',
          '<path fill="#40bf36" d="M-4 0h8v9h-8Z"/><path fill="#6eea54" d="M-4 1h3v3h-3ZM0 3h2v2H0ZM-3 6h3v2h-3Z"/>',
          '<path fill="#178035" d="M2 0h2v8H2ZM-1 2h1v1h-1ZM-3 4h2v2h-2Z"/>')
    for x, side in ((-6, 'left'), (1, 'right')):
        p.add(f'<g class="foot {side}">', rect(x, 8, 5, 4, '#138236'), rect(x, 8, 4, 2, '#78ed51'),
              rect(x, 11, 2, 1, '#041a0b'), rect(x + 3, 11, 2, 1, '#041a0b'), '</g>')
    p.add('</g></g></g>', text(40, -14, 'Sss...', GOLD, 14, opacity=0, class_='hiss'),
          '''<g class="impact" opacity="0" filter="url(#glow)">
  <path fill="#73fa47" d="M-11-37h22v10h16v16h11v22H27v16H11v10h-22V27h-16V11h-11v-22h11v-16h16Z"/>
  <path fill="#ffd84d" d="M-20-23h40v10h8v26h-8v10h-40V13h-8v-26h8Z"/>
  <path fill="#fff" d="M-7-29H7v19h12v5h40V5H19v5H7v19H-7V10h-12V5h-40V-5h40v-5h12Z"/>
</g>''')
    rng = Random(31)
    for i in range(38):
        angle = i * 2 * pi / 38
        dx = round(cos(angle) * rng.randint(65, 148))
        dy = round(sin(angle) * rng.randint(20, 43))
        size = rng.choice((4, 6, 8, 10))
        color = (WHITE, '#7ffc51', GOLD, '#20b647')[i % 4]
        path = (f'--x:{dx}px;--y:{dy}px;--end-x:{round(dx * 1.3)}px;'
                f'--end-y:{min(47, dy + rng.randint(12, 35))}px')
        p.add(rect(-size // 2, -size // 2, size, size, color, class_='debris', opacity=0, style=path))
    p.add('</g>')
    return p
