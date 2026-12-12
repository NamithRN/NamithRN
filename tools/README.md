# Building Namith’s profile

The README tiles local SVGs into one 960-unit CRT terminal. The layout follows
[vallabhatech’s profile](https://github.com/vallabhatech); the artwork, copy,
links and activity are generated here for NamithRN. The only remote image in
`README.md` is the Komarev profile-view counter.

From the repository root, using Python 3.9+ (no packages required):

```sh
python3 tools/build-all.py           # rebuild README.md and assets/ offline
python3 tools/build-all.py --check   # compare to the generators without writing
python3 tools/validate.py            # check layout, SVG references and README rows
```

To update the dated stats, run `python3 tools/build-all.py --refresh` with an
authenticated GitHub CLI. This reads public data via GraphQL, saves the compact
`activity.json` snapshot and rebuilds the profile. It does not push commits.
The dungeon uses the last 365 dates ending on the snapshot date, with Sunday
at the top of each column. The inventory shows the fraction of public non-fork
repositories containing each language, so the percentages need not sum to 100.

## What to edit

- `panels.py`: boot text, project selections and demo URLs (`QUESTS`), character
  sheet, skills (`GEAR`) and contact links (`CHANNELS`). Keep quests in pairs.
- `logos.py`: local 24×24 [Simple Icons](https://simpleicons.org/) paths (CC0).
  Java uses the v6 mark. `ON_BLACK` in `panels.py` sets contrasting colours.
- `dungeon.py`: night sky, day tiles, treasure thresholds, player and statistics.
- `creeper.py`: the closing animation uses the existing `creeper` sprite from
  `pixel.py`. A single loop synchronises the walk, charge, impact and debris.
- `terminal.py`: frame, text, scanlines and CSS animation support. The baseline
  drawing is a readable still, with motion enabled via `prefers-reduced-motion`.
- `build-all.py`: README assembly. Adjacent anchors have no whitespace so two
  half-width cards or four quarter-width buttons fit exactly. Each `?v=` is a
  hash of the SVG and changes only when that panel changes.

For still proofs use `STATIC=1 python3 tools/build-all.py`, then run the normal
build again before committing. Commit the snapshot, generated SVGs and README
alongside any generator changes.
