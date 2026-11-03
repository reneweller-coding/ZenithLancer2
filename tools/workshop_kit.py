"""Builds a sequel's own workshop from part one's goods (tools/part1/items): every new good takes the slot, tier and
price of a part-one good, its template, and brings its own name, text, look, model and way of firing. Its strength is
matched to the template's by the game's own nominal damage a second (Data.cpp weaponDps) at every level, so part one's
tested economy and difficulty curve carry over while the guns themselves are new.

The content (the goods, ships, sidekicks and pilots) lives in tools/gen_workshop2.py / gen_workshop3.py; this file
only reads, balances and writes. The same file sits in both sequels.
"""
import math
import os
import re

TOOLS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TOOLS)
PART1 = os.path.join(TOOLS, "part1", "items")
KINDS = ("front", "rear", "ship", "sidekick", "generator", "shield", "special")


def rng(v):
    """A value or a range a..b as a pair."""
    if ".." in v:
        a, b = v.split("..")
        return float(a), float(b)
    return float(v), float(v)


def num(x):
    """A short number for the data files."""
    if abs(x) >= 100:
        return "%d" % round(x)
    s = ("%.1f" if abs(x) >= 10 else "%.2f") % x
    return s.rstrip("0").rstrip(".") if "." in s else s


def rtext(a, b):
    return num(a) if num(a) == num(b) else "%s..%s" % (num(a), num(b))


def half_up(x):
    return math.floor(x + 0.5)


class Shot:
    """One shot line: its kind and its key=value pairs in their order."""

    def __init__(self, text):
        w = text.split()
        if w[0] == "shot":
            w = w[1:]
        self.kind = w[0]
        self.kv, self.order = {}, []
        for t in w[1:]:
            k, v = t.split("=", 1)
            self.kv[k] = v
            self.order.append(k)
        if "dmg" not in self.kv:
            self.kv["dmg"] = "4"
            self.order.append("dmg")
        self.dmg = list(rng(self.kv["dmg"]))

    def span(self):
        lv = self.kv.get("lv")
        if not lv:
            return 1, 11
        a, b = lv.split("-") if "-" in lv else (lv, lv)
        return int(a), int(b)

    def mode(self):
        return int(self.kv.get("mode", 0))

    def eff(self):
        """What the nominal damage leaves out: splinters, a seed's ring, a boomerang's way back, a tether's width."""
        split = float(self.kv.get("split", "8" if self.kind == "seed" else "0").split("..")[-1])
        if self.kind == "seed":
            return 1.0 + 0.12 * split
        f = 1.0 + 0.15 * split
        if self.kind == "boomerang" or self.kv.get("return"):
            f *= 1.5
        if self.kind == "tether" or self.kv.get("span"):
            f *= 1.25
        return f

    def at(self, key, u, d):
        if key == "dmg":
            return self.dmg[0] + (self.dmg[1] - self.dmg[0]) * u
        if key not in self.kv:
            return d
        a, b = rng(self.kv[key])
        return a + (b - a) * u

    def text(self):
        self.kv["dmg"] = rtext(*self.dmg)
        return "shot " + self.kind + " " + " ".join("%s=%s" % (k, self.kv[k]) for k in self.order)


def per_volley(shots, lv, mode, levels=True, eff=False):
    per = 0.0
    for s in shots:
        a, b = s.span() if levels else (1, 11)
        if levels and (lv < a or lv > b):
            continue
        if s.mode() not in (0, mode):
            continue
        u = (lv - a) / (b - a) if levels and b > a else 0.0
        n = max(1, half_up(s.at("n", u, 1)))
        d = s.at("dmg", u, 4)
        every = max(1.0, float(s.kv.get("every", 1)))
        if s.kind == "side":
            n *= 2
        if s.kind == "chain":
            n = 1.0 + 0.7 * s.at("chain", u, 2)
        if s.kind == "flame":
            n *= 1.5
        per += n * d / every * (s.eff() if eff else 1.0)
    return per


def dps(shots, rate, lv, mode=1, eff=False):
    t = (lv - 1) / 10.0
    return per_volley(shots, lv, mode, True, eff) * (rate[0] + (rate[1] - rate[0]) * t)


class Good:
    """A good of the workshop: its kind, name, fields (key -> raw text, in order) and shot lines."""

    def __init__(self, kind, name):
        self.kind, self.name = kind, name
        self.fields, self.shots = {}, []

    def get(self, k, d=None):
        return self.fields.get(k, d)


def read_items(folder=PART1):
    goods = {}
    for f in sorted(os.listdir(folder)):
        cur = None
        for line in open(os.path.join(folder, f), encoding="utf-8"):
            m = re.match(r"(%s)\s+(\S+)" % "|".join(KINDS), line)
            if m:
                cur = Good(m.group(1), m.group(2))
                goods[cur.name] = cur
                continue
            m = re.match(r"  (\S+)\s+(.*)", line)
            if m and cur:
                if m.group(1) == "shot":
                    cur.shots.append(Shot(m.group(2)))
                else:
                    cur.fields[m.group(1)] = m.group(2).strip()
    return goods


def expand_steps(shots):
    """Splits a line whose count n grows over its levels into one line per count, so the balance can give each step
    its own damage (otherwise the count's jumps leave a saw tooth of strength over the levels)."""
    out = []
    for s in shots:
        if ".." not in s.kv.get("n", "") or "lv" not in s.kv:
            out.append(s)
            continue
        a, b = s.span()
        groups = []
        for lv in range(a, b + 1):
            u = (lv - a) / (b - a) if b > a else 0.0
            n = max(1, half_up(s.at("n", u, 1)))
            if groups and groups[-1][2] == n:
                groups[-1][1] = lv
            else:
                groups.append([lv, lv, n])
        for g0, g1, n in groups:
            u0 = (g0 - a) / (b - a) if b > a else 0.0
            u1 = (g1 - a) / (b - a) if b > a else 0.0
            parts = []
            for k in s.order:
                if k == "lv":
                    parts.append("lv=%d-%d" % (g0, g1))
                elif k == "n":
                    parts.append("n=%d" % n)
                elif k == "dmg":
                    parts.append("dmg=%s" % rtext(s.at("dmg", u0, 4), s.at("dmg", u1, 4)))
                elif ".." in s.kv[k]:
                    x, y = rng(s.kv[k])
                    parts.append("%s=%s" % (k, rtext(x + (y - x) * u0, x + (y - x) * u1)))
                else:
                    parts.append("%s=%s" % (k, s.kv[k]))
            out.append(Shot(s.kind + " " + " ".join(parts)))
    return out


def balance_gun(shots, rate, tpl, modes):
    """Scales the damage of the new gun's lines until its damage a second meets the template's at every level."""
    trate = rng(tpl.get("rate"))
    worst = 0.0
    # Each level pulls the lines firing at it towards the template, the line's two ends by where the level lies on it.
    for it in range(400):
        lr = 0.35 if it < 300 else 0.1
        for m in modes:
            for lv in range(1, 12):
                t, n = dps(tpl.shots, trate, lv, m), dps(shots, rate, lv, m, True)
                if n <= 0 or t <= 0:
                    continue
                ratio = t / n
                for s in shots:
                    a, b = s.span()
                    if s.mode() not in (0, m) or lv < a or lv > b:
                        continue
                    u = (lv - a) / (b - a) if b > a else 0.5
                    k = lr / len(modes) if s.mode() == 0 else lr
                    s.dmg[0] *= ratio ** (k * (1 - u))
                    s.dmg[1] *= ratio ** (k * u)
    for m in modes:
        for lv in range(1, 12):
            t, n = dps(tpl.shots, trate, lv, m), dps(shots, rate, lv, m, True)
            if t > 0:
                worst = max(worst, abs(n / t - 1.0))
    return worst


def balance_side(shots, rate, tpl):
    t = per_volley(tpl.shots, 1, 1, False) * float(tpl.get("rate"))
    n = per_volley(shots, 1, 1, False, True) * rate
    for s in shots:
        s.dmg = [d * t / n for d in s.dmg]


QUOTE = ("title", "title_en", "desc", "desc_en", "mode1", "mode1_en", "mode2", "mode2_en")


def entry(kind, name, fields, shots=()):
    out = ["%s %s" % (kind, name)]
    for k, v in fields:
        if v is None:
            continue
        out.append('  %s "%s"' % (k, v) if k in QUOTE else "  %s %s" % (k, v))
    out += ["  " + s.text() for s in shots]
    return "\n".join(out) + "\n"


def gun(tpl, name, de, en, desc, desc_en, sound, shots, rate=None, modes=None, report=None):
    """A front or rear gun on a template: the template's price, tier, rate and energy unless rate is given."""
    shots = expand_steps([Shot(s) for s in shots])
    trate = rng(tpl.get("rate"))
    r = rng(rate) if rate else trate
    worst = balance_gun(shots, r, tpl, [1, 2] if tpl.kind == "rear" else [1])
    if report is not None:
        report.append("%-6s %-14s <- %-12s dps %5.0f / %5.0f (lv 1 / 11), off at most %2.0f %%" % (
            tpl.kind, name, tpl.name, dps(shots, r, 1), dps(shots, r, 11), worst * 100))
    e = rng(tpl.get("energy"))
    energy = (e[0] * trate[0] / r[0], e[1] * trate[1] / r[1])
    f = [("title", de), ("title_en", en), ("desc", desc), ("desc_en", desc_en), ("price", tpl.get("price")),
         ("tier", tpl.get("tier")), ("hidden", tpl.get("hidden")), ("rate", rtext(*r)), ("energy", rtext(*energy)),
         ("sound", sound)]
    if modes:
        f += [("mode1", modes[0]), ("mode1_en", modes[1]), ("mode2", modes[2]), ("mode2_en", modes[3])]
    return entry(tpl.kind, name, f, shots)


def sidekick(tpl, name, de, en, desc, desc_en, place, aim, rate, shots, extra=(), report=None):
    shots = [Shot(s) for s in shots]
    balance_side(shots, float(rate), tpl)
    if report is not None:
        report.append("side   %-14s <- %-12s dps %5.1f (%s %s)" % (name, tpl.name, per_volley(shots, 1, 1, False) * float(rate), place, aim))
    f = [("title", de), ("title_en", en), ("desc", desc), ("desc_en", desc_en), ("price", tpl.get("price")),
         ("tier", tpl.get("tier")), ("hidden", tpl.get("hidden")), ("model", name), ("place", place), ("aim", aim),
         ("rate", num(float(rate)))] + list(extra)
    return entry("sidekick", name, f, shots)


def ship(tpl, name, de, en, desc, desc_en, armor=0, speed=0, accel=0, radius=None):
    f = [("title", de), ("title_en", en), ("desc", desc), ("desc_en", desc_en), ("price", tpl.get("price")),
         ("tier", tpl.get("tier")), ("hidden", tpl.get("hidden")), ("model", name),
         ("armor", num(float(tpl.get("armor")) + armor)), ("speed", num(float(tpl.get("speed")) + speed)),
         ("accel", num(float(tpl.get("accel")) + accel)), ("radius", radius or tpl.get("radius"))]
    return entry("ship", name, f)


def system(tpl, name, de, en, desc, desc_en, **tweak):
    """A generator, shield or special: the template's values, with some of them changed (tweak: key=value)."""
    f = [("title", de), ("title_en", en), ("desc", desc), ("desc_en", desc_en)]
    for k, v in tpl.fields.items():
        if k in QUOTE:
            continue
        f.append((k, str(tweak.pop(k)) if k in tweak else v))
    f += [(k, str(v)) for k, v in tweak.items()]
    return entry(tpl.kind, name, f)


def write(rel, head, entries):
    path = os.path.join(ROOT, rel)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(head.rstrip("\n") + "\n\n" + "\n".join(entries))
    print("wrote", rel, "(%d)" % len(entries))


def models(rel, head, specs):
    """specs: [(name, comment, [part lines])]."""
    out = [head.rstrip("\n"), ""]
    for name, comment, parts in specs:
        if comment:
            out.append("# " + comment)
        out.append("model " + name)
        out += ["  part " + p for p in parts]
        out.append("")
    path = os.path.join(ROOT, rel)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out))
    print("wrote", rel, "(%d models)" % len(specs))
