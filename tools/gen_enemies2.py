"""Writes part two's enemies and their models: data/enemies/e1..e4.txt and data/models/e1..e4.txt.

Every enemy of an episode stands in for one of part one's (tools/part1/enemies, the same episode): it takes over its
place in the game (hp, radius, score, path, fire lines, drops, parts) and gets a new name, a new title, a new model
and the colours of its faction. So the second part keeps the first's tested difficulty for the workshop's gear while
everything looks and is called new. tools/gen_missions2.py uses the same table to turn part one's mission timelines
into part two's.

    python tools/gen_enemies2.py
"""
import math
import os
import re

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
    else:
        p += ["sphere r=%g color=%s" % (L * 0.3, body)]
    return p


def main():
    models_out, enemies_out = {}, {}
    for ep, table in T.items():
        tmpl = blocks(os.path.join(PART1, "e%d.txt" % ep))
        if ep == 1:
            tmpl.update(blocks(os.path.join(PART1, "e1_base.txt")))
        name = {("e%d_%s" % (ep, k)): "e%d_%s" % (ep, v[0]) for k, v in table.items()}
        popcorn = "e%d_%s" % (ep, list(table.values())[0][0])
        menv, eout = [], []
        for k, (new, title, title_en, fac, shape) in table.items():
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
        with open(os.path.join(ROOT, "data", "models", "e%d.txt" % ep), "w", encoding="utf-8", newline="\n") as f:
            f.write("# Episode %d of part two: the models of its enemies (tools/gen_enemies2.py).\n" % ep)
            f.write("\n".join(models_out[ep]) + "\n")
        print("e%d: %d enemies" % (ep, len(T[ep])))


if __name__ == "__main__":
    main()
