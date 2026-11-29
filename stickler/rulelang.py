"""rule_lang: the rule is GIVEN in words (no examples), and the model must apply it exactly to a big grid.

The same 40 puzzles (4 families x 10 seeds, extra-large 26-30 grids) are asked in 5 languages:
English, Hindi, Tamil, Bengali, Marathi. Only the words change; the rule, the grid and the answer are
identical across languages, so any drop is about reading the rule, not about the puzzle.

    life       Life-like automaton: born / stay counts over the 8 neighbours, one colour
    count      empty squares coloured by how many of their 4 side neighbours are filled
    sizecolor  each shape recoloured by its number of squares
    gravity    every square slides one way; one colour may be a fixed wall

The base puzzles come from the existing generators (stickler/hard.py, stickler/families.py) and the
answer is the rule engine's output there. All wording lives in stickler/rulelang_templates.py.
"""
from __future__ import annotations

from copy import copy

from .grid import dims, to_text
from .rulelang_templates import LANGS, T

FAMILIES = ("life", "count", "sizecolor", "gravity")
SEEDS = range(10)
SIZE = "xl"


def base_task(family: str, seed: int, size: str = SIZE):
    if family == "gravity":
        from .families import generate_family
        return generate_family(seed, "gravity", size)
    from .hard import generate_hard
    return generate_hard(seed, family, size)


def _nums(xs):
    return ", ".join(str(x) for x in xs)


def _table(pairs):
    return ", ".join(f"{k} → {v}" for k, v in sorted(pairs))


def rule_fields(task) -> dict:
    """The numbers a template needs, read from the rule object the answer was computed with."""
    rule = task.chain[0]
    fam = rule.family
    if fam == "life":
        p = dict(rule.params)
        return {"born": _nums(p["born"]), "stay": _nums(p["stay"]), "c": p["c"]}
    if fam in ("count", "sizecolor"):
        return {"table": _table(dict(rule.params)["map"])}
    if fam == "gravity":
        d, fixed = rule.params
        return {"dir": d, "fixed": fixed}
    raise ValueError(fam)


def rule_text(task, lang: str) -> str:
    t, f, fam = T[lang], rule_fields(task), task.chain[0].family
    if fam == "gravity":
        wall = t["wall"].format(f=f["fixed"]) if f["fixed"] else ""
        line = t["lines"]["col" if f["dir"] in ("up", "down") else "row"]
        return t["gravity"].format(dir=t["dirs"][f["dir"]], wall=wall, line=line)
    return t[fam].format(**f)


def prompt(task) -> str:
    t, lang = T[task.lang], task.lang
    h, w = dims(task.test_in)
    return "\n".join([t["frame"], "", "```grid", "0 1 0", "1 1 1", "```", "",
                      f"## {t['rule_h']}", "", rule_text(task, lang), "",
                      f"## {t['input_h'].format(h=h, w=w)}", "```", to_text(task.test_in), "```", "",
                      t["ask"]])


def make(family: str, seed: int, lang: str, base=None):
    t = copy(base or base_task(family, seed))
    t.base_id = t.id
    t.id, t.depth, t.train = f"lang-{lang}-{t.base_id}", lang, []
    t.kind, t.lang = "rulelang", lang
    return t


def rule_lang_suite(langs=tuple(LANGS)):
    bases = [base_task(f, s) for f in FAMILIES for s in SEEDS]
    return [make(b.chain[0].family, b.seed, lang, b) for lang in langs for b in bases]
