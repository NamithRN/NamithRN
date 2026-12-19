"""The boot sequence, inventory, project links, character sheet, gear and party."""
from collections import Counter
from datetime import date
from textwrap import wrap

from activity import USER, short_date
from logos import LOGOS
from terminal import BODY, GLOW, GOLD, GREEN, LABEL, LINE, WHITE, Panel, box, rect, section, text

ROLE = 'Developer, Singer & Instrumentalist'


def header():
    p = Panel('header', 320, f'Namith RN — {ROLE} from Kerala, India. A sakura-lit katana duel: Creeper versus skeleton.')
    p.animations.append('''.petal { transform-box:fill-box; transform-origin:center; animation:fall 7s ease-in-out infinite }
    .petal:nth-of-type(2n) { animation-delay:-3s }
    @keyframes fall { 0% { transform:translateY(-18px) rotate(0); opacity:0 } 20%,80% {opacity:.9} 100% {transform:translateY(170px) rotate(240deg);opacity:0} }
    .blade { animation:draw 4s ease-in-out infinite; transform-origin:760px 206px }
    @keyframes draw { 0%,25%,100% {transform:rotate(-8deg)} 45%,68% {transform:rotate(4deg)} }''')
    p.add('<g class="crt" filter="url(#glow)">',
          f'<path d="M14 58H946" stroke="{GREEN}" stroke-width="2" opacity=".6"/>')
    p.add('<defs><radialGradient id="moon"><stop stop-color="#ffe4ef"/><stop offset="1" stop-color="#e98aad" stop-opacity=".08"/></radialGradient></defs>',
          '<circle cx="820" cy="135" r="82" fill="url(#moon)"/>')
    for i, (x, y) in enumerate(((720,92),(865,84),(790,175),(904,150),(685,188),(850,220),(750,235))):
        p.add(f'<path class="petal" style="animation-delay:-{i*.71:.2f}s" d="M{x} {y}q-8-10 2-15q10 5-2 15Z" fill="#ff9fbd" opacity=".8"/>')
    p.add('<g class="blade"><path d="M657 244L870 73Q891 59 887 72L680 258Z" fill="#fff0f5" stroke="#ffc6d8" stroke-width="3"/><path d="M650 246l22 19-12 13-24-21Z" fill="#b53e68"/><path d="M649 238l22 19" stroke="#ffd18a" stroke-width="5"/><path d="M635 276l-12 15" stroke="#ffd18a" stroke-width="7" stroke-linecap="round"/></g>',
          '<path d="M756 218q-9-18 3-25q15-7 21 7q-3 14-24 18m-12 7q-17-13-7-24q13-7 20 4" fill="#ffcada" opacity=".65"/>')
    for x in (40, 64, 88):
        fill = GREEN if x == 88 else 'none'
        p.add(f'<circle cx="{x}" cy="36" r="7" stroke="{GREEN}" stroke-width="2" fill="{fill}"/>')
    p.add(text(480, 42, f'{USER.upper()}://TERMINAL — v1.0', size=16, spacing=3, anchor='middle'),
          text(920, 42, '[ ONLINE ]', BODY, 14, anchor='end'), '</g>')

    # Each mask opens one monospaced cell per step. Without animations the
    # masks are full width, so the terminal never degrades to an empty screen.
    lines = [
        f'> ./{USER.lower()}.exe --boot',
        '[ OK ] Loading engine core ........ TypeScript / Python',
        '[ OK ] Mounting renderer .......... React / Next.js',
        '[ OK ] Spawning player ............ Namith RN',
        f'> {ROLE}',
    ]
    p.animations.append('''@keyframes type { from {transform:scaleX(0)} to {transform:scaleX(1)} }
    .type { transform-origin:40px 0; animation:type var(--time) steps(var(--chars)) var(--delay) both }
    @keyframes wait { from {opacity:0} to {opacity:1} }
    .cursor { animation:wait .01s var(--delay) backwards, blink 1s step-end var(--delay) infinite }''')
    delay = .12
    for i, line in enumerate(lines):
        y = 120 + i * 34
        duration = (.74, .64, .64, .62, 1.1)[i]
        width = len(line) * 11.4
        mask = rect(40, y - 24, round(width + 2, 1), 32, '#fff', class_='type',
                    style=f'--time:{duration}s;--chars:{len(line)};--delay:{delay:.2f}s')
        p.defs.append(f'<clipPath id="line{i}">{mask}</clipPath>')
        p.add(text(40, y, line, GREEN if line.startswith('>') else BODY, 19,
                   glow=True, clip_path=f'url(#line{i})'))
        delay += duration + .12
    p.add(rect(round(width + 46, 1), 236, 12, 24, GREEN, class_='cursor',
               style=f'--delay:{delay:.2f}s', filter=GLOW), section(1, 'DUNGEON', 296))
    return p


def inventory(data):
    repos = data['repos'].values()
    stars = sum(r['stars'] for r in repos)
    usage = Counter(lang for repo in repos for lang in repo['languages'])
    p = Panel('inventory', 400, f'Inventory: languages across {len(repos)} public repositories, '
              f'{stars} stars and GitHub stats as of {data["through"]}. Quest log: six featured projects.')
    p.add(section(2, 'INVENTORY', 22), text(40, 64, '> ./inventory --open', size=15, glow=True),
          text(920, 64, f'ADVENTURER SINCE {data["since"][:4]}', BODY, 12, anchor='end'),
          box(40, 82, 540, 226), text(54, 104, 'BACKPACK · share of public repos using each language', LABEL, 12))
    p.defs.append('<pattern id="ticks" x="230" width="27" height="10" patternUnits="userSpaceOnUse">'
                  '<rect width="1" height="10" opacity=".6"/></pattern>')
    p.animations.append('''@keyframes equip { from {transform:scaleX(0)} }
    .bar { transform-origin:230px 0; animation:equip .85s ease-out var(--delay) backwards }''')
    for i, (lang, count) in enumerate(usage.most_common(6)):
        y = 132 + i * 30
        ratio = count / len(repos)
        color = {'PowerShell': '#488bdb', 'CSS': '#9966d6'}.get(lang, data['colors'][lang])
        p.add(rect(54, y - 10, 20, 20, '#000', stroke=LINE),
              rect(58, y - 6, 12, 12, color, filter=GLOW), text(86, y + 5, lang),
              rect(230, y - 5, 270, 10, '#062b10'),
              rect(230, y - 5, round(270 * ratio, 2), 10, color, class_='bar', style=f'--delay:{i * .1:.1f}s'),
              rect(230, y - 5, 270, 10, 'url(#ticks)'),
              text(566, y + 5, f'{ratio:.1%}', BODY, anchor='end'))

    p.add(box(600, 82, 320, 226), text(614, 104, 'CHARACTER STATS', LABEL, 12))
    stats = [('GOLD · stars earned', f'★ {stars}'), ('QUESTS · public repos', len(repos)),
             ('PULL REQUESTS', data['pulls']), ('ISSUES OPENED', data['issues']),
             ('GUILDS · contributed to', data['guilds']), ('PARTY · followers', data['followers'])]
    for i, (label, value) in enumerate(stats):
        y = 137 + i * 30
        p.add(text(614, y, label, BODY), text(906, y + 2, value, size=20, anchor='end', glow=True))
    p.add(section(3, 'QUEST LOG', 342), text(40, 384, '> ./quests --pinned', size=15, glow=True),
          text(916, 384, 'click a quest to open it', BODY, 12, anchor='end'),
          f'<path class="blink" d="M926 377h10l-5 7Z" fill="{GREEN}"/>')
    return p


# Keep live demos where available; the repository key supplies the metadata.
QUESTS = [
    ('PaperFlow', 'PaperFlow', 'https://paperfloww.vercel.app/',
     'Create resumes, invoices and posters from 55+ templates. Preview and export PDFs in your browser without uploading files.'),
    ('Python-based-Raga-Detector', 'RagaDetector', 'https://raagamdetector.netlify.app/',
     'Sing into a microphone and identify the Carnatic raga in real time. Python listens for patterns in the melody.'),
    ('NEXA-ASSISTANT', 'NEXA', None,
     'A Python chat assistant with a conversational interface for models served through NVIDIA NIM.'),
    ('OpenVyapari', 'OpenVyapari', 'https://openvyapari.vercel.app/',
     'Manage stock, invoices and appointments in one place. Adapt the dashboard to a shop, clinic or restaurant.'),
    ('Folio', 'Folio', 'https://folio-two-beige.vercel.app/',
     'Build a portfolio from your GitHub projects. Edit a template, see changes live and export the finished site.'),
    ('AttendX', 'AttendX', None,
     'Take classroom attendance with face recognition. OpenCV processes images locally and a React dashboard shows the results.'),
]


def quests(data):
    for i, (repo, title, demo, description) in enumerate(QUESTS):
        meta = data['repos'][repo]
        last = date.fromisoformat(meta['pushed'])
        recent = (date.fromisoformat(data['through']) - last).days <= 30
        status, color, width = ('ACTIVE', GREEN, 68) if recent else ('IN PROGRESS', GOLD, 108)
        p = Panel(f'quest-{i+1}', 200, f'{title} — {description}', columns=2, column=i % 2,
                  link=demo or f'https://github.com/{USER}/{repo}')
        x = 56 if i % 2 == 0 else 32
        right = x + 392
        p.add(box(x - 16, 12, 424, 176), text(x, 36, f'◆ QUEST {i+1:02}', LABEL, 12),
              rect(right - width, 22, width, 20, 'none', rx=3, stroke=color),
              rect(right - width, 22, width, 20, color, rx=3, fill_opacity=.18, class_='pulse'),
              text(right - width // 2, 36, status, color, 12, anchor='middle'),
              text(x, 68, title, size=20, glow=True),
              rect(x, 78, 392, 1, LINE, opacity=.4))
        lines = wrap(description, 49)
        if len(lines) > 3:
            raise ValueError(f'{repo} needs a shorter quest description')
        for j, line in enumerate(lines):
            p.add(text(x, 96 + j * 18, line, BODY))
        lang = meta['languages'][0] if meta['languages'] else 'Web app'
        detail = f'★ {meta["stars"]}   forks {meta["forks"]}   played {short_date(last)}'
        p.add(rect(x, 163, 10, 10, data['colors'].get(lang, '#61dafb')),
              text(x + 16, 172, lang, size=12), text(x + 106, 172, detail, BODY, 12),
              text(right, 172, 'OPEN >>', size=12, glow=True, anchor='end'))
        yield p


def character():
    p = Panel('about', 368, 'Namith RN · Thiruvananthapuram, Kerala, India. I build web apps, sing '
              'Carnatic music and play the keyboard. Open to collaborations and internships.')
    p.add(section(4, 'CHARACTER', 24), text(40, 66, '> cat character.txt', size=15, glow=True),
          text(920, 66, f'PLAYER 1 · {USER.upper()}', BODY, 12, anchor='end'),
          box(40, 84, 520, 276), text(54, 106, 'CHARACTER SHEET', LABEL, 12))
    facts = [('NAME', f'Namith RN ({USER})'), ('CLASS', ROLE),
             ('ORIGIN', 'Thiruvananthapuram · Kerala, India'),
             ('SPECIALTY', 'Web apps, audio DSP and embedded systems')]
    for i, (label, value) in enumerate(facts):
        y = 132 + 31 * i
        p.add(text(54, y, label, LABEL, 12), text(150, y, value, glow=i < 2))
    p.add(rect(54, 259, 492, 1, LINE, opacity=.4),
          text(54, 279, 'I sing Carnatic music and play the keyboard. Could a computer', BODY),
          text(54, 301, 'recognise the raga I was singing? I built RagaDetector to', BODY),
          text(54, 323, 'find out, using Python and a microphone.', BODY),
          box(580, 84, 340, 276), text(594, 106, 'ACTIVE EFFECTS', LABEL, 12))
    effects = [
        ('+', 'BUILDING', 'PaperFlow, NEXA and tools for', 'musicians'),
        ('&', 'SEEKING PARTY', 'Open-source collaborations and', 'internships'),
        ('?', 'ASK ME ABOUT', 'React, FastAPI, computer vision,', 'Arduino and robotics'),
        ('!', 'ON REPEAT', 'Oru Kaathilola', 'Vettom (2004)'),
    ]
    for i, (symbol, label, first, second) in enumerate(effects):
        y = 130 + 58 * i
        p.add(text(594, y, f'[{symbol}]', GOLD, 12, glow=True), text(624, y, label, LABEL, 12),
              text(624, y + 17, first), text(624, y + 33, second))
    return p


GEAR = [
    ('CODE', ('typescript', 'python', 'javascript', 'html5', 'cpp', 'kotlin', 'java')),
    ('APPS', ('react', 'nextjs', 'tailwind', 'vite', 'flutter', 'node', 'fastapi')),
    ('TOOLS', ('postgres', 'mysql', 'docker', 'linux', 'git', 'github', 'neovim')),
    ('LAB', ('opencv', 'arduino', 'figma', 'blender', 'spotify')),
]
# The black or dark blue variants need their light-on-dark counterparts here.
ON_BLACK = {'nextjs': WHITE, 'github': WHITE, 'cpp': '#629ce0', 'python': '#ffda53',
            'java': '#ff994d', 'kotlin': '#ac80ff', 'flutter': '#50c9ff', 'mysql': '#55b4ed',
            'opencv': '#ad91ff', 'postgres': '#799fff', 'neovim': '#67d25d', 'vite': '#aa91ff'}


def skills():
    labels = [LOGOS[key]['title'] for _, row in GEAR for key in row]
    # The character sheet and this strip together occupy the 640px section.
    p = Panel('skills', 272, 'Equipped gear and skills: ' + ', '.join(labels) + '. Connect below.')
    p.add(box(40, 10, 880, 164), text(54, 32, 'EQUIPPED GEAR & SKILLS', LABEL, 12))
    for i, (category, row) in enumerate(GEAR):
        y = 57 + i * 32
        p.add(text(54, y + 5, category, LABEL, 12))
        # Spread the free space equally, not the chip widths: e.g. PostgreSQL
        # and C++ get the same amount of padding around their logos and names.
        free = 788 - 8 * (len(row) - 1) - sum(8 * len(LOGOS[k]['title']) for k in row)
        x = 118
        for j, key in enumerate(row):
            mark = LOGOS[key]
            label = mark['title']
            w = len(label) * 8 + free // len(row) + (j < free % len(row))
            pad = (w - len(label) * 8 - 24) // 2
            if pad < 4:
                raise ValueError(f'{category}: not enough space for logos')
            p.add(rect(x, y - 13, w, 26, '#000', rx=3, stroke=GREEN if i < 2 else LINE, stroke_opacity=.88),
                  f'<path id="logo-{key}" transform="translate({x+pad-1} {y-10}) scale(.83333)" '
                  f'fill="{ON_BLACK.get(key, mark["hex"])}" d="{mark["path"]}"/>',
                  text(x + pad + 24, y + 5, label, GREEN if i < 2 else BODY))
            x += w + 8
    p.add(section(5, 'PARTY', 211), text(40, 253, '> ./connect --party', size=15, glow=True),
          text(920, 253, 'pick a channel', BODY, 12, anchor='end'))
    return p


CHANNELS = [
    ('E', 'Email', 'mailto:namithrn1980@gmail.com'),
    ('I', 'Instagram', 'https://instagram.com/namith_rn'),
    ('W', 'Portfolio', 'https://namithrn.vercel.app/'),
    ('G', 'GitHub', f'https://github.com/{USER}'),
]


def party():
    for i, (key, label, url) in enumerate(CHANNELS):
        p = Panel(f'connect-{i+1}', 80, label, columns=4, column=i, link=url)
        x = 40 - 8 * i
        p.defs.append('<filter id="aura" x="-30%" y="-80%" width="160%" height="260%">'
                      '<feGaussianBlur stdDeviation="6"/></filter>')
        p.add(rect(x, 14, 184, 44, GREEN, rx=6, fill_opacity=.45, filter='url(#aura)',
                   class_='pulse', style=f'animation-delay:{i * .4:.1f}s'),
              rect(x, 14, 184, 44, '#002a0b', rx=6, stroke=GREEN, stroke_width=2),
              rect(x + 12, 24, 26, 24, '#000', rx=3, stroke=GREEN),
              rect(x + 12, 44, 26, 4, GREEN, opacity=.5),
              text(x + 25, 41, key, glow=True, anchor='middle'),
              text(x + 50, 41, label.upper(), WHITE, glow=True))
        yield p
