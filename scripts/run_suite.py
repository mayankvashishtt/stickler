"""Resumable suite run for one model: results/<tag>-<suite>/results.jsonl.

    python3 scripts/run_suite.py --tag fable --agent claude --model claude-fable-5-2 --suite rule_lang \
        --filter '^lang-(en|hi)-' --workers 3

Keeps every existing record whose answer key still matches the current generator, runs only the missing
puzzles, and merges. API errors (usage limit, rate limit, provider error: "API error, no answer") are NOT
model fails: those records are dropped and retried after a wait, up to --retries times. Timeouts and tool
attempts stay as fails, the same rule as every other run.
"""
import argparse
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from stickler.runner import SUITES, report, run_suite  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..")


def norm(x):
    return json.loads(json.dumps(x))


def retryable(rec):
    c = rec.get("crash") or ""
    agent_err = any((x or "").startswith("(agent error") for x in rec.get("replies") or [])
    return "API error" in c or "limit" in c.lower() or agent_err


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True)
    ap.add_argument("--agent", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--suite", required=True)
    ap.add_argument("--filter", default="")
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--retries", type=int, default=30)
    ap.add_argument("--wait", type=int, default=1200, help="seconds to wait before retrying API errors")
    a = ap.parse_args()

    tasks = [t for t in SUITES[a.suite]() if re.search(a.filter, t.id)]
    out = os.path.join(ROOT, "results", f"{a.tag}-{a.suite}")
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "results.jsonl")
    want = {t.id: norm(t.test_out) for t in tasks}
    for attempt in range(a.retries + 1):
        have = {}
        if os.path.exists(path):
            for line in open(path):
                r = json.loads(line)
                if r["id"] in want and not retryable(r) and norm(r.get("expected", want[r["id"]])) == want[r["id"]]:
                    have[r["id"]] = r
        todo = [t for t in tasks if t.id not in have]
        print(f"[{a.tag}-{a.suite}] attempt {attempt}: {len(have)} kept, {len(todo)} to run", flush=True)
        if not todo:
            break
        if attempt:
            time.sleep(a.wait)
        tmp = os.path.join(ROOT, "results", "_tmp", f"{a.tag}-{a.suite}-{attempt}")
        recs = run_suite(a.agent, todo, 1, a.model, a.workers, tmp)
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)
        merged = list(have.values()) + recs
        with open(path, "w") as f:
            for r in sorted(merged, key=lambda r: r["id"]):
                f.write(json.dumps(r) + "\n")
    recs = [json.loads(line) for line in open(path)]
    good = [r for r in recs if not retryable(r)]
    if len(good) < len(recs):            # never count an API error as a model fail
        os.makedirs(os.path.join(ROOT, "results", "_api_errors"), exist_ok=True)
        with open(os.path.join(ROOT, "results", "_api_errors", f"{a.tag}-{a.suite}.jsonl"), "w") as f:
            f.writelines(json.dumps(r) + "\n" for r in recs if retryable(r))
        with open(path, "w") as f:
            f.writelines(json.dumps(r) + "\n" for r in good)
    with open(os.path.join(out, "report.md"), "w") as f:
        f.write(report(good))
    left = len(recs) - len(good)
    print(f"[{a.tag}-{a.suite}] DONE solved {sum(r['solved'] for r in good)}/{len(good)}"
          + (f" ({left} still API errors, not counted)" if left else ""), flush=True)


if __name__ == "__main__":
    main()
