"""Sectors: the rule is GIVEN (in words, plus 2 small worked examples) and the model must apply it
exactly to a big table, 30-60 rows. One wrong cell fails the puzzle, the same as the grids.

    finance     TDS on a ledger: threshold per section, rate by section and payee type, no-PAN rate
    law         limitation period: period by claim type, extension for a minor, acknowledgment restarts it
    health      dose by weight: mg/kg by age band, a cap, a cut for low kidney function, round down
    logistics   a train timetable: delay carried forward, recovered by slack, signal holds, dwell and
                crew-change minimums, never leave early
    education   results: attendance first, pass mark by category, one-subject grace, grade by total

Every rule combines 2-3 conditions, and every puzzle draws its own numbers (rates, thresholds, periods),
so a model cannot lean on the real-world rule it may have memorised. The rules are SIMPLIFIED AND
MADE UP for a puzzle: they are not legal, tax or medical advice.

Ground truth is computed by `solve` below. A puzzle is kept only if its test table hits every branch
of its rule and the two worked examples hit every branch between them.
"""
from __future__ import annotations

import datetime as dt
import random
import re
from dataclasses import dataclass, field
from typing import Callable, List, Optional, Tuple

SEEDS = range(8)


# ---- the task ------------------------------------------------------------------------
@dataclass
class SectorTask:
    id: str
    seed: int
    depth: str                      # the sector (report groups by this)
    size: str
    params: dict
    cols: List[str]
    out_cols: List[str]
    train: List[Tuple[list, list]]  # (input rows, answer rows) worked examples
    test_in: list
    test_out: list
    text: str = ""
    kind: str = "sector"
    chain: list = field(default_factory=list)
    steps: int = 1
    given: Optional[list] = None
    given_wrong: int = 0

    def rule(self) -> str:
        return f"{self.depth}: {self.params}"

    def solve(self, rows):
        return _solve_table(self.depth, self.params, rows)[0]


# ---- helpers ---------------------------------------------------------------------------
def _hm(m: int) -> str:
    return f"{m // 60:02d}:{m % 60:02d}"


def _min(s: str) -> int:
    h, m = s.split(":")
    return int(h) * 60 + int(m)


def _date(rng, y0, y1):
    return dt.date(rng.randint(y0, y1), rng.randint(1, 12), rng.randint(1, 28))   # day <= 28: no Feb 29


def _plus_years(d: dt.date, n: int) -> dt.date:
    return d.replace(year=d.year + n)


def _yr(n):
    return f"{n} year" if n == 1 else f"{n} years"


def _iso(d):
    return d.isoformat()


# ---- finance: TDS ------------------------------------------------------------------------
class Finance:
    name, cols, out_cols = "finance", ["txn", "payee", "section", "amount", "pan"], ["tds"]

    def params(self, rng):
        return {"c_ind": rng.choice([1, 2]), "c_firm": rng.choice([2, 3]), "j": rng.choice([5, 10]),
                "i": rng.choice([8, 10, 12]), "nopan": rng.choice([20, 25]),
                "th": {"194C": rng.choice([20000, 30000]), "194J": rng.choice([25000, 30000, 40000]),
                       "194I": rng.choice([50000, 60000])}}

    def rows(self, rng, p, n):
        out = []
        for i in range(n):
            sec = rng.choice(["194C", "194C", "194J", "194I"])
            th = p["th"][sec]
            amt = th if rng.random() < 0.08 else rng.choice([rng.randint(th // 4, th), rng.randint(th + 1, th * 4)])
            out.append((f"T{101 + i}", rng.choice(["IND", "FIRM"]), sec, amt, "N" if rng.random() < 0.18 else "Y"))
        return out

    def rate(self, p, r):
        rate = {"194J": p["j"], "194I": p["i"]}.get(r["section"]) or (p["c_ind"] if r["payee"] == "IND" else p["c_firm"])
        return max(rate, p["nopan"]) if r["pan"] == "N" else rate

    def solve(self, p, r):
        if r["amount"] <= p["th"][r["section"]]:
            return ("0",)
        return (str(r["amount"] * self.rate(p, r) // 100),)

    def branches(self, p, r):
        if r["amount"] <= p["th"][r["section"]]:
            return {"below", "at-threshold"} if r["amount"] == p["th"][r["section"]] else {"below"}
        return {"nopan" if r["pan"] == "N" else r["section"] + ("-" + r["payee"] if r["section"] == "194C" else "")}

    def text(self, p):
        th = p["th"]
        return (
            "Work out the tax deducted at source (TDS) for each payment in this ledger.\n"
            f"1. Threshold: if the amount is at or below the threshold for its section, TDS is 0. Thresholds: "
            f"194C {th['194C']}, 194J {th['194J']}, 194I {th['194I']}.\n"
            f"2. Rate, for amounts above the threshold: section 194C is {p['c_ind']}% when the payee is IND and "
            f"{p['c_firm']}% when the payee is FIRM; section 194J is {p['j']}%; section 194I is {p['i']}%.\n"
            f"3. No PAN: if pan is N, the rate is {p['nopan']}% instead (for amounts above the threshold).\n"
            "TDS = amount x rate / 100, rounded DOWN to a whole rupee.")


# ---- law: limitation period ------------------------------------------------------------------
class Law:
    name, cols, out_cols = "law", ["case", "claim", "cause_date", "minor", "ack_date", "filed_date"], ["deadline", "status"]

    def params(self, rng):
        a, b, c = rng.sample([1, 2, 3, 4, 5, 6], 3)
        return {"years": {"CONTRACT": a, "TORT": b, "RECOVERY": c}, "ext": rng.choice([1, 2])}

    def deadline(self, p, r):
        n = p["years"][r["claim"]]
        first = _plus_years(dt.date.fromisoformat(r["cause_date"]), n + (p["ext"] if r["minor"] == "Y" else 0))
        if r["ack_date"] != "-" and dt.date.fromisoformat(r["ack_date"]) <= first:
            return _plus_years(dt.date.fromisoformat(r["ack_date"]), n), True
        return first, False

    def rows(self, rng, p, n):
        out = []
        for i in range(n):
            claim = rng.choice(list(p["years"]))
            cause = _date(rng, 2010, 2018)
            minor = "Y" if rng.random() < 0.25 else "N"
            r = {"claim": claim, "cause_date": _iso(cause), "minor": minor, "ack_date": "-"}
            first, _ = self.deadline(p, r)
            if rng.random() < 0.35:   # an acknowledgment: usually inside the period, sometimes after it
                span = (first - cause).days
                ack = cause + dt.timedelta(days=rng.randint(30, span + 400))
                r["ack_date"] = _iso(ack.replace(day=min(ack.day, 28)))
            dl, _ = self.deadline(p, r)
            u = rng.random()
            filed = dl if u < 0.08 else dl + dt.timedelta(days=rng.choice([-1, 1]) * rng.randint(1, 500))
            filed = max(filed, cause + dt.timedelta(days=rng.randint(20, 90)))    # never filed before the cause
            out.append((f"C{201 + i}", claim, r["cause_date"], minor, r["ack_date"], _iso(filed)))
        return out

    def solve(self, p, r):
        dl, _ = self.deadline(p, r)
        return (_iso(dl), "TIMELY" if dt.date.fromisoformat(r["filed_date"]) <= dl else "BARRED")

    def branches(self, p, r):
        dl, restarted = self.deadline(p, r)
        f = dt.date.fromisoformat(r["filed_date"])
        b = {"timely" if f <= dl else "barred", r["claim"]}
        if f == dl:
            b.add("on-deadline")
        if r["minor"] == "Y":
            b.add("minor")
        if r["ack_date"] != "-":
            b.add("ack-restart" if restarted else "ack-too-late")
        if r["minor"] == "Y" and restarted:
            b.add("minor-restart")
        return b

    def text(self, p):
        y = p["years"]
        return (
            "Decide for each case whether it was filed in time. Dates are YYYY-MM-DD.\n"
            f"1. Period by claim type: CONTRACT {_yr(y['CONTRACT'])}, TORT {_yr(y['TORT'])}, RECOVERY "
            f"{_yr(y['RECOVERY'])}, counted from cause_date. Adding N years keeps the same month and day.\n"
            f"2. Minor: if minor is Y, add {p['ext']} extra {'year' if p['ext'] == 1 else 'years'} to that first period.\n"
            "3. Acknowledgment: if ack_date is given (not -) and it is on or before the deadline from steps 1-2, "
            "the period starts again from ack_date: the new deadline is ack_date plus the claim type's period "
            "(with NO minor extension). An ack_date after that deadline changes nothing.\n"
            "The case is TIMELY if filed_date is on or before the deadline, otherwise BARRED. Give the deadline "
            "and the status.")


# ---- health: dose by weight ------------------------------------------------------------------
class Health:
    name, cols, out_cols = "health", ["patient", "age", "weight_kg", "egfr"], ["dose_mg"]

    def params(self, rng):
        return {"age": rng.choice([12, 14, 16]), "child": rng.choice([10, 12, 15]), "adult": rng.choice([7, 8, 9]),
                "cap": rng.choice([600, 750, 900]), "egfr": rng.choice([30, 45, 60]), "cut": rng.choice([50, 75]),
                "step": rng.choice([5, 25])}

    def rows(self, rng, p, n):
        out = []
        for i in range(n):
            age = rng.randint(2, p["age"] - 1) if rng.random() < 0.4 else rng.randint(p["age"], 85)
            wt = max(10, min(130, int(rng.gauss(14 + 3 * age, 6) if age < 16 else rng.gauss(72, 18))))
            egfr = p["egfr"] if rng.random() < 0.06 else rng.randint(15, 120)
            out.append((f"P{301 + i}", age, wt, egfr))
        return out

    def calc(self, p, r):
        child = r["age"] < p["age"]
        dose = r["weight_kg"] * (p["child"] if child else p["adult"])
        capped = dose > p["cap"]
        dose = min(dose, p["cap"])
        low = r["egfr"] < p["egfr"]
        if low:
            dose = dose * p["cut"] // 100
        return dose // p["step"] * p["step"], child, capped, low

    def solve(self, p, r):
        return (str(self.calc(p, r)[0]),)

    def branches(self, p, r):
        _, child, capped, low = self.calc(p, r)
        b = {"child" if child else "adult"}
        if capped:
            b.add("capped")
        if low:
            b.add("low-egfr")
        if capped and low:
            b.add("capped+low")
        if r["egfr"] == p["egfr"]:
            b.add("egfr-at-cutoff")
        return b

    def text(self, p):
        return (
            "Work out the dose of a (made-up) medicine for each patient.\n"
            f"1. Dose by weight: patients younger than {p['age']} years get {p['child']} mg per kg; patients aged "
            f"{p['age']} or more get {p['adult']} mg per kg. Dose = weight_kg x mg per kg.\n"
            f"2. Cap: the dose can never be more than {p['cap']} mg; if it is, use {p['cap']}.\n"
            f"3. Kidneys: if egfr is below {p['egfr']}, give {p['cut']}% of the dose from step 2 (drop any fraction "
            "of a mg).\n"
            f"Finally round DOWN to a multiple of {p['step']} mg.")


# ---- logistics: train timetable ------------------------------------------------------------
class Logistics:
    name, cols, out_cols = "logistics", ["stop", "sched_arr", "sched_dep", "slack", "hold", "min_dwell", "crew"], \
        ["actual_arr", "actual_dep"]

    def params(self, rng):
        return {"late": rng.randint(18, 45), "crew": rng.choice([3, 4, 5, 6])}

    def rows(self, rng, p, n):
        t = rng.randint(5 * 60, 7 * 60)
        out = [("S01", "-", _hm(t), "0", "0", "0", "N")]
        for i in range(1, n):
            t += rng.randint(8, 22)
            arr = t
            last = i == n - 1
            t += rng.randint(1, 5)
            hold = rng.choice([4, 6, 8, 11]) if rng.random() < 0.12 else 0
            out.append((f"S{i + 1:02d}", _hm(arr), "-" if last else _hm(t), str(rng.choice([0, 0, 1, 2, 3, 4])),
                        str(hold), str(rng.randint(1, 3)), "Y" if rng.random() < 0.15 and not last else "N"))
        return out

    def run(self, p, rows):
        """Whole-table solve: the delay carries from row to row. Returns [(arr, dep, branches)]."""
        out, dep_delay = [], p["late"]
        out.append(("-", _hm(_min(rows[0]["sched_dep"]) + dep_delay), {"origin"}))
        for r in rows[1:]:
            b = set()
            slack, hold = int(r["slack"]), int(r["hold"])
            arr_delay = max(0, dep_delay - slack) + hold
            if dep_delay and dep_delay <= slack:
                b.add("recovered")
            if hold:
                b.add("hold")
            arr = _min(r["sched_arr"]) + arr_delay
            if r["sched_dep"] == "-":
                out.append((_hm(arr), "-", b | {"terminus"}))
                break
            need = int(r["min_dwell"]) + (p["crew"] if r["crew"] == "Y" else 0)
            dep = max(_min(r["sched_dep"]), arr + need)
            b.add("on-time-dep" if dep == _min(r["sched_dep"]) else ("crew-bound" if r["crew"] == "Y" else "dwell-bound"))
            dep_delay = dep - _min(r["sched_dep"])
            out.append((_hm(arr), _hm(dep), b))
        return out

    def text(self, p):
        return (
            f"A train runs through the stops below in order. It left the first stop {p['late']} minutes late. "
            "Times are HH:MM on one day. Work out the actual arrival and departure at every stop.\n"
            "1. Arrival delay at a stop = the departure delay at the stop before, minus that stop's slack "
            "(minutes the driver can make up on the way), but never below 0; then add that stop's hold (minutes "
            "stopped at a signal, 0 if none). actual_arr = sched_arr + arrival delay.\n"
            f"2. The train must stand at the stop for at least min_dwell minutes, plus {p['crew']} more minutes "
            "if crew is Y.\n"
            "3. It never leaves before sched_dep. So actual_dep = the later of sched_dep and actual_arr + the "
            "standing time from step 2. The departure delay (actual_dep - sched_dep) carries to the next stop.\n"
            "Write - for the arrival at the first stop and for the departure at the last stop.")


# ---- education: results ------------------------------------------------------------------
class Education:
    name, cols, out_cols = "education", ["roll", "category", "m1", "m2", "m3", "attendance"], ["result"]

    def params(self, rng):
        pm = rng.choice([33, 35, 40])
        return {"pass": {"GEN": pm, "OBC": pm - 3, "SC": pm - 5, "ST": pm - 5}, "att": rng.choice([70, 75]),
                "grace": rng.choice([2, 3, 5]), "a": rng.choice([225, 240]), "b": rng.choice([165, 180])}

    def rows(self, rng, p, n):
        out = []
        for i in range(n):
            cat = rng.choice(["GEN", "GEN", "OBC", "OBC", "SC", "ST"])
            pm = p["pass"][cat]
            marks = [max(0, min(100, int(rng.gauss(62, 18)))) for _ in range(3)]
            if rng.random() < 0.3:          # someone near the pass mark in one subject
                marks[rng.randrange(3)] = pm + rng.randint(-p["grace"] - 2, 1)
            att = p["att"] if rng.random() < 0.06 else min(100, max(40, int(rng.gauss(84, 10))))
            out.append((f"R{401 + i}", cat, *marks, att))
        return out

    def calc(self, p, r):
        if r["attendance"] < p["att"]:
            return "DETAINED"
        pm = p["pass"][r["category"]]
        short = [pm - r[k] for k in ("m1", "m2", "m3") if r[k] < pm]
        if not short:
            tot = r["m1"] + r["m2"] + r["m3"]
            return "A" if tot >= p["a"] else ("B" if tot >= p["b"] else "C")
        if len(short) == 1 and short[0] <= p["grace"]:
            return "GRACE"
        return "FAIL"

    def solve(self, p, r):
        return (self.calc(p, r),)

    def branches(self, p, r):
        res = self.calc(p, r)
        b = {res}
        if r["attendance"] == p["att"]:
            b.add("att-at-cutoff")
        if res in ("A", "B", "C", "GRACE", "FAIL") and r["category"] != "GEN" and \
                any(p["pass"][r["category"]] <= r[k] < p["pass"]["GEN"] for k in ("m1", "m2", "m3")):
            b.add("category-relief")
        return b

    def text(self, p):
        pm = p["pass"]
        return (
            "Give each student's result. Marks m1, m2, m3 are out of 100.\n"
            f"1. Attendance first: if attendance is below {p['att']}, the result is DETAINED (ignore the marks).\n"
            f"2. Pass mark in EVERY subject depends on category: GEN {pm['GEN']}, OBC {pm['OBC']}, SC {pm['SC']}, "
            f"ST {pm['ST']}.\n"
            f"3. Grace: a student below the pass mark in exactly ONE subject, and short by {p['grace']} marks or "
            "fewer, gets GRACE. Below the pass mark in two or more subjects, or short by more, is FAIL.\n"
            f"Everyone else passed: total = m1 + m2 + m3; A if total is {p['a']} or more, B if {p['b']} or more, "
            "otherwise C.")


SECTORS = {c.name: c for c in (Finance(), Law(), Health(), Logistics(), Education())}
ROWS = {"finance": (40, 60), "law": (30, 45), "health": (40, 60), "logistics": (30, 40), "education": (40, 60)}
EX_ROWS = {"finance": 8, "law": 8, "health": 8, "logistics": 8, "education": 8}


def _solve_table(sec, p, rows):
    s = SECTORS[sec]
    ds = [dict(zip(s.cols, r)) for r in rows]
    if sec == "logistics":
        res = s.run(p, ds)
        return [(r[0],) + x[:2] for r, x in zip(rows, res)], set().union(*(x[2] for x in res))
    return [(r[0],) + s.solve(p, d) for r, d in zip(rows, ds)], set().union(*(s.branches(p, d) for d in ds))


ALL_BRANCHES = {
    "finance": {"below", "at-threshold", "194C-IND", "194C-FIRM", "194J", "194I", "nopan"},
    "law": {"timely", "barred", "on-deadline", "minor", "ack-restart", "ack-too-late", "CONTRACT", "TORT", "RECOVERY"},
    "health": {"child", "adult", "capped", "low-egfr", "capped+low", "egfr-at-cutoff"},
    "logistics": {"origin", "terminus", "recovered", "hold", "on-time-dep", "dwell-bound", "crew-bound"},
    "education": {"DETAINED", "FAIL", "GRACE", "A", "B", "C", "att-at-cutoff", "category-relief"},
}


def generate_sector(sector: str, seed: int, tries: int = 2000) -> SectorTask:
    s = SECTORS[sector]
    rng = random.Random(seed * 9973 + sum(map(ord, sector)) * 17)
    need = ALL_BRANCHES[sector]
    for _ in range(tries):
        p = s.params(rng)
        test = s.rows(rng, p, rng.randint(*ROWS[sector]))
        if sector == "logistics" and _min(test[-1][1]) + 200 > 24 * 60:
            continue
        gold, hit = _solve_table(sector, p, test)
        if not hit >= need:
            continue
        ex, ex_hit = [], set()
        for _ in range(60):
            rows = s.rows(rng, p, EX_ROWS[sector])
            out, h = _solve_table(sector, p, rows)
            if h - ex_hit:
                ex.append((rows, out))
                ex_hit |= h
            if len(ex) == 2:
                break
        if len(ex) < 2:
            continue
        return SectorTask(id=f"sector-{sector}/{seed}", seed=seed, depth=sector, size="l", params=p, cols=s.cols,
                          out_cols=s.out_cols, train=ex, test_in=test, test_out=gold, text=s.text(p))
    raise RuntimeError(f"no {sector} puzzle for seed {seed}")


def sectors_suite(seeds=SEEDS):
    return [generate_sector(sec, s) for sec in SECTORS for s in seeds]


# ---- prompt, parsing, grading ------------------------------------------------------------
def _csv(header, rows):
    return "\n".join([",".join(header)] + [",".join(str(v) for v in r) for r in rows])


def answer_csv(task, rows):
    return _csv([task.cols[0]] + task.out_cols, rows)


def copy_reply(task):
    """Baseline: answers '0' for every output cell."""
    return "```csv\n" + answer_csv(task, [(r[0],) + ("0",) * len(task.out_cols) for r in task.test_in]) + "\n```"


INTRO = """You are given a rule written in words and a table. Apply the rule exactly to every row.
These are simplified, made-up rules for a puzzle (not real tax, legal or medical rules): follow them
exactly as written, even where real life would differ. Two worked examples show the rule in use.

You cannot run code. Reason it out. Every row must be right."""


def prompt(task: SectorTask) -> str:
    head = [task.cols[0]] + task.out_cols
    parts = [INTRO, "", "## Rule", "", task.text, ""]
    for i, (x, y) in enumerate(task.train, 1):
        parts += [f"## Worked example {i}", "Table:", "```csv", _csv(task.cols, x), "```", "Answer:", "```csv",
                  _csv(head, y), "```", ""]
    parts += [f"## Your table ({len(task.test_in)} rows)", "```csv", _csv(task.cols, task.test_in), "```", "",
              f"End your reply with the answer in a fenced block labelled `csv`: the header line "
              f"`{','.join(head)}`, then one line per row of the table, in the same order."]
    return "\n".join(parts)


def parse_answer(reply: str, task: SectorTask):
    blocks = re.findall(r"```csv\s*\n(.*?)```", reply, re.S) or re.findall(r"```[a-z]*\s*\n(.*?)```", reply, re.S)
    if not blocks:
        return None, "no csv block found"
    want = len(task.out_cols) + 1
    rows = []
    for line in blocks[-1].strip().splitlines():
        cells = [c.strip().strip('"').upper() for c in line.split(",")]
        if not any(cells) or cells[0] == task.cols[0].upper():
            continue
        if len(cells) != want:
            return None, f"row has {len(cells)} values, expected {want}: {line.strip()!r}"
        rows.append(tuple(cells))
    return (rows, None) if rows else (None, "empty csv block")


def grade(task: SectorTask, reply: str) -> dict:
    rows, err = parse_answer(reply, task)
    if rows is None:
        return {"solved": False, "cell_acc": 0.0, "error": err, "pred": None}
    gold = {r[0].upper(): tuple(str(v).upper() for v in r[1:]) for r in task.test_out}
    got = {}
    for r in rows:
        got.setdefault(r[0], r[1:])
    right = sum(1 for k, v in gold.items() if got.get(k) == v)
    extra = set(got) - set(gold)
    return {"solved": right == len(gold) and not extra and len(rows) == len(gold),
            "cell_acc": round(right / len(gold), 4), "pred": rows,
            "error": None if not extra and len(rows) == len(gold) else f"{len(rows)} rows vs {len(gold)}"}
