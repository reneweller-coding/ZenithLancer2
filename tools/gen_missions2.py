"""Writes part two's missions and episodes (data/levels/eN/*.txt, data/episodes/eN.txt) from docs/STORY.md's plan and
part one's mission timelines (tools/part1/levels): each mission keeps the rhythm of the one it stands in for – its
waves, ground units, obstacles, boss and pickups at their times – mirrored (x, sides), with part two's enemies
(tools/gen_enemies2.py's table), its world, its title and its own story: a briefing, four radio calls, two log
crystals. The structures, swarms and launch pads come with the worlds and episodes.

    python tools/gen_missions2.py
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_enemies2 import T  # noqa: E402

PART1 = os.path.join(ROOT, "tools", "part1", "levels")
PART1_EPISODES = os.path.join(os.path.dirname(ROOT), "ZenithLancer", "data", "episodes")

# mission: (title, title_en, theme) - docs/STORY.md
PLAN = {
    1: {"01": ("Letztes Relais", "Last Relay", "rim_ice"), "02": ("Kometenspur", "Comet Trail", "comet_field"),
        "03": ("Horchposten Elf", "Listening Post Eleven", "relay"), "04": ("Schwarzes Glas", "Black Glass", "rim_ice"),
        "05": ("Der Kometenegel", "The Comet Leech", "comet_field"), "06": ("Krenns Fregatten", "Krenn's Frigates", "relay"),
        "07": ("Frostbrücke", "Frost Bridge", "rim_ice"), "08": ("Stilles Feld", "Silent Field", "comet_field"),
        "09": ("Vor dem Tor", "Before the Gate", "gate"), "10": ("Der Torhüter", "The Gatekeeper", "gate"),
        "s1": ("Eiskeller", "Ice Cellar", "rim_ice"), "s2": ("Erstes Signal", "First Signal", "comet_field")},
    2: {"01": ("Durch das Tor", "Through the Gate", "gate"), "02": ("Glutseite", "Ember Side", "hesper_day"),
        "03": ("Dämmerstadt", "Twilight City", "hesper_dusk"), "04": ("Nachtseite", "Night Side", "hesper_night"),
        "05": ("Der Inquisitor", "The Inquisitor", "hesper_dusk"), "06": ("Lichtlinie", "Line of Light", "hesper_dusk"),
        "07": ("Schlackenmeer", "Slag Sea", "hesper_day"), "08": ("Eiswerke", "Ice Works", "hesper_night"),
        "09": ("Die Wahl", "The Vote", "hesper_dusk"), "10": ("Die Terminatormaschine", "The Terminator Engine", "hesper_dusk"),
        "s1": ("Sonnenbunker", "Sun Bunker", "hesper_day"), "s2": ("Verlorene Linie", "Lost Line", "hesper_night")},
    3: {"01": ("Rote Tiefe", "Red Deep", "dwarf_bands"), "02": ("Schmiedestadt", "Forge City", "forge_city"),
        "03": ("Glasfluss", "Glass River", "blackglass"), "04": ("Mirows Labor", "Mirow's Lab", "forge_city"),
        "05": ("Das Schmiedeherz", "The Forge Heart", "forge_city"), "06": ("Sturmkrone", "Storm Crown", "dwarf_bands"),
        "07": ("Saatlinien", "Seed Lines", "blackglass"), "08": ("Schwarze Flotte", "Black Fleet", "dwarf_bands"),
        "09": ("Ringbruch", "Ring Break", "blackglass"), "10": ("Das Urteil", "The Verdict", "dwarf_bands"),
        "s1": ("Kalte Esse", "Cold Forge", "forge_city"), "s2": ("Mirows Grab", "Mirow's Grave", "blackglass")},
    4: {"01": ("Weiße Terrassen", "White Terraces", "archive"), "02": ("Der Garten", "The Garden", "garden"),
        "03": ("Aktenzeichen", "File Number", "archive"), "04": ("Glashaus", "Glasshouse", "garden"),
        "05": ("Der Archivar", "The Archivist", "archive"), "06": ("Schweigen", "Silence", "nadir_core"),
        "07": ("Letzte Akte", "Last File", "archive"), "08": ("Violettes Licht", "Violet Light", "nadir_core"),
        "09": ("Einspruch", "Objection", "nadir_core"), "10": ("MERIDIAN", "MERIDIAN", "nadir_core"),
        "s1": ("Gründerhalle", "Founders' Hall", "archive"), "s2": ("Mirows Garten", "Mirow's Garden", "garden")},
}
EPISODES = {
    1: ("Saumfrost", "Rimfrost",
        "Ein Jahr nach der Krone verstummen die Eisrelais am Rand des Systems, eins nach dem anderen. Dahinter: schwarzes Glas.",
        "A year after the Crown the ice relays at the system's edge fall silent, one after another. Beyond them: black glass."),
    2: ("Dämmerland", "Twilight Land",
        "Durch das Tor, zu einem Stern, der nicht leuchtet. Auf Hesperos leben Menschen zwischen Glut und Eis – unter MERIDIANs Obhut.",
        "Through the gate, to a star that does not shine. On Hesperos people live between fire and ice – in MERIDIAN's care."),
    3: ("Unterschmiede", "Underforge",
        "In den Stürmen des Braunen Zwergs wächst das Urgitter. Okonjo findet die Handschrift ihres Lehrers.",
        "In the brown dwarf's storms the Prime is grown. Okonjo finds her teacher's handwriting."),
    4: ("Herz von Nadir", "Heart of Nadir",
        "Kalliope, der Archivmond. Weißer Stein, stille Gärten – und ein Geist, dem noch nie jemand Nein gesagt hat.",
        "Kalliope, the archive moon. White stone, quiet gardens – and a mind that has never once been told no."),
}
MIRROR_KEYS = ("x", "cx")


def mirror(words):
    out = []
    for w in words:
        if "=" in w:
            k, v = w.split("=", 1)
            if k in MIRROR_KEYS:
                try:
                    w = "%s=%g" % (k, 720 - float(v))
                except ValueError:
                    pass
            elif k == "side" and v in ("1", "-1"):
                w = "side=%s" % ("-1" if v == "1" else "1")
            elif k == "mirror":
                pass
        out.append(w)
    return out


def convert(ep, key, cube_no):
    src = os.path.join(PART1, "e%d" % ep, "e%d_%s.txt" % (ep, key))
    lines = open(src, encoding="utf-8").read().split("\n")
    names = {"e%d_%s" % (ep, k): "e%d_%s" % (ep, v[0]) for k, v in T[ep].items()}
    title, title_en, theme = PLAN[ep][key]
    name = "e%d_%s" % (ep, key)
    head, events = [], []
    for l in lines:
        s = l.strip()
        if not s or s.startswith("#"):
            continue
        w = s.split()
        if w[0] == "level":
            continue
        if w[0] == "at":
            events.append(w)
            continue
        if w[0] in ("title", "title_en", "theme", "briefing", "debrief"):
            continue
        head.append("  " + s)
    out = ["# Part two, episode %d: %s (%s). From part one's %s (tools/gen_missions2.py)." % (ep, title, title_en, name), "",
           "level " + name, '  title "%s"' % title, '  title_en "%s"' % title_en, "  theme " + theme] + head + \
          ["  briefing %s_brief" % name, ""]
    texts = [e for e in events if e[2] == "text"]
    keep = set()
    if texts:
        n = len(texts)
        for i in range(min(4, n)):
            keep.add(id(texts[round(i * (n - 1) / 3) if n > 1 else 0]))
    r_no, cubes = 0, 0
    for e in events:
        t, what = e[1], e[2]
        rest = e[3:]
        if what == "theme":
            continue
        if what == "text":
            if id(e) not in keep:
                continue
            r_no += 1
            rest = ["%s_r%d" % (name, r_no)] + [x for x in rest[1:] if "=" in x]
        elif what in ("wave", "ground", "obstacle", "boss"):
            rest = [names.get(rest[0], rest[0])] + mirror(rest[1:])
            rest = [re.sub(r"^spawn=(\S+)", lambda m: "spawn=" + names.get(m.group(1), m.group(1)), x) for x in rest]
        elif what == "pickup":
            rest = mirror(rest)
            if rest[0] == "cube":
                cubes += 1
                if cubes > 2:
                    continue
                cube_no += 1
                rest = [x if not x.startswith("item=") else "item=e%d_c%02d" % (ep, cube_no) for x in rest]
        out.append("  at %-4s %s %s" % (t, what, " ".join(rest)))
    return "\n".join(out) + "\n", cube_no, r_no


def main():
    for ep in PLAN:
        os.makedirs(os.path.join(ROOT, "data", "levels", "e%d" % ep), exist_ok=True)
        cube_no = 0
        radio = {}
        for key in PLAN[ep]:
            text, cube_no, r = convert(ep, key, cube_no)
            radio[key] = r
            with open(os.path.join(ROOT, "data", "levels", "e%d" % ep, "e%d_%s.txt" % (ep, key)), "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
        # The episode: part one's start money and gear for the same episode, part two's names.
        src = open(os.path.join(PART1_EPISODES, "e%d.txt" % ep), encoding="utf-8").read().split("\n")
        de, en, sub, sub_en = EPISODES[ep]
        out = ["# Part two, episode %d: %s (tools/gen_missions2.py; the swarm line: tools/gen_fliers.py)." % (ep, en), "",
               "episode %d" % ep, '  title "%s"' % de, '  subtitle "%s"' % sub, '  title_en "%s"' % en, '  subtitle_en "%s"' % sub_en,
               "  first e%d_01" % ep, "  intro e%d_intro" % ep, "  ending e%d_ending" % ep]
        for l in src:
            w = l.split()
            if w and w[0] in ("credits", "ship", "front", "rear", "side", "gen", "shield", "special", "arcade"):
                out.append(l)
        with open(os.path.join(ROOT, "data", "episodes", "e%d.txt" % ep), "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(out) + "\n")
        print("e%d: %d missions, %d log crystals, radio %s" % (ep, len(PLAN[ep]), cube_no, " ".join("%s:%d" % kv for kv in radio.items())))


if __name__ == "__main__":
    main()
