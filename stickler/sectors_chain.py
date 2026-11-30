"""Sectors, multi-period hidden-rule version (the `sectors_chain` suite).

Steps are what break models, so each sector task is a CHAIN: one hidden rule applied period by period
(12 months of card accounts, 10 hearings, 14 days of doses, 8 warehouse periods, 6 exam rounds), and each
period's result is the next period's starting state (carried balance, escalating penalty count, current
dose, backlog and overtime, fails and grace left). The answer is every period's output, so one slip early
fails the task.

Stickler style: no rule text. 4 worked example tables (with the answer column) show the hidden rule; a
template with 3-4 hidden numbers, a side table to join, and an "unless" exception. Fair: an induction oracle
that tries every point of the template's grid finds exactly one that reproduces all the examples, every
branch shows up at least twice in the examples, and every branch shows up in the test.
The rules are SIMPLIFIED AND MADE UP for a puzzle: they are not legal, tax or medical advice.
"""
from __future__ import annotations

import itertools
import random
from collections import Counter
from dataclasses import dataclass

from .sectors import SectorTask, _block, _csv

N_EXAMPLES = 4
SEEDS = range(8)


def _period_major(ents, periods, make):
    """Rows period by period (all entities for period 1, then period 2, ...), ids in that order."""
    rows = []
    for t in range(1, periods + 1):
        for e in ents:
            rows.append(make(t, e))
    return [(f"R{i + 1:03d}",) + r for i, r in enumerate(rows)]


# ---- finance: 12 months of card accounts -------------------------------------------------------
class Finance:
    name, periods = "finance", 12
    cols = ["row", "month", "account", "billed", "paid"]
    out_cols = ["closing"]
    GRID = {"free": [0, 2000, 5000, 10000], "fee": [100, 250, 500], "minpct": [10, 20, 30]}
    branches_all = {"interest", "no-interest", "fee", "paid-enough", "credit"}
    glossary = ("Columns: row id; month (1-12); account; billed = new charges this month; paid = payment this "
                "month. Each account starts month 1 with balance 0. Side tables: each account's tier, and each "
                "tier's monthly interest rate (%). Answer: closing = the account's balance at the end of the month "
                "(it is next month's opening balance; it can be negative).")

    def table(self, rng, n_ent):
        accts = [f"C{i + 1:02d}" for i in range(n_ent)]
        tiers = [(a, rng.choice("ABC")) for a in accts]
        rates = [("A", rng.choice([1, 2])), ("B", rng.choice([3, 4])), ("C", rng.choice([5, 6]))]

        def make(t, a):
            billed = rng.choice([0, rng.randint(500, 9000), rng.randint(500, 20000)])
            u = rng.random()
            paid = 0 if u < 0.3 else (rng.randint(100, 3000) if u < 0.7 else rng.randint(3000, 25000))
            return (t, a, billed, paid)
        return _period_major(accts, self.periods, make), {"tiers": tiers, "rates": rates}

    def solve(self, p, rows, ctx):
        tier, rate = dict(ctx["tiers"]), dict(ctx["rates"])
        bal, out, hit = {}, [], Counter()
        for r in rows:
            a = r["account"]
            op = bal.get(a, 0)
            interest = (op - p["free"]) * rate[tier[a]] // 100 if op > p["free"] else 0
            hit["interest" if interest else "no-interest"] += 1
            due = op + r["billed"]
            fee = 0
            if due > 0 and r["paid"] * 100 < due * p["minpct"]:
                fee = p["fee"]
                hit["fee"] += 1
            elif due > 0:
                hit["paid-enough"] += 1
            bal[a] = due - r["paid"] + interest + fee
            if bal[a] < 0:
                hit["credit"] += 1
            out.append((str(bal[a]),))
        return out, hit

    def note(self, ctx):
        return _block("Account tiers:", ["account", "tier"], ctx["tiers"]) + _block("Tier rates:", ["tier", "rate"], ctx["rates"])

    def describe(self, p):
        return (f"interest = (opening - {p['free']}) x tier rate % if opening > {p['free']}; fee {p['fee']} if paid < "
                f"{p['minpct']}% of opening + billed (and that is > 0); closing = opening + billed - paid + interest + fee")


# ---- law: 10 hearings per case -------------------------------------------------------------
class Law:
    name, periods = "law", 10
    cols = ["row", "hearing", "case", "outcome"]
    out_cols = ["total_cost", "status"]
    GRID = {"penalty": [100, 200, 500], "free_adj": [0, 1], "dismiss": [2, 3], "reset": [False, True]}
    branches_all = {"heard", "adj-free", "adj-penalty", "noshow", "dismissed", "after-dismissal"}
    glossary = ("Columns: row id; hearing number (1-10); case; outcome = HEARD, ADJ (adjourned at a party's "
                "request) or NOSHOW (a party did not come). Side tables: each case's court, and each court's fee "
                "per hearing. Answer: total_cost = the case's costs so far, this hearing included; status = ACTIVE "
                "or DISMISSED.")

    def table(self, rng, n_ent):
        cases = [f"K{i + 1:02d}" for i in range(n_ent)]
        courts = [(c, rng.choice(["HC", "DC", "TR"])) for c in cases]
        fees = [("HC", rng.choice([500, 600])), ("DC", rng.choice([200, 250])), ("TR", rng.choice([100, 150]))]
        make = lambda t, c: (t, c, rng.choices(["HEARD", "ADJ", "NOSHOW"], [5, 4, 1])[0])
        return _period_major(cases, self.periods, make), {"courts": courts, "fees": fees}

    def solve(self, p, rows, ctx):
        court, fee = dict(ctx["courts"]), dict(ctx["fees"])
        cost, adj, noshow, dead, out, hit = {}, Counter(), Counter(), set(), [], Counter()
        for r in rows:
            c = r["case"]
            if c in dead:
                hit["after-dismissal"] += 1
                out.append((str(cost[c]), "DISMISSED"))
                continue
            cost[c] = cost.get(c, 0) + fee[court[c]]
            if r["outcome"] == "ADJ":
                adj[c] += 1
                n = adj[c] - p["free_adj"]
                if n > 0:
                    cost[c] += p["penalty"] * n          # escalating: 1x, 2x, 3x ... the penalty
                    hit["adj-penalty"] += 1
                else:
                    hit["adj-free"] += 1
            elif r["outcome"] == "HEARD":
                hit["heard"] += 1
                if p["reset"]:
                    adj[c] = 0
            else:
                noshow[c] += 1
                hit["noshow"] += 1
                if noshow[c] >= p["dismiss"]:
                    dead.add(c)
                    hit["dismissed"] += 1
            out.append((str(cost[c]), "DISMISSED" if c in dead else "ACTIVE"))
        return out, hit

    def note(self, ctx):
        return _block("Case courts:", ["case", "court"], ctx["courts"]) + _block("Court fees:", ["court", "fee"], ctx["fees"])

    def describe(self, p):
        return (f"court fee each hearing; the n-th ADJ adds {p['penalty']} x (n - {p['free_adj']}); HEARD resets the "
                f"ADJ count: {p['reset']}; dismissed at NOSHOW number {p['dismiss']}")


# ---- health: 14 days of dose titration ----------------------------------------------------
class Health:
    name, periods = "health", 14
    cols = ["row", "day", "patient", "level"]
    out_cols = ["dose_mg"]
    GRID = {"lo": [2, 3, 4], "hi": [6, 7, 8], "step": [25, 50], "crit": [10, 12]}
    branches_all = {"hold", "down", "up", "same", "at-max", "at-min", "resume"}
    glossary = ("Columns: row id; day (1-14); patient; level = today's blood level of a (made-up) medicine. Side "
                "table: each patient's starting dose and maximum dose. Answer: dose_mg = the dose given that day.")

    def table(self, rng, n_ent):
        pts = [(f"P{i + 1:02d}", rng.choice([100, 150, 200]), rng.choice([200, 250, 300])) for i in range(n_ent)]
        make = lambda t, pt: (t, pt[0], rng.choice([rng.randint(0, 13), rng.randint(2, 9)]))
        return _period_major(pts, self.periods, make), {"patients": pts}

    def solve(self, p, rows, ctx):
        info = {x[0]: x[1:] for x in ctx["patients"]}
        dose, held, out, hit = {}, set(), [], Counter()
        for r in rows:
            pid, lvl = r["patient"], r["level"]
            start, mx = info[pid]
            prev = dose.get(pid, start)                  # the last dose actually given (start dose before day 1)
            if lvl >= p["crit"]:
                hit["hold"] += 1
                held.add(pid)
                out.append(("0",))
                continue
            if pid in held:
                hit["resume"] += 1
                held.discard(pid)
            if lvl > p["hi"]:
                new = prev - p["step"]
                if new < p["step"]:
                    new = p["step"]
                    hit["at-min"] += 1
                hit["down"] += 1
            elif lvl < p["lo"]:
                new = prev + p["step"]
                if new > mx:
                    new = mx
                    hit["at-max"] += 1
                hit["up"] += 1
            else:
                new = prev
                hit["same"] += 1
            dose[pid] = new
            out.append((str(new),))
        return out, hit

    def note(self, ctx):
        return _block("Patients:", ["patient", "start_dose", "max_dose"], ctx["patients"])

    def describe(self, p):
        return (f"hold (0) if level >= {p['crit']} (next day continues from the last given dose); > {p['hi']}: "
                f"down {p['step']} (not below {p['step']}); < {p['lo']}: up {p['step']} (not above max); else same")


# ---- logistics: 8 periods of warehouse backlog --------------------------------------------
class Logistics:
    name, periods = "logistics", 8
    cols = ["row", "period", "site", "arrivals", "closed"]
    out_cols = ["shipped", "backlog"]
    GRID = {"limit": [20, 40, 60], "extra": [10, 20, 30], "spoil": [0, 5, 10]}
    branches_all = {"all-shipped", "full-capacity", "overtime", "closed", "spoil"}
    glossary = ("Columns: row id; period (1-8); site; arrivals = units arriving this period; closed = Y if the "
                "site is closed this period. Each site starts with backlog 0. Side table: each site's normal "
                "capacity per period. Answer: shipped = units shipped this period; backlog = units left waiting "
                "at the end of the period.")

    def table(self, rng, n_ent):
        sites = [(f"W{i + 1:02d}", rng.choice([40, 60, 80, 100])) for i in range(n_ent)]
        make = lambda t, s: (t, s[0], rng.randint(0, int(s[1] * 1.6)), "Y" if rng.random() < 0.08 else "N")
        return _period_major(sites, self.periods, make), {"sites": sites}

    def solve(self, p, rows, ctx):
        cap = dict(ctx["sites"])
        back, ot, out, hit = {}, set(), [], Counter()
        for r in rows:
            s = r["site"]
            b = back.get(s, 0)
            if p["spoil"] and b > 0:                     # waiting stock loses some units every period
                lost = min(b, p["spoil"])
                b -= lost
                hit["spoil"] += 1
            avail = b + r["arrivals"]
            c = cap[s] + (p["extra"] if s in ot else 0)
            if s in ot:
                hit["overtime"] += 1
            if r["closed"] == "Y":
                c = 0
                hit["closed"] += 1
            shipped = min(avail, c)
            hit["all-shipped" if shipped == avail else "full-capacity"] += 1
            back[s] = avail - shipped
            if back[s] > p["limit"]:
                ot.add(s)
            else:
                ot.discard(s)
            out.append((str(shipped), str(back[s])))
        return out, hit

    def note(self, ctx):
        return _block("Sites:", ["site", "capacity"], ctx["sites"])

    def describe(self, p):
        return (f"lose {p['spoil']} of waiting stock first; ship min(waiting + arrivals, capacity (+{p['extra']} if last "
                f"backlog > {p['limit']})), 0 if closed")


# ---- education: 6 exam rounds ----------------------------------------------------------
class Education:
    name, periods = "education", 6
    cols = ["row", "round", "student", "mark"]
    out_cols = ["status"]
    GRID = {"pass": [35, 40], "relax": [5, 10], "drop": [2, 3], "bump": [0, 5], "grace": [0, 5, 10]}
    branches_all = {"PASS", "FAIL", "DROPPED", "grace-used", "probation-fail", "category-relief"}
    glossary = ("Columns: row id; round (1-6); student; mark out of 100. Side table: each student's category "
                "(GEN or RES). Answer: status = PASS, FAIL or DROPPED for that round.")

    def table(self, rng, n_ent):
        st = [(f"S{i + 1:02d}", rng.choice(["GEN", "GEN", "RES"])) for i in range(n_ent)]
        make = lambda t, s: (t, s[0], max(0, min(100, int(rng.gauss(48, 16)))))
        return _period_major(st, self.periods, make), {"students": st}

    def solve(self, p, rows, ctx):
        cat = dict(ctx["students"])
        fails, grace, prob, out, hit = Counter(), {}, set(), [], Counter()
        for r in rows:
            s = r["student"]
            if fails[s] >= p["drop"]:
                out.append(("DROPPED",))
                hit["DROPPED"] += 1
                continue
            pm = p["pass"] - (p["relax"] if cat[s] == "RES" else 0) + (p["bump"] if s in prob else 0)
            left = grace.get(s, p["grace"])
            m = r["mark"]
            if m >= pm:
                res = "PASS"
                if cat[s] == "RES" and m < p["pass"] + (p["bump"] if s in prob else 0):
                    hit["category-relief"] += 1
            elif pm - m <= left:
                res = "PASS"
                grace[s] = left - (pm - m)                 # grace marks are used up
                hit["grace-used"] += 1
            else:
                res = "FAIL"
                fails[s] += 1
                if s in prob:
                    hit["probation-fail"] += 1
            if res == "FAIL":
                prob.add(s)
            else:
                prob.discard(s)
            hit[res] += 1
            out.append((res,))
        return out, hit

    def note(self, ctx):
        return _block("Students:", ["student", "category"], ctx["students"])

    def describe(self, p):
        return (f"pass {p['pass']} (RES -{p['relax']}), +{p['bump']} the round after a fail; {p['grace']} grace marks "
                f"to spend over the rounds; DROPPED after {p['drop']} fails")


SECTORS = {c.name: c for c in (Finance(), Law(), Health(), Logistics(), Education())}
ENTITIES = {"finance": ((12, 18), (3, 5)), "law": ((12, 18), (3, 5)), "health": ((10, 14), (3, 4)),
            "logistics": ((16, 24), (4, 6)), "education": ((25, 35), (6, 9))}   # (test, example) entity counts


def grid(sector):
    g = SECTORS[sector].GRID
    return [dict(zip(g, vals)) for vals in itertools.product(*g.values())]


def solve_table(sector, p, rows, ctx):
    s = SECTORS[sector]
    out, hit = s.solve(p, [dict(zip(s.cols, r)) for r in rows], ctx)
    return [(r[0],) + o for r, o in zip(rows, out)], hit


def induce(sector, examples):
    return [p for p in grid(sector) if all(solve_table(sector, p, x, c)[0] == y for x, c, y in examples)]


@dataclass
class ChainSectorTask(SectorTask):
    hidden: bool = True
    chained: bool = True

    def rule(self) -> str:
        return f"{self.depth} (chain, hidden): {SECTORS[self.depth].describe(self.params)}"

    def solve(self, rows, ctx=None):
        return solve_table(self.depth, self.params, rows, self.ctx if ctx is None else ctx)[0]


def generate(sector: str, seed: int, tries: int = 600) -> ChainSectorTask:
    s = SECTORS[sector]
    rng = random.Random(seed * 5023 + sum(map(ord, sector)) * 61 + 17)
    pts = grid(sector)
    (tlo, thi), (elo, ehi) = ENTITIES[sector]
    for _ in range(tries):
        p = rng.choice(pts)
        test, ctx = s.table(rng, rng.randint(tlo, thi))
        gold, hit = solve_table(sector, p, test, ctx)
        if not set(hit) >= s.branches_all:
            continue
        ex, ex_hit = [], Counter()
        for _ in range(N_EXAMPLES):
            rows, c = s.table(rng, rng.randint(elo, ehi))
            out, h = solve_table(sector, p, rows, c)
            ex.append((rows, c, out))
            ex_hit += h
        if any(ex_hit[b] < 2 for b in s.branches_all) or induce(sector, ex) != [p]:
            continue
        return ChainSectorTask(id=f"sector-{sector}/{seed}", seed=seed, depth=sector, size="xl", params=p,
                               cols=s.cols, out_cols=s.out_cols, train=ex, test_in=test, test_out=gold, ctx=ctx)
    raise RuntimeError(f"no chain {sector} puzzle for seed {seed}")


def sectors_chain_suite(seeds=SEEDS):
    return [generate(sec, s) for sec in SECTORS for s in seeds]


INTRO = """You are solving a table puzzle. Each worked example below is a table (with its side tables) and
the answer column(s), all made by ONE hidden rule. The rule is applied period by period: each row's answer
depends on that row, the side tables, and what happened to the same account / case / patient / site /
student in earlier periods. Nobody tells you the rule: work it out from the examples, then apply it to the
new table, every period. The rule is a simplified, made-up one (not real finance, legal or medical rules).

You cannot run code. Reason it out. Every row must be right."""


def prompt(task: ChainSectorTask) -> str:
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
