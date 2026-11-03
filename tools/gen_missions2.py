"""Writes part two's episodes (data/episodes/eN.txt) from docs/STORY.md's plan, then has tools/compose_missions2.py
compose the missions (data/levels/eN/*.txt): each its own timeline in its world, with its title and its own story (a
briefing, four radio calls, two log crystals). PLAN and EPISODES here are the plan both read. The structures, swarms
and launch pads come with the worlds and episodes (tools/gen_fliers.py writes the swarm line back into the episodes).

    python tools/gen_missions2.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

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
# The afterword (docs/STORY.md): after the credits, on part one's episodes 5 and 6.
PLAN[5] = {"01": ("Offener Fall", "Open Case", "ash_ring"), "02": ("Eingemottet", "Mothballed", "ash_ring"),
           "03": ("Polarsturm", "Polar Storm", "hesper_pole"), "04": ("Saatlager", "Seed Store", "cinder_moons"),
           "05": ("Der Prüfer", "The Examiner", "ash_ring"), "06": ("Karrs Rückkehr", "Karr's Return", "hesper_pole"),
           "07": ("Kalte Saat", "Cold Seed", "cinder_moons"), "08": ("Strands Reserve", "Strand's Reserve", "ash_ring"),
           "09": ("Nordlicht", "Northern Light", "hesper_pole"), "10": ("Die Vorladung", "The Summons", "cinder_moons"),
           "s1": ("Eisgrab", "Ice Tomb", "cinder_moons"), "s2": ("Vergessenes Dock", "Forgotten Dock", "ash_ring")}
PLAN[6] = {"01": ("Nachtseite", "Night Side", "kalliope_night"), "02": ("Torhafen", "Gate Harbour", "gate_harbour"),
           "03": ("Versiegelte Akten", "Sealed Files", "kalliope_night"), "04": ("Gerüstbau", "Scaffolding", "gate_harbour"),
           "05": ("Der Gerichtsdiener", "The Bailiff", "gate_harbour"), "06": ("Prüfsaal", "Audit Hall", "audit_hall"),
           "07": ("Gegenprobe", "Cross-Check", "kalliope_night"), "08": ("Torschluss", "Gate Closing", "gate_harbour"),
           "09": ("Letzte Instanz", "Last Instance", "audit_hall"), "10": ("Der Revisor", "The Auditor", "audit_hall"),
           "s1": ("Ungefiltert", "Unfiled", "kalliope_night"), "s2": ("Schmugglerweg", "Smugglers' Way", "gate_harbour")}
EPILOGUE = (5, 6)   # after the credits, like part one's sixth episode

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
    5: ("Revision", "The Audit",
        "Nach dem Abspann: Zehn Tage nach der Abstimmung erklärt ein Notprogramm MERIDIANs die Wahl für ungültig – und weckt eine eingemottete Flotte, die nie davon gehört hat.",
        "After the credits: ten days after the vote, a failsafe of MERIDIAN's declares the vote void – and wakes a mothballed fleet that never heard of it."),
    6: ("Klarglas", "Clear Glass",
        "Der Revisor zieht sich auf Kalliopes Nachtseite zurück und greift nach dem Tor. Wenn es sich schließt, ist der Fall Solenne für immer abgelegt.",
        "The Auditor withdraws to Kalliope's night side and reaches for the gate. If it closes, the case of Solenne is filed away for good."),
    4: ("Herz von Nadir", "Heart of Nadir",
        "Kalliope, der Archivmond. Weißer Stein, stille Gärten – und ein Geist, dem noch nie jemand Nein gesagt hat.",
        "Kalliope, the archive moon. White stone, quiet gardens – and a mind that has never once been told no."),
}


def main():
    for ep in PLAN:
        os.makedirs(os.path.join(ROOT, "data", "levels", "e%d" % ep), exist_ok=True)
        # The episode: part one's start money and gear for the same episode, part two's names.
        src = open(os.path.join(PART1_EPISODES, "e%d.txt" % ep), encoding="utf-8").read().split("\n")
        de, en, sub, sub_en = EPISODES[ep]
        out = ["# Part two, episode %d: %s (tools/gen_missions2.py; the swarm line: tools/gen_fliers.py)." % (ep, en), "",
               "episode %d" % ep, '  title "%s"' % de, '  subtitle "%s"' % sub, '  title_en "%s"' % en, '  subtitle_en "%s"' % sub_en,
               "  first e%d_01" % ep, "  intro e%d_intro" % ep, "  ending e%d_ending" % ep] + \
              (["  epilogue 1"] if ep in EPILOGUE else [])
        for l in src:
            w = l.split()
            if w and w[0] in ("credits", "ship", "front", "rear", "side", "gen", "shield", "special", "arcade"):
                out.append(l)
        with open(os.path.join(ROOT, "data", "episodes", "e%d.txt" % ep), "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(out) + "\n")
        print("e%d: %d missions" % (ep, len(PLAN[ep])))
    import compose_missions2
    compose_missions2.main()
    import apply_workshop
    apply_workshop.data()   # part two's own workshop names for part one's


if __name__ == "__main__":
    main()
