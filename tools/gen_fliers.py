"""Writes the swarm fliers: four small kinds for every episode (a dart, a ring, a needle, a moth) in the episode's
colours, data/models/swarm.txt and data/enemies/swarm.txt, and the "swarm" line of every episode (data/episodes/eN.txt)
that sends them between the waves. Tyrian topped up its levels with random fliers; these do the same, so a mission
comes to 350-450 enemies. They are not in the kill ratio, pay a fifth of their score as credits and shoot rarely.

    python tools/gen_fliers.py

The models have been rebuilt by hand since: they are written only with --models (and then the old ones are back).
"""
import math
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# body, plate, glow, second glow, shot colour
PALETTES = {
    1: ("#14161e", "#26304a", "#60e8ff", "#b080ff", "#60e8ff"),
    2: ("#16141a", "#2e2a30", "#ffb040", "#ff60d0", "#ffb040"),
    3: ("#181214", "#33222a", "#ff4a30", "#ffd060", "#ff5a30"),
    4: ("#141220", "#2a2440", "#c070ff", "#ffd060", "#c070ff"),
    5: ("#5a5e64", "#2c3a52", "#a8c8ff", "#ff8a20", "#a8c8ff"),
    6: ("#ece8e0", "#b02a2a", "#ffd060", "#ff4040", "#ff4040"),
}
# The kinds' names in each episode (German, English).
NAMES = {
    1: [("Reifpfeil", "Rime Dart"), ("Frostring", "Frost Ring"), ("Kometennadel", "Comet Needle"), ("Schneemotte", "Snow Moth")],
    2: [("Dämmerpfeil", "Dusk Dart"), ("Glutring", "Glow Ring"), ("Staubnadel", "Dust Needle"), ("Lichtmotte", "Light Moth")],
    3: [("Schlackenpfeil", "Slag Dart"), ("Essenring", "Forge Ring"), ("Funkennadel", "Spark Needle"), ("Aschemotte", "Ash Moth")],
    4: [("Glyphenpfeil", "Glyph Dart"), ("Siegelring", "Seal Ring"), ("Tintennadel", "Ink Needle"), ("Archivmotte", "Archive Moth")],
    5: [("Reservepfeil", "Reserve Dart"), ("Frostflocke", "Frost Flake"), ("Meldenadel", "Dispatch Needle"), ("Polarband", "Polar Ribbon")],
    6: [("Aktenpfeil", "File Dart"), ("Stempelring", "Stamp Ring"), ("Federnadel", "Pen Needle"), ("Lampenfalter", "Lamp Moth")],
}
# The swarm is tougher in the later episodes, like the waves.
HP = {1: 6, 2: 9, 3: 13, 4: 18, 5: 24, 6: 30}


def dart(b, p, g, g2):
    return ["hull len=20 wid=7 hgt=4 shape=dart color=%s" % b, "wing span=10 root=10 tip=3 sweep=7 z=3 thick=1 color=%s stripe=%s" % (p, g),
            "engine r=1.6 len=4 z=9 glow=%s color=%s" % (g2, b), "light r=0.9 y=2 z=-4 color=%s" % g]


def ring(b, p, g, g2):
    return ["ring r=8 thick=1.6 seg=14 color=%s group=spin spin=260" % p, "sphere r=4 color=%s" % b, "light r=1.6 y=2 color=%s" % g] + \
        [("light r=0.8 x=%g z=%g color=%s group=spin" % (x, z, g2)) for x, z in ((8, 0), (-8, 0), (0, 8), (0, -8))]


def needle(b, p, g, g2):
    return ["hull len=26 wid=4 hgt=3.5 shape=needle color=%s" % b, "fin h=4 root=8 tip=2 sweep=4 z=6 thick=0.8 color=%s" % p,
            "wing span=6 root=8 tip=1 sweep=6 z=6 thick=0.8 color=%s" % p, "engine r=1.2 len=3 z=12 glow=%s color=%s" % (g, b)]


def moth(b, p, g, g2):
    return ["hull len=12 wid=8 hgt=5 shape=blob color=%s" % b, "wing span=14 root=12 tip=8 sweep=-2 z=0 thick=0.8 color=%s stripe=%s" % (p, g2),
            "light r=1.2 y=3 color=%s" % g, "light r=0.7 x=10 z=2 y=1 color=%s" % g2]


# The afterword's own shapes (episodes 5 and 6), one for each of the four roles.
def wrapdart(b, p, g, g2):
    return ["hull len=20 wid=8 hgt=4 shape=wedge color=%s" % b, "box w=7 h=2 d=10 y=2 color=%s" % p,
            "box w=8 h=0.5 d=1 y=3.2 z=-2 color=%s emit=0.5" % g2, "engine r=1.6 len=4 z=9 glow=%s color=%s" % (g2, b)]


def flake(b, p, g, g2):
    return ["disc r=3 h=1.5 seg=6 color=%s emit=0.5 group=spin spin=180" % g] +         [("box w=1.2 h=1 d=10 x=%g z=%g rot=%g color=%s emit=0.6 group=spin" % (5 * math.sin(a), -5 * math.cos(a), math.degrees(a), g))
         for a in [i * 1.0472 for i in range(6)]]


def dispatch(b, p, g, g2):
    return ["hull len=24 wid=5 hgt=3 shape=arrow color=%s" % b, "box w=0.8 h=0.8 d=20 y=1.8 color=%s emit=0.6" % g2,
            "engine r=1.2 len=3 z=11 glow=%s color=%s" % (g2, b)]


def ribbon(b, p, g, g2):
    return ["plate pts=\"-10,-2;10,-6;9,2;-11,5\" thick=0.6 color=%s emit=0.7" % g, "plate pts=\"-8,4;9,1;8,7;-9,9\" thick=0.6 y=-0.5 color=%s emit=0.5" % p,
            "light r=1 color=#ffffff"]


def filedart(b, p, g, g2):
    return ["box w=10 h=1 d=16 color=%s" % b, "box w=10 h=1.2 d=3 z=-5 y=0.4 color=%s" % p, "light r=0.8 y=1 z=4 color=%s" % g]


def stampring(b, p, g, g2):
    return ["disc r=7 h=2 seg=14 color=%s group=spin spin=220" % p, "disc r=4 h=2.4 seg=14 color=%s" % b,
            "box w=4 h=0.6 d=0.8 y=1.4 color=%s emit=0.7" % g, "box w=0.8 h=0.6 d=4 y=1.4 color=%s emit=0.7" % g]


def pen(b, p, g, g2):
    return ["hull len=24 wid=3.5 hgt=3.5 shape=needle color=%s" % b, "cone r=1.6 len=5 z=-13 color=%s" % g,
            "box w=0.6 h=4 d=6 y=2 z=4 color=%s" % p]


def lampmoth(b, p, g, g2):
    return ["sphere r=3 color=%s emit=0.9" % g, "wing span=12 root=8 tip=6 sweep=-2 thick=0.6 dihedral=6 color=%s stripe=%s" % (b, g2),
            "cone r=2 len=3 y=3 pitch=-90 color=%s" % p]


OWN = {5: [wrapdart, flake, dispatch, ribbon], 6: [filedart, stampring, pen, lampmoth]}

# kind: (builder, path, speed, fire line or None)
KINDS = [
    (dart, "swoop cx=360 cy=320 dur=4.5", 240, "fire aimed every=4.0 delay=1.5 speed=210 bullet=needle color=%s cap=1 diff=3"),
    (ring, "sine amp=70 freq=0.5", 170, "fire ring n=4 every=5.0 delay=2.2 speed=130 bullet=orb color=%s cap=1 diff=4"),
    (needle, "dive turn=70", 300, None),
    (moth, "zigzag amp=90 freq=0.7", 190, "fire aimed every=4.5 delay=2.0 speed=180 bullet=orb color=%s cap=1 diff=3"),
]
SUFFIX = ["sdart", "sring", "sneedle", "smoth"]

models, enemies, swarm = [], [], {}
for ep in range(1, 7):
    b, p, g, g2, shot = PALETTES[ep]
    swarm[ep] = []
    for k, (build, path, speed, fire) in enumerate(KINDS):
        build = OWN.get(ep, [build] * 4)[k] if ep in OWN else build
        name = "e%d_%s" % (ep, SUFFIX[k])
        de, en = NAMES[ep][k]
        swarm[ep].append(name)
        models += ["", "# %s (%s): a swarm flier of episode %d." % (de, en, ep), "model " + name] + ["  part " + x for x in build(b, p, g, g2)]
        hp = HP[ep] * (1.4 if k == 1 else 0.8 if k == 2 else 1.0)
        enemies += ["", "enemy " + name, '  title "%s"' % de, '  title_en "%s"' % en, "  model " + name, "  swarm 1", "  worth 0.2",
                    "  hp %g" % round(hp, 1), "  radius %d" % (11 if k == 1 else 9), "  score %d" % (8 + 4 * ep), "  speed %d" % speed,
                    "  path " + path, "  face %s" % ("spin" if k == 1 else "move")] + \
            (["  " + fire % shot] if fire else []) + ["  drop power 0.01 mode=arcade", "  explode small", "  contact 8"]

if "--models" in sys.argv:
    with open(os.path.join(ROOT, "data", "models", "swarm.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("# The swarm fliers, four kinds for every episode. Written by tools/gen_fliers.py.\n")
        f.write("\n".join(models) + "\n")
with open(os.path.join(ROOT, "data", "enemies", "swarm.txt"), "w", encoding="utf-8", newline="\n") as f:
    f.write("# The swarm fliers (swarm 1: not in the kill ratio; worth: the share of the score paid as credits). They come in\n"
            "# squads between the waves, by the episodes' \"swarm\" lines. Written by tools/gen_fliers.py.\n")
    f.write("\n".join(enemies) + "\n")

# Every episode: a squad of 3-6 about every 3.6 s while no boss holds the field (the first two a little less often:
# the pilots start there with the prototype's single gun).
EVERY = {1: 4.6, 2: 4.0, 3: 3.6, 4: 3.6, 5: 3.6, 6: 3.6}
for ep in range(1, 7):
    path = os.path.join(ROOT, "data", "episodes", "e%d.txt" % ep)
    if not os.path.exists(path):
        continue
    s = open(path, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in s else "\n"
    s = re.sub(r"\r?\n  swarm [^\r\n]*", "", s)
    s = re.sub(r"(\r?\n  ending [^\r\n]*)", r"\1" + nl + "  swarm every=%g group=6 " % EVERY[ep] + "" + " ".join(swarm[ep]), s, count=1)
    open(path, "w", encoding="utf-8", newline="").write(s)
print("swarm fliers:", sum(len(v) for v in swarm.values()))
