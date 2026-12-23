"""Writes part two's enemies and their models: data/enemies/e1..e4.txt and data/models/e1..e4.txt.

Every enemy of an episode stands in for one of part one's (tools/part1/enemies, the same episode): it takes over its
place in the game (hp, radius, score, path, fire lines, drops, parts) and gets a new name, a new title, a new model
and the colours of its faction. So the second part keeps the first's tested difficulty for the workshop's gear while
everything looks and is called new. tools/gen_missions2.py uses the same table to turn part one's mission timelines
into part two's.

    python tools/gen_enemies2.py

The models of the bosses and their parts have builds of their own since version 1.3 (data/models/bosses.txt), and others were
rebuilt by hand: the models are written only with --models (and then the old ones are back).
"""
import math
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PART1 = os.path.join(ROOT, "tools", "part1", "enemies")

# The factions: body, plate, glow (lights, crystals), shot colours (first, second).
FACTION = {
    "prime_ice": ("#14161e", "#26304a", "#60e8ff", ("#60e8ff", "#b080ff")),
    "prime_amber": ("#16141a", "#2e2a30", "#ffb040", ("#ffb040", "#ff60d0")),
    "prime_red": ("#181214", "#33222a", "#ff4a30", ("#ff5a30", "#ff60d0")),
    "prime_violet": ("#141220", "#2a2440", "#c070ff", ("#c070ff", "#60f0ff")),
    "relay": ("#c8ccd4", "#7a8494", "#ff8030", ("#ff9040", "#60e8ff")),
    "fleet": ("#262a30", "#3c424c", "#ff3a40", ("#ff4050", "#ffd060")),
    "colony": ("#8a6a40", "#5a4630", "#ffc060", ("#ffc060", "#ff7040")),
    "forge": ("#3a2a24", "#5a3a2c", "#ff6020", ("#ff7030", "#ffd060")),
    "archive": ("#d8d4cc", "#9a948a", "#ffd060", ("#ffd060", "#c070ff")),
    # The afterword (episodes 5 and 6).
    "prime_cold": ("#121620", "#2c3a52", "#a8c8ff", ("#a8c8ff", "#c070ff")),
    "aurora": ("#16302a", "#2a5a4a", "#70ffb0", ("#70ffb0", "#60e8ff")),
    "reserve": ("#7a7e84", "#4a4e54", "#ff8a20", ("#ff8a20", "#ff4040")),
    "audit": ("#ece8e0", "#b02a2a", "#ffd060", ("#ff4040", "#ffd060")),
    "archive_night": ("#2a2830", "#4a4656", "#b080ff", ("#b080ff", "#ffd060")),
    "harbour": ("#9a8a6a", "#5a5040", "#ffb040", ("#ffb040", "#ff4040")),
}

# template -> (new name, title, title_en, faction, shape)
# shapes: mote dart wing spinner carrier skater hulk picket turret crawler kiln tower sledge hauler rock crystalrock
#         mine jelly gunship freighter bomber boat buoy reef  boss_* part
T = {
    1: {
        "mote": ("glint", "Glitzer", "Glint", "prime_ice", "mote"),
        "shard": ("needle", "Eisnadel", "Ice Needle", "prime_ice", "dart"),
        "latticewing": ("frostwing", "Frostschwinge", "Frost Wing", "prime_ice", "wing"),
        "weaver": ("spinner", "Glasspinner", "Glass Spinner", "prime_ice", "spinner"),
        "hivecarrier": ("broodshell", "Brutschale", "Brood Shell", "prime_ice", "carrier"),
        "skimmer": ("skater", "Eisläufer", "Ice Skater", "prime_ice", "skater"),
        "crane": ("relayhulk", "Relaiswrack", "Relay Hulk", "relay", "hulk"),
        "patrol": ("picket", "Relaiswächter", "Relay Picket", "relay", "picket"),
        "slagturret": ("frostturret", "Frostgeschütz", "Frost Turret", "relay", "turret"),
        "crawler": ("icecrawler", "Eiskriecher", "Ice Crawler", "prime_ice", "crawler"),
        "furnace": ("cryokiln", "Kälteofen", "Cryo Kiln", "relay", "kiln"),
        "flaretower": ("beacontower", "Funkfeuerturm", "Beacon Tower", "relay", "tower"),
        "orewagon": ("sledge", "Lastschlitten", "Sledge", "relay", "sledge"),
        "oreloco": ("icehauler", "Eisfrachter", "Ice Hauler", "relay", "hauler"),
        "slagrock": ("cometrock", "Kometenbrocken", "Comet Chunk", "prime_ice", "rock"),
        "dockwarden": ("relaywarden", "Relaiswächter Eins", "Relay Warden", "relay", "boss_station"),
        "dock_gun": ("relay_gun", "Relaisgeschütz", "Relay Gun", "relay", "part_gun"),
        "cindermaw": ("frostmaw", "Frostschlund", "Frost Maw", "prime_ice", "boss_maw"),
        "sandreaver": ("snowreaper", "Schneeschnitter", "Snow Reaper", "prime_ice", "boss_reaper"),
        "crucible": ("leech", "Kometenegel", "Comet Leech", "prime_ice", "boss_leech"),
        "crucible_arm": ("leech_tendril", "Saugarm", "Leech Tendril", "prime_ice", "part_tendril"),
        "frigate": ("listener", "Horchfregatte", "Listening Frigate", "relay", "boss_frigate"),
        "frigate_gun": ("listener_gun", "Horchgeschütz", "Listener Gun", "relay", "part_gun"),
        "magmawyrm": ("icewyrm", "Eiswurm", "Ice Wyrm", "prime_ice", "boss_wyrm"),
        "wyrm_segment": ("icewyrm_segment", "Eiswurmglied", "Ice Wyrm Segment", "prime_ice", "part_segment"),
        "warden": ("gatekeeper", "Der Torhüter", "The Gatekeeper", "prime_ice", "boss_gate"),
        "warden_maw": ("gate_lock", "Torschloss", "Gate Lock", "prime_ice", "part_core"),
        "warden_hammer": ("gate_clamp", "Torklammer", "Gate Clamp", "prime_ice", "part_clamp"),
        "oldsmelter": ("cellarkeeper", "Der Kellerwächter", "The Cellar Keeper", "relay", "boss_station"),
        "gardener": ("signalghost", "Signalgeist", "Signal Ghost", "prime_ice", "boss_ghost"),
    },
    2: {
        "mote": ("ember", "Glutfunke", "Ember Spark", "prime_amber", "mote"),
        "swallow": ("swift", "Dämmersegler", "Dusk Swift", "prime_amber", "wing"),
        "ray": ("dustray", "Staubrochen", "Dust Ray", "prime_amber", "wing"),
        "lancefish": ("lancer_b", "Schwarzer Pfeil", "Black Arrow", "fleet", "dart"),
        "jelly": ("lantern", "Glutlaterne", "Ember Lantern", "prime_amber", "jelly"),
        "harvester": ("reaper", "Lichtmäher", "Light Reaper", "prime_amber", "carrier"),
        "hydrofoil": ("buggy", "Kolonistenbuggy", "Colony Buggy", "colony", "sledge"),
        "buoy": ("pylon", "Messpylon", "Survey Pylon", "colony", "tower"),
        "reef": ("bastion", "Bastion", "Bastion", "fleet", "kiln"),
        "seamine": ("slagmine", "Schlackenmine", "Slag Mine", "prime_amber", "mine"),
        "floe": ("slagfloe", "Schlackenscholle", "Slag Floe", "colony", "rock"),
        "sentry": ("sentry", "Wachdrohne", "Sentry Drone", "fleet", "mote"),
        "interceptor": ("interceptor", "Abfangjäger", "Interceptor", "fleet", "picket"),
        "gunboat": ("tank", "Kettenpanzer", "Track Tank", "fleet", "crawler"),
        "frigate": ("corvette", "Korvette", "Corvette", "fleet", "gunship"),
        "bomber": ("bomber", "Bomber", "Bomber", "fleet", "bomber"),
        "freighter": ("ore_barge", "Erzbarke", "Ore Barge", "colony", "freighter"),
        "organ": ("inquisitor", "Der Inquisitor", "The Inquisitor", "fleet", "boss_gunship"),
        "organ_pipe": ("inquisitor_gun", "Richtgeschütz", "Judgement Gun", "fleet", "part_gun"),
        "mandat": ("edict", "Der Erlass", "The Edict", "fleet", "boss_frigate"),
        "mandat_turret": ("edict_turret", "Erlassbatterie", "Edict Battery", "fleet", "part_gun"),
        "leviathan": ("terminator", "Die Terminatormaschine", "The Terminator Engine", "colony", "boss_crawler"),
        "lev_deck": ("terminator_deck", "Mähwerk", "Harvester Deck", "colony", "part_clamp"),
        "lev_node": ("terminator_node", "Lichtsammler", "Light Collector", "prime_amber", "part_core"),
        "icebreaker": ("sunbreaker", "Sonnenbrecher", "Sunbreaker", "fleet", "boss_reaper"),
        "archivist": ("bunkerguard", "Bunkerwächter", "Bunker Guard", "colony", "boss_station"),
        "archive_lens": ("bunker_lens", "Wächterlinse", "Guard Lens", "colony", "part_core"),
        "stormreaper": ("linekeeper", "Hüter der Linie", "Keeper of the Line", "prime_amber", "boss_ghost"),
    },
    3: {
        "chip": ("cinder", "Zunder", "Cinder", "prime_red", "mote"),
        "mite": ("forgemite", "Schmiedemilbe", "Forge Mite", "prime_red", "dart"),
        "prospector": ("bellows", "Blasebalg", "Bellows", "forge", "spinner"),
        "mine": ("slagbomb", "Schlackenbombe", "Slag Bomb", "prime_red", "mine"),
        "shardwing": ("glasswing", "Glasschwinge", "Glass Wing", "prime_red", "wing"),
        "hunter": ("hunter", "Jäger der Flotte", "Fleet Hunter", "fleet", "picket"),
        "borer": ("ram", "Rammbock", "Battering Ram", "fleet", "bomber"),
        "tunneler": ("furnaceship", "Ofenschiff", "Furnace Ship", "forge", "freighter"),
        "hauler": ("cauldron", "Kesselträger", "Cauldron Carrier", "forge", "carrier"),
        "frigate": ("destroyer", "Zerstörer", "Destroyer", "fleet", "gunship"),
        "carrier": ("forgecarrier", "Schmiedeträger", "Forge Carrier", "prime_red", "carrier"),
        "pebble": ("ashrock", "Aschebrocken", "Ash Chunk", "forge", "rock"),
        "rock": ("glassrock", "Glasbrocken", "Glass Chunk", "prime_red", "crystalrock"),
        "hulk": ("forgehulk", "Schmiedewrack", "Forge Hulk", "forge", "hulk"),
        "ironrock": ("anvil", "Amboss", "Anvil", "forge", "rock"),
        "crystalrock": ("seedrock", "Saatkristall", "Seed Crystal", "prime_red", "crystalrock"),
        "drillturret": ("forgeturret", "Schmiedegeschütz", "Forge Turret", "forge", "turret"),
        "cutter": ("cutter", "Glasschneider", "Glass Cutter", "prime_red", "crawler"),
        "ore_titan": ("forgetitan", "Schmiedetitan", "Forge Titan", "forge", "boss_maw"),
        "tracker": ("stormhound", "Sturmhund", "Storm Hound", "fleet", "boss_reaper"),
        "queen": ("forgeheart", "Das Schmiedeherz", "The Forge Heart", "prime_red", "boss_heart"),
        "queen_jaw": ("forgeheart_valve", "Herzklappe", "Heart Valve", "prime_red", "part_clamp"),
        "queen_sac": ("forgeheart_crucible", "Glutkessel", "Ember Crucible", "prime_red", "part_core"),
        "whitethorn": ("ringanchor", "Ringanker", "Ring Anchor", "prime_red", "boss_gate"),
        "wt_gun": ("ringanchor_gun", "Ankergeschütz", "Anchor Gun", "prime_red", "part_gun"),
        "mind": ("verdict", "Das Urteil", "The Verdict", "fleet", "boss_flagship"),
        "mind_eye": ("verdict_battery", "Urteilsbatterie", "Verdict Battery", "fleet", "part_gun"),
        "mind_shard": ("verdict_bridge", "Brücke der Urteil", "Verdict Bridge", "fleet", "part_core"),
    },
    4: {
        "sporeling": ("mote", "Archivmotte", "Archive Moth", "archive", "mote"),
        "mothwing": ("quill", "Federkiel", "Quill Wing", "archive", "wing"),
        "lancefly": ("stylus", "Griffel", "Stylus", "archive", "dart"),
        "umbrella": ("seal", "Siegel", "Seal", "archive", "jelly"),
        "beetle": ("ledger", "Hauptbuch", "Ledger", "archive", "hulk"),
        "seedmine": ("inkmine", "Tintenmine", "Ink Mine", "prime_violet", "mine"),
        "broodmother": ("scriptorium", "Skriptorium", "Scriptorium", "archive", "carrier"),
        "sporepod": ("gardenpod", "Gartenkapsel", "Garden Pod", "archive", "kiln"),
        "thornvine": ("hedge", "Gartenhecke", "Garden Hedge", "prime_violet", "tower"),
        "crawler": ("gardener", "Gärtner", "Gardener", "archive", "crawler"),
        "riverray": ("violetray", "Violettrochen", "Violet Ray", "prime_violet", "wing"),
        "hivemite": ("glyph", "Glyphe", "Glyph", "prime_violet", "mote"),
        "shard": ("shard", "Glasglyphe", "Glass Glyph", "prime_violet", "dart"),
        "prism": ("prism", "Prisma", "Prism", "prime_violet", "spinner"),
        "latticeship": ("vault", "Gewölbeschiff", "Vault Ship", "prime_violet", "carrier"),
        "amberdart": ("blackdart", "Schwarzer Speer", "Black Spear", "fleet", "dart"),
        "amberwarden": ("warden", "Archivwache", "Archive Warden", "archive", "gunship"),
        "dirjet": ("jet", "Flottenjet", "Fleet Jet", "fleet", "picket"),
        "dirgunboat": ("gunboat", "Kanonenboot", "Gunboat", "fleet", "gunship"),
        "dirtank": ("tank", "Archivpanzer", "Archive Tank", "fleet", "crawler"),
        "dirflak": ("flak", "Flakturm", "Flak Tower", "fleet", "turret"),
        "dirfrigate": ("frigate", "Fregatte der Flotte", "Fleet Frigate", "fleet", "freighter"),
        "brandroder": ("archivist", "Der Archivar", "The Archivist", "archive", "boss_station"),
        "brand_turret": ("archivist_pen", "Federhalter", "Pen Holder", "archive", "part_gun"),
        "brand_sprayer": ("archivist_seal", "Archivsiegel", "Archive Seal", "archive", "part_core"),
        "thornmother": ("lastword", "Das Letzte Wort", "The Last Word", "fleet", "boss_flagship"),
        "thorn_arm": ("lastword_arm", "Schwenkbatterie", "Swing Battery", "fleet", "part_clamp"),
        "thorn_crown": ("lastword_bridge", "Kommandobrücke", "Command Bridge", "fleet", "part_core"),
        "tumor": ("foundersguard", "Gründerwache", "Founders' Guard", "archive", "boss_heart"),
        "tumor_node": ("foundersguard_node", "Wachknoten", "Guard Node", "archive", "part_core"),
        "diktat": ("meridian", "MERIDIAN", "MERIDIAN", "archive", "boss_meridian"),
        "diktat_battery": ("meridian_ring", "Ring der Ordnung", "Ring of Order", "prime_violet", "part_clamp"),
        "diktat_bow": ("meridian_seal", "Siegel der Gründer", "Founders' Seal", "archive", "part_gun"),
        "diktat_core": ("meridian_core", "Kern", "The Core", "prime_violet", "part_core"),
    },
}
T[5] = {
    "mote": ("rimefleck", "Reifflocke", "Rime Fleck", "prime_cold", "frostseed"),
    "shard": ("icicle", "Eiszapfen", "Icicle", "prime_cold", "rimewing"),
    "petal": ("aurorette", "Polarfunke", "Aurora Spark", "aurora", "auroraribbon"),
    "seedling": ("coldseed", "Kaltkeim", "Cold Germ", "prime_cold", "germ"),
    "spear": ("wrapped", "Eingemotteter", "Mothballed", "reserve", "wrapped"),
    "moth": ("polarveil", "Polarschleier", "Polar Veil", "aurora", "veil"),
    "prism": ("clerk", "Schreiber", "Clerk", "audit", "clerk"),
    "wisp": ("sealer", "Siegler", "Sealer", "audit", "sealdisc"),
    "weaver": ("balance", "Waage", "Balance", "audit", "scales"),
    "raider": ("tug", "Reserveschlepper", "Reserve Tug", "reserve", "tug"),
    "streak": ("runner", "Meldeboot", "Dispatch Boat", "reserve", "skiff"),
    "lantern": ("seedstore", "Saatspeicher", "Seed Store", "prime_cold", "seedvault"),
    "cantor": ("monitor", "Monitor", "Monitor", "reserve", "monitor"),
    "enforcer": ("gaveldrone", "Gerichtsdrohne", "Gavel Drone", "audit", "gavel"),
    "sail": ("lightsail", "Lichtsegel", "Light Sail", "aurora", "lightsail"),
    "spire": ("frostspire", "Frostturm", "Frost Spire", "prime_cold", "seedspire"),
    "node": ("relaymast", "Prüfmast", "Audit Mast", "audit", "sealtower"),
    "dockgun": ("dockgun", "Dockgeschütz", "Dock Gun", "reserve", "dockgun"),
    "crystal": ("mothhulk", "Eingemottetes Wrack", "Mothballed Hulk", "reserve", "frozenhulk"),
    "ringsmith": ("examiner", "Der Prüfer", "The Examiner", "audit", "boss_examiner"),
    "ringsmith_hand": ("examiner_pan", "Waagschale", "Scale Pan", "audit", "part_pan"),
    "citadel": ("dockfort", "Die Werftfestung", "The Dock Fortress", "reserve", "boss_dockfort"),
    "citadel_gun": ("dockfort_gun", "Festungsgeschütz", "Fortress Gun", "reserve", "part_gun"),
    "warden": ("polewarden", "Der Polwächter", "The Pole Warden", "audit", "boss_polewarden"),
    "warden_eye": ("polewarden_eye", "Polauge", "Pole Eye", "aurora", "part_core"),
    "curator": ("summons", "Die Vorladung", "The Summons", "reserve", "boss_summons"),
    "curator_petal": ("summons_battery", "Ladungsbatterie", "Writ Battery", "reserve", "part_gun"),
    "firstseed": ("frostgerm", "Der Frostkeim", "The Frost Germ", "prime_cold", "boss_frostgerm"),
}
T[6] = {
    "glimmer": ("filemote", "Aktenfunke", "File Spark", "audit", "filemote"),
    "splinter": ("staple", "Heftklammer", "Staple", "audit", "staple"),
    "jelly": ("nightlamp", "Nachtlampe", "Night Lamp", "archive_night", "nightlamp"),
    "hunter": ("rivetdrone", "Nietdrohne", "Rivet Drone", "harbour", "scaffold"),
    "reverb": ("cargoring", "Frachtring", "Cargo Ring", "harbour", "cargoring"),
    "shard": ("vaultstone", "Gewölbestein", "Vault Stone", "archive_night", "vaultblock"),
    "remnant": ("holdout", "Unbeugsamer", "Holdout", "reserve", "holdout"),
    "gunboat": ("writship", "Vollstrecker", "Enforcer Ship", "audit", "writship"),
    "platform": ("craneturret", "Krangeschütz", "Crane Gun", "harbour", "cranebot"),
    "mercy": ("bailiff", "Der Gerichtsdiener", "The Bailiff", "audit", "boss_bailiff"),
    "mercy_gun": ("bailiff_hammer", "Pfändhammer", "Distraint Hammer", "audit", "part_hammer"),
    "weaver": ("appeal", "Die Berufung", "The Appeal", "reserve", "boss_appeal"),
    "weaver_vane": ("appeal_mast", "Flaggenmast", "Flag Mast", "reserve", "part_mast"),
    "echo": ("auditor", "Der Revisor", "The Auditor", "audit", "boss_auditor"),
    "echo_shard": ("auditor_seal", "Siegel des Revisors", "Auditor's Seal", "audit", "part_seal"),
}
# Second variants in the afterword: the same place in the game (part one's enemy), a look and a bullet of their own;
# tools/compose_missions2.py gives each half of its template's waves.
ALT = {
    5: {"mote": ("frostspark", "Frostfunke", "Frost Spark", "prime_cold", "starflake"),
        "shard": ("glassdart", "Glaspfeil", "Glass Dart", "prime_cold", "splitdart"),
        "petal": ("aurorawisp", "Polarirrlicht", "Aurora Wisp", "aurora", "ribbonknot"),
        "seedling": ("frostbud", "Frostknospe", "Frost Bud", "prime_cold", "bud"),
        "spear": ("reservelance", "Reservelanze", "Reserve Lance", "reserve", "lance"),
        "moth": ("polemoth", "Polarmotte", "Pole Moth", "aurora", "mothwings"),
        "prism": ("notary", "Notar", "Notary", "audit", "notary"),
        "wisp": ("witness", "Zeuge", "Witness", "audit", "eye"),
        "weaver": ("arbiter", "Schlichter", "Arbiter", "audit", "arbiter"),
        "raider": ("lighter", "Leichter", "Lighter", "reserve", "lighter"),
        "streak": ("flareboat", "Leuchtboot", "Flare Boat", "reserve", "flareboat")},
    6: {"glimmer": ("indexcard", "Karteikarte", "Index Card", "audit", "card"),
        "splinter": ("clip", "Klammer", "Clip", "audit", "clip"),
        "jelly": ("vaultlamp", "Gewölbelampe", "Vault Lamp", "archive_night", "hanginglamp"),
        "hunter": ("welder", "Schweißdrohne", "Welder Drone", "harbour", "welder")},
}
ALT_BULLET = {"orb": "needle", "needle": "shard", "shard": "orb", "big": "ring", "ring": "big", "wave": "orb", "missile": "missile",
              "mine": "mine"}

# Part two's final mind is a step stronger than the flagship it stands in for.
HP_SCALE = {"e4_meridian": 1.3, "e4_meridian_core": 1.3}


def blocks(path):
    out = {}
    for blk in re.split(r"\n(?=enemy )", open(path, encoding="utf-8").read()):
        m = re.match(r"enemy (\S+)\n", blk)
        if m:
            out[m.group(1)] = [l for l in blk.split("\n")[1:] if l.startswith("  ")]
    return out


# ---------------------------------------------------------------------------------------------------- models
def H(r, n=0):
    """A stable pseudo-random number 0..1 from a name and an index (the same model every run)."""
    h = 2166136261
    for c in "%s/%d" % (r, n):
        h = ((h ^ ord(c)) * 16777619) & 0xffffffff
    return (h % 10007) / 10007.0


def around_spikes(L, n, length, color, z0):
    """n spikes in a ring around (0, z0), pointing outward (a maw's teeth, a leech's tendrils)."""
    return [("spike r=%g len=%g x=%g z=%g y=%g pitch=10 rot=%g color=%s mirror=0" % (L * 0.03, length, L * 0.22 * math.sin(a),
             z0 - L * 0.22 * math.cos(a), L * 0.08, math.degrees(a), color)) for a in [i * 2 * math.pi / n for i in range(n)]]


def build(name, shape, fac, radius):
    body, plate, glow, _ = FACTION[fac]
    prime = fac.startswith("prime")
    L = max(12.0, radius * 2.2)
    r = lambda k: H(name, k)
    p = []
    crys = lambda x, z, y, ln, rot, pitch=60: p.append(
        "crystal r=%g len=%g x=%g y=%g z=%g pitch=%g rot=%g color=%s emit=0.85" % (ln * 0.22, ln, x, y, z, pitch, rot, glow))
    if shape == "mote":
        p += ["sphere r=%g color=%s" % (L * 0.28, body), "ring r=%g thick=%g color=%s emit=0.7 group=spin spin=%d" % (L * 0.42, L * 0.06, glow, 200 + int(r(1) * 200))]
        if prime:
            crys(0, 0, L * 0.1, L * 0.6, 0, 90)
        else:
            p.append("light r=%g y=%g color=%s" % (L * 0.1, L * 0.2, glow))
    elif shape in ("dart", "picket"):
        p += ["hull len=%g wid=%g hgt=%g shape=%s color=%s" % (L, L * 0.32, L * 0.18, "needle" if prime else "dart", body),
              "wing span=%g root=%g tip=%g sweep=%g z=%g thick=%g color=%s stripe=%s" % (L * 0.42, L * 0.45, L * 0.12, L * 0.3, L * 0.12, L * 0.04, plate, glow),
              "engine r=%g len=%g z=%g glow=%s color=%s" % (L * 0.07, L * 0.18, L * 0.45, glow, body)]
        if shape == "picket":
            p.append("gun r=%g len=%g x=%g z=%g color=%s" % (L * 0.03, L * 0.35, L * 0.18, -L * 0.2, plate))
        if prime:
            crys(0, -L * 0.05, L * 0.1, L * 0.35, 0, 0)
    elif shape == "wing":
        p += ["hull len=%g wid=%g hgt=%g shape=%s color=%s" % (L * 0.7, L * 0.3, L * 0.16, "blob" if prime else "wedge", body),
              "wing span=%g root=%g tip=%g sweep=%g z=%g thick=%g color=%s stripe=%s" % (L * 0.65, L * 0.5, L * 0.2, -L * 0.05 if prime else L * 0.25, 0, L * 0.04, plate, glow),
              "light r=%g y=%g color=%s" % (L * 0.06, L * 0.12, glow)]
        if prime:
            crys(L * 0.45, 0, L * 0.05, L * 0.3, 90, 10)
            crys(-L * 0.45, 0, L * 0.05, L * 0.3, -90, 10)
    elif shape in ("spinner", "jelly"):
        p += ["disc r=%g h=%g seg=%d color=%s" % (L * 0.36, L * 0.12, 6 if prime else 12, body),
              "dome r=%g ry=%g y=%g color=%s emit=0.4" % (L * 0.24, L * 0.16, L * 0.1, glow)]
        if shape == "spinner":
            p += ["ring r=%g thick=%g y=%g color=%s emit=0.6 group=spin spin=120" % (L * 0.5, L * 0.04, L * 0.06, glow)]
            p += ["crystal r=%g len=%g x=%g y=%g rot=90 color=%s emit=0.8 group=spin" % (L * 0.05, L * 0.2, sx * L * 0.5, L * 0.06, glow) for sx in (-1, 1)]
        else:
            p += ["spike r=%g len=%g x=%g z=%g y=%g pitch=%g rot=%g color=%s mirror=0" % (L * 0.04, L * 0.4, L * 0.3 * math.sin(a), -L * 0.3 * math.cos(a), -L * 0.02, -30, math.degrees(a), plate)
                  for a in [i * math.pi / 3 for i in range(6)]]
    elif shape in ("carrier", "freighter", "gunship", "bomber", "hulk"):
        long_ = shape in ("freighter", "bomber")
        p += ["hull len=%g wid=%g hgt=%g shape=%s round=2 color=%s" % (L * (1.1 if long_ else 0.95), L * (0.45 if long_ else 0.7), L * 0.2, "hex" if shape in ("carrier", "hulk") else "box", body),
              "greeble n=%d w=%g d=%g y=%g size=%g seed=%d color=%s" % (12 + int(r(2) * 20), L * 0.5, L * 0.7, L * 0.1, L * 0.04, int(r(3) * 900), plate),
              "box w=%g h=%g d=%g y=%g z=%g color=%s" % (L * 0.25, L * 0.1, L * 0.3, L * 0.1, L * 0.2, plate)]
        p += ["engine r=%g len=%g x=%g z=%g glow=%s color=%s" % (L * 0.06, L * 0.15, L * 0.18, L * 0.5, glow, body)]
        if shape in ("gunship", "hulk"):
            p += ["gun r=%g len=%g x=%g y=%g z=%g color=%s" % (L * 0.03, L * 0.3, L * 0.28, L * 0.12, -L * 0.25, plate)]
        if shape == "carrier":
            p += ["box w=%g h=%g d=%g y=%g z=%g color=#101216" % (L * 0.3, L * 0.02, L * 0.4, L * 0.21, -L * 0.05),
                  "ring r=%g thick=%g y=%g color=%s emit=0.6" % (L * 0.3, L * 0.03, L * 0.22, glow)]
        if prime:
            for k in range(3):
                crys((r(10 + k) - 0.5) * L * 0.6, (r(20 + k) - 0.5) * L * 0.6, L * 0.15, L * 0.3, r(30 + k) * 360)
        else:
            p += ["light r=%g x=%g y=%g z=%g color=%s" % (L * 0.03, L * 0.3, L * 0.12, -L * 0.3, glow)]
    elif shape == "skater":
        p += ["hull len=%g wid=%g hgt=%g shape=arrow color=%s" % (L, L * 0.5, L * 0.15, body),
              "fin h=%g root=%g tip=%g sweep=%g z=%g thick=%g color=%s" % (L * 0.25, L * 0.4, L * 0.1, L * 0.2, L * 0.2, L * 0.03, plate),
              "engine r=%g len=%g x=%g z=%g glow=%s color=%s" % (L * 0.06, L * 0.15, L * 0.15, L * 0.45, glow, body)]
        crys(0, -L * 0.1, L * 0.12, L * 0.3, 0, 0)
    elif shape == "mine":
        p += ["sphere r=%g color=%s" % (L * 0.3, body), "light r=%g y=%g color=%s" % (L * 0.1, L * 0.25, glow)]
        p += ["spike r=%g len=%g x=%g z=%g pitch=%g rot=%g color=%s mirror=0" % (L * 0.05, L * 0.3, L * 0.25 * math.sin(a), -L * 0.25 * math.cos(a), 0, math.degrees(a), plate)
              for a in [i * math.pi / 3 for i in range(6)]]
    elif shape in ("rock", "crystalrock"):
        p += ["sphere r=%g rx=%g ry=%g rz=%g seg=7 color=%s noise=0.35" % (L * 0.45, L * 0.5, L * 0.35, L * 0.42, plate if not prime else body)]
        if shape == "crystalrock" or prime:
            for k in range(3):
                crys((r(40 + k) - 0.5) * L * 0.5, (r(50 + k) - 0.5) * L * 0.5, L * 0.2, L * 0.35, r(60 + k) * 360, 40)
    elif shape in ("turret", "kiln", "tower", "crawler", "sledge", "hauler"):
        if shape == "turret":
            p += ["disc r=%g h=%g seg=10 color=%s" % (L * 0.4, L * 0.12, plate), "box w=%g h=%g d=%g y=%g color=%s group=head pivot=0,0" % (L * 0.4, L * 0.15, L * 0.4, L * 0.12, body),
                  "gun r=%g len=%g x=%g y=%g z=%g color=%s group=head" % (L * 0.04, L * 0.45, L * 0.08, L * 0.2, -L * 0.3, plate),
                  "light r=%g y=%g color=%s group=head" % (L * 0.05, L * 0.3, glow)]
        elif shape == "kiln":
            p += ["box w=%g h=%g d=%g color=%s" % (L * 0.8, L * 0.25, L * 0.8, plate), "box w=%g h=%g d=%g y=%g taper=0.4 color=%s" % (L * 0.6, L * 0.25, L * 0.6, L * 0.25, body),
                  "disc r=%g h=%g y=%g seg=10 color=%s emit=0.7" % (L * 0.15, L * 0.05, L * 0.5, glow),
                  "gun r=%g len=%g x=%g y=%g z=%g color=%s group=head" % (L * 0.04, L * 0.35, L * 0.2, L * 0.35, -L * 0.2, plate)]
        elif shape == "tower":
            p += ["disc r=%g h=%g seg=8 color=%s" % (L * 0.3, L * 0.1, plate), "box w=%g h=%g d=%g taper=0.5 color=%s" % (L * 0.25, L * 0.9, L * 0.25, body),
                  "light r=%g y=%g color=%s" % (L * 0.1, L * 0.95, glow)]
            if prime:
                crys(0, 0, L * 0.6, L * 0.5, 0, 90)
        elif shape == "crawler":
            p += ["box w=%g h=%g d=%g y=%g color=%s" % (L * 0.6, L * 0.2, L * 0.85, L * 0.05, body),
                  "box w=%g h=%g d=%g x=%g color=#1a1c20 mirror=1" % (L * 0.14, L * 0.16, L * 0.9, L * 0.34),
                  "box w=%g h=%g d=%g y=%g color=%s group=head pivot=0,0" % (L * 0.35, L * 0.15, L * 0.35, L * 0.25, plate),
                  "gun r=%g len=%g y=%g z=%g color=%s group=head" % (L * 0.04, L * 0.45, L * 0.32, -L * 0.3, plate)]
            if prime:
                crys(0, L * 0.2, L * 0.3, L * 0.3, 0, 70)
        else:
            long_ = 1.4 if shape == "hauler" else 1.0
            p += ["box w=%g h=%g d=%g y=%g color=%s" % (L * 0.5, L * 0.25, L * 0.8 * long_, L * 0.05, body),
                  "box w=%g h=%g d=%g y=%g z=%g color=%s" % (L * 0.45, L * 0.2, L * 0.25, L * 0.3, -L * 0.3 * long_, plate),
                  "light r=%g y=%g z=%g x=%g color=%s mirror=1" % (L * 0.04, L * 0.2, -L * 0.42 * long_, L * 0.15, glow)]
            if shape == "hauler":
                p += ["gun r=%g len=%g y=%g z=%g color=%s group=head" % (L * 0.04, L * 0.3, L * 0.35, L * 0.1, plate)]
    elif shape.startswith("part_"):
        if shape == "part_gun":
            p += ["disc r=%g h=%g seg=10 color=%s" % (L * 0.35, L * 0.15, plate), "box w=%g h=%g d=%g y=%g color=%s" % (L * 0.3, L * 0.2, L * 0.35, L * 0.15, body),
                  "gun r=%g len=%g x=%g y=%g z=%g color=%s" % (L * 0.05, L * 0.5, L * 0.08, L * 0.25, -L * 0.3, plate), "light r=%g y=%g color=%s" % (L * 0.06, L * 0.36, glow)]
        elif shape == "part_core":
            p += ["sphere r=%g color=%s" % (L * 0.3, body), "dome r=%g ry=%g y=%g color=%s emit=0.85" % (L * 0.22, L * 0.18, L * 0.1, glow),
                  "ring r=%g thick=%g y=%g color=%s emit=0.6 group=spin spin=90" % (L * 0.38, L * 0.04, L * 0.1, glow)]
        elif shape in ("part_clamp", "part_tendril", "part_segment"):
            p += ["hull len=%g wid=%g hgt=%g shape=%s color=%s" % (L * 0.9, L * 0.45, L * 0.25, "blob" if prime else "box", body),
                  "box w=%g h=%g d=%g y=%g z=%g color=%s" % (L * 0.3, L * 0.15, L * 0.4, L * 0.15, -L * 0.2, plate), "light r=%g y=%g z=%g color=%s" % (L * 0.06, L * 0.25, -L * 0.35, glow)]
            if prime:
                crys(0, 0, L * 0.25, L * 0.4, r(70) * 360, 70)
    elif shape.startswith("boss_"):
        # A great ship or construct of its faction: a hull, a core, rings or crystals, guns, much detail.
        kinds = {"boss_station": "hex", "boss_frigate": "box", "boss_gunship": "wedge", "boss_flagship": "box", "boss_crawler": "box",
                 "boss_maw": "blob", "boss_reaper": "arrow", "boss_leech": "blob", "boss_wyrm": "cigar", "boss_gate": "hex",
                 "boss_ghost": "blob", "boss_heart": "hex", "boss_meridian": "hex"}
        hs = kinds.get(shape, "hex")
        p += ["hull len=%g wid=%g hgt=%g shape=%s round=3 color=%s" % (L * 1.0, L * (0.95 if hs in ("hex", "blob") else 0.6), L * 0.18, hs, body),
              "greeble n=%d w=%g d=%g y=%g size=%g seed=%d color=%s" % (50, L * 0.7, L * 0.8, L * 0.09, L * 0.035, int(r(4) * 900), plate),
              "box w=%g h=%g d=%g y=%g z=%g color=%s" % (L * 0.9, L * 0.06, L * 0.15, L * 0.05, -L * 0.2, plate),
              "disc r=%g h=%g y=%g seg=14 color=%s" % (L * 0.2, L * 0.08, L * 0.1, plate),
              "dome r=%g ry=%g y=%g seg=16 color=%s emit=0.85" % (L * 0.15, L * 0.09, L * 0.14, glow),
              "light r=%g y=%g color=%s" % (L * 0.035, L * 0.24, "#ffffff"),
              "engine r=%g len=%g x=%g z=%g glow=%s color=%s" % (L * 0.06, L * 0.12, L * 0.18, L * 0.5, glow, body),
              "ring r=%g thick=%g y=%g seg=24 color=%s emit=0.7 group=spin spin=%d" % (L * 0.32, L * 0.012, L * 0.22, glow, 30 + int(r(5) * 40))]
        if prime or shape in ("boss_gate", "boss_meridian", "boss_heart"):
            for k in range(5):
                crys((r(80 + k) - 0.5) * L * 0.7, (r(90 + k) - 0.5) * L * 0.7, L * 0.18, L * (0.18 + 0.12 * r(95 + k)), r(99 + k) * 360, 55)
        if shape == "boss_meridian":
            p += ["box w=%g h=%g d=%g y=%g taper=0.7 color=%s" % (L * 0.14, L * 0.5, L * 0.14, L * 0.15, body),
                  "box w=%g h=%g d=%g y=%g color=%s emit=1" % (L * 0.02, L * 0.42, L * 0.145, L * 0.18, glow),
                  "ring r=%g thick=%g y=%g seg=32 color=#ffd060 emit=0.8 group=spin spin=-20" % (L * 0.48, L * 0.01, L * 0.3)]
        if shape in ("boss_flagship", "boss_frigate", "boss_crawler"):
            p += ["light r=%g x=%g y=%g z=%g color=%s mirror=1" % (L * 0.02, L * 0.25, L * 0.12, z, glow) for z in (-L * 0.3, 0, L * 0.3)]
        if shape == "boss_crawler":
            p += ["box w=%g h=%g d=%g x=%g color=#1a1c20 mirror=1" % (L * 0.1, L * 0.12, L * 1.0, L * 0.38)]
        # Each kind of boss its own outline, so no two look alike.
        if shape == "boss_station":
            p += [("disc r=%g h=%g x=%g z=%g seg=8 color=%s" % (L * 0.07, L * 0.32, x, z, plate)) for x in (-L * 0.36, L * 0.36) for z in (-L * 0.32, L * 0.32)]
            p += [("light r=%g x=%g y=%g z=%g color=%s" % (L * 0.03, x, L * 0.34, z, glow)) for x in (-L * 0.36, L * 0.36) for z in (-L * 0.32, L * 0.32)]
            p += ["disc r=%g h=%g y=%g z=%g pitch=40 seg=16 color=%s group=spin spin=25" % (L * 0.16, L * 0.02, L * 0.3, L * 0.22, plate)]
        elif shape in ("boss_frigate", "boss_flagship"):
            decks = 3 if shape == "boss_flagship" else 2
            p += [("box w=%g h=%g d=%g y=%g z=%g color=%s" % (L * (0.5 - 0.1 * i), L * 0.07, L * (0.7 - 0.15 * i), L * (0.12 + 0.07 * i), L * 0.1, plate if i % 2 else body)) for i in range(decks)]
            p += ["box w=%g h=%g d=%g y=%g z=%g color=%s" % (L * 0.14, L * 0.12, L * 0.12, L * (0.12 + 0.07 * decks), L * 0.28, plate),
                  "light r=%g y=%g z=%g color=#ffffff" % (L * 0.02, L * (0.25 + 0.07 * decks), L * 0.28)]
            p += [("gun r=%g len=%g x=%g y=%g z=%g color=%s" % (L * 0.02, L * 0.22, L * 0.22, L * 0.14, z, plate)) for z in (-L * 0.25, -L * 0.05, L * 0.15)]
        elif shape == "boss_gunship":
            p += ["wing span=%g root=%g tip=%g sweep=%g z=%g thick=%g color=%s stripe=%s" % (L * 0.45, L * 0.5, L * 0.15, L * 0.25, L * 0.05, L * 0.03, plate, glow),
                  "gun r=%g len=%g x=%g y=%g z=%g color=%s" % (L * 0.05, L * 0.55, L * 0.3, L * 0.08, -L * 0.25, plate)]
        elif shape == "boss_crawler":
            p += ["box w=%g h=%g d=%g y=%g z=%g color=%s" % (L * 0.9, L * 0.1, L * 0.12, L * 0.05, -L * 0.55, plate)]
            p += [("spike r=%g len=%g x=%g z=%g y=%g color=%s" % (L * 0.025, L * 0.12, x, -L * 0.6, L * 0.05, plate)) for x in [(-0.4 + 0.1 * i) * L for i in range(9)]]
            p += [("sphere r=%g x=%g y=%g z=%g color=%s emit=0.6" % (L * 0.08, x, L * 0.2, L * 0.25, glow)) for x in (-L * 0.25, 0, L * 0.25)]
        elif shape == "boss_maw":
            p += ["disc r=%g h=%g y=%g z=%g seg=14 color=#08080a" % (L * 0.14, L * 0.02, L * 0.19, -L * 0.25)]
            p += around_spikes(L, 8, L * 0.3, plate, -L * 0.25)
        elif shape == "boss_reaper":
            p += ["wing span=%g root=%g tip=%g sweep=%g z=%g thick=%g color=%s stripe=%s" % (L * 0.6, L * 0.45, L * 0.05, L * 0.55, L * 0.1, L * 0.025, plate, glow)]
        elif shape in ("boss_leech", "boss_ghost"):
            p += around_spikes(L, 10 if shape == "boss_leech" else 6, L * 0.55 if shape == "boss_leech" else L * 0.35, plate if shape == "boss_leech" else glow, 0)
            if shape == "boss_ghost":
                p += ["dome r=%g y=%g glass=1 color=%s emit=0.3" % (L * 0.35, L * 0.08, glow)]
        elif shape == "boss_wyrm":
            p += [("ring r=%g thick=%g z=%g y=%g pitch=90 color=%s emit=0.5" % (L * 0.2, L * 0.025, z, L * 0.05, glow)) for z in (-L * 0.35, -L * 0.15, L * 0.05, L * 0.25)]
        elif shape == "boss_gate":
            p += ["ring r=%g thick=%g y=%g seg=32 color=%s" % (L * 0.62, L * 0.05, L * 0.05, plate),
                  "ring r=%g thick=%g y=%g seg=32 color=%s emit=0.8 group=spin spin=15" % (L * 0.55, L * 0.012, L * 0.08, glow)]
            p += [("box w=%g h=%g d=%g x=%g z=%g y=%g color=%s" % (L * 0.12, L * 0.1, L * 0.12, L * 0.62 * math.sin(a), -L * 0.62 * math.cos(a), L * 0.05, body))
                  for a in [i * math.pi / 2 + math.pi / 4 for i in range(4)]]
        elif shape == "boss_heart":
            p += [("disc r=%g h=%g x=%g z=%g y=%g seg=10 color=%s" % (L * 0.08, L * 0.18, L * 0.35 * math.sin(a), -L * 0.35 * math.cos(a), L * 0.05, plate))
                  for a in [i * math.pi / 3 for i in range(6)]]
            p += ["sphere r=%g y=%g color=%s emit=0.9" % (L * 0.2, L * 0.15, glow)]
        elif shape == "boss_meridian":
            # A white stepped obelisk in rings of gold and violet, turning against each other.
            p += [("box w=%g h=%g d=%g y=%g color=%s" % (L * (0.36 - 0.08 * i), L * 0.08, L * (0.36 - 0.08 * i), L * (0.1 + 0.08 * i), body)) for i in range(4)]
            p += ["ring r=%g thick=%g y=%g seg=40 color=#c070ff emit=0.8 group=spin spin=35" % (L * 0.6, L * 0.012, L * 0.25),
                  "ring r=%g thick=%g y=%g seg=40 color=#ffd060 emit=0.7" % (L * 0.7, L * 0.008, L * 0.2)]
            p += [("light r=%g x=%g z=%g y=%g color=#ffd060 group=spin" % (L * 0.03, L * 0.6 * math.sin(a), -L * 0.6 * math.cos(a), L * 0.25)) for a in [i * math.pi / 4 for i in range(8)]]
    elif shape in AFTER:
        p += AFTER[shape](L, body, plate, glow, r)
    else:
        p += ["sphere r=%g color=%s" % (L * 0.3, body)]
    return p


# ---------------------------------------------------------------------------------------------------- the afterword's shapes
def _ring(n, rad, f):
    return [f(rad * math.sin(a), -rad * math.cos(a), math.degrees(a)) for a in [i * 2 * math.pi / n for i in range(n)]]


AFTER = {
    # The cold Prime: black glass under frost.
    "frostseed": lambda L, b, pl, g, r: ["sphere r=%g color=%s" % (L * 0.26, b), "sphere r=%g color=%s emit=0.6" % (L * 0.12, g)]
        + _ring(6, L * 0.26, lambda x, z, a: "crystal r=%g len=%g x=%g z=%g pitch=90 rot=%g color=%s emit=0.7" % (L * 0.05, L * 0.28, x, z, a, g)),
    "rimewing": lambda L, b, pl, g, r: ["hull len=%g wid=%g hgt=%g shape=needle color=%s" % (L * 0.8, L * 0.2, L * 0.14, b),
        "wing span=%g root=%g tip=%g sweep=%g z=%g thick=%g color=%s stripe=%s" % (L * 0.5, L * 0.3, L * 0.05, -L * 0.2, L * 0.1, L * 0.03, pl, g)]
        + ["crystal r=%g len=%g x=%g z=%g pitch=180 color=%s emit=0.7" % (L * 0.03, L * 0.25, x, L * 0.15, g) for x in (-L * 0.4, -L * 0.25, L * 0.25, L * 0.4)],
    "germ": lambda L, b, pl, g, r: ["sphere r=%g rx=%g ry=%g rz=%g color=%s" % (L * 0.25, L * 0.22, L * 0.2, L * 0.3, b),
        "crystal r=%g len=%g z=%g pitch=0 color=%s emit=0.9" % (L * 0.08, L * 0.4, -L * 0.25, g),
        "ring r=%g thick=%g color=%s emit=0.5 group=spin spin=160" % (L * 0.32, L * 0.03, pl)],
    "starflake": lambda L, b, pl, g, r: ["disc r=%g h=%g seg=6 color=%s" % (L * 0.14, L * 0.06, g)]
        + _ring(6, L * 0.2, lambda x, z, a: "box w=%g h=%g d=%g x=%g z=%g rot=%g color=%s emit=0.6" % (L * 0.05, L * 0.04, L * 0.32, x, z, a, g))
        + ["ring r=%g thick=%g color=%s emit=0.4 group=spin spin=240" % (L * 0.42, L * 0.02, b)],
    "splitdart": lambda L, b, pl, g, r: ["hull len=%g wid=%g hgt=%g shape=needle color=%s" % (L * 0.6, L * 0.14, L * 0.1, b)]
        + ["crystal r=%g len=%g x=%g z=%g pitch=0 rot=%g color=%s emit=0.8" % (L * 0.05, L * 0.45, sx * L * 0.12, -L * 0.25, sx * 12, g) for sx in (-1, 1)]
        + ["engine r=%g len=%g z=%g glow=%s color=%s" % (L * 0.05, L * 0.12, L * 0.32, g, b)],
    "bud": lambda L, b, pl, g, r: ["sphere r=%g color=%s" % (L * 0.18, g + " emit=0.8")]
        + _ring(5, L * 0.12, lambda x, z, a: "plate pts=\"0,%g;%g,0;0,%g;%g,0\" thick=%g x=%g z=%g rot=%g y=%g color=%s" % (-L * 0.3, L * 0.1, L * 0.05, -L * 0.1, L * 0.02, x, z, a, L * 0.05, b)),
    "seedvault": lambda L, b, pl, g, r: ["hull len=%g wid=%g hgt=%g shape=hex round=2 color=%s" % (L, L * 0.8, L * 0.25, b),
        "dome r=%g ry=%g y=%g color=%s emit=0.7 glass=1" % (L * 0.3, L * 0.18, L * 0.12, g)]
        + _ring(6, L * 0.38, lambda x, z, a: "crystal r=%g len=%g x=%g z=%g y=%g pitch=50 rot=%g color=%s emit=0.8" % (L * 0.06, L * 0.32, x, z, L * 0.12, a, g))
        + ["greeble n=20 w=%g d=%g y=%g size=%g seed=%d color=%s" % (L * 0.6, L * 0.6, L * 0.12, L * 0.03, int(r(7) * 900), pl)],
    "seedspire": lambda L, b, pl, g, r: ["disc r=%g h=%g seg=6 color=%s" % (L * 0.3, L * 0.08, pl),
        "crystal r=%g len=%g y=%g pitch=90 color=%s emit=0.7" % (L * 0.14, L * 0.9, L * 0.45, g)]
        + _ring(3, L * 0.16, lambda x, z, a: "crystal r=%g len=%g x=%g z=%g y=%g pitch=70 rot=%g color=%s emit=0.6" % (L * 0.07, L * 0.45, x, z, L * 0.2, a, g)),
    # Hesperos' poles: aurora life.
    "auroraribbon": lambda L, b, pl, g, r: ["plate pts=\"%g,%g;%g,%g;%g,%g;%g,%g\" thick=%g color=%s emit=0.7" % (-L * 0.4, -L * 0.1, L * 0.4, -L * 0.25, L * 0.35, L * 0.05, -L * 0.45, L * 0.2, L * 0.02, g),
        "plate pts=\"%g,%g;%g,%g;%g,%g;%g,%g\" thick=%g y=%g color=%s emit=0.5" % (-L * 0.3, L * 0.15, L * 0.35, L * 0.05, L * 0.3, L * 0.3, -L * 0.35, L * 0.4, L * 0.02, -L * 0.04, pl),
        "sphere r=%g color=%s emit=0.9" % (L * 0.08, "#ffffff")],
    "veil": lambda L, b, pl, g, r: ["sphere r=%g color=%s" % (L * 0.14, b)]
        + _ring(4, L * 0.1, lambda x, z, a: "plate pts=\"0,0;%g,%g;0,%g;%g,%g\" thick=%g x=%g z=%g rot=%g color=%s emit=0.6" % (L * 0.2, -L * 0.35, -L * 0.5, -L * 0.2, -L * 0.35, L * 0.02, x, z, a, g)),
    "ribbonknot": lambda L, b, pl, g, r: ["ring r=%g thick=%g color=%s emit=0.8 group=spin spin=200" % (L * 0.3, L * 0.05, g),
        "ring r=%g thick=%g pitch=90 color=%s emit=0.6 group=spin spin=-160" % (L * 0.26, L * 0.05, pl),
        "ring r=%g thick=%g pitch=45 color=%s emit=0.6" % (L * 0.22, L * 0.04, g), "sphere r=%g color=#ffffff emit=0.8" % (L * 0.07)],
    "mothwings": lambda L, b, pl, g, r: ["hull len=%g wid=%g hgt=%g shape=tear color=%s" % (L * 0.5, L * 0.14, L * 0.12, b),
        "wing span=%g root=%g tip=%g sweep=%g z=%g thick=%g dihedral=8 color=%s stripe=%s" % (L * 0.55, L * 0.35, L * 0.3, -L * 0.1, -L * 0.08, L * 0.02, pl, g),
        "wing span=%g root=%g tip=%g sweep=%g z=%g thick=%g dihedral=-4 color=%s stripe=%s" % (L * 0.4, L * 0.25, L * 0.25, L * 0.15, L * 0.15, L * 0.02, pl, g)],
    "lightsail": lambda L, b, pl, g, r: ["box w=%g h=%g d=%g color=%s" % (L * 0.06, L * 0.06, L * 0.9, b),
        "plate pts=\"%g,%g;%g,%g;%g,%g;%g,%g\" thick=%g y=%g color=%s emit=0.6" % (-L * 0.5, -L * 0.3, L * 0.5, -L * 0.3, L * 0.4, L * 0.4, -L * 0.4, L * 0.4, L * 0.015, L * 0.05, g),
        "engine r=%g len=%g z=%g glow=%s color=%s" % (L * 0.05, L * 0.12, L * 0.48, g, b)],
    # The Reserve: mothballed Black Fleet hulls, grey under wraps, hazard orange.
    "wrapped": lambda L, b, pl, g, r: ["hull len=%g wid=%g hgt=%g shape=dart color=%s" % (L * 0.9, L * 0.3, L * 0.18, b),
         "box w=%g h=%g d=%g y=%g color=%s" % (L * 0.34, L * 0.16, L * 0.5, L * 0.04, pl),
         "wing span=%g root=%g tip=%g sweep=%g z=%g thick=%g color=%s stripe=%s" % (L * 0.38, L * 0.4, L * 0.15, L * 0.2, L * 0.15, L * 0.04, pl, g),
         "engine r=%g len=%g z=%g glow=%s color=%s" % (L * 0.07, L * 0.15, L * 0.45, g, b)]
        + ["box w=%g h=%g d=%g y=%g z=%g color=%s emit=0.4" % (L * 0.36, L * 0.03, L * 0.05, L * 0.13, z, g) for z in (-L * 0.15, L * 0.05)],
    "lance": lambda L, b, pl, g, r: ["hull len=%g wid=%g hgt=%g shape=needle color=%s" % (L * 1.1, L * 0.16, L * 0.12, b),
        "box w=%g h=%g d=%g y=%g z=%g color=%s" % (L * 0.2, L * 0.1, L * 0.3, L * 0.05, L * 0.15, pl),
        "fin h=%g root=%g tip=%g sweep=%g z=%g x=%g roll=-30 mirror=1 color=%s" % (L * 0.2, L * 0.25, L * 0.08, L * 0.1, L * 0.3, L * 0.06, pl),
        "engine r=%g len=%g z=%g glow=%s color=%s" % (L * 0.06, L * 0.14, L * 0.55, g, b), "light r=%g z=%g color=%s" % (L * 0.04, -L * 0.5, g)],
    "tug": lambda L, b, pl, g, r: ["box w=%g h=%g d=%g round=2 color=%s" % (L * 0.5, L * 0.3, L * 0.6, b),
        "box w=%g h=%g d=%g x=%g z=%g color=%s mirror=1" % (L * 0.1, L * 0.1, L * 0.35, L * 0.22, -L * 0.4, pl),
        "engine r=%g len=%g x=%g z=%g glow=%s color=%s" % (L * 0.08, L * 0.15, L * 0.15, L * 0.38, g, b),
        "light r=%g y=%g color=%s" % (L * 0.06, L * 0.2, g)],
    "lighter": lambda L, b, pl, g, r: ["box w=%g h=%g d=%g color=%s" % (L * 0.25, L * 0.2, L * 0.8, b)]
        + ["box w=%g h=%g d=%g x=%g z=%g color=%s" % (L * 0.2, L * 0.2, L * 0.22, sx * L * 0.25, z, pl) for sx in (-1, 1) for z in (-L * 0.2, L * 0.1)]
        + ["engine r=%g len=%g z=%g glow=%s color=%s" % (L * 0.07, L * 0.12, L * 0.45, g, b)],
    "skiff": lambda L, b, pl, g, r: ["hull len=%g wid=%g hgt=%g shape=arrow color=%s" % (L * 0.8, L * 0.36, L * 0.12, b),
        "box w=%g h=%g d=%g y=%g color=%s emit=0.5" % (L * 0.04, L * 0.04, L * 0.7, L * 0.08, g),
        "engine r=%g len=%g x=%g z=%g glow=%s color=%s" % (L * 0.05, L * 0.12, L * 0.1, L * 0.4, g, b)],
    "flareboat": lambda L, b, pl, g, r: ["hull len=%g wid=%g hgt=%g shape=box round=1 color=%s" % (L * 0.7, L * 0.3, L * 0.14, b)]
        + ["box w=%g h=%g d=%g x=%g y=%g z=%g color=%s" % (L * 0.03, L * 0.35, L * 0.03, sx * L * 0.12, L * 0.18, -L * 0.1, pl) for sx in (-1, 1)]
        + ["light r=%g x=%g y=%g z=%g color=%s" % (L * 0.06, sx * L * 0.12, L * 0.36, -L * 0.1, g) for sx in (-1, 1)]
        + ["engine r=%g len=%g z=%g glow=%s color=%s" % (L * 0.06, L * 0.12, L * 0.38, g, b)],
    "monitor": lambda L, b, pl, g, r: ["hull len=%g wid=%g hgt=%g shape=box round=2 color=%s" % (L * 1.1, L * 0.45, L * 0.2, b),
        "disc r=%g h=%g y=%g seg=10 color=%s group=head pivot=0,0" % (L * 0.18, L * 0.1, L * 0.18, pl),
        "gun r=%g len=%g x=%g y=%g z=%g color=%s group=head" % (L * 0.04, L * 0.45, L * 0.06, L * 0.24, -L * 0.25, pl),
        "greeble n=16 w=%g d=%g y=%g size=%g seed=%d color=%s" % (L * 0.35, L * 0.9, L * 0.1, L * 0.035, int(r(5) * 900), pl),
        "box w=%g h=%g d=%g y=%g z=%g color=%s emit=0.4" % (L * 0.46, L * 0.03, L * 0.06, L * 0.11, L * 0.35, g),
        "engine r=%g len=%g x=%g z=%g glow=%s color=%s" % (L * 0.06, L * 0.14, L * 0.15, L * 0.56, g, b)],
    "holdout": lambda L, b, pl, g, r: ["hull len=%g wid=%g hgt=%g shape=wedge color=%s" % (L * 0.8, L * 0.4, L * 0.16, b),
        "wing span=%g root=%g tip=%g sweep=%g z=%g thick=%g color=%s stripe=%s" % (L * 0.35, L * 0.35, L * 0.2, L * 0.1, L * 0.1, L * 0.04, pl, "#ff4040"),
        "gun r=%g len=%g x=%g z=%g color=%s" % (L * 0.03, L * 0.35, L * 0.14, -L * 0.25, pl),
        "engine r=%g len=%g x=%g z=%g glow=%s color=%s" % (L * 0.05, L * 0.12, L * 0.1, L * 0.42, g, b)],
    "frozenhulk": lambda L, b, pl, g, r: ["hull len=%g wid=%g hgt=%g shape=box round=2 color=%s" % (L * 1.0, L * 0.45, L * 0.22, b),
        "box w=%g h=%g d=%g y=%g color=%s" % (L * 0.5, L * 0.12, L * 0.8, L * 0.12, pl),
        "greeble n=20 w=%g d=%g y=%g size=%g seed=%d color=%s" % (L * 0.4, L * 0.9, L * 0.18, L * 0.04, int(r(6) * 900), b)]
        + ["box w=%g h=%g d=%g y=%g z=%g color=%s emit=0.3" % (L * 0.52, L * 0.02, L * 0.04, L * 0.19, z, g) for z in (-L * 0.3, 0, L * 0.3)],
    "dockgun": lambda L, b, pl, g, r: ["box w=%g h=%g d=%g color=%s" % (L * 0.7, L * 0.15, L * 0.7, pl),
        "box w=%g h=%g d=%g y=%g color=%s group=head pivot=0,0" % (L * 0.35, L * 0.2, L * 0.4, L * 0.16, b),
        "gun r=%g len=%g x=%g y=%g z=%g color=%s group=head" % (L * 0.04, L * 0.5, L * 0.1, L * 0.26, -L * 0.3, pl),
        "box w=%g h=%g d=%g y=%g color=%s emit=0.5" % (L * 0.72, L * 0.02, L * 0.05, L * 0.08, g)],
    # The Audit: white enamel, red seals, gold scales.
    "clerk": lambda L, b, pl, g, r: ["box w=%g h=%g d=%g color=%s" % (L * 0.3, L * 0.2, L * 0.4, b)]
        + ["plate pts=\"%g,%g;%g,%g;%g,%g;%g,%g\" thick=%g x=%g y=%g color=%s" % (-L * 0.15, -L * 0.2, L * 0.15, -L * 0.2, L * 0.15, L * 0.2, -L * 0.15, L * 0.2, L * 0.01, sx * L * 0.25, L * 0.05, "#fffaf0") for sx in (-1, 1)]
        + ["disc r=%g h=%g y=%g seg=12 color=%s emit=0.4" % (L * 0.08, L * 0.03, L * 0.11, pl)],
    "notary": lambda L, b, pl, g, r: ["disc r=%g h=%g seg=10 color=%s" % (L * 0.22, L * 0.1, pl),
        "box w=%g h=%g d=%g y=%g taper=0.5 color=%s" % (L * 0.16, L * 0.35, L * 0.16, L * 0.2, b),
        "sphere r=%g y=%g color=%s emit=0.7" % (L * 0.08, L * 0.42, g)],
    "eye": lambda L, b, pl, g, r: ["sphere r=%g color=%s" % (L * 0.24, b), "dome r=%g z=%g pitch=90 color=%s emit=0.9" % (L * 0.12, -L * 0.18, pl),
        "plate pts=\"%g,%g;%g,%g;%g,%g\" thick=%g y=%g color=%s" % (-L * 0.3, 0, L * 0.3, 0, 0, -L * 0.3, L * 0.02, L * 0.2, b)]
        + ["ring r=%g thick=%g color=%s emit=0.6 group=spin spin=90" % (L * 0.35, L * 0.02, g)],
    "sealdisc": lambda L, b, pl, g, r: ["disc r=%g h=%g seg=16 color=%s" % (L * 0.3, L * 0.08, pl),
        "disc r=%g h=%g y=%g seg=16 color=%s" % (L * 0.2, L * 0.05, L * 0.06, "#801818"),
        "box w=%g h=%g d=%g y=%g color=%s emit=0.6" % (L * 0.2, L * 0.03, L * 0.04, L * 0.1, g),
        "box w=%g h=%g d=%g y=%g color=%s emit=0.6" % (L * 0.04, L * 0.03, L * 0.2, L * 0.1, g)],
    "scales": lambda L, b, pl, g, r: ["box w=%g h=%g d=%g color=%s" % (L * 0.8, L * 0.04, L * 0.04, g),
        "box w=%g h=%g d=%g y=%g taper=0.6 color=%s" % (L * 0.06, L * 0.3, L * 0.06, -L * 0.15, b)]
        + ["disc r=%g h=%g x=%g y=%g seg=12 color=%s" % (L * 0.14, L * 0.03, sx * L * 0.38, -L * 0.12, g) for sx in (-1, 1)]
        + ["sphere r=%g color=%s emit=0.7" % (L * 0.06, pl)],
    "arbiter": lambda L, b, pl, g, r: ["ring r=%g thick=%g color=%s emit=0.6 group=spin spin=60" % (L * 0.32, L * 0.04, g),
        "ring r=%g thick=%g pitch=90 color=%s" % (L * 0.32, L * 0.04, b), "sphere r=%g color=%s emit=0.6" % (L * 0.12, pl)],
    "gavel": lambda L, b, pl, g, r: ["box w=%g h=%g d=%g color=%s" % (L * 0.16, L * 0.16, L * 0.8, b),
        "box w=%g h=%g d=%g z=%g color=%s" % (L * 0.6, L * 0.3, L * 0.3, -L * 0.3, pl),
        "box w=%g h=%g d=%g z=%g color=%s emit=0.5" % (L * 0.62, L * 0.04, L * 0.05, -L * 0.3, g),
        "engine r=%g len=%g z=%g glow=%s color=%s" % (L * 0.06, L * 0.14, L * 0.45, g, b)],
    "sealtower": lambda L, b, pl, g, r: ["disc r=%g h=%g seg=8 color=%s" % (L * 0.3, L * 0.1, b),
        "box w=%g h=%g d=%g y=%g taper=0.4 color=%s" % (L * 0.2, L * 0.8, L * 0.2, L * 0.4, b),
        "disc r=%g h=%g y=%g pitch=90 seg=16 color=%s" % (L * 0.18, L * 0.04, L * 0.75, pl),
        "light r=%g y=%g color=%s" % (L * 0.06, L * 0.9, g)],
    "filemote": lambda L, b, pl, g, r: ["box w=%g h=%g d=%g color=%s" % (L * 0.35, L * 0.03, L * 0.45, "#fffaf0"),
        "box w=%g h=%g d=%g z=%g y=%g color=%s emit=0.4" % (L * 0.25, L * 0.03, L * 0.04, -L * 0.1, L * 0.02, pl),
        "ring r=%g thick=%g color=%s emit=0.6 group=spin spin=300" % (L * 0.35, L * 0.02, g)],
    "card": lambda L, b, pl, g, r: ["box w=%g h=%g d=%g color=%s" % (L * 0.5, L * 0.025, L * 0.32, "#f0e8d0"),
        "box w=%g h=%g d=%g z=%g y=%g color=%s" % (L * 0.5, L * 0.03, L * 0.05, -L * 0.12, L * 0.01, pl),
        "light r=%g x=%g y=%g color=%s" % (L * 0.05, L * 0.18, L * 0.03, g)],
    "staple": lambda L, b, pl, g, r: ["box w=%g h=%g d=%g color=%s" % (L * 0.5, L * 0.06, L * 0.06, b)]
        + ["box w=%g h=%g d=%g x=%g z=%g color=%s" % (L * 0.06, L * 0.06, L * 0.4, sx * L * 0.22, -L * 0.18, b) for sx in (-1, 1)]
        + ["light r=%g color=%s" % (L * 0.06, pl)],
    "clip": lambda L, b, pl, g, r: ["ring r=%g thick=%g seg=10 color=%s" % (L * 0.22, L * 0.04, b),
        "ring r=%g thick=%g seg=10 z=%g color=%s" % (L * 0.14, L * 0.04, -L * 0.14, b), "light r=%g z=%g color=%s" % (L * 0.06, L * 0.15, pl)],
    "writship": lambda L, b, pl, g, r: ["hull len=%g wid=%g hgt=%g shape=wedge color=%s" % (L * 1.05, L * 0.6, L * 0.2, b),
        "box w=%g h=%g d=%g y=%g z=%g color=%s" % (L * 0.6, L * 0.06, L * 0.12, L * 0.11, -L * 0.2, pl),
        "disc r=%g h=%g y=%g z=%g seg=16 color=%s" % (L * 0.14, L * 0.05, L * 0.12, L * 0.1, "#801818"),
        "gun r=%g len=%g x=%g y=%g z=%g color=%s" % (L * 0.04, L * 0.5, L * 0.2, L * 0.08, -L * 0.3, g),
        "engine r=%g len=%g x=%g z=%g glow=%s color=%s" % (L * 0.06, L * 0.14, L * 0.2, L * 0.5, g, b)],
    # Kalliope's night side and the gate harbour.
    "nightlamp": lambda L, b, pl, g, r: ["box w=%g h=%g d=%g taper=0.3 color=%s" % (L * 0.4, L * 0.15, L * 0.4, b),
        "sphere r=%g y=%g color=%s emit=0.9" % (L * 0.16, -L * 0.15, g), "ring r=%g thick=%g y=%g color=%s" % (L * 0.22, L * 0.03, -L * 0.15, pl)],
    "hanginglamp": lambda L, b, pl, g, r: ["cone r=%g len=%g pitch=-90 color=%s" % (L * 0.25, L * 0.3, b),
        "sphere r=%g y=%g color=%s emit=0.9" % (L * 0.12, -L * 0.12, g), "box w=%g h=%g d=%g y=%g color=%s" % (L * 0.03, L * 0.3, L * 0.03, L * 0.25, pl)],
    "vaultblock": lambda L, b, pl, g, r: ["box w=%g h=%g d=%g round=1 color=%s" % (L * 0.8, L * 0.4, L * 0.7, b),
        "box w=%g h=%g d=%g y=%g color=%s" % (L * 0.6, L * 0.05, L * 0.5, L * 0.22, pl),
        "box w=%g h=%g d=%g y=%g color=%s emit=0.6" % (L * 0.3, L * 0.02, L * 0.04, L * 0.25, g)],
    "scaffold": lambda L, b, pl, g, r: ["box w=%g h=%g d=%g x=%g color=%s mirror=1" % (L * 0.04, L * 0.04, L * 0.6, L * 0.2, b),
        "box w=%g h=%g d=%g z=%g color=%s mirror=1" % (L * 0.44, L * 0.04, L * 0.04, L * 0.25, b),
        "box w=%g h=%g d=%g z=%g color=%s" % (L * 0.44, L * 0.04, L * 0.04, -L * 0.25, b),
        "sphere r=%g color=%s emit=0.6" % (L * 0.1, g), "engine r=%g len=%g z=%g glow=%s color=%s" % (L * 0.05, L * 0.1, L * 0.32, g, pl)],
    "welder": lambda L, b, pl, g, r: ["sphere r=%g color=%s" % (L * 0.2, b),
        "box w=%g h=%g d=%g x=%g z=%g rot=20 color=%s mirror=1" % (L * 0.05, L * 0.05, L * 0.35, L * 0.12, -L * 0.25, pl),
        "light r=%g z=%g color=#ffffff" % (L * 0.07, -L * 0.42)],
    "cargoring": lambda L, b, pl, g, r: ["ring r=%g thick=%g seg=24 color=%s" % (L * 0.45, L * 0.07, b),
        "ring r=%g thick=%g seg=24 color=%s emit=0.5 group=spin spin=40" % (L * 0.38, L * 0.02, g)]
        + _ring(6, L * 0.45, lambda x, z, a: "box w=%g h=%g d=%g x=%g z=%g rot=%g color=%s" % (L * 0.14, L * 0.14, L * 0.18, x, z, a, pl)),
    "cranebot": lambda L, b, pl, g, r: ["box w=%g h=%g d=%g color=%s" % (L * 0.6, L * 0.12, L * 0.6, pl),
        "box w=%g h=%g d=%g y=%g color=%s group=head pivot=0,0" % (L * 0.12, L * 0.4, L * 0.12, L * 0.2, b),
        "box w=%g h=%g d=%g y=%g z=%g color=%s group=head" % (L * 0.08, L * 0.08, L * 0.6, L * 0.4, -L * 0.2, b),
        "gun r=%g len=%g y=%g z=%g color=%s group=head" % (L * 0.04, L * 0.3, L * 0.32, -L * 0.45, g),
        "light r=%g y=%g color=%s" % (L * 0.05, L * 0.45, g)],
    # Parts.
    "part_pan": lambda L, b, pl, g, r: ["disc r=%g h=%g seg=14 color=%s" % (L * 0.4, L * 0.08, g),
        "box w=%g h=%g d=%g y=%g color=%s" % (L * 0.04, L * 0.4, L * 0.04, L * 0.2, b), "light r=%g y=%g color=%s" % (L * 0.06, L * 0.06, pl)],
    "part_hammer": lambda L, b, pl, g, r: ["box w=%g h=%g d=%g color=%s" % (L * 0.7, L * 0.35, L * 0.35, b),
        "box w=%g h=%g d=%g z=%g color=%s" % (L * 0.12, L * 0.12, L * 0.6, L * 0.4, pl), "light r=%g y=%g color=%s" % (L * 0.06, L * 0.2, g)],
    "part_mast": lambda L, b, pl, g, r: ["box w=%g h=%g d=%g y=%g color=%s" % (L * 0.08, L * 0.8, L * 0.08, L * 0.4, b),
        "plate pts=\"0,0;%g,%g;0,%g\" thick=%g y=%g color=%s emit=0.4" % (L * 0.4, -L * 0.1, -L * 0.3, L * 0.02, L * 0.6, g)],
    "part_seal": lambda L, b, pl, g, r: ["disc r=%g h=%g seg=16 color=%s" % (L * 0.38, L * 0.1, pl),
        "disc r=%g h=%g y=%g seg=16 color=%s emit=0.7" % (L * 0.2, L * 0.04, L * 0.07, g), "ring r=%g thick=%g y=%g color=%s" % (L * 0.4, L * 0.03, L * 0.05, b)],
    # The bosses.
    "boss_examiner": lambda L, b, pl, g, r: ["hull len=%g wid=%g hgt=%g shape=hex round=3 color=%s" % (L * 0.7, L * 0.7, L * 0.2, b),
        "box w=%g h=%g d=%g y=%g color=%s" % (L * 1.3, L * 0.05, L * 0.08, L * 0.25, g),
        "box w=%g h=%g d=%g y=%g taper=0.5 color=%s" % (L * 0.12, L * 0.5, L * 0.12, L * 0.3, b),
        "dome r=%g ry=%g y=%g color=%s emit=0.8" % (L * 0.12, L * 0.08, L * 0.55, pl),
        "greeble n=40 w=%g d=%g y=%g size=%g seed=%d color=%s" % (L * 0.5, L * 0.5, L * 0.1, L * 0.03, int(r(4) * 900), pl),
        "ring r=%g thick=%g y=%g seg=24 color=%s emit=0.6 group=spin spin=20" % (L * 0.4, L * 0.012, L * 0.12, g)]
        + ["light r=%g x=%g y=%g color=%s" % (L * 0.04, sx * L * 0.6, L * 0.25, g) for sx in (-1, 1)],
    "boss_dockfort": lambda L, b, pl, g, r: ["hull len=%g wid=%g hgt=%g shape=box round=3 color=%s" % (L * 1.0, L * 0.7, L * 0.25, b),
        "greeble n=50 w=%g d=%g y=%g size=%g seed=%d color=%s" % (L * 0.6, L * 0.9, L * 0.13, L * 0.035, int(r(4) * 900), pl)]
        + ["box w=%g h=%g d=%g x=%g z=%g color=%s" % (L * 0.12, L * 0.12, L * 0.7, sx * L * 0.55, -L * 0.15, pl) for sx in (-1, 1)]
        + ["box w=%g h=%g d=%g y=%g z=%g color=%s emit=0.4" % (L * 0.72, L * 0.02, L * 0.05, L * 0.26, z, g) for z in (-L * 0.35, 0, L * 0.35)]
        + ["engine r=%g len=%g x=%g z=%g glow=%s color=%s" % (L * 0.07, L * 0.14, L * 0.22, L * 0.5, g, b),
           "disc r=%g h=%g y=%g seg=14 color=%s" % (L * 0.16, L * 0.08, L * 0.15, pl)],
    "boss_polewarden": lambda L, b, pl, g, r: ["disc r=%g h=%g seg=12 color=%s" % (L * 0.5, L * 0.12, b),
        "box w=%g h=%g d=%g y=%g taper=0.7 color=%s" % (L * 0.14, L * 0.9, L * 0.14, L * 0.45, pl),
        "ring r=%g thick=%g y=%g seg=32 color=#70ffb0 emit=0.8 group=spin spin=25" % (L * 0.55, L * 0.015, L * 0.2),
        "ring r=%g thick=%g y=%g pitch=30 seg=32 color=#60e8ff emit=0.7 group=spin spin=-35" % (L * 0.45, L * 0.012, L * 0.3),
        "sphere r=%g y=%g color=%s emit=0.9" % (L * 0.1, L * 0.92, g),
        "greeble n=30 w=%g d=%g y=%g size=%g seed=%d color=%s" % (L * 0.6, L * 0.6, L * 0.07, L * 0.03, int(r(4) * 900), pl)],
    "boss_summons": lambda L, b, pl, g, r: ["hull len=%g wid=%g hgt=%g shape=wedge round=3 color=%s" % (L * 1.1, L * 0.65, L * 0.2, b),
        "greeble n=55 w=%g d=%g y=%g size=%g seed=%d color=%s" % (L * 0.55, L * 0.9, L * 0.11, L * 0.035, int(r(4) * 900), pl)]
        + ["box w=%g h=%g d=%g y=%g z=%g color=%s" % (L * (0.45 - 0.1 * i), L * 0.07, L * (0.5 - 0.1 * i), L * (0.12 + 0.07 * i), L * 0.15, pl if i % 2 else b) for i in range(3)]
        + ["plate pts=\"0,0;%g,%g;%g,%g;0,%g\" thick=%g x=%g y=%g z=%g color=#ff4040 emit=0.3 mirror=1" % (L * 0.2, L * 0.1, L * 0.2, L * 0.4, L * 0.3, L * 0.01, L * 0.3, L * 0.15, -L * 0.1)]
        + ["engine r=%g len=%g x=%g z=%g glow=%s color=%s" % (L * 0.07, L * 0.15, L * 0.2, L * 0.55, g, b),
           "light r=%g y=%g z=%g color=#ffffff" % (L * 0.025, L * 0.36, L * 0.15)],
    "boss_frostgerm": lambda L, b, pl, g, r: ["sphere r=%g rx=%g ry=%g rz=%g color=%s" % (L * 0.4, L * 0.4, L * 0.3, L * 0.45, b),
        "sphere r=%g y=%g color=%s emit=0.9" % (L * 0.15, L * 0.2, g)]
        + _ring(8, L * 0.42, lambda x, z, a: "crystal r=%g len=%g x=%g z=%g y=%g pitch=40 rot=%g color=%s emit=0.7" % (L * 0.07, L * 0.4, x, z, L * 0.05, a, g))
        + _ring(5, L * 0.2, lambda x, z, a: "plate pts=\"0,%g;%g,0;0,%g;%g,0\" thick=%g x=%g z=%g y=%g rot=%g color=%s" % (-L * 0.25, L * 0.08, L * 0.05, -L * 0.08, L * 0.02, x, z, L * 0.25, a, pl)),
    "boss_bailiff": lambda L, b, pl, g, r: ["hull len=%g wid=%g hgt=%g shape=box round=3 color=%s" % (L * 1.0, L * 0.6, L * 0.25, b),
        "box w=%g h=%g d=%g z=%g color=%s" % (L * 0.9, L * 0.3, L * 0.25, -L * 0.45, pl),
        "box w=%g h=%g d=%g z=%g y=%g color=%s emit=0.5" % (L * 0.92, L * 0.03, L * 0.04, -L * 0.45, L * 0.16, g),
        "greeble n=45 w=%g d=%g y=%g size=%g seed=%d color=%s" % (L * 0.5, L * 0.7, L * 0.13, L * 0.035, int(r(4) * 900), pl),
        "disc r=%g h=%g y=%g z=%g seg=16 color=#801818" % (L * 0.16, L * 0.04, L * 0.14, L * 0.15),
        "engine r=%g len=%g x=%g z=%g glow=%s color=%s" % (L * 0.07, L * 0.14, L * 0.2, L * 0.5, g, b)],
    "boss_appeal": lambda L, b, pl, g, r: ["hull len=%g wid=%g hgt=%g shape=cigar color=%s" % (L * 1.1, L * 0.3, L * 0.2, b),
        "hull len=%g wid=%g hgt=%g shape=cigar x=%g color=%s mirror=1" % (L * 0.9, L * 0.22, L * 0.16, L * 0.32, b),
        "box w=%g h=%g d=%g y=%g color=%s" % (L * 0.7, L * 0.04, L * 0.2, L * 0.08, pl),
        "greeble n=40 w=%g d=%g y=%g size=%g seed=%d color=%s" % (L * 0.6, L * 0.8, L * 0.1, L * 0.035, int(r(4) * 900), pl),
        "engine r=%g len=%g x=%g z=%g glow=%s color=%s" % (L * 0.07, L * 0.15, L * 0.32, L * 0.5, g, b),
        "light r=%g y=%g color=#ff4040" % (L * 0.03, L * 0.15)],
    "boss_auditor": lambda L, b, pl, g, r: ["box w=%g h=%g d=%g round=3 color=%s" % (L * 0.8, L * 0.3, L * 0.8, b),
        "box w=%g h=%g d=%g y=%g color=%s" % (L * 0.55, L * 0.2, L * 0.55, L * 0.25, b),
        "box w=%g h=%g d=%g y=%g color=%s emit=0.5" % (L * 1.4, L * 0.04, L * 0.05, L * 0.4, g),
        "box w=%g h=%g d=%g y=%g taper=0.6 color=%s" % (L * 0.1, L * 0.35, L * 0.1, L * 0.45, g)]
        + ["disc r=%g h=%g x=%g y=%g seg=14 color=%s emit=0.4" % (L * 0.2, L * 0.03, sx * L * 0.65, L * 0.3, g) for sx in (-1, 1)]
        + ["disc r=%g h=%g y=%g seg=16 color=#801818" % (L * 0.18, L * 0.05, L * 0.37),
           "ring r=%g thick=%g y=%g seg=40 color=#ff4040 emit=0.7 group=spin spin=-18" % (L * 0.62, L * 0.01, L * 0.2),
           "ring r=%g thick=%g y=%g seg=40 color=%s emit=0.6 group=spin spin=25" % (L * 0.7, L * 0.008, L * 0.15, g),
           "greeble n=50 w=%g d=%g y=%g size=%g seed=%d color=%s" % (L * 0.6, L * 0.6, L * 0.16, L * 0.03, int(r(4) * 900), pl)],
}


def main():
    models_out, enemies_out = {}, {}
    for ep, table in T.items():
        tmpl = blocks(os.path.join(PART1, "e%d.txt" % ep))
        if ep == 1:
            tmpl.update(blocks(os.path.join(PART1, "e1_base.txt")))
        name = {("e%d_%s" % (ep, k)): "e%d_%s" % (ep, v[0]) for k, v in table.items()}
        popcorn = "e%d_%s" % (ep, list(table.values())[0][0])
        menv, eout = [], []
        rows = [(k, v, False) for k, v in table.items()] + [(k, v, True) for k, v in ALT.get(ep, {}).items()]
        for k, (new, title, title_en, fac, shape), alt in rows:
            src = "e%d_%s" % (ep, k)
            lines = tmpl[src]
            full = "e%d_%s" % (ep, new)
            shots = FACTION[fac][3]
            radius = next((float(l.split()[1]) for l in lines if l.startswith("  radius ")), 20.0)
            out = ["", "enemy " + full, '  title "%s"' % title, '  title_en "%s"' % title_en, "  model " + full]
            fire_n = 0
            for l in lines:
                key = l.split()[0]
                if key in ("title", "title_en", "model"):
                    continue
                if key == "part":
                    w = l.split()
                    w[1] = name.get(w[1], w[1])
                    l = "  " + " ".join(w)
                if key == "fire":
                    l = re.sub(r"color=#[0-9a-fA-F]{6}", "color=%s" % shots[fire_n % 2], l)
                    if alt:
                        l = re.sub(r"bullet=(\w+)", lambda m: "bullet=" + ALT_BULLET.get(m.group(1), m.group(1)), l)
                    l = re.sub(r"spawn=(\S+)", lambda m: "spawn=" + name.get(m.group(1), popcorn), l)
                    fire_n += 1
                if key == "hp" and full in HP_SCALE:
                    l = "  hp %g" % round(float(l.split()[1]) * HP_SCALE[full])
                out.append(l)
            eout += out
            menv += ["", "# %s (%s): %s, %s." % (title, title_en, fac, shape), "model " + full] + ["  part " + x for x in build(full, shape, fac, radius)]
        enemies_out[ep] = eout
        models_out[ep] = menv
    for ep in T:
        with open(os.path.join(ROOT, "data", "enemies", "e%d.txt" % ep), "w", encoding="utf-8", newline="\n") as f:
            f.write("# Episode %d of part two: its enemies (each stands in for one of part one's, tools/gen_enemies2.py).\n" % ep)
            f.write("\n".join(enemies_out[ep]) + "\n")
        if "--models" in sys.argv:
            with open(os.path.join(ROOT, "data", "models", "e%d.txt" % ep), "w", encoding="utf-8", newline="\n") as f:
                f.write("# Episode %d of part two: the models of its enemies (tools/gen_enemies2.py).\n" % ep)
                f.write("\n".join(models_out[ep]) + "\n")
        print("e%d: %d enemies" % (ep, len(T[ep]) + len(ALT.get(ep, {}))))


if __name__ == "__main__":
    main()
