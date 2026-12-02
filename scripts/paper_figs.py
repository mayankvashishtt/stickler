"""Every number and figure in the arXiv paper, from results/. Writes paper/arxiv/numbers.json and paper/arxiv/fig*.pdf.

    python3 scripts/paper_figs.py
"""
import json
import os
import random
import sys
from collections import Counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import ListedColormap  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(__file__))
from trap_report import conway_answer, fisher, wilson  # noqa: E402

OUT = os.path.join(ROOT, "paper", "arxiv")
DROP = {"d2l/17", "d2m/13", "d2m/10"}         # d2m/10: a 4-neighbour halo also fits (found in labelling)
M = [("Astra", "GPT-6.2-Astra", ["gpt-astra"], "gpt-astra"),
     ("Fable", "Fable 5.2", ["fable-hard", "fable-tough", "fable-life"], "fable"),
     ("Opus", "Opus 5.5", ["claude-hard", "claude-tough", "claude-life"], "claude"),
     ("Sol", "GPT-6.2-Sol", ["gpt-sol"], "gpt-sol"),
     ("Sonnet", "Sonnet 5.5", ["sonnet-hard", "sonnet-tough", "sonnet-life"], "sonnet"),
     ("Haiku", "Haiku 5.5", ["haiku-hard", "haiku-tough", "haiku-life"], "haiku")]
FAM = [("Chain, 2 steps", lambda r: r["depth"] == 2), ("Chain, 3 steps", lambda r: r["depth"] == 3),
       ("Colour by size", lambda r: r["depth"] == "sizecolor"), ("Count neighbours", lambda r: r["depth"] == "count"),
       ("Life, 11--16", lambda r: r["depth"] == "life" and r["size"] == "m"),
       ("Life, 18--26", lambda r: r["depth"] == "life" and r["size"] == "l"),
       ("Life, 26--30", lambda r: r["depth"] == "life" and r["size"] == "xl")]
plt.rcParams.update({"font.family": "serif", "font.size": 8, "axes.spines.top": False, "axes.spines.right": False,
                     "pdf.fonttype": 42})
C = {"solved": "#4c72b0", "slip": "#dd8452", "wrong": "#c44e52", "other": "#bbbbbb", "none": "#eeeeee"}


def jl(path):
    return [json.loads(x) for x in open(os.path.join(ROOT, path))] if os.path.exists(os.path.join(ROOT, path)) else []


def board(dirs):
    d = {}
    for x in dirs:
        for r in jl(f"results/{x}/results.jsonl"):
            if r["id"] not in DROP:
                d[r["id"]] = r
    return d


def answered(r):
    return not r["solved"] and not r.get("error") and "crash" not in r and r.get("replies")


def boot(sets, ids, n=10000, seed=0):
    rng = random.Random(seed)
    out = []
    for _ in range(n):
        s = [rng.choice(ids) for _ in ids]
        out.append([sum(x[i] for i in s) for x in sets])
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    N = {}
    B = {s: board(dirs) for s, _, dirs, _ in M}
    ids = sorted(B["Fable"])
    assert all(sorted(b) == ids for b in B.values()), "boards differ"
    N["n_main"] = len(ids)
    # ---- main board
    N["main"] = {s: {f: [sum(r["solved"] for r in B[s].values() if fn(r)), sum(1 for r in B[s].values() if fn(r))]
                     for f, fn in FAM} for s, *_ in M}
    N["total"] = {s: sum(r["solved"] for r in B[s].values()) for s, *_ in M}
    sol = [{i: int(B[s][i]["solved"]) for i in ids} for s, *_ in M]
    bs = boot(sol, ids)
    N["ci"] = {}
    for j, (s, *_) in enumerate(M):
        v = sorted(b[j] for b in bs)
        N["ci"][s] = [v[250], v[9749]]
    N["pairs"] = {}
    for a, b in [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5)]:
        d = sorted(x[a] - x[b] for x in bs)
        N["pairs"][f"{M[a][0]}-{M[b][0]}"] = [N["total"][M[a][0]] - N["total"][M[b][0]], d[250], d[9749],
                                             sum(x > 0 for x in d) / len(d)]
    N["no_answer"] = {s: sum(1 for r in B[s].values() if not r["solved"] and not answered(r)) for s, *_ in M}
    # ---- near misses
    N["near"] = {}
    for s, *_ in M:
        acc = [r["cell_acc"] for r in B[s].values() if answered(r) and r.get("pred")]
        acc = [a for a in acc if a > 0]
        N["near"][s] = [len(acc), sum(a >= .99 for a in acc), sum(.95 <= a < .99 for a in acc), sum(a < .95 for a in acc)]
    # ---- labels
    lab = {n: {r["key"]: r["label"] for r in jl(f"results/labels/{n}.jsonl")} for n in ("codex", "claude")}
    N["labels"], allpairs, wrong_acc, slip_acc = {}, [], [], []
    for s, long, *_ in M:
        c, dis, n = Counter(), 0, 0
        for i, r in B[s].items():
            k = f"{long}|{i}"
            if not answered(r) or k not in lab["codex"] or k not in lab["claude"]:
                continue
            n += 1
            a, b = lab["codex"][k], lab["claude"][k]
            allpairs.append((a, b))
            if a == b:
                c[a] += 1
                (wrong_acc if a == "WRONG_RULE" else slip_acc if a == "RIGHT_RULE_SLIP" else []).append(r["cell_acc"])
            else:
                dis += 1
        N["labels"][s] = [n, c["RIGHT_RULE_SLIP"], c["WRONG_RULE"], c["NO_RULE_STATED"], dis]
    po = sum(a == b for a, b in allpairs) / len(allpairs)
    ca, cb = Counter(a for a, _ in allpairs), Counter(b for _, b in allpairs)
    pe = sum(ca[k] * cb[k] for k in ca) / len(allpairs) ** 2
    N["kappa"], N["n_labelled"], N["n_agree"] = (po - pe) / (1 - pe), len(allpairs), sum(a == b for a, b in allpairs)
    N["wrong_acc_ge95"] = [sum(a >= .95 for a in wrong_acc), len(wrong_acc)]
    N["wrong_acc_median"] = sorted(wrong_acc)[len(wrong_acc) // 2] if wrong_acc else None
    # ---- combined failure type: the stated-rule check where it applies (Life, count, colour by size),
    #      otherwise the agreed label (chain rules)
    rc = {r["key"]: r for r in jl("results/rule_check.jsonl")}
    N["combined"], N["rc"] = {}, {}
    rc_caused_acc, rc_slip_acc = [], []
    for s, long, *_ in M:
        c = Counter()
        rcc = Counter()
        for i, r in B[s].items():
            k = f"{long}|{i}"
            if r["solved"]:
                continue
            if not answered(r):
                c["none"] += 1
                continue
            if k in rc:
                x = rc[k]
                if x["status"] != "ok":
                    c["unclear"] += 1
                    rcc["unclear"] += 1
                elif x["stated_is_truth"]:
                    c["slip"] += 1
                    rcc["slip"] += 1
                    rc_slip_acc.append(r["cell_acc"])
                else:
                    c["wrong"] += 1
                    rcc["wrong"] += 1
                    rcc["exact"] += x["stated_is_pred"]
                    rcc["expl"] += x["explained"]
                    rcc["wrongsq"] += x["wrong"]
                    rc_caused_acc.append(r["cell_acc"])
            else:
                a_, b_ = lab["codex"].get(k), lab["claude"].get(k)
                c[{"RIGHT_RULE_SLIP": "slip", "WRONG_RULE": "wrong"}.get(a_, "unclear") if a_ == b_ else "unclear"] += 1
        N["combined"][s] = dict(c)
        N["rc"][s] = dict(rcc)
    N["rc_caused_ge95"] = [sum(a >= .95 for a in rc_caused_acc), len(rc_caused_acc)]
    N["rc_caused_median"] = sorted(rc_caused_acc)[len(rc_caused_acc) // 2]
    N["rc_slip_median"] = sorted(rc_slip_acc)[len(rc_slip_acc) // 2]
    N["rc_relabel"] = sum(1 for k, x in rc.items() if x["status"] == "ok" and x["stated_is_truth"]
                          and lab["codex"].get(k) == lab["claude"].get(k) == "WRONG_RULE")
    # main-board Life failures that are Conway answers
    N["life_conway"] = {s: [sum(conway_answer(r) for r in B[s].values() if r["depth"] == "life" and answered(r) and r.get("pred")),
                            sum(1 for r in B[s].values() if r["depth"] == "life" and answered(r))] for s, *_ in M}
    # ---- trap v2
    N["trap2"] = {}
    for s, _, _, tag in M:
        rs = jl(f"results/{tag}-trap2/results.jsonl")   # timeouts and tool attempts count as failures, as on the main board
        arms = {a: [r for r in rs if r["depth"] == a] for a in ("trap", "far", "conway", "traphint")}
        if len(arms["far"]) < 40:
            continue
        row = {a: [sum(r["solved"] for r in v), len(v)] for a, v in arms.items()}
        for a in ("trap", "far", "traphint"):
            f = [r for r in arms[a] if not r["solved"] and r.get("pred")]
            row[a + "_conway"] = [sum(conway_answer(r) for r in f), len(f)]
        kt, nt = row["trap"]
        kf, nf = row["far"]
        row["p_score"] = fisher(kt, nt - kt, kf, nf - kf)
        (ct, ft), (cf, ff) = row["trap_conway"], row["far_conway"]
        row["p_conway"] = fisher(ct, ft - ct, cf, ff - cf)
        h = {r["seed"]: r["solved"] for r in arms["traphint"]}
        both = [(r["solved"], h[r["seed"]]) for r in arms["trap"] if r["seed"] in h]
        row["hint_fixed"], row["hint_broke"] = sum(1 for x, y in both if not x and y), sum(1 for x, y in both if x and not y)
        row["ci"] = {a: wilson(*row[a]) for a in ("trap", "far", "conway", "traphint")}
        N["trap2"][s] = row
    # ---- other suites (straight from results/)
    other = {}
    for suite in ("hardboard", "breadth_hard", "steps", "trap", "fix", "tables"):
        other[suite] = {}
        for s, _, _, tag in M:
            rs = jl(f"results/{tag}-{suite}/results.jsonl")
            if suite == "hardboard" and s == "Fable":     # two timeouts rerun; README counts 17
                red = {r["id"]: r for r in jl("results/fable-hardboard-redo/results.jsonl")}
                rs = [red.get(r["id"], r) for r in rs]
            if rs:
                other[suite][s] = [sum(r["solved"] for r in rs), len(rs)]
    N["other"] = other

    # ---- Figure 1: one wrong-rule near miss (Fable, life-l/4)
    r = B["Fable"]["life-l/4"]
    exp, pred, tin = r["expected"], r["pred"], r["test_in"]
    diff = [[(1 if e else 0) + (2 if p != e else 0) for e, p in zip(re_, rp)] for re_, rp in zip(exp, pred)]
    fig, ax = plt.subplots(1, 3, figsize=(6.8, 2.5))
    cm = ListedColormap(["#ffffff", "#4c72b0"])
    for a, g, t in ((ax[0], [[1 if v else 0 for v in row] for row in tin], "Test input"),
                    (ax[1], [[1 if v else 0 for v in row] for row in exp], "Correct output"),
                    (ax[2], diff, f"Fable 5.2: {sum(p != e for re_, rp in zip(exp, pred) for e, p in zip(re_, rp))} of "
                                  f"{len(exp) * len(exp[0])} squares wrong")):
        a.imshow(g, cmap=ListedColormap(["#ffffff", "#4c72b0", "#e8443a", "#e8443a"]) if g is diff else cm,
                 vmin=0, vmax=3 if g is diff else 1, interpolation="nearest")
        a.set_xticks([]), a.set_yticks([]), a.set_title(t, fontsize=8)
        for sp in a.spines.values():
            sp.set_visible(True), sp.set_linewidth(.4)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_nearmiss.pdf"), bbox_inches="tight")
    plt.close(fig)
    N["fig1"] = {"acc": r["cell_acc"], "rule": r["rule"], "reply_head": r["replies"][-1][:300]}

    # ---- Figure 2: what happened to each puzzle, per model
    fig, ax = plt.subplots(figsize=(6.8, 2.2))
    names = [s for s, *_ in M]
    parts = []
    for s in names:
        c = N["combined"][s]
        parts.append([N["total"][s], c.get("slip", 0), c.get("wrong", 0), c.get("unclear", 0), c.get("none", 0)])
    lbl = ["Solved", "Right rule, slipped", "Wrong rule caused the failure", "Unclear", "No answer"]
    col = [C["solved"], C["slip"], C["wrong"], C["other"], C["none"]]
    left = [0] * len(names)
    for k in range(5):
        vals = [p[k] for p in parts]
        ax.barh(names[::-1], vals[::-1], left=left[::-1], color=col[k], label=lbl[k], edgecolor="white", linewidth=.4)
        left = [a + b for a, b in zip(left, vals)]
    ax.set_xlim(0, N["n_main"])
    ax.set_xlabel(f"Puzzles on the main board (n = {N['n_main']})")
    ax.legend(ncol=3, fontsize=6.5, frameon=False, loc="upper center", bbox_to_anchor=(.5, 1.32))
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_outcomes.pdf"), bbox_inches="tight")
    plt.close(fig)

    # ---- Figure 3: cell accuracy of wrong-rule failures
    fig, ax = plt.subplots(figsize=(3.3, 2.0))
    bins = [.80 + .01 * i for i in range(21)]
    ax.hist([[min(max(a, .80), 1.0) for a in rc_caused_acc], [min(max(a, .80), 1.0) for a in rc_slip_acc]], bins=bins,
            color=[C["wrong"], C["slip"]], label=["Wrong rule caused it", "Right rule, slipped"], stacked=True)
    ax.set_xlabel("Share of squares correct")
    ax.set_ylabel("Failures")
    ax.legend(frameon=False, fontsize=6.5)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_wrongacc.pdf"), bbox_inches="tight")
    plt.close(fig)

    # ---- Figure 4: Conway answers among failures, trap vs far
    t2 = N["trap2"]
    fig, ax = plt.subplots(figsize=(6.8, 2.2))
    ms = list(t2)
    w = .26
    for j, (arm, name, colr) in enumerate((("trap", "Trap (1 off Conway)", C["wrong"]),
                                           ("traphint", "Trap + warning", C["slip"]),
                                           ("far", "Far (3+ off)", C["solved"]))):
        k = [t2[m][arm + "_conway"] for m in ms]
        ax.bar([i + (j - 1) * w for i in range(len(ms))], [a / b if b else 0 for a, b in k], w, color=colr, label=name)
        for i, (a, b) in enumerate(k):
            ax.text(i + (j - 1) * w, (a / b if b else 0) + .02, f"{a}/{b}", ha="center", fontsize=6.5)
    ax.set_xticks(range(len(ms)), ms)
    ax.set_ylim(0, 1.12)
    ax.set_ylabel("Failures that are\nConway answers")
    ax.legend(frameon=False, fontsize=6, loc="upper right", bbox_to_anchor=(1, 1.25), ncol=3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig4_trap.pdf"), bbox_inches="tight")
    plt.close(fig)
    json.dump(N, open(os.path.join(OUT, "numbers.json"), "w"), indent=1, default=float)
    print("ok", N["n_main"], N["kappa"])


if __name__ == "__main__":
    main()
