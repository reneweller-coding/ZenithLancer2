"""Writes the swarm fliers: four small kinds for every episode (a dart, a ring, a needle, a moth) in the episode's
colours, data/models/swarm.txt and data/enemies/swarm.txt, and the "swarm" line of every episode (data/episodes/eN.txt)
that sends them between the waves. Tyrian topped up its levels with random fliers; these do the same, so a mission
comes to 350-450 enemies. They are not in the kill ratio, pay a fifth of their score as credits and shoot rarely.

    python tools/gen_fliers.py
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# body, plate, glow, second glow, shot colour
PALETTES = {
    1: ("#14161e", "#26304a", "#60e8ff", "#b080ff", "#60e8ff"),
    2: ("#16141a", "#2e2a30", "#ffb040", "#ff60d0", "#ffb040"),
    3: ("#181214", "#33222a", "#ff4a30", "#ffd060", "#ff5a30"),
    4: ("#141220", "#2a2440", "#c070ff", "#ffd060", "#c070ff"),
}
# The kinds' names in each episode (German, English).
NAMES = {
    1: [("Reifpfeil", "Rime Dart"), ("Frostring", "Frost Ring"), ("Kometennadel", "Comet Needle"), ("Schneemotte", "Snow Moth")],
    2: [("Dämmerpfeil", "Dusk Dart"), ("Glutring", "Glow Ring"), ("Staubnadel", "Dust Needle"), ("Lichtmotte", "Light Moth")],
    3: [("Schlackenpfeil", "Slag Dart"), ("Essenring", "Forge Ring"), ("Funkennadel", "Spark Needle"), ("Aschemotte", "Ash Moth")],
    4: [("Glyphenpfeil", "Glyph Dart"), ("Siegelring", "Seal Ring"), ("Tintennadel", "Ink Needle"), ("Archivmotte", "Archive Moth")],
}
# The swarm is tougher in the later episodes, like the waves.
HP = {1: 6, 2: 9, 3: 13, 4: 18}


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


# kind: (builder, path, speed, fire line or None)
KINDS = [
    (dart, "swoop cx=360 cy=320 dur=4.5", 240, "fire aimed every=4.0 delay=1.5 speed=210 bullet=needle color=%s cap=1 diff=3"),
    (ring, "sine amp=70 freq=0.5", 170, "fire ring n=4 every=5.0 delay=2.2 speed=130 bullet=orb color=%s cap=1 diff=4"),
    (needle, "dive turn=70", 300, None),
    (moth, "zigzag amp=90 freq=0.7", 190, "fire aimed every=4.5 delay=2.0 speed=180 bullet=orb color=%s cap=1 diff=3"),
]
SUFFIX = ["sdart", "sring", "sneedle", "smoth"]

models, enemies, swarm = [], [], {}
for ep in range(1, 5):
    b, p, g, g2, shot = PALETTES[ep]
    swarm[ep] = []
    for k, (build, path, speed, fire) in enumerate(KINDS):
        name = "e%d_%s" % (ep, SUFFIX[k])
        de, en = NAMES[ep][k]
        swarm[ep].append(name)
        models += ["", "# %s (%s): a swarm flier of episode %d." % (de, en, ep), "model " + name] + ["  part " + x for x in build(b, p, g, g2)]
        hp = HP[ep] * (1.4 if k == 1 else 0.8 if k == 2 else 1.0)
        enemies += ["", "enemy " + name, '  title "%s"' % de, '  title_en "%s"' % en, "  model " + name, "  swarm 1", "  worth 0.2",
                    "  hp %g" % round(hp, 1), "  radius %d" % (11 if k == 1 else 9), "  score %d" % (8 + 4 * ep), "  speed %d" % speed,
                    "  path " + path, "  face %s" % ("spin" if k == 1 else "move")] + \
            (["  " + fire % shot] if fire else []) + ["  drop power 0.01 mode=arcade", "  explode small", "  contact 8"]

with open(os.path.join(ROOT, "data", "models", "swarm.txt"), "w", encoding="utf-8", newline="\n") as f:
    f.write("# The swarm fliers, four kinds for every episode. Written by tools/gen_fliers.py.\n")
    f.write("\n".join(models) + "\n")
with open(os.path.join(ROOT, "data", "enemies", "swarm.txt"), "w", encoding="utf-8", newline="\n") as f:
    f.write("# The swarm fliers (swarm 1: not in the kill ratio; worth: the share of the score paid as credits). They come in\n"
            "# squads between the waves, by the episodes' \"swarm\" lines. Written by tools/gen_fliers.py.\n")
    f.write("\n".join(enemies) + "\n")

# Every episode: a squad of 3-6 about every 3.6 s while no boss holds the field (the first two a little less often:
# the pilots start there with the prototype's single gun).
EVERY = {1: 4.6, 2: 4.0, 3: 3.6, 4: 3.6}
for ep in range(1, 5):
    path = os.path.join(ROOT, "data", "episodes", "e%d.txt" % ep)
    s = open(path, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in s else "\n"
    s = re.sub(r"\r?\n  swarm [^\r\n]*", "", s)
    s = re.sub(r"(\r?\n  ending [^\r\n]*)", r"\1" + nl + "  swarm every=%g group=6 " % EVERY[ep] + "" + " ".join(swarm[ep]), s, count=1)
    open(path, "w", encoding="utf-8", newline="").write(s)
print("swarm fliers:", sum(len(v) for v in swarm.values()))
