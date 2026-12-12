"""Map a real year of GitHub activity onto a seven-row dungeon."""
from datetime import date, timedelta
from random import Random

from activity import MONTHS, USER, short_date
from terminal import GLOW, GOLD, GREEN, LABEL, LINE, WHITE, Panel, box, rect, text

LEVELS = ('#0e5a22', '#16912f', '#22cc46', '#7dff8f')


def explore(p):
    p.defs.append('''<clipPath id="button"><rect x="690" y="10" width="230" height="32" rx="6"/></clipPath>
<linearGradient id="shine"><stop stop-color="#fff" stop-opacity="0"/>
  <stop offset=".5" stop-color="#fff" stop-opacity=".5"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<filter id="bloom" x="-35%" y="-100%" width="170%" height="300%"><feGaussianBlur stdDeviation="7"/></filter>''')
    p.animations.append('''.reflect { animation:glint 2.8s ease-in-out infinite }
@keyframes glint { 0% {transform:skewX(-20deg)} 60%,100% {transform:translateX(355px) skewX(-20deg)} }
.arrows { animation:nudge .9s ease-in-out infinite alternate }
@keyframes nudge { to {transform:translateX(5px)} }''')
    p.add(text(40, 30, '> ./explore --dungeon "my last 365 days"', size=15, glow=True),
          text(40, 50, '1 tile = 1 day  ·  dark stone = no activity  ·  brighter = more  ·  gold = best day', LABEL, 12),
          rect(690, 10, 230, 32, GREEN, rx=6, class_='pulse', filter='url(#bloom)'),
          rect(690, 10, 230, 32, '#003b0f', rx=6, stroke=GREEN, stroke_width=2),
          '<g clip-path="url(#button)">', rect(610, 10, 70, 32, 'url(#shine)', class_='reflect'), '</g>',
          text(708, 31, 'CLICK TO EXPLORE', WHITE, 15, spacing=1, glow=True),
          f'<path class="arrows" fill="{GREEN}" filter="{GLOW}" d="M886 19l9 7-9 7ZM896 19l9 7-9 7Z"/>')


def night_sky(p):
    p.defs.append('''<clipPath id="horizon"><rect x="17" y="56" width="926" height="84"/></clipPath>
<linearGradient id="sky" x2="0" y2="1"><stop stop-color="#00040a"/><stop offset="1" stop-color="#021a0c"/></linearGradient>
<radialGradient id="moon"><stop offset=".46" stop-color="#d9ffe0" stop-opacity=".4"/>
  <stop offset="1" stop-color="#d9ffe0" stop-opacity="0"/></radialGradient>''')
    p.animations.append('''.star { animation:twinkle 3s ease-in-out infinite }
@keyframes twinkle { 50% {opacity:.15} }
.comet { animation:shoot 9s linear infinite }
@keyframes shoot { 0% {opacity:0} 2% {opacity:1} 10%,100% {transform:translate(260px,46px);opacity:0} }
.airship { animation:sail 30s linear -10s infinite }
@keyframes sail { from {transform:translateX(-600px)} to {transform:translateX(450px)} }
.float { animation:bob 2s ease-in-out infinite alternate }
@keyframes bob { to {transform:translateY(-3px)} }''')
    p.add('<g clip-path="url(#horizon)">', rect(17, 56, 926, 84, 'url(#sky)'))
    rng = Random(42)
    for i in range(52):
        x, y = rng.randint(22, 937), rng.randint(61, 110)
        shape = (f'M{x-2} {y}h5v1h-5ZM{x} {y-2}h1v5h-1Z' if i % 6 == 0 else
                 f'M{x} {y}h{1+i%2}v{1+i%2}h-{1+i%2}Z')
        p.add(f'<path d="{shape}" fill="{WHITE if i % 3 else "#9fffb0"}" class="star" '
              f'style="animation-delay:-{rng.random()*3:.1f}s"/>')
    p.add('''<circle cx="853" cy="82" r="34" fill="url(#moon)"/>
<circle cx="853" cy="82" r="14" fill="#e8ffe8" filter="url(#glow)"/><circle cx="862" cy="77" r="11" fill="#00060c"/>
<path class="comet" d="M197 63l52 9-1 2Z" opacity="0" fill="url(#shine)"/>
<g transform="translate(540 80)"><g class="airship"><g class="float">
  <path d="M0 1l7 3-7 4Z" fill="#45aa53"/><rect x="4" width="34" height="10" rx="5" fill="#2c9141"/>
  <path fill="#89ec84" d="M9 2h24v2H9Z"/><path fill="#0c5a1e" d="M15 10h13v5H15Z"/>
  <path fill="#ffe87a" d="M18 11h2v2h-2ZM23 11h2v2h-2Z"/>
  <rect class="blink" x="38" y="4" width="2" height="2" fill="#ff6161"/>
</g></g></g>
<path d="M16 126Q128 109 252 124T504 127T738 123T944 130V141H16Z" fill="#031a0a" stroke="#007429"/>
<g stroke="#00852e" fill="#062b10">
  <path d="M87 118V86h4v4h4v-4h4v4h4v10h34V78h4v4h4v-4h5v40Z"/>
  <path d="M103 100v18m34-18v18m7-36V70"/>
</g>
<path d="M144 69l10 3-10 3Z" fill="#ffd84d"/>
<path class="pulse" d="M93 96h4v5h-4ZM142 89h4v5h-4Z" fill="#ffd84d"/>
<path d="M114 118v-8a6 6 0 0 1 12 0v8Z"/>
<path d="M317 141v-12a10 10 0 0 1 20 0v12" stroke="#007c32"/>
<path class="pulse" d="M308 118h3v6h-3Z" fill="#ffae2b" filter="url(#glow)"/>
<path d="M344 116v12" stroke="#105521" stroke-width="2"/>''',
          text(349, 124, 'DUNGEON ▼', LABEL, 10), '</g>')


TILES = '''<g id="wall">
  <rect width="14" height="14" fill="#0a1f0f"/><path d="M0 0h14v2H0Z" fill="#163a1e"/>
  <path stroke="#040f07" d="M0 7.5h14M6.5 2v5m-3 1v6m7-6v6"/>
</g>
<g id="loot"><path fill="#bf8015" d="M2 4h10v8H2Z"/><path fill="#ffd84d" d="M2 4h10v3H2Z"/>
  <path fill="#4e3200" d="M2 7h10v1H2Zm4-1h2v4H6Z"/></g>
<g id="player"><path fill="#fff" d="M5 1h4v4H5ZM3 6h8v2H3Zm2-1h4v6H5Zm-1 5h2v3H4Zm4 0h2v3H8Z"/>
  <path d="M11 3h1v7h-1Z" fill="#adffff"/></g>
<g id="torch"><path d="M6 5h2v8H6Z" fill="#905215"/><path d="M5 3h4v4H5Z" fill="#ffaf34"/></g>'''


def tile(name, x, y):
    return f'<use href="#{name}" x="{x}" y="{y}"/>'


def calendar(p, days, counts, best):
    p.defs.append(TILES)
    offset = (days[0].weekday() + 1) % 7  # GitHub weeks start on Sunday
    for row, label in ((1, 'Mon'), (3, 'Wed'), (5, 'Fri')):
        p.add(text(40, 167 + row * 16, label, LABEL, 12))
    last_label = 0
    positions = []
    for i, (day, count) in enumerate(zip(days, counts)):
        col, row = divmod(offset + i, 7)
        x, y = 76 + col * 16, 156 + row * 16
        positions.append((x, y))
        if (i == 0 or day.day == 1) and x - last_label >= 32 and x <= 902:
            p.add(text(x, 150, MONTHS[day.month - 1], LABEL, 12))
            last_label = x
        if count:
            level = sum(count >= threshold for threshold in (2, 4, 7))
            p.add(rect(x, y, 14, 14, LEVELS[level], filter=GLOW if level >= 2 else None))
            if level == 3:
                p.add(tile('loot', x, y))
        else:
            p.add(tile('wall', x, y))
            if (col, row) in {(4, 2), (12, 5), (19, 1), (20, 5), (28, 4), (37, 2), (44, 5)}:
                p.add(f'<g class="pulse" filter="{GLOW}">{tile("torch", x, y)}</g>')
    if counts[best]:
        x, y = positions[best]
        p.add(rect(x - 2, y - 2, 18, 18, 'none', stroke=GOLD, stroke_width=2,
                   filter=GLOW, class_='pulse'))

    # Walk the seven most recent cells, including the jump to the new week.
    # Keep the base transform on the parent so a still shows the latest date.
    x, y = positions[-1]
    steps = '\n'.join(f'  {i * 13}% {{transform:translate({px-x}px,{py-y}px)}}'
                      for i, (px, py) in enumerate(positions[-7:]))
    p.animations.append('.walk {animation:walk 4.2s step-end infinite}\n@keyframes walk {\n' + steps + '\n}')
    p.add(f'<g transform="translate({x} {y})"><g class="walk" filter="{GLOW}">',
          rect(0, 0, 14, 14, '#000', opacity=.55), tile('player', 0, 0), '</g></g>')

    p.add(text(76, 301, 'no activity', LABEL, 12), tile('wall', 166, 290),
          text(192, 301, 'few', LABEL, 12))
    for i, color in enumerate(LEVELS):
        p.add(rect(222 + i * 16, 290, 14, 14, color))
    p.add(tile('loot', 270, 290), text(296, 301, 'many (treasure)', LABEL, 12),
          tile('player', 446, 290), text(466, 301, 'me · walking the last week', LABEL, 12),
          rect(716, 290, 14, 14, 'none', stroke=GOLD, stroke_width=2), text(738, 301, 'best day', LABEL, 12))


def dungeon(data):
    end = date.fromisoformat(data['through'])
    days = [end - timedelta(days=i) for i in range(364, -1, -1)]
    counts = [data['contributions'].get(day.isoformat(), 0) for day in days]
    best = counts.index(max(counts))
    run = longest = 0
    for n in counts:
        run = run + 1 if n else 0
        longest = max(longest, run)
    active = sum(n > 0 for n in counts)
    total = sum(counts)
    p = Panel('dungeon', 400, f'Contribution dungeon: {total} contributions in the year ending {end}. '
              f'Best streak: {longest} days. Explore my repositories.',
              link=f'https://github.com/{USER}?tab=repositories')
    explore(p)
    night_sky(p)
    calendar(p, days, counts, best)
    stats = [('XP · contributions', total), ('STREAK · days in a row', f'{run} (best {longest})'),
             ('BEST DAY', f'{counts[best]} · {short_date(days[best])}' if total else '—'),
             (f'AS OF {short_date(end).upper()}, {end.year}', f'{active} active day' + ('s' if active != 1 else ''))]
    for i, (label, value) in enumerate(stats):
        x = 46 + i * 221
        size = min(22, 295 // len(str(value)))
        p.add(box(x, 324, 205, 62), text(x + 14, 344, label, LABEL, 12),
              text(x + 14, 372, value, size=size, glow=True))
    return p
