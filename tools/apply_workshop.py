"""Puts the sequel's own workshop names (tools/workshop_map.json, written by gen_workshop2/3.py) in place of part one's
wherever the data name goods: the episodes' starting gear and the plans and gun drops in the missions. The mission
generators call it after they write; run it by hand after the workshop changes:

    python tools/apply_workshop.py          the data
    python tools/apply_workshop.py --src    also the few defaults the program names (once, after a new workshop)
"""
import glob
import json
import os
import re
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TOOLS)
GEAR = ("ship", "front", "rear", "side", "gen", "shield", "special")


def load():
    path = os.path.join(TOOLS, "workshop_map.json")
    return json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}


def data(m=None):
    m = m if m is not None else load()
    if not m:
        return 0
    changed = 0
    item = re.compile(r"\b(item2?)=(\S+)")
    for path in glob.glob(os.path.join(ROOT, "data", "episodes", "*.txt")) + glob.glob(os.path.join(ROOT, "data", "levels", "*", "*.txt")):
        text = open(path, encoding="utf-8").read()
        out = []
        for line in text.split("\n"):
            w = line.split()
            if w and w[0] in GEAR and line.startswith("  ") and "episodes" in path:
                line = "  " + " ".join([w[0]] + [m.get(x, x) for x in w[1:]])
            line = item.sub(lambda g: "%s=%s" % (g.group(1), m.get(g.group(2), g.group(2))), line)
            out.append(line)
        new = "\n".join(out)
        if new != text:
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(new)
            changed += 1
    return changed


def src(m=None):
    m = m if m is not None else load()
    fixes = {
        "src/Data.h": [('m_ship = "lancer"', 'm_ship = "%s"' % m["lancer"]), ('m_front = "pulse"', 'm_front = "%s"' % m["pulse"]),
                       ('m_gen = "cell"', 'm_gen = "%s"' % m["cell"]), ('m_shield = "veil"', 'm_shield = "%s"' % m["veil"])],
    }
    for f in ("src/AppPlay.cpp", "src/AppModes.cpp", "src/main.cpp"):
        fixes[f] = [('"tailgun"', '"%s"' % m["tailgun"]), ('"singularity"', '"%s"' % m["singularity"]),
                    ('"halo_s"', '"%s"' % m["halo_s"])]
    # The tests' gear (CMakeLists.txt: --loadout "front=name:lv,...").
    path = os.path.join(ROOT, "CMakeLists.txt")
    text = open(path, encoding="utf-8", newline="").read()
    sub = lambda g: g.group(1) + m.get(g.group(2), g.group(2))
    new = re.sub(r'--loadout "[^"]*"', lambda q: re.sub(r"([=,]|^)([a-z_0-9]+)(?=[:,\"]|$)", sub, q.group(0)), text)
    if new != text:
        open(path, "w", encoding="utf-8", newline="").write(new)
        print("names in CMakeLists.txt")
    for f, pairs in fixes.items():
        path = os.path.join(ROOT, f)
        text = open(path, encoding="utf-8", newline="").read()
        new = text
        for a, b in pairs:
            new = new.replace(a, b)
        if new != text:
            open(path, "w", encoding="utf-8", newline="").write(new)
            print("names in", f)


if __name__ == "__main__":
    print("data files changed:", data())
    if "--src" in sys.argv:
        src()
