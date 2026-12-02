"""Trap v2 report: results/TRAP2.md from results/<tag>-trap2/results.jsonl.

For each model and arm: solved / n with a 95% Wilson range. For trap and traphint fails: how many are
"Conway answers" (the model's grid agrees with Conway's output on more squares than with the true output)
and how many replies name Conway. Trap vs far is a Fisher exact test; trap vs traphint is paired on seeds 0-23.
"""
import json
import os
import sys
from math import comb, sqrt

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from stickler.hard import CONWAY, LocalRule  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..")
MODELS = [("gpt-astra", "GPT-6.2-Astra"), ("fable", "Fable 5.2"), ("claude", "Opus 5.5"),
          ("gpt-sol", "GPT-6.2-Sol"), ("sonnet", "Sonnet 5.5"), ("haiku", "Haiku 5.5")]
ARMS = [("trap", "Trap (1 off Conway)"), ("far", "Far (3+ off)"), ("conway", "Conway itself"),
        ("traphint", "Trap + hint")]


def wilson(k, n, z=1.96):
    if not n:
        return 0, 0
    p = k / n
    d = 1 + z * z / n
    c, h = (p + z * z / (2 * n)) / d, z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0, c - h), min(1, c + h)


def fisher(a, b, c, d):
    """Two-sided Fisher exact p for [[a, b], [c, d]]."""
    n, r1, c1 = a + b + c + d, a + b, a + c
    pr = lambda x: comb(c1, x) * comb(n - c1, r1 - x) / comb(n, r1)
    p0 = pr(a)
    return min(1.0, sum(pr(x) for x in range(max(0, r1 - (n - c1)), min(r1, c1) + 1) if pr(x) <= p0 * (1 + 1e-9)))


def agree(a, b):
    if not a or not b or len(a) != len(b) or any(len(x) != len(y) for x, y in zip(a, b)):
        return None
    return sum(u == v for x, y in zip(a, b) for u, v in zip(x, y))


def conway_answer(r):
    """True if the model's grid is closer to Conway's output than to the right one."""
    colour = max(v for row in r["expected"] for v in row) or max(v for row in r["test_in"] for v in row)
    c = LocalRule("life", (("born", CONWAY[0]), ("stay", CONWAY[1]), ("c", colour))).apply(
        tuple(tuple(x) for x in r["test_in"]))
    a, b = agree(r.get("pred"), [list(x) for x in c]), agree(r.get("pred"), r["expected"])
    return a is not None and a > b


def main():
    out = ["# Stickler: Trap v2", "",
           "Medium Life grids, tools off, one attempt. Range = 95% Wilson. A 'Conway answer' is a wrong grid that",
           "agrees with Conway's rule on more squares than with the true rule.", ""]
    head = "| Model | " + " | ".join(n for _, n in ARMS) + " |"
    rows, detail = [head, "| --- |" + " --- |" * len(ARMS)], []
    for tag, name in MODELS:
        path = os.path.join(ROOT, "results", f"{tag}-trap2", "results.jsonl")
        if not os.path.exists(path):
            continue
        recs = [json.loads(line) for line in open(path)]
        by = {a: [r for r in recs if r["depth"] == a] for a, _ in ARMS}   # timeouts / tool attempts = fails
        cells = []
        for a, _ in ARMS:
            k, n = sum(r["solved"] for r in by[a]), len(by[a])
            lo, hi = wilson(k, n)
            cells.append(f"{k}/{n} ({lo:.0%} to {hi:.0%})" if n else "not run")
        rows.append(f"| {name} | " + " | ".join(cells) + " |")
        t, f = by["trap"], by["far"]
        if t:
            fails = [r for r in t if not r["solved"]]
            ca = sum(conway_answer(r) for r in fails)
            named = sum("conway" in " ".join(r.get("replies") or []).lower() for r in fails)
            line = f"- **{name}**: {len(fails)} trap fails, {ca} are Conway answers, {named} name Conway."
            if f:
                kt, kf = sum(r["solved"] for r in t), sum(r["solved"] for r in f)
                line += f" Trap vs far: {kt}/{len(t)} vs {kf}/{len(f)}, Fisher p = {fisher(kt, len(t) - kt, kf, len(f) - kf):.3f}."
            h = {r["seed"]: r["solved"] for r in by["traphint"]}
            both = [(r["solved"], h[r["seed"]]) for r in t if r["seed"] in h]
            if both:
                up, down = sum(1 for x, y in both if not x and y), sum(1 for x, y in both if x and not y)
                line += f" Hint (same {len(both)} puzzles): fixed {up}, broke {down}."
            detail.append(line)
    out += rows + [""] + detail + [""]
    with open(os.path.join(ROOT, "results", "TRAP2.md"), "w") as fh:
        fh.write("\n".join(out))
    print("\n".join(out))


if __name__ == "__main__":
    main()
