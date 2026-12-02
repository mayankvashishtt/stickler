"""Does the model's OWN stated rule explain its wrong squares?

For every main-board failure in the Life, count-neighbours and colour-by-size families (rules with a simple
table form), GPT-6.2-Astra (via Codex, tools off) reads the failed model's reply and writes the rule the model
finally applied, including any guesses, as JSON. We then run that rule with code on the test input and compare:

    stated == truth                      -> the rule difference never matters on this test: the failure is a slip
    stated == model's grid               -> the model's stated rule reproduces its answer exactly
    wrong squares explained              -> share of the model's wrong squares where the stated rule gives the
                                            same wrong value

Outputs results/rule_check.jsonl (resumable) and results/RULE_CHECK.md.

    python3 scripts/rule_check.py [--workers 6]
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(__file__))
from label_failures import failures  # noqa: E402
from stickler.hard import N4, N8, _n  # noqa: E402
from stickler.grid import objects  # noqa: E402

OUT = os.path.join(ROOT, "results", "rule_check.jsonl")
FAMS = ("life", "count", "sizecolor")

PROMPT = """Below is a solver's reply to a grid puzzle. Extract the rule the solver FINALLY applied to the test grid,
including any case it said it guessed or assumed (count a guessed case as part of its rule). Ignore ideas it
dropped. Do not judge whether the rule is correct. Output ONLY one JSON object, no other text.

Puzzle family: {family}
{schema}

If the reply does not let you write the rule in this form, output {{"unclear": true, "why": "<short>"}}.

SOLVER'S REPLY (final grid removed):
<<<
{text}
>>>"""

SCHEMA = {
    "life": 'Life-like rule on the 8 surrounding squares. JSON: {"born": [counts at which an EMPTY square becomes '
            'filled], "survive": [counts at which a FILLED square stays filled], "counts_self": false}. Set '
            '"counts_self": true only if the solver counted the square itself in the total (3x3 block count).',
    "count": 'Each EMPTY square gets a colour from how many filled squares share a SIDE with it (0 to 4); filled '
             'squares stay. JSON: {"map": {"0": colour, "1": colour, "2": colour, "3": colour, "4": colour}}. '
             'Use 0 for "stays empty".',
    "sizecolor": 'Each shape (connected filled squares) is recoloured by its number of squares. JSON: '
                 '{"map": {"<size>": colour, ...}} for every size the solver mentions.',
}


def trim(reply, cap=14000):
    t = re.sub(r"```grid.*?```", "[final grid removed]", reply, flags=re.S)
    t = re.sub(r"```\s*\n[\d\s]+```", "[grid removed]", t)
    return t if len(t) <= cap else t[:cap // 2] + "\n[... cut ...]\n" + t[-cap // 2:]


def ask(text):
    with tempfile.TemporaryDirectory() as tmp:
        cmd = ["codex", "exec", "--skip-git-repo-check", "--ephemeral", "--ignore-user-config", "--ignore-rules",
               "-s", "read-only", "-C", tmp, "-m", "gpt-6.2-astra", "-c", 'model_reasoning_effort="medium"',
               "-c", 'web_search="disabled"', "-"]
        p = subprocess.run(cmd, input=text, capture_output=True, text=True, timeout=600, cwd=tmp)
    m = re.findall(r"\{.*\}", p.stdout or "", re.S)
    if not m:
        raise RuntimeError((p.stdout or p.stderr or "")[-200:])
    return json.loads(m[-1])


def apply(family, rule, g, colour):
    h, w = len(g), len(g[0])
    out = [list(r) for r in g]
    if family == "life":
        born, surv = set(rule["born"]), set(rule["survive"])
        for y in range(h):
            for x in range(w):
                n = _n(g, y, x, N8) + (1 if rule.get("counts_self") and g[y][x] else 0)
                out[y][x] = colour if ((g[y][x] and n in surv) or (not g[y][x] and n in born)) else 0
        return out
    if family == "count":
        mp = {int(k): int(v) for k, v in rule["map"].items()}
        for y in range(h):
            for x in range(w):
                if not g[y][x]:
                    out[y][x] = mp.get(_n(g, y, x, N4), 0)
        return out
    mp = {int(k): int(v) for k, v in rule["map"].items()}
    for _, cells in objects(tuple(tuple(r) for r in g)):
        if len(cells) not in mp:
            return None
        for y, x in cells:
            out[y][x] = mp[len(cells)]
    return out


def colour_of(r):
    vals = {v for row in r["expected"] for v in row if v} or {v for row in r["test_in"] for v in row if v}
    return max(vals) if vals else 1


def check(item, rec, rule):
    fam = item["id"].split("-")[0]
    if rule.get("unclear"):
        return {"status": "unclear", "why": rule.get("why", "")}
    try:
        s = apply(fam, rule, rec["test_in"], colour_of(rec))
    except Exception as e:
        return {"status": "unclear", "why": f"could not apply: {e}"}
    if s is None:
        return {"status": "unclear", "why": "stated rule misses a shape size"}
    exp, pred = rec["expected"], rec["pred"]
    cells = [(y, x) for y in range(len(exp)) for x in range(len(exp[0]))]
    wrong = [(y, x) for y, x in cells if pred[y][x] != exp[y][x]]
    expl = sum(1 for y, x in wrong if s[y][x] == pred[y][x])
    off_own = sum(1 for y, x in cells if s[y][x] != pred[y][x])
    return {"status": "ok", "stated_is_truth": s == [list(r) for r in exp], "stated_is_pred": s == [list(r) for r in pred],
            "wrong": len(wrong), "explained": expl, "off_own_rule": off_own}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--report", action="store_true")
    a = ap.parse_args()
    recs = {}
    from label_failures import MODELS
    for model, dirs in MODELS.items():
        for d in dirs:
            for line in open(os.path.join(ROOT, "results", d, "results.jsonl")):
                r = json.loads(line)
                recs[f"{model}|{r['id']}"] = r
    items = [i for i in failures() if i["id"].split("-")[0] in FAMS and recs[i["key"]].get("pred")
             and len(recs[i["key"]]["pred"]) == len(recs[i["key"]]["expected"])]
    done = {json.loads(x)["key"]: json.loads(x) for x in open(OUT)} if os.path.exists(OUT) else {}
    todo = [i for i in items if i["key"] not in done]
    print(f"{len(items)} failures in {FAMS}; {len(done)} done, {len(todo)} to extract", flush=True)

    def one(i):
        fam = i["id"].split("-")[0]
        try:
            rule = ask(PROMPT.format(family=fam, schema=SCHEMA[fam], text=trim(i["reply"])))
        except Exception as e:
            print("skip", i["key"], str(e)[:100], flush=True)
            return None
        return {"key": i["key"], "rule": rule, **check(i, recs[i["key"]], rule)}

    if not a.report:
        with ThreadPoolExecutor(a.workers) as pool, open(OUT, "a") as f:
            for res in pool.map(one, todo):
                if res:
                    f.write(json.dumps(res) + "\n")
                    f.flush()
        done = {json.loads(x)["key"]: json.loads(x) for x in open(OUT)}
    report(items, done)


def report(items, done):
    lab = {}
    for n in ("codex", "claude"):
        p = os.path.join(ROOT, "results", "labels", f"{n}.jsonl")
        lab[n] = {json.loads(x)["key"]: json.loads(x)["label"] for x in open(p)}
    rows = [done[i["key"]] for i in items if i["key"] in done]
    ok = [r for r in rows if r["status"] == "ok"]
    truth = [r for r in ok if r["stated_is_truth"]]
    caused = [r for r in ok if not r["stated_is_truth"]]
    exact = [r for r in caused if r["stated_is_pred"]]
    wr = sum(r["wrong"] for r in caused)
    ex = sum(r["explained"] for r in caused)
    most = [r for r in caused if r["wrong"] and r["explained"] / r["wrong"] >= 0.5]

    def agreed(k):
        a, b = lab["codex"].get(k), lab["claude"].get(k)
        return a if a == b else "disagree"

    def by_label(group):
        from collections import Counter
        return dict(Counter(agreed(r["key"]) for r in group))

    out = ["# Does the stated rule explain the wrong squares?", "",
           f"{len(items)} failures in the Life, count-neighbours and colour-by-size families. A model's stated rule "
           f"(as extracted by GPT-6.2-Astra) was applied with code to the test input.", "",
           f"- Extracted and applied: {len(ok)}; unclear: {len(rows) - len(ok)}; not yet run: {len(items) - len(rows)}",
           f"- Stated rule gives the TRUE answer on this test (the rule difference does not matter, so the failure "
           f"is a slip): {len(truth)}. By agreed label: {by_label(truth)}",
           f"- Stated rule gives a WRONG answer on this test: {len(caused)}. By agreed label: {by_label(caused)}",
           f"  - its output equals the model's grid exactly: {len(exact)}",
           f"  - it explains at least half of the model's wrong squares: {len(most)}",
           f"  - wrong squares explained overall: {ex} of {wr} ({ex / max(wr, 1):.0%})", "",
           "## Every case", "", "| Failure | Agreed label | Stated = truth | Stated = model grid | Wrong squares explained |",
           "| --- | --- | --- | --- | --- |"]
    for r in sorted(rows, key=lambda r: r["key"]):
        if r["status"] != "ok":
            out.append(f"| {r['key']} | {agreed(r['key'])} | unclear: {r.get('why', '')[:60]} | | |")
        else:
            out.append(f"| {r['key']} | {agreed(r['key'])} | {r['stated_is_truth']} | {r['stated_is_pred']} | "
                       f"{r['explained']}/{r['wrong']} |")
    open(os.path.join(ROOT, "results", "RULE_CHECK.md"), "w").write("\n".join(out) + "\n")
    print("\n".join(out[:12]))


if __name__ == "__main__":
    main()
