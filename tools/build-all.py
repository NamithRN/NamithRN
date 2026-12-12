#!/usr/bin/env python3
"""Build the README and its local SVGs. Pass --refresh to update the GitHub snapshot."""
import argparse
import json
from pathlib import Path
import xml.etree.ElementTree as ET

from activity import SNAPSHOT, USER, fetch
from creeper import footer
from dungeon import dungeon
from panels import character, header, inventory, party, quests, skills

ROOT = Path(__file__).resolve().parents[1]


def build(data):
    files = {}

    def image(panel):
        svg = panel.render()
        ET.fromstring(svg)
        files[ROOT / 'assets' / f'{panel.name}.svg'] = svg
        return panel.image(svg)

    # Whitespace between anchors would wrap a 50% pair or a 25% group onto
    # another line. GitHub strips CSS from README HTML, so tile with widths.
    cards = [image(p) for p in quests(data)]
    if len(cards) % 2:
        raise ValueError('Quests must be paired to keep the terminal rails aligned.')
    files[ROOT / 'README.md'] = '\n'.join([
        '<p align="center">',
        '  ' + image(header()),
        '  ' + image(dungeon(data)),
        '  ' + image(inventory(data)),
        '<!-- QUESTS:START -->',
        *(a + b for a, b in zip(cards[::2], cards[1::2])),
        '<!-- QUESTS:END -->',
        '  ' + image(character()),
        '  ' + image(skills()),
        '<!-- CONNECT:START -->',
        ''.join(image(p) for p in party()),
        '<!-- CONNECT:END -->',
        '  ' + image(footer()),
        '</p>', '',
        '<div align="center">',
        f'  <img src="https://komarev.com/ghpvc/?username={USER}&amp;label=Profile%20Views'
        f'&amp;color=00FF00&amp;style=flat-square" alt="{USER} profile views">',
        '</div>', '',
    ])
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--refresh', action='store_true', help='query the public profile with gh')
    mode.add_argument('--check', action='store_true', help='check for stale outputs without writing')
    args = parser.parse_args()
    data = fetch() if args.refresh else json.loads(SNAPSHOT.read_text(encoding='utf-8'))
    files = build(data)
    if args.refresh:
        files[SNAPSHOT] = json.dumps(data, indent=2) + '\n'
    if args.check:
        stale = [p.name for p, content in files.items() if not p.is_file() or p.read_bytes() != content.encode()]
        if stale:
            raise SystemExit('Rebuild: ' + ', '.join(stale))
        print('README and SVGs match the generators.')
        return
    (ROOT / 'assets').mkdir(exist_ok=True)
    for path, content in files.items():
        path.write_bytes(content.encode())
    print(f'Built README and SVGs using public activity through {data["through"]}.')


if __name__ == '__main__':
    main()
