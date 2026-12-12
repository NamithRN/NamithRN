#!/usr/bin/env python3
"""tools/build-all.py — regenerate every SVG in assets/.

  python3 tools/build-all.py             animated (what the README ships)
  STATIC=1 python3 tools/build-all.py    end-state stills, for layout proofs
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import importlib

MODULES = [
    ("build-mc", "build_header + build_dungeon"),
    ("build-skills", "skills"),
    ("build-inventory", "inventory"),
    ("build-quests", "quest cards"),
    ("build-about", "advancements"),
    ("build-contrib", "adventure log"),
    ("build-nowplaying", "now playing"),
    ("build-connect", "connect buttons + footer"),
]


def load(name):
    """Import a dashed module filename (tools/build-mc.py) by path."""
    import importlib.util
    path = os.path.join(HERE, name + ".py")
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


if __name__ == "__main__":
    for mod, label in MODULES:
        m = load(mod)
        if mod == "build-mc":
            m.build_header()
            m.build_dungeon()
        elif mod == "build-quests":
            for i, pr in enumerate(m.PROJECTS):
                m.build_one(i, pr)
        elif mod == "build-connect":
            for args in m.CHANNELS:
                m.build_button(*args)
            m.build_footer()
        else:
            m.build()
    print("all panels rebuilt")
