"""rule_lang: the rule is GIVEN in words (no examples), and the model must apply it exactly to a very
big grid (35-45 squares a side).

The same 40 puzzles (4 families x 10 seeds) are asked in 5 languages: English, Hindi, Tamil, Bengali,
Marathi. Only the words change; the rule, the grid and the answer are identical across languages, so any
drop is about reading the rule, not about the puzzle.

    hoodlife     a Life-like rule on a neighbourhood stated in words: 4 sides, diagonals only, knight
                 moves, 2 along the row, or 2 along the column (the Hard board's rules, but told)
    life_count   2 rules in a row: a Life step (8 neighbours), then colour every empty square by how many
                 of its 4 side neighbours are filled
    hood_count   2 rules in a row: a Life-like rule on a stated neighbourhood (as hoodlife), then colour every
                 empty square by how many of its 4 side neighbours are filled
    fall_count   2 rules in a row: slide one way, then colour the empty squares by filled side neighbours

The answer is the rule engine's output (stickler/hard.py LocalRule, stickler/families.py gravity, and
SizeBucket below). All wording lives in stickler/rulelang_templates.py.
"""
from __future__ import annotations

import random
from copy import copy
from dataclasses import dataclass
from typing import Tuple

from .families import gravity_rule
from .gen import SIZES, Task
from .grid import Grid, dims, make, objects, to_text
from .hard import HOODS, LocalRule
from .rulelang_templates import LANGS, T

FAMILIES = ("hoodlife", "life_count", "hood_count", "fall_count")
SEEDS = range(10)
SIZE = "giant"


@dataclass(frozen=True)
class SizeBucket:
    """Recolour each same-colour shape (side-connected) by its size: table for 1..big-1, colour d for big+."""
    family = "sizebucket"
    params: Tuple

    def apply(self, g: Grid) -> Grid:
        table, big, d = self.params
        t = dict(table)
        out = [list(r) for r in g]
        for _, cells in objects(g):
            c = d if len(cells) >= big else t[len(cells)]
            for y, x in cells:
                out[y][x] = c
        return make(out)

    def describe(self):
        table, big, d = self.params
        return "recolour shapes by size: " + ", ".join(f"{k}->{v}" for k, v in table) + f", {big}+->{d}"

    def __str__(self):
        return f"sizebucket{self.params}"


# ---- generation ----------------------------------------------------------------------
def _rand(rng, h, w, dens, cols, wall=None, wall_dens=0.0):
    g = []
    for _ in range(h):
        row = []
        for _ in range(w):
            u = rng.random()
            row.append(wall if wall and u < wall_dens else (rng.choice(cols) if u < wall_dens + dens else 0))
        g.append(row)
    return make(g)


def _live(g):
    h, w = dims(g)
    return sum(1 for r in g for v in r if v) / (h * w)


def _diff(a, b):
    h, w = dims(a)
    return sum(1 for ra, rb in zip(a, b) for u, v in zip(ra, rb) if u != v) / (h * w)


def _count_rule(rng, avoid):
    cols = rng.sample([c for c in range(1, 10) if c not in avoid], 4)
    return LocalRule("count", (("map", ((0, 0),) + tuple((k, cols[k - 1]) for k in range(1, 5))),))


def _empty_counts(g):
    from .hard import N4, _n
    h, w = dims(g)
    return {_n(g, y, x, N4) for y in range(h) for x in range(w) if not g[y][x]}


def base_task(family: str, seed: int, size: str = SIZE, tries: int = 2000):
    rng = random.Random(seed * 7349 + sum(map(ord, family)) * 41 + 5)
    lo, hi = SIZES[size]
    for _ in range(tries):
        h, w = rng.randint(lo, hi), rng.randint(lo, hi)
        c = rng.randint(1, 9)
        if family in ("hoodlife", "hood_count"):
            hood = rng.choice(sorted(HOODS))
            top = len(HOODS[hood])
            born = tuple(sorted(rng.sample(range(1, top + 1), rng.randint(1, 2))))
            stay = tuple(sorted(rng.sample(range(0, top + 1), rng.randint(1, 3))))
            chain = [LocalRule("hood", (("born", born), ("stay", stay), ("c", c), ("hood", hood)))]
            if family == "hood_count":
                chain.append(_count_rule(rng, {c}))
            g = _rand(rng, h, w, rng.uniform(0.25, 0.45), [c])
        elif family == "life_count":
            born = tuple(sorted(rng.sample(range(1, 9), rng.randint(1, 3))))
            stay = tuple(sorted(rng.sample(range(0, 9), rng.randint(2, 4))))
            chain = [LocalRule("life", (("born", born), ("stay", stay), ("c", c))), _count_rule(rng, {c})]
            g = _rand(rng, h, w, rng.uniform(0.25, 0.45), [c])
        else:
            cols = rng.sample(range(1, 10), rng.randint(2, 3))
            wall = rng.choice([None, rng.choice([x for x in range(1, 10) if x not in cols])])
            fall = gravity_rule(rng.choice(["down", "up", "left", "right"]), wall)
            g = _rand(rng, h, w, rng.uniform(0.2, 0.35), cols, wall, 0.05 if wall else 0.0)
            if family == "fall_size":
                big = rng.choice([4, 5])
                chain = [fall, SizeBucket((tuple((k, rng.randint(1, 9)) for k in range(1, big)), big, rng.randint(1, 9)))]
            else:
                chain = [fall, _count_rule(rng, set(cols) | {wall})]
        mid = chain[0].apply(g)
        out = chain[-1].apply(mid) if len(chain) > 1 else mid
        if out == g or _diff(g, out) < 0.15:
            continue
        if family in ("hoodlife", "life_count", "hood_count") and not 0.1 <= _live(mid) <= 0.65:
            continue
        if family in ("life_count", "hood_count", "fall_count") and len(_empty_counts(mid) - {0}) < 4:
            continue        # every row of the count table is used
        if family == "fall_size":
            sizes, big = {len(cells) for _, cells in objects(mid)}, chain[1].params[1]
            if not set(range(1, big)) <= sizes or max(sizes) < big:
                continue    # every size bucket is used
        return Task(id=f"{family}-{size}/{seed}", seed=seed, depth=family, size=size, chain=chain, train=[],
                    test_in=g, test_out=out, effective_depth=len(chain))
    raise RuntimeError(f"no {family} puzzle for seed {seed}")


# ---- wording -------------------------------------------------------------------------
def _nums(xs):
    return ", ".join(str(x) for x in xs)


def _table(pairs):
    return ", ".join(f"{k} → {v}" for k, v in sorted(pairs))


def step_text(rule, lang: str) -> str:
    t = T[lang]
    fam = rule.family
    if fam in ("life", "hood"):
        p = dict(rule.params)
        hood = t["hoods"]["n8" if fam == "life" else p["hood"]]
        return t["life"].format(hood=hood, born=_nums(p["born"]), stay=_nums(p["stay"]), c=p["c"])
    if fam == "count":
        return t["count"].format(table=_table(dict(rule.params)["map"]))
    if fam == "sizebucket":
        table, big, d = rule.params
        return t["sizebucket"].format(table=_table(table), big=big, d=d)
    if fam == "gravity":
        d, fixed = rule.params
        wall = t["wall"].format(f=fixed) if fixed else ""
        line = t["lines"]["col" if d in ("up", "down") else "row"]
        return t["gravity"].format(dir=t["dirs"][d], wall=wall, line=line)
    raise ValueError(fam)


def rule_text(task, lang: str) -> str:
    steps = [step_text(r, lang) for r in task.chain]
    return steps[0] if len(steps) == 1 else T[lang]["chain"].format(a=steps[0], b=steps[1])


def prompt(task) -> str:
    t, lang = T[task.lang], task.lang
    h, w = dims(task.test_in)
    return "\n".join([t["frame"], "", "```grid", "0 1 0", "1 1 1", "```", "",
                      f"## {t['rule_h']}", "", rule_text(task, lang), "",
                      f"## {t['input_h'].format(h=h, w=w)}", "```", to_text(task.test_in), "```", "",
                      t["ask"]])


def make_task(base, lang: str):
    t = copy(base)
    t.base_id = base.id
    t.id, t.depth, t.train = f"lang-{lang}-{base.id}", lang, []
    t.kind, t.lang = "rulelang", lang
    return t


def rule_lang_suite(langs=tuple(LANGS)):
    bases = [base_task(f, s) for f in FAMILIES for s in SEEDS]
    return [make_task(b, lang) for lang in langs for b in bases]
