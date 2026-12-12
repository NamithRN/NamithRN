#!/usr/bin/env python3
"""Check SVG layout and the rows of independently linked images GitHub renders."""
from collections import Counter
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

from logos import LOGOS
from terminal import WIDTH

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
NS = '{http://www.w3.org/2000/svg}'


def check_text(root):
    width, height = float(root.get('width')), float(root.get('height'))
    parents = {child: parent for parent in root.iter() for child in parent}
    lines = {}
    for el in root.iter(NS + 'text'):
        value = el.text or ''
        x, y = float(el.get('x')), float(el.get('y'))
        length = float(el.get('textLength'))
        x -= length * {'start': 0, 'middle': .5, 'end': 1}[el.get('text-anchor', 'start')]
        node = el
        while node in parents:
            for dx, dy in re.findall(r'translate\(\s*(-?[\d.]+)[ ,]+(-?[\d.]+)\s*\)', node.get('transform', '')):
                x += float(dx)
                y += float(dy)
            node = parents[node]
        if x < 4 or x + length > width - 4 or y < float(el.get('font-size')) or y > height - 2:
            yield f'text outside panel: {value!r}'
        for left, right, other in lines.setdefault(y, []):
            if x < right and x + length > left:
                yield f'overlapping labels: {value!r} and {other!r}'
        lines[y].append((x, x + length, value))
        # Catch missing whitespace where two adjacent Python string literals
        # combine, but allow the filenames shown in the boot sequence.
        for suffix in re.findall(r'\b[a-z]{3,}\.([a-z]{2,})(?=\s|$)', value):
            if suffix not in {'app', 'com', 'dev', 'exe', 'js', 'json', 'md', 'py', 'svg', 'txt'}:
                yield f'check missing space after full stop: {value!r}'


def check_svg(path):
    raw = path.read_text(encoding='utf-8')
    root = ET.fromstring(raw)
    if not root.findtext(NS + 'title'):
        yield 'missing title'
    ids = Counter(el.get('id') for el in root.iter() if el.get('id'))
    for name, count in ids.items():
        if count != 1:
            yield f'duplicate id: {name}'
    for ref in re.findall(r'url\(([^)]+)\)|href="([^"]+)"', raw):
        target = ref[0] or ref[1]
        if not target.startswith('#') or target[1:] not in ids:
            yield f'non-local or missing reference: {target}'
    if path.name == 'skills.svg':
        actual = {i[5:] for i in ids if i.startswith('logo-')}
        if actual != LOGOS.keys():
            yield f'unexpected or missing logos: {sorted(actual ^ LOGOS.keys())}'
    styles = root.findtext(NS + 'style', '')
    keyframes = set(re.findall(r'@keyframes\s+([\w-]+)', styles))
    if keyframes and 'prefers-reduced-motion: no-preference' not in styles:
        yield 'animations missing reduced-motion guard'
    for name in set(re.findall(r'animation:\s*([\w-]+)', styles)) - keyframes:
        yield f'animation has no keyframes: {name}'
    yield from check_text(root)


class Images(HTMLParser):
    def __init__(self):
        super().__init__()
        self.link = None
        self.rows = {}

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if tag == 'a':
            self.link = attrs.get('href')
        if tag == 'img' and attrs['src'].startswith('./assets/'):
            self.rows.setdefault(self.getpos()[0], []).append((attrs, self.link))

    def handle_endtag(self, tag):
        if tag == 'a':
            self.link = None


def check_readme():
    raw = (ROOT / 'README.md').read_text(encoding='utf-8')
    parser = Images()
    parser.feed(raw)
    lines = raw.splitlines()
    seen = set()
    for line, row in parser.rows.items():
        if len(row) > 1 and lines[line - 1].count('</a><a ') != len(row) - 1:
            yield f'line {line}: adjacent links must have no whitespace'
        for attrs, link in row:
            src, _, version = attrs['src'].partition('?v=')
            path = ROOT / src
            if not path.is_file() or path in seen:
                yield f'missing or repeated image: {src}'
                continue
            seen.add(path)
            if version != sha256(path.read_bytes()).hexdigest()[:8]:
                yield f'stale image hash: {src}'
            if not attrs.get('alt') or attrs.get('align') != 'top':
                yield f'missing alt or top alignment: {src}'
            width = int(ET.parse(path).getroot().get('width'))
            if width * len(row) != WIDTH or attrs.get('width') != f'{100 // len(row)}%':
                yield f'images do not tile the row: {src}'
            if (len(row) > 1 or path.name == 'dungeon.svg') and not (link or '').startswith(('https://', 'mailto:')):
                yield f'missing destination: {src}'
    for path in set(ASSETS.glob('*.svg')) - seen:
        yield f'not referenced by the README: {path.name}'


def main(args):
    paths = list(map(Path, args)) if args else sorted(ASSETS.glob('*.svg'))
    errors = [f'{p.name}: {problem}' for p in paths for problem in check_svg(p)]
    if not args:
        errors.extend(check_readme())
    if errors:
        sys.exit('\n'.join(errors))
    print(f'PASS: {len(paths)} SVG panels' + ('' if args else ' and README layout'))


if __name__ == '__main__':
    main(sys.argv[1:])
