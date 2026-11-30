"""Write REVIEW.md: every rule_lang template in English and Hindi, for a native-speaker check.
Run after editing stickler/rulelang_templates.py:  python3 scripts/review_md.py"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from stickler.rulelang import FAMILIES, base_task, rule_text  # noqa: E402
from stickler.rulelang_templates import LANGS, T  # noqa: E402

ORDER = ["frame", "rule_h", "input_h", "ask", "repeat", "chain", "life", "parity", "duel", "hoods", "count", "gravity",
         "wall", "dirs", "lines"]
WHAT = {"frame": "instructions at the top of every prompt (an example grid block follows it)",
        "rule_h": "heading above the rule", "input_h": "heading above the input grid",
        "ask": "the final question",
        "repeat": "applies one rule 3 times in a row ({a} is the rule text)",
        "chain": "joins three rules as step 1, 2 and 3 ({a}, {b}, {c} are rule texts)",
        "life": "Life-like rule; {hood} is one of the neighbourhoods below",
        "parity": "Life-like rule with separate lists for even and odd squares (row number + column number)",
        "duel": "two-colour Life-like rule; a new square takes the colour most of its neighbours have, ties go to {a}",
        "hoods": "neighbourhoods, put into {hood}",
        "count": "colour empty squares by number of filled side neighbours",
        "gravity": "slide one way",
        "wall": "added to gravity when one colour is a fixed wall",
        "dirs": "slide directions, put into {dir}", "lines": "put into {line} (column for up/down, row for left/right)"}

out = ["# rule_lang: templates for native-speaker review", "",
       "Every sentence the `rule_lang` suite (v2: 3 rounds per puzzle) shows a model, in English and Hindi. The source is",
       "[`stickler/rulelang_templates.py`](stickler/rulelang_templates.py); this file is generated from it by",
       "`python3 scripts/review_md.py`, so edit the .py file, not this one.", "",
       "**What to check, per language:** is it natural, correct, and does it say exactly what the English says",
       "(no rule detail lost or added)? Rules kept on purpose: numbers and colours stay as ASCII digits, lists are",
       "`3, 4`, tables are `1 → 5`, the block label `grid` stays in English. `{name}` is a placeholder the code fills.", "",
       "| Language | Reviewer | Status |", "| --- | --- | --- |"]
out += [f"| {LANGS[l]} | | {'reference' if l == 'en' else 'not reviewed yet'} |" for l in LANGS]
out += ["", "**Spots the author was least sure of** (please look at these first):", "",
        "- Word for a grid cell: hi खाना. Is it the natural word for a square of a grid?",
        "- `hoods`, knight: is the chess-knight description clear and exact (2 squares one way, then 1 to the side)?",
        "- `life`: the {hood} phrase is dropped into a sentence; check the grammar works for all six phrases.",
        "- `parity`: सम / विषम for even / odd squares, and `क्रमांक दीजिए` for 'number the rows'.",
        "- `duel`: `बराबर-बराबर पड़ोसियों` for 'the same number of its neighbours' (the tie rule).",
        "- `repeat`: दौर for 'round'.",
        "- `स्तंभ` for column (gravity adds `(कॉलम)`). `grid` is transliterated (ग्रिड).",
        "",
        "Tamil, Bengali and Marathi (v1 only) are in git history; v2 is English and Hindi.", ""]
for key in ORDER:
    out += [f"## `{key}`: {WHAT[key]}", ""]
    for lang in LANGS:
        v = T[lang][key]
        out.append(f"**{LANGS[lang]} ({lang})**")
        out.append("")
        if isinstance(v, dict):
            out += [f"- `{k}`: {x}" for k, x in v.items()]
        else:
            out += ["```text", v, "```"]
        out.append("")
out += ["## Filled-in examples (one puzzle per family, seed 0; more neighbourhoods for hood3 seeds 1, 3, 7)", ""]
for fam, seed in [(f, 0) for f in FAMILIES] + [("hood3", s) for s in (1, 3, 7)]:
    t = base_task(fam, seed)
    out += [f"### {fam} (`{t.id}`)", ""]
    for lang in LANGS:
        out += [f"**{LANGS[lang]}**", "", "```text", rule_text(t, lang), "```", ""]
path = os.path.join(os.path.dirname(__file__), "..", "REVIEW.md")
open(path, "w").write("\n".join(out))
print("wrote", os.path.normpath(path))
