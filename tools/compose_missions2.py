"""Composes part two's missions anew (data/levels/eN/*.txt): their own timelines, not part one's.

Each mission takes from the part-one mission it stands in for (tools/part1/levels) only its frame and its weight:
length, scroll, music, the forks and secrets, its boss (the story names it) and how much there is to shoot - the
"budget", enemies x hit points, on Normal and on the harder difficulties separately, for fliers, ground units and
obstacles. Everything in between is composed: set pieces (swoops, pincers, grids, orbits, strafing runs, gunships,
convoys, turret rows, minefields, rock rain ...) drawn with weights from the mission's theme (docs/STORY.md), from
the enemies the mission may use (those of its part-one counterpart: the episode keeps introducing its enemies in the
same order), spread so that the pressure rises towards the boss. The radio calls, log crystals, credits, keys and
plans get times of their own.

    python tools/compose_missions2.py e2_06 e3_09        python tools/compose_missions2.py --all

The missions have grown by hand since 1.3 (journeys over several grounds, fleets, landmarks, moods, enemies with a
manner of their own): composing one again loses these lines, so they must be named, or all of them asked for.
"""
import os
import random
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_enemies2 import ALT, T  # noqa: E402
from gen_missions2 import PLAN  # noqa: E402

PART1 = os.path.join(ROOT, "tools", "part1", "levels")

# The theme of each mission: which set pieces it leans on (each tag x3 weight).
STYLE = {
    1: {"01": "strafe turrets swoop", "02": "rocks storm dive", "03": "turrets gunship pincer", "04": "nests rocks turrets",
        "05": "rocks swarm dive", "06": "strafe pincer convoy", "07": "turrets convoy grid", "08": "mines rocks hunters",
        "09": "pincer orbit gunship", "10": "orbit gunship pincer", "s1": "turrets nests gunship", "s2": "mines hunters orbit"},
    2: {"01": "strafe pincer gunship", "02": "turrets convoy rocks", "03": "swoop orbit turrets", "04": "turrets mines gunship",
        "05": "hunters strafe pincer", "06": "convoy strafe turrets", "07": "rocks convoy turrets", "08": "turrets gunship mines",
        "09": "pincer orbit sides", "10": "convoy gunship turrets", "s1": "turrets nests gunship", "s2": "mines orbit hunters"},
    3: {"01": "storm dive rocks", "02": "turrets gunship convoy", "03": "rocks snake dive", "04": "turrets gunship nests",
        "05": "gunship swarm orbit", "06": "pincer strafe gunship", "07": "swarm grid hunters", "08": "gunship strafe pincer",
        "09": "turrets gunship convoy", "10": "gunship pincer orbit", "s1": "turrets gunship rocks", "s2": "mines orbit hunters"},
    4: {"01": "turrets grid swoop", "02": "snake orbit nests", "03": "grid turrets gunship", "04": "nests snake turrets",
        "05": "gunship grid orbit", "06": "ambush pincer snake", "07": "turrets grid gunship", "08": "orbit swarm gunship",
        "09": "gunship strafe pincer", "10": "orbit gunship swarm", "s1": "turrets gunship grid", "s2": "snake swoop nests"},
    5: {"01": "convoy strafe pincer", "02": "turrets convoy gunship", "03": "storm dive swoop", "04": "nests rocks turrets",
        "05": "gunship strafe grid", "06": "pincer orbit hunters", "07": "nests mines snake", "08": "turrets gunship convoy",
        "09": "storm orbit swoop", "10": "gunship pincer grid", "s1": "rocks nests mines", "s2": "turrets ambush convoy"},
    6: {"01": "turrets snake ambush", "02": "convoy turrets swoop", "03": "grid turrets mines", "04": "convoy gunship sides",
        "05": "gunship turrets pincer", "06": "grid orbit gunship", "07": "ambush snake grid", "08": "convoy strafe gunship",
        "09": "gunship orbit pincer", "10": "grid gunship orbit", "s1": "mines snake hunters", "s2": "strafe swoop convoy"},
}
TAGS = {  # tag -> set pieces it favours
    "strafe": ["strafe_run"], "turrets": ["turret_row"], "swoop": ["swoop_pair", "arc_sweep"], "rocks": ["rock_rain"],
    "storm": ["random_storm"], "dive": ["v_dive"], "gunship": ["hover_heavy", "carrier_assault"], "pincer": ["sides_pincer"],
    "nests": ["nests"], "swarm": ["random_storm", "arc_sweep"], "convoy": ["convoy", "bomber_run"], "grid": ["grid_wall"],
    "mines": ["mine_field"], "hunters": ["chase_hunters", "uturn_ambush"], "orbit": ["orbit_ring"], "sides": ["sides_pincer"],
    "snake": ["spline_snake"], "ambush": ["uturn_ambush", "loop_column"],
}
AIR = ["swoop_pair", "v_dive", "grid_wall", "sides_pincer", "sine_line", "hover_heavy", "orbit_ring", "strafe_run",
       "loop_column", "chase_hunters", "carrier_assault", "random_storm", "uturn_ambush", "arc_sweep", "spline_snake",
       "mine_field", "bomber_run"]
GROUND = ["turret_row", "convoy", "nests", "ground_heavy"]
OBST = ["rock_rain"]


def enemies(ep):
    """name -> (kind, hp, path) of part two's enemies of an episode."""
    out = {}
    s = open(os.path.join(ROOT, "data", "enemies", "e%d.txt" % ep), encoding="utf-8").read()
    s += open(os.path.join(ROOT, "data", "enemies", "common.txt"), encoding="utf-8").read()
    for blk in re.split(r"\n(?=enemy )", s):
        m = re.match(r"enemy (\S+)", blk)
        if not m:
            continue
        g = lambda k, d: (re.search(r"\n  %s ([^\n]+)" % k, blk) or [None, d])[1]
        out[m.group(1)] = (g("kind", "air"), float(g("hp", "10")), g("path", "-").split()[0])
    return out


def roles(names, info):
    """The mission's enemies sorted into roles."""
    r = {k: [] for k in ("popcorn", "fighter", "heavy", "mine", "straight", "glight", "gheavy", "obstacle")}
    air = [n for n in names if info[n][0] == "air" and info[n][2] not in ("hover", "drift")]
    hps = sorted(info[n][1] for n in air)
    median = hps[len(hps) // 2] if hps else 0
    for n in names:
        kind, hp, path = info[n]
        if kind == "obstacle":
            if hp < 2000:
                r["obstacle"].append(n)
        elif kind == "ground":
            r["glight" if hp <= 120 else "gheavy"].append(n)
        elif kind == "air":
            if path == "hover":
                r["heavy"].append(n)
            elif path == "drift":
                r["mine"].append(n)
            elif path == "straight" and hp > median:
                r["straight"].append(n)
            elif hp <= median:
                r["popcorn"].append(n)
            else:
                r["fighter"].append(n)
    return r


def template(ep, key):
    """The part-one mission's frame: header lines, timed frame events, budgets, the enemies it used."""
    lines = open(os.path.join(PART1, "e%d" % ep, "e%d_%s.txt" % (ep, key)), encoding="utf-8").read().split("\n")
    names = {"e%d_%s" % (ep, k): "e%d_%s" % (ep, v[0]) for k, v in T[ep].items()}
    head, frame, used = [], [], {}
    budget = {}   # (diff, cat) -> hp
    boss = None
    info = enemies(ep)
    texts = 0
    for l in lines:
        s = l.strip()
        if not s or s.startswith("#"):
            continue
        w = s.split()
        if w[0] == "at":
            t, what, rest = float(w[1]), w[2], w[3:]
            kv = dict(x.split("=", 1) for x in rest if "=" in x)
            if what in ("wave", "ground", "obstacle"):
                n = names.get(rest[0], rest[0])
                if n not in info:
                    continue
                if kv.get("drop") in ("key", "plan"):   # the prize squadrons: kept whole, at a time of their own
                    frame.append((t, "prize", [what, n] + rest[1:]))
                    continue
                if "drop" in kv:   # credits, shields, armour: on a wave of the new timeline near the same moment
                    frame.append((t, "drop", [x for x in rest if x.split("=")[0] in ("drop", "value", "item")]))
                count = int(kv.get("n", 1)) * int(kv.get("repeat", 1)) * (2 if kv.get("mirror") == "1" else 1)
                hp = info[n][1] * float(kv.get("hp", 1))
                if info[n][0] == "obstacle":
                    if hp >= 2000:   # the big rocks and hulks: placed anew, one by one
                        frame.append((t, "big", [n, int(kv.get("n", 1)) * int(kv.get("repeat", 1)), kv.get("diff", "")]))
                        continue
                    cat = "obst"
                else:
                    cat = "ground" if what == "ground" or info[n][0] == "ground" else "air"
                d = kv.get("diff", "0").split("-")[0]
                lvl = 3 if int(d or 0) >= 3 else 0
                used.setdefault(n, [0, 0])[1 if lvl else 0] += count
                budget[(lvl, cat)] = budget.get((lvl, cat), 0.0) + count * hp
            elif what == "boss":
                boss = (t, names.get(rest[0], rest[0]), [x for x in rest[1:] if x.startswith("hp=")])
            elif what == "text":
                texts += 1
            elif what in ("pickup", "scroll", "music", "warn", "clear", "end"):
                frame.append((t, what, rest))
            continue
        if w[0] in ("level", "title", "title_en", "theme", "briefing", "debrief"):
            continue
        head.append("  " + s)
    # The afterword's second variants: each takes half of its template's fliers.
    for k, v in ALT.get(ep, {}).items():
        base, alt = "e%d_%s" % (ep, T[ep][k][0]), "e%d_%s" % (ep, v[0])
        if base in used and alt in info:
            n0, n3 = used[base]
            used[alt] = [n0 // 2, n3 // 2]
            used[base] = [n0 - n0 // 2, n3 - n3 // 2]
    length = float(next((l.split()[1] for l in head if l.split()[0] == "length"), 180))
    return head, frame, budget, used, boss, length


class Composer:
    def __init__(self, rng, pools, info):
        self.rng, self.p, self.info = rng, pools, info
        self.uses, self.cap, self.got = {}, {}, {}
        self.k = 1.0   # the size of the pieces: sparse missions get more, smaller ones

    def N(self, lo, hi, least):
        return max(least, int(round(self.rng.randint(lo, hi) * self.k)))

    def pick(self, role):
        """An enemy of the role, as often as the part-one mission used it (more small fry than big ones)."""
        lst = self.p.get(role) or []
        if not lst or self.got.get(role, 0) >= self.cap.get(role, 1 << 30):
            return None
        self.got[role] = self.got.get(role, 0) + 1
        return self.rng.choices(lst, [self.uses.get(n, [0])[0] + 1.0 for n in lst])[0]

    def side(self):
        return self.rng.choice((1, -1))

    def piece(self, kind):
        """A set piece: (events [(dt, line)], threat, seconds, category) or None if the mission has no enemy for it."""
        r, R = self.rng, self.rng.randint
        hp = lambda n: self.info[n][1]
        ev = []

        def w(dt, verb, n, count, rest):
            ev.append((dt, "%s %s%s %s" % (verb, n, "" if count == 1 else " n=%d" % count, rest)))
            return count * hp(n)

        th = 0.0
        if kind == "swoop_pair":
            n = self.pick("popcorn")
            if not n:
                return None
            c, s = self.N(6, 9, 3), self.side()
            cy, dur = R(220, 320), r.choice((3.5, 4.0, 4.5))
            th += w(0, "wave", n, c, "form=column x=%d gap=0.25 path=swoop side=%d cx=360 cy=%d dur=%g" % (120 if s > 0 else 600, s, cy, dur))
            th += w(r.choice((2.5, 3.0, 3.5)), "wave", self.pick("popcorn"), c, "form=column x=%d gap=0.25 path=swoop side=%d cx=360 cy=%d dur=%g" % (600 if s > 0 else 120, -s, cy, dur))
            return ev, th, 7, "air"
        if kind == "v_dive":
            n = self.pick("fighter") or self.pick("popcorn")
            if not n:
                return None
            th += w(0, "wave", n, self.N(4, 6, 3), "form=v x=%d spacing=%d path=dive turn=%d" % (R(220, 500), R(50, 70), R(50, 90)))
            return ev, th, 5, "air"
        if kind == "grid_wall":
            n = self.pick("popcorn")
            if not n:
                return None
            cols = R(4, 6)
            th += w(0, "wave", n, cols * (2 if self.k >= 0.75 else 1), "form=grid cols=%d x=360 spacing=%d dy=50 path=straight speed=%d" % (cols, R(60, 72), R(130, 160)))
            return ev, th, 6, "air"
        if kind == "sides_pincer":
            n = self.pick("fighter") or self.pick("popcorn")
            if not n:
                return None
            th += w(0, "wave", n, self.N(6, 8, 2), "form=sides x=60 gap=%g path=arc side=1 turn=%d" % (r.choice((0.3, 0.35, 0.4)), R(70, 90)))
            return ev, th, 6, "air"
        if kind == "sine_line":
            n = self.pick("fighter")
            if not n:
                return None
            th += w(0, "wave", n, self.N(3, 5, 2), "form=line x=360 spacing=%d path=sine amp=%d freq=0.3 speed=%d" % (R(140, 190), R(60, 90), R(125, 150)))
            return ev, th, 7, "air"
        if kind == "hover_heavy":
            n = self.pick("heavy")
            if not n:
                return None
            x = R(160, 560)
            th += w(0, "wave", n, 1, "x=%d path=hover stop=%d wait=%d" % (x, R(140, 200), R(6, 9)))
            return ev, th, 8, "air"
        if kind == "carrier_assault":
            n, m = self.pick("heavy"), self.pick("popcorn")
            if not n or not m:
                return None
            th += w(0, "wave", n, 1, "x=360 path=hover stop=%d wait=%d" % (R(140, 180), R(7, 10)))
            th += w(2, "wave", m, self.N(5, 7, 2), "form=column x=100 gap=0.3 path=swoop side=1 cx=360 cy=%d dur=4 mirror=1" % R(240, 300))
            return ev, th, 10, "air"
        if kind == "orbit_ring":
            n = self.pick("popcorn")
            if not n:
                return None
            s = self.side()
            th += w(0, "wave", n, self.N(6, 8, 3), "form=column x=%d gap=0.3 path=orbit cx=%d cy=%d r=%d dur=4 side=%d" % (600 if s < 0 else 120, R(330, 400), R(230, 290), R(100, 140), s))
            return ev, th, 7, "air"
        if kind == "strafe_run":
            n = self.pick("fighter") or self.pick("popcorn")
            if not n:
                return None
            th += w(0, "wave", n, self.N(4, 5, 2), "form=column gap=0.6 path=strafe side=%d y=%d amp=60 freq=0.4 speed=150" % (self.side(), R(100, 170)))
            return ev, th, 7, "air"
        if kind == "loop_column":
            n = self.pick("fighter") or self.pick("popcorn")
            if not n:
                return None
            th += w(0, "wave", n, self.N(4, 5, 2), "form=column x=%d gap=0.35 path=loop stop=%d r=70 mirror=1" % (R(140, 260), R(230, 290)))
            return ev, th, 7, "air"
        if kind == "chase_hunters":
            n = self.pick("fighter")
            if not n:
                return None
            th += w(0, "wave", n, self.N(2, 3, 1), "form=line x=360 spacing=200 path=chase turn=%d dur=3" % R(50, 70))
            return ev, th, 7, "air"
        if kind == "random_storm":
            n = self.pick("popcorn")
            if not n:
                return None
            th += w(0, "wave", n, self.N(10, 14, 4), "form=random range=620 gap=%g path=dive turn=%d speed=%d" % (r.choice((0.2, 0.25)), R(40, 60), R(195, 225)))
            return ev, th, 5, "air"
        if kind == "uturn_ambush":
            n = self.pick("fighter") or self.pick("popcorn")
            if not n:
                return None
            th += w(0, "wave", n, self.N(4, 6, 2), "form=line x=360 spacing=%d path=uturn stop=%d r=80" % (R(100, 130), R(230, 290)))
            return ev, th, 6, "air"
        if kind == "arc_sweep":
            n = self.pick("popcorn")
            if not n:
                return None
            th += w(0, "wave", n, self.N(6, 8, 2), "form=column x=%d gap=0.3 path=arc side=1 turn=%d mirror=1" % (R(80, 140), R(60, 80)))
            return ev, th, 6, "air"
        if kind == "spline_snake":
            n = self.pick("popcorn")
            if not n:
                return None
            pts = [(R(80, 200), -40), (R(520, 640), R(160, 240)), (R(80, 200), R(380, 460)), (R(520, 640), R(600, 680)), (360, 900)]
            if r.random() < 0.5:
                pts = [(720 - x, y) for x, y in pts]
            th += w(0, "wave", n, self.N(7, 9, 3), 'form=column gap=0.3 path=spline pts="%s" dur=%d' % (";".join("%d,%d" % p for p in pts), R(6, 8)))
            return ev, th, 9, "air"
        if kind == "mine_field":
            n = self.pick("mine")
            if not n:
                return None
            th += w(0, "wave", n, self.N(4, 6, 2), "form=random range=560 gap=0.8 path=drift speed=%d" % R(50, 70))
            return ev, th, 6, "air"
        if kind == "bomber_run":
            n = self.pick("straight")
            if not n:
                return None
            th += w(0, "wave", n, self.N(2, 3, 1), "form=line x=360 spacing=%d path=straight speed=%d" % (R(180, 260), R(90, 120)))
            return ev, th, 7, "air"
        if kind == "turret_row":
            n = self.pick("glight")
            if not n:
                return None
            c = self.N(2, 3, 1)
            th += w(0, "ground", n, c, "form=line x=%d spacing=%d" % (360 if c > 1 else R(160, 560), 300 if c == 2 else 220))
            return ev, th, 6, "ground"
        if kind == "nests":
            n = self.pick("glight")
            if not n:
                return None
            th += w(0, "ground", n, self.N(3, 4, 1), "form=random range=520 gap=0.8")
            return ev, th, 7, "ground"
        if kind == "convoy":
            n = self.pick("gheavy") or self.pick("glight")
            if not n:
                return None
            th += w(0, "ground", n, self.N(2, 3, 1), "form=column x=%d gap=1.5 path=ground dir=180 speed=%d" % (R(150, 570), R(18, 26)))
            return ev, th, 9, "ground"
        if kind == "ground_heavy":
            n = self.pick("gheavy")
            if not n:
                return None
            th += w(0, "ground", n, 1, "x=%d" % R(160, 560))
            return ev, th, 6, "ground"
        if kind == "rock_rain":
            n = self.pick("obstacle")
            if not n:
                return None
            c = self.N(3, 6, 1)
            ev.append((0, "obstacle %s n=%d form=random range=600 gap=%g path=drift speed=%d" % (n, c, r.choice((0.8, 1.0, 1.2)), R(60, 90))))
            return ev, c * hp(n), 6, "obst"
        return None


def compose(ep, key, seed):
    head, frame, budget, used, boss, length = template(ep, key)
    info = enemies(ep)
    pools = roles(sorted(used), info)
    # Only the mission's own enemies (the episode brings them in the order part one did); pieces whose role
    # stays empty fall back on a neighbour role or drop out.
    rng = random.Random(seed)
    comp = Composer(rng, pools, info)
    comp.uses = used
    title, title_en, theme = PLAN[ep][key]
    name = "e%d_%s" % (ep, key)
    end_t = next((t for t, w, _ in frame if w == "end"), length)
    boss_t = boss[0] if boss else None
    stop = (boss_t - 6) if boss_t else (end_t - 8)
    style = STYLE[ep][key].split()
    weights = {k: 1.0 for k in AIR + GROUND + OBST}
    for tag in style:
        for p in TAGS.get(tag, []):
            weights[p] += 3.0
    events, density = [], []

    def fill(cat, lvl, kinds, t0, t1):
        total = budget.get((lvl, cat), 0.0)
        if total <= 0:
            return
        comp.k = 1.0
        # The big ones (gunships, bombers, heavy ground) no more often than part one had them.
        units = lambda role: sum(used[n][1 if lvl else 0] for n in pools[role])
        comp.cap = {"heavy": max(1, round(units("heavy") * 1.25)), "straight": max(1, round(units("straight") * 0.6)),
                    "gheavy": max(1, round(units("gheavy") * 0.6))}
        for attempt in range(4):
            done, last, pieces, dead = 0.0, None, [], set()
            comp.got = {}
            tries = 0
            while done < total * 0.97 and tries < 400:
                tries += 1
                frac = done / total
                # Early on the light pieces, towards the boss the heavy ones.
                ks = [k for k in kinds if k != last and weights[k] > 0 and k not in dead] or                      [k for k in kinds if weights[k] > 0 and k not in dead]
                if not ks:
                    return
                ws = [weights[k] * (0.4 if frac < 0.25 and k in ("hover_heavy", "carrier_assault", "convoy", "ground_heavy") else
                                    1.6 if frac > 0.6 and k in ("hover_heavy", "carrier_assault", "sides_pincer", "random_storm", "convoy") else 1.0)
                      for k in ks]
                k = rng.choices(ks, ws)[0]
                res = comp.piece(k)
                if not res:
                    dead.add(k)
                    continue
                ev, th, secs, _ = res
                if done + th > total * 1.15 and done > total * 0.6:
                    continue
                pieces.append((ev, secs * (0.4 + 0.6 * min(1.0, comp.k))))
                done += th
                last = k
            if not pieces:
                return
            pace = [1.3 - 0.6 * i / max(1, len(pieces) - 1) for i in range(len(pieces))]
            s = (t1 - t0) / sum(secs * pc for (_, secs), pc in zip(pieces, pace))
            # Too sparse: smaller pieces, more of them; too crowded: bigger ones.
            if 0.8 <= s <= 1.25 or (s > 1.25 and comp.k <= 0.3) or (s < 0.8 and comp.k >= 1.4):
                break
            comp.k = max(0.3, min(1.4, comp.k * s ** -0.8))
        # Spread over the flight without holes: the gaps shrink towards the boss.
        density.append("%s%s x%.1f k%.1f" % (cat, "+" if lvl else "", s, comp.k))
        t = t0
        for (ev, secs), pc in zip(pieces, pace):
            tt = min(t, t1)
            for dt, line in ev:
                events.append((round(tt + dt, 1), line + (" diff=3" if lvl else "")))
            t += secs * pc * s * rng.uniform(0.85, 1.15)

    fill("air", 0, AIR, 3, stop)
    fill("ground", 0, GROUND, 6, stop - 4)
    fill("obst", 0, OBST, 8, stop - 6)
    fill("air", 3, AIR, 10, stop)
    fill("ground", 3, GROUND, 14, stop - 4)
    fill("obst", 3, OBST, 14, stop - 6)
    for t, w, rest in frame:
        if w == "big":
            for i in range(rest[1]):
                events.append((round(rng.uniform(10, stop - 8), 1), "obstacle %s x=%d path=drift speed=%d%s" % (
                    rest[0], rng.randint(120, 600), rng.randint(40, 65), " diff=" + rest[2] if rest[2] else "")))

    scale = stop / max(1.0, (boss_t or end_t) - 6)
    carriers = [i for i, (t, l) in enumerate(events) if l.startswith("wave ") and "diff=" not in l
                and int((re.search(r" n=(\d+)", l) or [0, 1])[1]) >= 3]
    for t, w, rest in frame:
        if w == "drop" and carriers:
            i = min(carriers, key=lambda j: abs(events[j][0] - t * scale))
            carriers.remove(i)
            events[i] = (events[i][0], events[i][1] + " " + " ".join(rest))
        elif w == "prize":
            events.append((round(min(stop - 4, max(12, t * scale + rng.uniform(-5, 5)))), " ".join(rest)))

    # The frame: scroll changes, credits, crystals, keys, plans, the boss's music and warning, the end.
    span = stop - 3
    credits = [rest for t, w, rest in frame if w == "pickup" and rest and rest[0] == "credits"]
    for i, rest in enumerate(credits):
        if boss_t and i == len(credits) - 1 and any(t > boss_t for t, w, r in frame if w == "pickup" and r and r[0] == "credits"):
            events.append((boss_t + 4, "pickup credits x=360 " + " ".join(x for x in rest if x.startswith("value="))))
            continue
        t = 3 + span * (i + 0.5) / max(1, len(credits)) + rng.uniform(-6, 6)
        events.append((round(t), "pickup credits x=%d %s" % (rng.randint(160, 560), " ".join(x for x in rest if x.startswith("value=")))))
    cube = 0
    for frac in (0.28, 0.68):
        cube += 1
        events.append((round(3 + span * frac + rng.uniform(-5, 5)), "pickup cube x=%d item=CUBE%d" % (rng.randint(140, 580), cube)))
    for t, w, rest in frame:
        if w == "pickup" and rest and rest[0] in ("key", "plan"):
            tt = min(stop - 2, max(10, t * stop / max(1.0, (boss_t or end_t) - 6) + rng.uniform(-6, 6)))
            events.append((round(tt), "pickup " + " ".join(rest)))
        elif w == "pickup" and rest and rest[0] not in ("credits", "cube"):
            events.append((round(min(stop, t * stop / max(1.0, (boss_t or end_t) - 6))), "pickup " + " ".join(rest)))
    if any(w == "scroll" for _, w, _ in frame):
        base = next((l.split()[1] for l in head if l.split()[0] == "scroll"), "60")
        fast = max(int(r[0]) for _, w, r in frame if w == "scroll")
        if fast > int(base):
            t = round(3 + span * rng.uniform(0.45, 0.62))
            events.append((t, "scroll %d" % fast))
            events.append((t + rng.randint(14, 22), "scroll %s" % base))
    for t, w, rest in frame:
        if w in ("music", "warn", "clear") and boss_t and abs(t - boss_t) < 10:
            events.append((t, " ".join([w] + rest)))
    if boss:
        events.append((boss_t, " ".join(["boss", boss[1]] + boss[2])))
    events.append((end_t, "end"))

    # The radio calls: the boss missions' calls belong to their boss; the others spread over the flight.
    centric = key in ("05", "10")
    if centric and not (ep == 1 and key == "05"):
        rt = [(boss_t - 2, ""), (boss_t + 5, " hold=0"), (boss_t + 16, " hold=0"), (boss_t + 1, "")]
    elif centric:
        rt = [(round(3 + span * 0.4), ""), (boss_t + 5, " hold=0"), (boss_t + 16, " hold=0"), (boss_t + 1, "")]
    elif boss:
        rt = [(1, ""), (round(3 + span * 0.36), ""), (round(3 + span * 0.7), ""), (boss_t + 1, "")]
    else:
        rt = [(1, ""), (round(3 + span * 0.36), ""), (round(3 + span * 0.68), ""), (round(end_t - 10), "")]
    # Four more: early, before the middle, after it and late (in a boss fight: one more while it lasts).
    if centric:
        before = boss_t if boss_t else end_t
        rt += [(1 if rt[0][0] > 6 else round(3 + span * 0.12), ""), (round(before * 0.3), ""), (round(before * 0.62), ""),
               (boss_t + 28, " hold=0")]
    elif boss:
        rt += [(round(3 + span * 0.18), ""), (round(min(boss_t - 4, 3 + span * 0.53)), ""), (boss_t + 6, " hold=0"),
               (boss_t + 18, " hold=0")]
    else:
        rt += [(round(3 + span * 0.12), ""), (round(3 + span * 0.22), ""), (round(3 + span * 0.52), ""),
               (round(3 + span * 0.84), "")]
    for i, (t, extra) in enumerate(rt):
        events.append((t, "text %s_r%d%s" % (name, i + 1, extra)))

    events.sort(key=lambda e: (e[0], 0 if e[1].startswith(("scroll", "music", "warn")) else 1))
    out = ["# Part two, episode %d: %s (%s). Composed by tools/compose_missions2.py (style: %s)." % (ep, title, title_en, STYLE[ep][key]),
           "", "level " + name, '  title "%s"' % title, '  title_en "%s"' % title_en, "  theme " + theme] + head + \
          ["  briefing %s_brief" % name, ""]
    for t, line in events:
        out.append("  at %-5s %s" % (("%g" % t), line))
    return "\n".join(out) + "\n", density


def main():
    only = [x for x in sys.argv[1:] if x != "--all"]
    if not only and "--all" not in sys.argv:
        sys.exit("name the missions, or --all: this writes over what was added to them by hand")
    for ep in PLAN:
        cube_no = 0
        for key in PLAN[ep]:
            name = "e%d_%s" % (ep, key)
            text, density = compose(ep, key, 7000 + 97 * ep + sum(map(ord, key)))
            # The crystals numbered through the episode, two a mission (as the stories have them).
            for i in (1, 2):
                cube_no += 1
                text = text.replace("item=CUBE%d" % i, "item=e%d_c%02d" % (ep, cube_no))
            if only and name not in only:
                continue
            with open(os.path.join(ROOT, "data", "levels", "e%d" % ep, name + ".txt"), "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
            n = sum(1 for l in text.split("\n") if " wave " in l or " ground " in l or " obstacle " in l)
            print("%s %-24s %3d waves  spread %s" % (name, PLAN[ep][key][1], n, ", ".join(density)))


if __name__ == "__main__":
    main()
