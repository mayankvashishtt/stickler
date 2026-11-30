"""rule_lang (v2, harder): the rule is GIVEN in words (no examples), and the model must apply it exactly to a
very big grid (35-45 squares a side), for 3 rounds.

The same 40 puzzles (4 families x 10 seeds) are asked in English and Hindi. Only the words change; the rule,
the grid and the answer are identical across languages, so any drop is about reading the rule, not the puzzle.

    hood3        a Life-like rule on a neighbourhood stated in words (8 around, 4 sides, diagonals only, knight
                 moves, 2 along the row, 2 along the column), applied 3 times
    parity3      the same, but squares are even or odd by row number + column number, and even and odd squares
                 have their own birth and keep lists; applied 3 times
    duel3        two colours: a Life-like rule where a newborn square takes the colour most of its neighbours
                 have (ties go to the first colour), survivors keep theirs; applied 3 times
    alt3         two Life-like rules that take turns: rule A, then rule B, then rule A again. A and B have
                 different neighbourhoods, lists and birth colours (survivors keep their colour, so the grid
                 ends up two-coloured, but counts ignore colour)

v1 (40 puzzles of 1-2 steps: hood life, life→count, hood→count, slide→count) is in git history. Fable 5.2
solved 33/40 of it in English, so it no longer separated models.

Every puzzle is kept only if each of its 3 rounds changes at least 8% of the squares, no grid repeats, and
every clause of the rule is exercised (the even/odd split, the tie rule and rule B all change the answer).
The answer is computed by `Stated` below; tests/test_rule_lang.py re-derives it from the English text alone.
"""
from __future__ import annotations

import random
from copy import copy
from dataclasses import dataclass
from typing import Tuple

from .gen import SIZES, Task
from .grid import Grid, dims, make, to_text
from .hard import HOODS, N8, _n
from .rulelang_templates import LANGS, T

FAMILIES = ("hood3", "parity3", "duel3", "alt3")
SEEDS = range(10)
SIZE = "giant"
ROUNDS = 3
ALL_HOODS = dict(HOODS, n8=N8)


@dataclass(frozen=True)
class Stated:
    """One rule as the text states it.

    kind "life":   neighbours = ALL_HOODS[hood]; empty -> c if count in born; coloured keeps its colour if
                   count in stay; else 0.
    kind "parity": as life, but (born, stay) are chosen by the parity of row + column: params born=(even, odd),
                   stay=(even, odd).
    kind "duel":   as life, but a newborn takes colour a or b, whichever more neighbours have (tie -> a).
    """
    kind: str
    params: Tuple

    @property
    def family(self):
        return self.kind

    def apply(self, g: Grid) -> Grid:
        p = dict(self.params)
        h, w = dims(g)
        out = [list(r) for r in g]
        offs = ALL_HOODS[p["hood"]]
        for y in range(h):
            for x in range(w):
                n = _n(g, y, x, offs)
                if self.kind == "parity":
                    k = (y + x) % 2          # 0-based y + x has the same parity as 1-based row + column
                    born, stay = p["born"][k], p["stay"][k]
                else:
                    born, stay = p["born"], p["stay"]
                if g[y][x]:
                    out[y][x] = g[y][x] if n in stay else 0
                elif n in born:
                    if self.kind == "duel":
                        a, b = p["a"], p["b"]
                        na = sum(1 for dy, dx in offs if 0 <= y + dy < h and 0 <= x + dx < w and g[y + dy][x + dx] == a)
                        out[y][x] = a if na >= n - na else b
                    else:
                        out[y][x] = p["c"]
                else:
                    out[y][x] = 0
        return make(out)

    def describe(self) -> str:
        p = dict(self.params)
        return f"{self.kind} rule on {p['hood']}: " + ", ".join(f"{k}={v}" for k, v in self.params if k != "hood")

    def __str__(self):
        return f"{self.kind}{self.params}"


# ---- generation ----------------------------------------------------------------------
def _rand(rng, h, w, dens, cols):
    return make([[rng.choice(cols) if rng.random() < dens else 0 for _ in range(w)] for _ in range(h)])


def _live(g):
    h, w = dims(g)
    return sum(1 for r in g for v in r if v) / (h * w)


def _diff(a, b):
    h, w = dims(a)
    return sum(1 for ra, rb in zip(a, b) for u, v in zip(ra, rb) if u != v) / (h * w)


def _run(chain, g):
    seq = [g]
    for r in chain:
        seq.append(r.apply(seq[-1]))
    return seq


def _lists(rng, top):
    born = tuple(sorted(rng.sample(range(1, top + 1), rng.randint(1, 2))))
    stay = tuple(sorted(rng.sample(range(0, top + 1), rng.randint(2, 3))))
    return born, stay


def _ok_seq(seq, life_steps):
    """Each round changes >= 8% of squares, no grid repeats, density stays sane after every Life round."""
    if any(_diff(a, b) < 0.08 for a, b in zip(seq, seq[1:])):
        return False
    if len(set(seq)) != len(seq):
        return False
    return all(0.12 <= _live(seq[i]) <= 0.6 for i in life_steps)


def base_task(family: str, seed: int, size: str = SIZE, tries: int = 4000):
    rng = random.Random(seed * 9173 + sum(map(ord, family)) * 53 + 11)
    lo, hi = SIZES[size]
    for _ in range(tries):
        h, w = rng.randint(lo, hi), rng.randint(lo, hi)
        hood = rng.choice(sorted(ALL_HOODS))
        top = len(ALL_HOODS[hood])
        c = rng.randint(1, 9)
        if family == "hood3":
            born, stay = _lists(rng, top)
            rule = Stated("life", (("hood", hood), ("born", born), ("stay", stay), ("c", c)))
            chain = [rule] * ROUNDS
            g = _rand(rng, h, w, rng.uniform(0.25, 0.45), [c])
        elif family == "parity3":
            (be, se), (bo, so) = _lists(rng, top), _lists(rng, top)
            if be == bo or se == so:
                continue                      # both lists differ between even and odd squares
            rule = Stated("parity", (("hood", hood), ("born", (be, bo)), ("stay", (se, so)), ("c", c)))
            chain = [rule] * ROUNDS
            g = _rand(rng, h, w, rng.uniform(0.25, 0.45), [c])
        elif family == "duel3":
            born, stay = _lists(rng, top)
            if not any(b % 2 == 0 for b in born):
                continue                      # a tie must be possible, so the tie clause matters
            a, b = rng.sample(range(1, 10), 2)
            rule = Stated("duel", (("hood", hood), ("born", born), ("stay", stay), ("a", a), ("b", b)))
            chain = [rule] * ROUNDS
            g = _rand(rng, h, w, rng.uniform(0.25, 0.45), [a, b])
        else:                                 # alt3: A, B, A
            hood2 = rng.choice([x for x in sorted(ALL_HOODS) if x != hood])
            c2 = rng.choice([x for x in range(1, 10) if x != c])
            (b1, s1), (b2, s2) = _lists(rng, top), _lists(rng, len(ALL_HOODS[hood2]))
            ra = Stated("life", (("hood", hood), ("born", b1), ("stay", s1), ("c", c)))
            rb = Stated("life", (("hood", hood2), ("born", b2), ("stay", s2), ("c", c2)))
            chain = [ra, rb, ra]
            g = _rand(rng, h, w, rng.uniform(0.25, 0.45), [c])
        seq = _run(chain, g)
        out = seq[-1]
        if not _ok_seq(seq, [1, 2, 3]):
            continue
        if family == "alt3" and any(_diff(_run([r] * ROUNDS, g)[-1], out) < 0.05 for r in chain[:2]):
            continue                          # both rules matter
        if family == "parity3":               # the even/odd split matters in the answer
            p = dict(chain[0].params)
            flat = [Stated("life", (("hood", hood), ("born", p["born"][k]), ("stay", p["stay"][k]), ("c", c)))
                    for k in (0, 1)]
            if any(_diff(_run([f] * ROUNDS, g)[-1], out) < 0.05 for f in flat):
                continue
        if family == "duel3":                 # both colours survive, and the tie rule changes the answer
            p = dict(chain[0].params)
            flipped = Stated("duel", tuple((k, v) for k, v in chain[0].params if k not in ("a", "b"))
                             + (("a", p["b"]), ("b", p["a"])))
            if _run([flipped] * ROUNDS, g)[-1] == out:
                continue
            cnt = [sum(1 for r in out for v in r if v == x) for x in (p["a"], p["b"])]
            if min(cnt) < 0.05 * h * w:
                continue
        return Task(id=f"{family}-{size}/{seed}", seed=seed, depth=family, size=size, chain=chain, train=[],
                    test_in=g, test_out=out, effective_depth=len(chain))
    raise RuntimeError(f"no {family} puzzle for seed {seed}")


# ---- wording -------------------------------------------------------------------------
def _nums(xs):
    return ", ".join(str(x) for x in xs)


def step_text(rule, lang: str) -> str:
    t = T[lang]
    fam = rule.family
    if fam in ("life", "parity", "duel"):
        p = dict(rule.params)
        hood = t["hoods"][p["hood"]]
        if fam == "life":
            return t["life"].format(hood=hood, born=_nums(p["born"]), stay=_nums(p["stay"]), c=p["c"])
        if fam == "parity":
            return t["parity"].format(hood=hood, c=p["c"], born_e=_nums(p["born"][0]), born_o=_nums(p["born"][1]),
                                      stay_e=_nums(p["stay"][0]), stay_o=_nums(p["stay"][1]))
        return t["duel"].format(hood=hood, born=_nums(p["born"]), stay=_nums(p["stay"]), a=p["a"], b=p["b"])
    raise ValueError(fam)


def rule_text(task, lang: str) -> str:
    ch = task.chain
    if len(ch) == ROUNDS and all(r is ch[0] for r in ch):
        return T[lang]["repeat"].format(a=step_text(ch[0], lang))
    a, b, c = (step_text(r, lang) for r in ch)
    return T[lang]["chain"].format(a=a, b=b, c=c)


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


_CACHE = {}


def rule_lang_suite(langs=tuple(LANGS)):
    if "bases" not in _CACHE:
        _CACHE["bases"] = [base_task(f, s) for f in FAMILIES for s in SEEDS]
    return [make_task(b, lang) for lang in langs for b in _CACHE["bases"]]
