"""Label every main-board failure: did the model find the right rule and slip, or find the wrong rule?

Two blind labellers (GPT-6.2-Astra through Codex, Sonnet 5.5 through Claude Code), tools off. Each sees
the true rule, the failed model's written reasoning (start and end, grid removed) and how many squares
were wrong, never which model wrote it. Output:

    results/labels/<labeller>.jsonl   one label per failure (resumable)
    results/LABELS.md                 counts per model, agreement between labellers (Cohen's kappa)
    paper/SPOTCHECK.md                all disagreements + 20 random agreed ones, for a human to check

    python3 scripts/label_failures.py [--workers 4] [--only codex|claude]
"""
import argparse
import json
import os
import random
import re
import subprocess
import sys
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, ROOT)

DROP = {"d2l/17", "d2m/13", "d2m/10"}   # d2m/10: a 4-neighbour halo also fits
MODELS = {"GPT-6.2-Astra": ["gpt-astra"], "Fable 5.2": ["fable-hard", "fable-tough", "fable-life"],
          "Opus 5.5": ["claude-hard", "claude-tough", "claude-life"], "GPT-6.2-Sol": ["gpt-sol"],
          "Sonnet 5.5": ["sonnet-hard", "sonnet-tough", "sonnet-life"],
          "Haiku 5.5": ["haiku-hard", "haiku-tough", "haiku-life"]}
LABELS = ["RIGHT_RULE_SLIP", "WRONG_RULE", "NO_RULE_STATED"]
LABELLERS = {"codex": "gpt-6.2-astra", "claude": "sonnet"}

PROMPT = """You are checking answers to a grid puzzle benchmark. A solver saw before/after examples of a hidden
rule, had to state the rule and apply it to a new grid. Its final grid was wrong. Decide WHY.

TRUE RULE: {rule}

The solver's final grid had {wrong} of {total} squares wrong.

SOLVER'S REASONING (start and end; the final grid itself is removed):
<<<
{text}
>>>

Pick exactly one label:
- RIGHT_RULE_SLIP: the rule the solver finally used is the same as the true rule (same steps, same numbers,
  same colours; different wording is fine), so the wrong squares come from applying it.
- WRONG_RULE: the rule the solver finally used differs from the true rule in any detail (a number, a colour,
  a step, the neighbourhood, the order of steps), or it said it was unsure and guessed.
- NO_RULE_STATED: the text never says clearly which rule it used.

Judge the rule it FINALLY used, not ideas it tried and dropped. Answer with the label on the first line, then one
short sentence naming the difference, if any."""


def failures():
    out = []
    for model, dirs in MODELS.items():
        for d in dirs:
            for line in open(os.path.join(ROOT, "results", d, "results.jsonl")):
                r = json.loads(line)
                if r["id"] in DROP or r["solved"] or not r.get("replies"):
                    continue
                if r.get("error") or "crash" in r:
                    continue                      # no answer at all: counted separately, not labelled
                exp, pred = r["expected"], r.get("pred")
                total = sum(len(x) for x in exp)
                if pred and len(pred) == len(exp) and all(len(a) == len(b) for a, b in zip(pred, exp)):
                    wrong = sum(u != v for a, b in zip(pred, exp) for u, v in zip(a, b))
                else:
                    wrong = "all (wrong size)"
                out.append({"key": f"{model}|{r['id']}", "model": model, "id": r["id"], "rule": r["rule"],
                            "wrong": wrong, "total": total, "reply": r["replies"][-1]})
    return out


def trim(reply, head=3500, tail=2000):
    t = re.sub(r"```grid.*?```", "[final grid removed]", reply, flags=re.S)
    t = re.sub(r"```\s*\n[\d\s]+```", "[grid removed]", t)
    return t if len(t) <= head + tail else t[:head] + "\n[... middle cut ...]\n" + t[-tail:]


def ask(labeller, text):
    with tempfile.TemporaryDirectory() as tmp:
        if labeller == "codex":
            cmd = ["codex", "exec", "--skip-git-repo-check", "--ephemeral", "--ignore-user-config",
                   "--ignore-rules", "-s", "read-only", "-C", tmp, "-m", LABELLERS["codex"],
                   "-c", 'model_reasoning_effort="medium"', "-c", 'web_search="disabled"', "-"]
        else:
            cmd = ["claude", "-p", "--model", LABELLERS["claude"], "--tools", "", "--strict-mcp-config"]
        p = subprocess.run(cmd, input=text, capture_output=True, text=True, timeout=600, cwd=tmp)
    out = (p.stdout or "").strip()
    found = re.findall(r"\b(" + "|".join(LABELS) + r")\b", out)
    if not found:
        raise RuntimeError((out or p.stderr or "")[-300:])
    return found[-1], out          # the LAST label: labellers sometimes correct themselves mid-answer


def run(labeller, items, workers):
    path = os.path.join(ROOT, "results", "labels", f"{labeller}.jsonl")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    done = {json.loads(x)["key"] for x in open(path)} if os.path.exists(path) else set()
    todo = [i for i in items if i["key"] not in done]
    print(f"[{labeller}] {len(done)} done, {len(todo)} to label", flush=True)

    def one(i):
        text = PROMPT.format(rule=i["rule"], wrong=i["wrong"], total=i["total"], text=trim(i["reply"]))
        try:
            lab, why = ask(labeller, text)
        except Exception as e:           # usage limit etc.: leave it for the next run
            print(f"[{labeller}] skip {i['key']}: {str(e)[:120]}", flush=True)
            return None
        return {"key": i["key"], "label": lab, "why": why}

    with ThreadPoolExecutor(workers) as pool, open(path, "a") as f:
        for rec in pool.map(one, todo):
            if rec:
                f.write(json.dumps(rec) + "\n")
                f.flush()


def kappa(pairs):
    n = len(pairs)
    if not n:
        return float("nan")
    po = sum(a == b for a, b in pairs) / n
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in LABELS) / (n * n)
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


def report(items):
    lab = {}
    for name in LABELLERS:
        p = os.path.join(ROOT, "results", "labels", f"{name}.jsonl")
        lab[name] = {json.loads(x)["key"]: json.loads(x) for x in open(p)} if os.path.exists(p) else {}
    both = [i for i in items if all(i["key"] in lab[n] for n in LABELLERS)]
    pairs = [(lab["codex"][i["key"]]["label"], lab["claude"][i["key"]]["label"]) for i in both]
    agree = [i for i, (a, b) in zip(both, pairs) if a == b]
    out = ["# Stickler: why did the failures fail?", "",
           f"{len(items)} main-board failures with an answer. Two blind labellers (GPT-6.2-Astra, Sonnet 5.5) "
           f"labelled {len(both)}. Agreement {len(agree)}/{len(both)}, Cohen's kappa {kappa(pairs):.2f}. "
           "Counts below use only the failures both labellers agree on; disagreements go to a human (paper/SPOTCHECK.md).",
           "", "| Model | Agreed | Right rule, slipped | Wrong rule | No rule stated | Disagreed |",
           "| --- | --- | --- | --- | --- | --- |"]
    for m in MODELS:
        a = [i for i in agree if i["model"] == m]
        c = Counter(lab["codex"][i["key"]]["label"] for i in a)
        dis = sum(1 for i in both if i["model"] == m and i not in agree)
        out.append(f"| {m} | {len(a)} | {c['RIGHT_RULE_SLIP']} | {c['WRONG_RULE']} | {c['NO_RULE_STATED']} | {dis} |")
    with open(os.path.join(ROOT, "results", "LABELS.md"), "w") as f:
        f.write("\n".join(out) + "\n")
    print("\n".join(out))

    rng = random.Random(7)
    sample = rng.sample(agree, min(20, len(agree)))
    dis = [i for i in both if i not in agree]
    sc = ["# Spot-check: failure labels", "",
          "For each one, read the true rule and the solver's text, then write your own label in the Mine column",
          "(RIGHT_RULE_SLIP / WRONG_RULE / NO_RULE_STATED). The full reply is in the results file named in the id.",
          "We report how often you agree with the labellers.", ""]
    for title, group in (("Labellers disagreed", dis), ("Random 20 where labellers agreed", sample)):
        sc += [f"## {title} ({len(group)})", ""]
        for i in group:
            sc += [f"### {i['key']}  ({i['wrong']} of {i['total']} squares wrong)", f"**True rule:** {i['rule']}", "",
                   f"- GPT: {lab['codex'][i['key']]['label']}: {lab['codex'][i['key']]['why'].splitlines()[-1][:200]}",
                   f"- Sonnet: {lab['claude'][i['key']]['label']}: {lab['claude'][i['key']]['why'].splitlines()[-1][:200]}",
                   "- **Mine:** ", ""]
    with open(os.path.join(ROOT, "paper", "SPOTCHECK.md"), "w") as f:
        f.write("\n".join(sc) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--only", choices=list(LABELLERS))
    ap.add_argument("--report", action="store_true", help="only rebuild the report")
    ap.add_argument("--limit", type=int, help="label only the first N (for a pilot)")
    a = ap.parse_args()
    items = failures()
    if a.limit:
        items = items[: a.limit]
    if not a.report:
        names = [a.only] if a.only else list(LABELLERS)
        with ThreadPoolExecutor(len(names)) as pool:
            list(pool.map(lambda n: run(n, items, a.workers), names))
    report(failures())


if __name__ == "__main__":
    main()
