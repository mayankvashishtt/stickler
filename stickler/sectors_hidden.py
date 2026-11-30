"""Sectors, hidden-rule version (the `sectors` suite). Stickler style: NO rule text. The model gets 5 worked
example tables (input rows + the answer column) made by one hidden rule, works the rule out, and applies it to
a new 150-300 row table. One wrong cell fails.

Each sector's rule is a template with 3-4 interacting conditions (thresholds, an "unless" exception, a
cross-row running total / window / count, and a join with a side table shown above every table). Only the
template's numbers are hidden; they come from a small grid (GRID). Fair:

  * the examples pin the numbers down: an induction oracle that tries EVERY point of the grid finds exactly
    one that reproduces all example answers (checked at generation time and in tests), and
  * every branch of the rule shows up at least twice in the examples, and at least once in the test.

The stated-rule version stays as `sectors_told` (stickler/sectors.py), the control.
The rules are SIMPLIFIED AND MADE UP for a puzzle: they are not legal, tax or medical advice.
"""
from __future__ import annotations

import datetime as dt
import itertools
import random
from collections import Counter
from dataclasses import dataclass

from .sectors import SectorTask, _block, _csv, _d, _hm, _iso, _min

N_EXAMPLES = 4
EX_ROWS = (30, 45)
TEST_ROWS = (150, 300)
SEEDS = range(8)


# ---- finance: TDS, hidden limits and window ---------------------------------------------------
class Finance:
    name = "finance"
    cols = ["txn", "date", "payee", "section", "amount", "pan", "memo"]
    out_cols = ["tds"]
    GRID = {"single": [15000, 20000, 25000, 30000, 35000, 40000], "window": [14, 21, 30, 45, 60, 90],
            "limit": [50000, 60000, 75000, 80000, 100000], "nopan": [20, 25, 30], "floor": [0, 2500, 5000]}
    branches_all = {"below", "single", "window-cross", "window-after", "nopan", "reimb-skip", "reimb-big", "floor"}
    glossary = ("Columns: txn = payment id; date; payee; section = the tax section of the payment; amount in "
                "rupees; pan = whether the payee gave a PAN (Y/N); memo = REIMB for a reimbursement, - otherwise. "
                "The rate card gives a rate (%) per section. Answer: tds = tax deducted on that payment, in whole "
                "rupees.")

    def table(self, rng, n):
        card = [(s, rng.choice([1, 2, 5, 10])) for s in ("194C", "194J", "194H")]
        payees = [(f"P{i + 1:02d}", "N" if rng.random() < 0.15 else "Y") for i in range(max(3, n // 9))]
        d, rows = dt.date(2025, 4, 1) + dt.timedelta(days=rng.randint(0, 30)), []
        for i in range(n):
            d += dt.timedelta(days=rng.choice([0, 1, 1, 2, 3]))
            pid, pan = rng.choice(payees)
            amt = rng.randint(1000, 45000) if rng.random() < 0.8 else rng.randint(500, 6000)
            rows.append((f"T{i + 1:03d}", _iso(d), pid, rng.choice(card)[0], amt, pan,
                         "REIMB" if rng.random() < 0.08 else "-"))
        return rows, {"card": card}

    def solve(self, p, rows, ctx):
        rate = dict(ctx["card"])
        hist, untaxed, out, hit = {}, {}, [], Counter()
        for r in rows:
            d, a, k = _d(r["date"]), r["amount"], (r["payee"], r["section"])
            if r["memo"] == "REIMB" and a <= p["single"]:
                out.append(("0",))
                hit["reimb-skip"] += 1
                continue
            if r["memo"] == "REIMB":
                hit["reimb-big"] += 1
            if a < p["floor"]:                 # small payments: no TDS and not counted anywhere
                out.append(("0",))
                hit["floor"] += 1
                continue
            hist.setdefault(k, []).append((d, a))
            win = sum(x for dd, x in hist[k] if (d - dd).days < p["window"])
            untaxed[k] = [(dd, x) for dd, x in untaxed.get(k, []) if (d - dd).days < p["window"]] + [(d, a)]
            single, over = a > p["single"], win > p["limit"]
            if not (single or over):
                out.append(("0",))
                hit["below"] += 1
                continue
            base = sum(x for _, x in untaxed[k])
            untaxed[k] = []
            rt = p["nopan"] if r["pan"] == "N" else rate[r["section"]]
            if r["pan"] == "N":
                hit["nopan"] += 1
            hit["single" if single else ("window-cross" if base > a else "window-after")] += 1
            out.append((str(base * rt // 100),))
        return out, hit

    def note(self, ctx):
        return _block("Rate card:", ["section", "rate"], ctx["card"])

    def describe(self, p):
        return (f"TDS if amount > {p['single']} or the payee+section total over the last {p['window']} days > "
                f"{p['limit']}; catch-up of untaxed payments in that window; rate from the card, {p['nopan']}% "
                f"without PAN; REIMB skipped unless > {p['single']}; payments under {p['floor']} ignored")


# ---- law: deadlines, hidden extension, ACK cap, Sundays ----------------------------------------
class Law:
    name = "law"
    cols = ["row", "date", "claim", "type", "event", "minor"]
    out_cols = ["deadline"]
    GRID = {"ext": [0, 90, 180, 365], "acks": [1, 2, 3, 4], "sunday": [False, True], "mode": ["ack", "extend"]}
    branches_all = {"cause", "cause-minor", "ack-restart", "ack-late", "ack-over-cap", "restart-keeps-later",
                    "sunday-move"}
    glossary = ("Columns: row id; date (YYYY-MM-DD); claim id; type of claim; event = CAUSE (the claim arises), "
                "ACK (the other side acknowledges it) or FILED (the case is filed); minor = whether the claimant "
                "was a minor at CAUSE (Y/N, - on other rows). The period table gives a number of days per claim "
                "type. Answer: deadline = the claim's filing deadline after that row (YYYY-MM-DD).")

    def table(self, rng, n):
        per = [(t, rng.choice([365, 540, 730, 1000, 1095])) for t in ("CONTRACT", "TORT", "RECOVERY")]
        span = dict(per)
        rows, k = [], 0
        while len(rows) < n - 7:
            k += 1
            cid, typ = f"K{k:02d}", rng.choice(list(span))
            d = dt.date(rng.randint(2010, 2016), rng.randint(1, 12), rng.randint(1, 28))
            ev = [(d, "CAUSE", "Y" if rng.random() < 0.35 else "N")]
            for _ in range(rng.randint(1, 5)):
                d = d + dt.timedelta(days=rng.randint(span[typ] // 8, int(span[typ] * 1.3)))
                ev.append((d, "ACK", "-"))
            ev.append((d + dt.timedelta(days=rng.randint(10, 400)), "FILED", "-"))
            rows += [(dd, cid, typ, e, m, i) for i, (dd, e, m) in enumerate(ev)]
        rows.sort(key=lambda r: (r[0], r[1], r[5]))
        return [(f"E{i + 1:03d}", _iso(d), c, t, e, m) for i, (d, c, t, e, m, _) in enumerate(rows)], {"periods": per}

    def solve(self, p, rows, ctx):
        span = dict(ctx["periods"])
        dl, acks, out, hit = {}, {}, [], Counter()

        def move(x):
            if p["sunday"] and x.weekday() == 6:
                hit["sunday-move"] += 1
                return x + dt.timedelta(days=1)
            return x

        for r in rows:
            c, d, e, n = r["claim"], _d(r["date"]), r["event"], span[r["type"]]
            if e == "CAUSE":
                dl[c] = move(d + dt.timedelta(days=n + (p["ext"] if r["minor"] == "Y" else 0)))
                acks[c] = 0
                hit["cause-minor" if r["minor"] == "Y" else "cause"] += 1
            elif e == "ACK":
                acks[c] += 1
                if acks[c] > p["acks"]:
                    hit["ack-over-cap"] += 1
                elif d > dl[c]:
                    hit["ack-late"] += 1
                else:
                    new = move((d if p["mode"] == "ack" else dl[c]) + dt.timedelta(days=n))
                    hit["restart-keeps-later" if new < dl[c] else "ack-restart"] += 1
                    dl[c] = max(dl[c], new)
            out.append((_iso(dl[c]),))
        return out, hit

    def note(self, ctx):
        return _block("Periods:", ["type", "days"], ctx["periods"])

    def describe(self, p):
        return (f"deadline = CAUSE + period (+{p['ext']} days if minor); ACK on/before the deadline restarts "
                f"(never earlier), only the first {p['acks']} ACKs count; Sunday deadlines move to Monday: "
                f"{p['sunday']}; restart from {'the ACK date' if p['mode'] == 'ack' else 'the old deadline'}")


# ---- health: dose, hidden cut-offs and gap ---------------------------------------------------
class Health:
    name = "health"
    cols = ["row", "time", "patient", "drug", "order"]
    out_cols = ["dose_mg"]
    GRID = {"age": [10, 12, 14, 16, 18], "egfr": [30, 40, 45, 50, 60], "cut": [50, 60, 75], "gap": [3, 4, 5, 6, 8],
            "step": [10, 25, 50], "doses": [2, 3, 99]}
    branches_all = {"child", "adult", "capped", "low-egfr", "gap-skip", "stat-skips-gap", "given", "dose-cap"}
    glossary = ("Columns: row id; time (HH:MM, one day); patient; drug; order = STAT for an urgent order, - "
                "otherwise. The patient table gives age, weight_kg and egfr (kidney function); the drug card gives "
                "child and adult mg per kg and a cap in mg. Answer: dose_mg = the dose actually given (0 if none).")

    def table(self, rng, n):
        drugs = [(dname, rng.choice([10, 12, 15]), rng.choice([6, 7, 8]), rng.choice([500, 600, 750]))
                 for dname in ("DA", "DB")]
        pts = []
        for i in range(max(3, n // 10)):
            age = rng.randint(3, 20) if rng.random() < 0.5 else rng.randint(21, 85)
            wt = max(10, min(130, int(rng.gauss(14 + 3 * age, 5) if age < 18 else rng.gauss(80, 22))))
            pts.append((f"P{i + 1:02d}", age, wt, rng.randint(15, 110)))
        times = sorted(rng.sample(range(0, 24 * 60), n))
        rows = [(f"D{i + 1:03d}", _hm(t), rng.choice(pts)[0], rng.choice(["DA", "DB"]),
                 "STAT" if rng.random() < 0.08 else "-") for i, t in enumerate(times)]
        return rows, {"patients": pts, "drugs": drugs}

    def solve(self, p, rows, ctx):
        pts = {x[0]: x[1:] for x in ctx["patients"]}
        drugs = {x[0]: x[1:] for x in ctx["drugs"]}
        last, count, out, hit = {}, Counter(), [], Counter()
        for r in rows:
            age, wt, egfr = pts[r["patient"]]
            child_mg, adult_mg, cap = drugs[r["drug"]]
            key, t = (r["patient"], r["drug"]), _min(r["time"])
            if key in last and t - last[key] < p["gap"] * 60:
                if r["order"] != "STAT":
                    out.append(("0",))
                    hit["gap-skip"] += 1
                    continue
                hit["stat-skips-gap"] += 1
            if count[(r["patient"], r["drug"])] >= p["doses"]:     # at most this many doses a day, even STAT
                out.append(("0",))
                hit["dose-cap"] += 1
                continue
            child = age < p["age"]
            dose = wt * (child_mg if child else adult_mg)
            if dose > cap:
                hit["capped"] += 1
            dose = min(dose, cap)
            if egfr < p["egfr"]:
                dose = dose * p["cut"] // 100
                hit["low-egfr"] += 1
            dose = dose // p["step"] * p["step"]
            hit["child" if child else "adult"] += 1
            hit["given"] += 1
            last[key] = t
            count[key] += 1
            out.append((str(dose),))
        return out, hit

    def note(self, ctx):
        return (_block("Patients:", ["patient", "age", "weight_kg", "egfr"], ctx["patients"]) +
                _block("Drug card:", ["drug", "child_mg_per_kg", "adult_mg_per_kg", "cap_mg"], ctx["drugs"]))

    def describe(self, p):
        return (f"child if age < {p['age']}; weight x mg/kg, capped; x{p['cut']}% if egfr < {p['egfr']}; round "
                f"down to {p['step']}; 0 if the same drug was given < {p['gap']} h ago unless STAT; at most {p['doses']} doses")


# ---- logistics: trains, hidden crew time and short-dwell threshold -----------------------------
class Logistics:
    name = "logistics"
    cols = ["row", "train", "stop", "sched_arr", "sched_dep", "slack", "min_dwell", "crew"]
    out_cols = ["actual_arr", "actual_dep"]
    GRID = {"crew": [2, 3, 4, 5, 6], "very": [5, 8, 10, 12, 15], "turn": [8, 10, 12, 15, 20], "slack2": [False, True]}
    branches_all = {"first-late", "rake-bound", "rake-on-time", "recovered", "on-time-dep", "dwell-bound",
                    "crew-bound", "short-dwell"}
    glossary = ("Columns: row id; train; stop (S01 is the first stop); sched_arr and sched_dep (HH:MM, one day; - "
                "where there is none); slack = minutes that can be made up on the way to this stop; min_dwell = "
                "minutes a train normally stands; crew = Y if the crew changes here. The roster gives each train's "
                "rake (set of coaches); trains are listed in the order they run; the note says how late the first "
                "train of each rake left. Answer: actual_arr, actual_dep (HH:MM, - where there is none).")

    def table(self, rng, n):
        k = max(3, n // 15)
        sizes = [n // k] * k
        sizes[-1] += n - sum(sizes)
        free = {x: rng.randint(4 * 60, 5 * 60) for x in "AB"}
        trains = []
        for j, m in enumerate(sizes):
            rake = rng.choice("AB")
            t = free[rake] + rng.randint(5, 30)
            start, rows = t, [("S01", "-", _hm(t), "0", "0", "N")]
            for i in range(1, m):
                t += rng.randint(4, 9)
                arr, last = t, i == m - 1
                t += rng.randint(1, 3)
                rows.append((f"S{i + 1:02d}", _hm(arr), "-" if last else _hm(t), str(rng.choice([0, 0, 1, 2, 3])),
                             str(rng.randint(1, 3)), "Y" if rng.random() < 0.15 and not last else "N"))
            free[rake] = arr
            trains.append((start, j, rake, rows))
        trains.sort()
        out, roster = [], []
        for j, (_, _, rake, rows) in enumerate(trains):
            roster.append((f"T{j + 1}", rake))
            out += [(f"T{j + 1}",) + r for r in rows]
        return ([(f"R{i + 1:03d}", *r) for i, r in enumerate(out)],
                {"roster": roster, "late": {x: rng.randint(12, 35) for x in "AB"}})

    def solve(self, p, rows, ctx):
        rake_of = dict(ctx["roster"])
        out, hit, end, dep_delay = [], Counter(), {}, 0
        for r in rows:
            rake = rake_of[r["train"]]
            sd = None if r["sched_dep"] == "-" else _min(r["sched_dep"])
            if r["sched_arr"] == "-":
                if rake not in end:
                    dep = sd + ctx["late"][rake]
                    hit["first-late"] += 1
                else:
                    dep = max(sd, end[rake] + p["turn"])
                    hit["rake-bound" if dep > sd else "rake-on-time"] += 1
                dep_delay = dep - sd
                out.append(("-", _hm(dep)))
                continue
            sl = int(r["slack"]) * (2 if p["slack2"] and r["crew"] == "Y" else 1)   # crew-change stops: double slack
            delay = max(0, dep_delay - sl)
            if dep_delay and dep_delay <= sl:
                hit["recovered"] += 1
            arr = _min(r["sched_arr"]) + delay
            if sd is None:
                end[rake] = arr
                out.append((_hm(arr), "-"))
                continue
            dwell = 1 if delay > p["very"] else int(r["min_dwell"])
            dep = max(sd, arr + dwell + (p["crew"] if r["crew"] == "Y" else 0))
            if dep == sd:
                hit["on-time-dep"] += 1
            else:
                hit["crew-bound" if r["crew"] == "Y" else "dwell-bound"] += 1
                if delay > p["very"] and int(r["min_dwell"]) > 1:
                    hit["short-dwell"] += 1
            dep_delay = dep - sd
            out.append((_hm(arr), _hm(dep)))
        return out, hit

    def note(self, ctx):
        return (_block("Roster:", ["train", "rake"], ctx["roster"]) +
                ["First train on each rake left late by: " +
                 ", ".join(f"{k} {v} minutes" for k, v in sorted(ctx["late"].items())) + "."])

    def describe(self, p):
        return (f"delay carried minus slack; stand min_dwell (1 if > {p['very']} min late) + {p['crew']} if crew; "
                f"never early; next train on a rake waits for its arrival + {p['turn']}; slack doubled at crew stops: "
                f"{p['slack2']}")


# ---- education: admissions, hidden pass marks and grace -------------------------------------
class Education:
    name = "education"
    cols = ["applicant", "category", "pwd", "m1", "m2", "m3"]
    out_cols = ["result"]
    GRID = {"pass": [30, 33, 35, 38, 40], "relax": [(2, 5), (3, 5), (5, 8), (5, 10)], "grace": [0, 1, 2, 3, 4, 5],
            "grace_open": [False, True]}
    branches_all = {"PWD", "OPEN", "OBC", "SC", "ST", "WAIT", "REJECT", "grace-quota", "grace-wait",
                    "reserved-on-open", "category-relief"}
    glossary = ("Columns: applicant id (the list is in merit order, best first); category (GEN, OBC, SC, ST); pwd "
                "= person with disability (Y/N); m1, m2, m3 = marks out of 100. The seat line gives how many seats of "
                "each kind there are. Answer: result = the kind of seat taken (PWD, OPEN, OBC, SC, ST), WAIT, or "
                "REJECT.")

    def table(self, rng, n):
        rows = []
        for i in range(n):
            cat = rng.choice(["GEN", "GEN", "GEN", "OBC", "OBC", "SC", "ST"])
            marks = [max(0, min(100, int(rng.gauss(60, 18)))) for _ in range(3)]
            if rng.random() < 0.35:
                marks[rng.randrange(3)] = rng.randint(22, 41)
            rows.append([cat, "Y" if rng.random() < 0.1 else "N"] + marks)
        rows.sort(key=lambda r: -sum(r[2:]))
        seats = {"PWD": max(1, n // 50), "OPEN": int(n * rng.uniform(0.2, 0.3)), "OBC": int(n * rng.uniform(0.08, 0.12)),
                 "SC": max(2, int(n * rng.uniform(0.05, 0.08))), "ST": max(1, int(n * rng.uniform(0.03, 0.05)))}
        return [(f"A{i + 1:03d}", *r) for i, r in enumerate(rows)], {"seats": seats}

    def solve(self, p, rows, ctx):
        left, out, hit = dict(ctx["seats"]), [], Counter()
        relax = {"GEN": 0, "OBC": p["relax"][0], "SC": p["relax"][1], "ST": p["relax"][1]}
        for r in rows:
            pm = p["pass"] - relax[r["category"]]
            short = [pm - r[k] for k in ("m1", "m2", "m3") if r[k] < pm]
            if r["category"] != "GEN" and any(pm <= r[k] < p["pass"] for k in ("m1", "m2", "m3")):
                hit["category-relief"] += 1
            if len(short) > 1 or (short and short[0] > p["grace"]):
                out.append(("REJECT",))
                hit["REJECT"] += 1
                continue
            grace, res = bool(short), "WAIT"
            if r["pwd"] == "Y" and left["PWD"]:
                res = "PWD"
            elif (not grace or p["grace_open"]) and left["OPEN"]:
                res = "OPEN"
                if r["category"] != "GEN":
                    hit["reserved-on-open"] += 1
            elif r["category"] != "GEN" and left[r["category"]]:
                res = r["category"]
                if grace:
                    hit["grace-quota"] += 1
            if res != "WAIT":
                left[res] -= 1
            elif grace:
                hit["grace-wait"] += 1
            hit[res] += 1
            out.append((res,))
        return out, hit

    def note(self, ctx):
        return ["Seats: " + ", ".join(f"{k} {v}" for k, v in ctx["seats"].items()) + "."]

    def describe(self, p):
        return (f"pass {p['pass']} in every subject (OBC -{p['relax'][0]}, SC/ST -{p['relax'][1]}), one subject short "
                f"by <= {p['grace']} is grace; PWD seat first, then OPEN (grace too: {p['grace_open']}), then own category")


SECTORS = {c.name: c for c in (Finance(), Law(), Health(), Logistics(), Education())}


def grid(sector):
    g = SECTORS[sector].GRID
    return [dict(zip(g, vals)) for vals in itertools.product(*g.values())]


def solve_table(sector, p, rows, ctx):
    s = SECTORS[sector]
    out, hit = s.solve(p, [dict(zip(s.cols, r)) for r in rows], ctx)
    return [(r[0],) + o for r, o in zip(rows, out)], hit


def induce(sector, examples):
    """The induction oracle: every point of the template's grid that reproduces every example answer."""
    return [p for p in grid(sector) if all(solve_table(sector, p, x, c)[0] == y for x, c, y in examples)]


@dataclass
class HiddenSectorTask(SectorTask):
    hidden: bool = True

    def rule(self) -> str:
        return f"{self.depth} (hidden): {SECTORS[self.depth].describe(self.params)}"

    def solve(self, rows, ctx=None):
        return solve_table(self.depth, self.params, rows, self.ctx if ctx is None else ctx)[0]


def generate(sector: str, seed: int, tries: int = 400) -> HiddenSectorTask:
    s = SECTORS[sector]
    rng = random.Random(seed * 7741 + sum(map(ord, sector)) * 29 + 11)
    pts = grid(sector)
    for _ in range(tries):
        p = rng.choice(pts)
        test, ctx = s.table(rng, rng.randint(*TEST_ROWS))
        gold, hit = solve_table(sector, p, test, ctx)
        if not set(hit) >= s.branches_all:
            continue
        ex, ex_hit = [], Counter()
        for _ in range(N_EXAMPLES):
            rows, c = s.table(rng, rng.randint(*EX_ROWS))
            out, h = solve_table(sector, p, rows, c)
            ex.append((rows, c, out))
            ex_hit += h
        if any(ex_hit[b] < 2 for b in s.branches_all):
            continue
        if induce(sector, ex) != [p]:
            continue                       # the examples must pin the hidden numbers down exactly
        return HiddenSectorTask(id=f"sector-{sector}/{seed}", seed=seed, depth=sector, size="xl", params=p,
                                cols=s.cols, out_cols=s.out_cols, train=ex, test_in=test, test_out=gold, ctx=ctx)
    raise RuntimeError(f"no hidden {sector} puzzle for seed {seed}")


def sectors_suite(seeds=SEEDS):
    return [generate(sec, s) for sec in SECTORS for s in seeds]


INTRO = """You are solving a table puzzle. Each worked example below is a table (with its side table) and the
answer column, all made by ONE hidden rule. Nobody tells you the rule: work it out from the examples, then
apply it to the new table. The rule is a simplified, made-up one (not real tax, legal or medical rules); it can
use thresholds, exceptions, earlier rows (running totals, time windows, counts) and the side table.

You cannot run code. Reason it out. Every row must be right."""


def prompt(task: HiddenSectorTask) -> str:
    s = SECTORS[task.depth]
    head = [task.cols[0]] + task.out_cols
    parts = [INTRO, "", s.glossary, ""]
    for i, (x, c, y) in enumerate(task.train, 1):
        ans = {r[0]: r[1:] for r in y}
        parts += [f"## Example {i}"] + s.note(c) + [
            "Table with answer:", "```csv", _csv(task.cols + task.out_cols, [tuple(r) + ans[r[0]] for r in x]), "```", ""]
    parts += [f"## Your table ({len(task.test_in)} rows)"] + s.note(task.ctx) + [
        "```csv", _csv(task.cols, task.test_in), "```", "",
        f"End your reply with the answer in a fenced block labelled `csv`: the header line `{','.join(head)}`, "
        "then one line per row of the table."]
    return "\n".join(parts)
