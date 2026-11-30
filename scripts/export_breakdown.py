"""Per-language, per-sector and per-step scores for the website.

    python3 scripts/export_breakdown.py      # writes web/breakdown.json
"""
import glob
import json
import os
import re

ROOT = os.path.join(os.path.dirname(__file__), "..")
NAMES = {"gpt-astra": "GPT-6.2-Astra", "fable": "Fable 5.2", "claude": "Opus 5.5", "gpt-sol": "GPT-6.2-Sol",
         "sonnet": "Sonnet 5.5", "haiku": "Haiku 5.5"}
CARDS = [
    ("rule_lang", "By language", "The same 40 puzzles. The rule is written out in words and applied for 3 rounds; only the language changes.",
     [("en", "English"), ("hi", "Hindi")]),
    ("sectors", "By sector", "Work out a hidden real-style rule from 5 example tables, then apply it to a 150-300 row table. One wrong cell fails.",
     [("finance", "Finance"), ("law", "Law"), ("health", "Health"), ("logistics", "Logistics"), ("education", "Education")]),
    ("steps_curve", "By number of steps", "The same puzzle, asked after 1, 2, 3, 5, 8 or 12 steps of the rule.",
     [("k01", "1 step"), ("k02", "2 steps"), ("k03", "3 steps"), ("k05", "5 steps"), ("k08", "8 steps"),
      ("k12", "12 steps")]),
]


def main():
    out = {"cards": []}
    for suite, title, what, groups in CARDS:
        card = {"suite": suite, "title": title, "what": what, "groups": [g for _, g in groups], "models": {},
                "total": {"rule_lang": 40, "sectors": 8, "steps_curve": 8}[suite]}
        for d in sorted(glob.glob(os.path.join(ROOT, "results", f"*-{suite}"))):    # exact: sectors != sectors_chain
            tag = re.sub(rf"-{suite}$", "", os.path.basename(d))
            f = os.path.join(d, "results.jsonl")
            if tag not in NAMES or not os.path.exists(f):
                continue
            recs = [json.loads(line) for line in open(f)]
            m = card["models"].setdefault(NAMES[tag], {})
            for key, label in groups:
                rs = [r for r in recs if r.get("depth") == key]
                if rs:
                    m[label] = {"solved": sum(r["solved"] for r in rs), "n": len(rs)}
        out["cards"].append(card)
    json.dump(out, open(os.path.join(ROOT, "web", "breakdown.json"), "w"), separators=(",", ":"))
    for c in out["cards"]:
        print(c["title"], c["models"])


if __name__ == "__main__":
    main()
