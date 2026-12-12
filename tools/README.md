# tools/

Every image in `assets/` is generated — nothing is hand-edited, so the whole
profile can be re-themed or re-worded in one pass.

| file | what it draws |
|:--|:--|
| `pixel.py` | 24 hand-drawn 16×16 Minecraft sprites + a 5×7 bitmap font |
| `mcui.py` | the panel toolkit: MC GUI chrome, section badges, animation library |
| `build-mc.py` | `header.svg` (title screen) + `dungeon.svg` (select world) |
| `build-inventory.py` | `inventory.svg` — 27-slot chest grid + hotbar + player card |
| `build-quests.py` | `quest-1..8.svg` — one card per project |
| `build-about.py` | `about.svg` — advancement cards + terminal |
| `build-connect.py` | `connect-1..4.svg` + `footer.svg` |
| `build-all.py` | rebuilds everything |

```bash
python3 tools/build-all.py            # animated SVGs, what the README ships
STATIC=1 python3 tools/build-all.py   # end-state stills, for layout proofs
```

Each builder parses its own output with `xml.etree` before returning, so a
malformed panel fails the build instead of shipping.
