"""rule_lang: an oracle that reads ONLY the English rule text must reproduce the ground truth,
and every language must carry the same numbers."""
import re
import string
import unittest
from collections import Counter

from stickler.agents import OracleAgent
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


def _shapes(g):
    h, w = len(g), len(g[0])
    seen = set()
    for y in range(h):
        for x in range(w):
            if g[y][x] and (y, x) not in seen:
                comp, stack = [], [(y, x)]
                seen.add((y, x))
                while stack:
                    a, b = stack.pop()
                    comp.append((a, b))
                    for dy, dx in N4:
                        n = (a + dy, b + dx)
                        if 0 <= n[0] < h and 0 <= n[1] < w and n not in seen and g[n[0]][n[1]] == g[y][x]:
                            seen.add(n)
                            stack.append(n)
                yield comp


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


def english_step(text, g):
    """Apply one rule as the English sentence states it. Written from the text, not from the generators."""
    h, w = len(g), len(g[0])
    if text.startswith("The neighbours of a square are"):
        offs = next(v for k, v in HOODS_BY_TEXT.items() if text.startswith("The neighbours of a square are " + k))
        c = int(re.search(r"becomes colour (\d)", text).group(1))
        born = {int(v) for v in re.search(r"becomes colour \d if this count is one of: ([\d, ]+)\.", text).group(1).split(",")}
        stay = {int(v) for v in re.search(r"stays colour \d if this count is one of: ([\d, ]+)\.", text).group(1).split(",")}
        return tuple(tuple(c if (_count(g, y, x, offs) in (stay if g[y][x] else born)) else 0 for x in range(w))
                     for y in range(h))
    if text.startswith("Coloured squares (not 0) do not change"):
        tab = _table(text)
        return tuple(tuple(g[y][x] or tab[_count(g, y, x, N4)] for x in range(w)) for y in range(h))
    if text.startswith("A shape is a group"):
        tab = _table(text)
        big, d = map(int, re.search(r"a shape of (\d+) or more squares gets colour (\d)", text).groups())
        out = [list(r) for r in g]
        for comp in _shapes(g):
            for a, b in comp:
                out[a][b] = d if len(comp) >= big else tab[len(comp)]
        return tuple(map(tuple, out))
    if text.startswith("Every coloured square slides"):
        m = re.search(r"Squares of colour (\d) never move", text)
        return _slide(g, re.search(r"slides (\w+) as far", text).group(1), int(m.group(1)) if m else None)
    raise ValueError(text[:40])


def english_oracle(text, g):
    if text.startswith("Apply these rules one after the other."):
        a = re.search(r"Step 1: (.*?)\n\nStep 2", text, re.S).group(1)
        b = re.search(r"Step 2 \(.*?\): (.*?)\n\nGive only", text, re.S).group(1)
        return english_step(b, english_step(a, g))
    return english_step(text, g)


class RuleLang(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks = rule_lang_suite()

    def test_shape(self):
        self.assertEqual(len(self.tasks), 40 * 5)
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


if __name__ == "__main__":
    unittest.main()
