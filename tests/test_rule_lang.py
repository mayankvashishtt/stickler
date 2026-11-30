"""rule_lang (v2): an oracle that reads ONLY the English rule text must reproduce the ground truth,
every language must carry the same numbers, and a copy (no-op) answer must fail."""
import re
import string
import unittest
from collections import Counter

from stickler.agents import CopyAgent, OracleAgent
from stickler.episode import GridEnv, prompt
from stickler.rulelang import rule_lang_suite, rule_text
from stickler.rulelang_templates import LANGS, T

HOODS_BY_TEXT = {   # written from the English wording, not imported from the engine
    "the 8 squares that touch it by a side or by a corner":
        [(dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx],
    "the 4 squares that share a side with it": [(-1, 0), (1, 0), (0, -1), (0, 1)],
    "the 4 squares that touch it only at a corner": [(-1, -1), (-1, 1), (1, -1), (1, 1)],
    "the 8 squares a chess knight's move away": [(a * u, b * v) for a, b in ((2, 1), (1, 2)) for u in (1, -1) for v in (1, -1)],
    "the 2 squares to its left and the 2 squares to its right": [(0, -2), (0, -1), (0, 1), (0, 2)],
    "the 2 squares above it and the 2 squares below it": [(-2, 0), (-1, 0), (1, 0), (2, 0)],
}
N4 = [(-1, 0), (1, 0), (0, -1), (0, 1)]


def _count(g, y, x, offs):
    h, w = len(g), len(g[0])
    return sum(1 for dy, dx in offs if 0 <= y + dy < h and 0 <= x + dx < w and g[y + dy][x + dx])


def _table(text):
    return {int(a): int(b) for a, b in re.findall(r"(\d+) → (\d+)", text)}


def _slide(g, d, wall):
    rot = {"down": 0, "right": 1, "up": 2, "left": 3}[d]     # turn so the slide is "down", slide, turn back
    cw = lambda a: tuple(zip(*a[::-1]))
    ccw = lambda a: tuple(zip(*a))[::-1]
    a = g
    for _ in range(rot):
        a = cw(a)
    cols = []
    for col in zip(*a):
        new, stack = [0] * len(col), []
        for i, v in enumerate(list(col) + [None]):
            if v is None or v == wall:
                for j, u in enumerate(reversed(stack)):          # pack at the bottom of the segment
                    new[i - 1 - j] = u
                stack = []
                if v is not None:
                    new[i] = v
            elif v:
                stack.append(v)
        cols.append(new)
    a = tuple(zip(*cols))
    for _ in range(rot):
        a = ccw(a)
    return tuple(tuple(r) for r in a)


def _list(text, rx):
    return {int(v) for v in re.search(rx + r" ([\d, ]+)\.", text).group(1).split(",")}


def _offs(text):
    return next(v for k, v in HOODS_BY_TEXT.items() if "The neighbours of a square are " + k in text)


def english_step(text, g):
    """Apply one rule as the English sentence states it. Written from the text, not from the generators."""
    h, w = len(g), len(g[0])
    if text.startswith("The neighbours of a square are"):
        offs = _offs(text)
        c = int(re.search(r"becomes colour (\d)", text).group(1))
        born = _list(text, r"An empty square \(0\) becomes colour \d if this count is one of:")
        stay = _list(text, r"A coloured square keeps its colour if this count is one of:")
        return tuple(tuple((g[y][x] if _count(g, y, x, offs) in stay else 0) if g[y][x]
                           else (c if _count(g, y, x, offs) in born else 0) for x in range(w)) for y in range(h))
    if text.startswith("Number the rows 1, 2, 3, ... from the top"):
        offs = _offs(text)
        c = int(re.search(r"becomes colour (\d)", text).group(1))
        born = {k: _list(text, rf"An empty {k} square becomes colour \d if this count is one of:") for k in ("even", "odd")}
        stay = {k: _list(text, rf"A coloured {k} square keeps its colour if this count is one of:") for k in ("even", "odd")}
        out = []
        for y in range(h):
            row = []
            for x in range(w):
                k = "even" if ((y + 1) + (x + 1)) % 2 == 0 else "odd"
                n = _count(g, y, x, offs)
                row.append((g[y][x] if n in stay[k] else 0) if g[y][x] else (c if n in born[k] else 0))
            out.append(tuple(row))
        return tuple(out)
    if text.startswith("Only colours"):
        offs = _offs(text)
        a, b = map(int, re.match(r"Only colours (\d) and (\d) are used", text).groups())
        tie = int(re.search(r"same number of its neighbours, it becomes colour (\d)", text).group(1))
        born = _list(text, r"becomes coloured if this count is one of:")
        stay = _list(text, r"A coloured square keeps its colour if this count is one of:")
        out = []
        for y in range(h):
            row = []
            for x in range(w):
                n = _count(g, y, x, offs)
                if g[y][x]:
                    row.append(g[y][x] if n in stay else 0)
                elif n in born:
                    na = sum(1 for dy, dx in offs if 0 <= y + dy < h and 0 <= x + dx < w and g[y + dy][x + dx] == a)
                    nb = sum(1 for dy, dx in offs if 0 <= y + dy < h and 0 <= x + dx < w and g[y + dy][x + dx] == b)
                    row.append(a if na > nb else b if nb > na else tie)
                else:
                    row.append(0)
            out.append(tuple(row))
        return tuple(out)
    if text.startswith("Coloured squares (not 0) do not change"):
        tab = _table(text)
        return tuple(tuple(g[y][x] or tab[_count(g, y, x, N4)] for x in range(w)) for y in range(h))
    if text.startswith("Every coloured square slides"):
        m = re.search(r"Squares of colour (\d) never move", text)
        return _slide(g, re.search(r"slides (\w+) as far", text).group(1), int(m.group(1)) if m else None)
    raise ValueError(text[:40])


def english_oracle(text, g):
    if text.startswith("Apply the rule below 3 times in a row"):
        r = re.search(r"The rule: (.*?)\n\nGive only", text, re.S).group(1)
        for _ in range(3):
            g = english_step(r, g)
        return g
    if text.startswith("Apply these 3 rules one after the other."):
        a = re.search(r"Step 1: (.*?)\n\nStep 2", text, re.S).group(1)
        b = re.search(r"Step 2 \(.*?\): (.*?)\n\nStep 3", text, re.S).group(1)
        c = re.search(r"Step 3 \(.*?\): (.*?)\n\nGive only", text, re.S).group(1)
        return english_step(c, english_step(b, english_step(a, g)))
    raise ValueError(text[:40])


class RuleLang(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks = rule_lang_suite()

    def test_shape(self):
        self.assertEqual(len(self.tasks), 40 * len(LANGS))
        ids = {lang: sorted(t.base_id for t in self.tasks if t.lang == lang) for lang in LANGS}
        for lang in LANGS:
            self.assertEqual(ids[lang], ids["en"])
            self.assertEqual(len(ids[lang]), 40)
        for t in self.tasks:
            self.assertGreaterEqual(min(len(t.test_in), len(t.test_in[0])), 35, t.id)

    def test_english_oracle_reproduces_truth(self):
        for t in self.tasks:
            if t.lang == "en":
                self.assertEqual(english_oracle(rule_text(t, "en"), t.test_in), t.test_out, t.id)

    def test_same_numbers_in_every_language(self):
        en = {t.base_id: Counter(re.findall(r"\d+", rule_text(t, "en"))) for t in self.tasks if t.lang == "en"}
        for t in self.tasks:
            self.assertEqual(Counter(re.findall(r"\d+", rule_text(t, t.lang))), en[t.base_id], t.id)

    def test_same_grid_and_truth_across_languages(self):
        by = {}
        for t in self.tasks:
            by.setdefault(t.base_id, []).append(t)
        for ts in by.values():
            self.assertEqual(len({(t.test_in, t.test_out) for t in ts}), 1)

    def test_templates_complete(self):
        keys = set(T["en"])
        for lang in LANGS:
            self.assertEqual(set(T[lang]), keys, lang)
            for k, v in T[lang].items():
                if isinstance(v, str):
                    fields = {f for _, f, _, _ in string.Formatter().parse(v) if f}
                    en_fields = {f for _, f, _, _ in string.Formatter().parse(T["en"][k]) if f}
                    self.assertEqual(fields, en_fields, (lang, k))
                else:
                    self.assertEqual(set(v), set(T["en"][k]), (lang, k))
        for t in self.tasks:
            p = prompt(t)
            self.assertNotRegex(p, r"\{[a-z]+\}")
            self.assertIn("```grid", p)

    def test_oracle_solves(self):
        for t in self.tasks:
            o = OracleAgent()
            o.reset(t)
            env = GridEnv(t)
            env.reset()
            self.assertTrue(env.step(o.act(""))[3]["solved"], t.id)

    def test_copy_fails(self):
        for t in self.tasks:
            o = CopyAgent()
            o.reset(t)
            env = GridEnv(t)
            env.reset()
            self.assertFalse(env.step(o.act(""))[3]["solved"], t.id)

    def test_shortcuts_fail(self):
        """Stopping after round 1 or 2 (or skipping the first step) gives a different grid."""
        from stickler.rulelang import _run
        for t in self.tasks:
            if t.lang == "en":
                seq = _run(t.chain, t.test_in)
                self.assertEqual(len(set(seq)), 4, t.id)
                self.assertNotEqual(_run(t.chain[1:], t.test_in)[-1], t.test_out, t.id)


if __name__ == "__main__":
    unittest.main()
