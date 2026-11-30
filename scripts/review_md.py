"""Write REVIEW.md: every rule_lang template in every language, for a native-speaker check.
Run after editing stickler/rulelang_templates.py:  python3 scripts/review_md.py"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from stickler.rulelang import FAMILIES, base_task, rule_text  # noqa: E402
from stickler.rulelang_templates import LANGS, T  # noqa: E402

ORDER = ["frame", "rule_h", "input_h", "ask", "chain", "life", "hoods", "count", "sizebucket", "gravity", "wall",
         "dirs", "lines"]
WHAT = {"frame": "instructions at the top of every prompt (an example grid block follows it)",
        "rule_h": "heading above the rule", "input_h": "heading above the input grid",
        "ask": "the final question", "chain": "joins two rules as step 1 and step 2 ({a}, {b} are rule texts)",
        "life": "Life-like rule; {hood} is one of the neighbourhoods below",
        "hoods": "neighbourhoods, put into {hood}",
        "count": "colour empty squares by number of filled side neighbours",
        "sizebucket": "recolour shapes by size, with an 'N or more' bucket", "gravity": "slide one way",
        "wall": "added to gravity when one colour is a fixed wall",
        "dirs": "slide directions, put into {dir}", "lines": "put into {line} (column for up/down, row for left/right)"}

out = ["# rule_lang: templates for native-speaker review", "",
       "Every sentence the `rule_lang` suite shows a model, in all five languages. The source is",
       "[`stickler/rulelang_templates.py`](stickler/rulelang_templates.py); this file is generated from it by",
       "`python3 scripts/review_md.py`, so edit the .py file, not this one.", "",
       "**What to check, per language:** is it natural, correct, and does it say exactly what the English says",
       "(no rule detail lost or added)? Rules kept on purpose: numbers and colours stay as ASCII digits, lists are",
       "`3, 4`, tables are `1 → 5`, the block label `grid` stays in English. `{name}` is a placeholder the code fills.", "",
       "| Language | Reviewer | Status |", "| --- | --- | --- |"]
out += [f"| {LANGS[l]} | | {'reference' if l == 'en' else 'not reviewed yet'} |" for l in LANGS]
out += ["", "**Spots the author was least sure of** (please look at these first):", "",
        "- Word for a grid cell: hi खाना, mr घर, bn ঘর, ta கட்டம். Is it the natural word for a square of a grid?",
        "- Tamil `life`: the list sits mid-sentence (`இந்த எண்ணிக்கை {born} இவற்றில் ஒன்றாக`). With one number",
        "  (e.g. `3 இவற்றில் ஒன்றாக`) it may read oddly.",
        "- `hoods`, knight: is the chess-knight description clear and exact (2 squares one way, then 1 to the side)?",
        "- `life`: the {hood} phrase is dropped into a sentence; check the grammar works for all six phrases.",
        "- Hindi/Marathi `स्तंभ` for column (Hindi adds `(कॉलम)` in gravity). Bengali uses `কলাম`, Tamil `நெடுவரிசை`.",
        "- `grid` is transliterated (ग्रिड, গ্রিড, கிரிட்). Fine, or is there a better native word?",
        "- Marathi `रंग {c} कायम राहतो` / Bengali `রং {c}-ই থাকে` for 'stays colour c'.", ""]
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
out += ["## Filled-in examples (one puzzle per family, seed 0; a different neighbourhood for seeds 1-3)", ""]
for fam, seed in [(f, 0) for f in FAMILIES] + [("hoodlife", s) for s in (1, 2, 5)]:
    t = base_task(fam, seed)
    out += [f"### {fam} (`{t.id}`)", ""]
    for lang in LANGS:
        out += [f"**{LANGS[lang]}**", "", "```text", rule_text(t, lang), "```", ""]
path = os.path.join(os.path.dirname(__file__), "..", "REVIEW.md")
open(path, "w").write("\n".join(out))
print("wrote", os.path.normpath(path))
