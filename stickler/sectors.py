"""Sectors: the rule is GIVEN (in words, plus 2 worked examples) and the model must apply it exactly to a
big table, 100-150 rows, often joined with a second table (a rate card, a holiday list, a patient list and
drug card, a rake roster, a seat matrix). One wrong cell fails the puzzle, the same as the grids.

Every rule carries state from row to row (a slip early on spreads), mixes 4-5 conditions, and has
"unless" exceptions that hit only a few rows:

    finance     TDS over a ledger that crosses the Indian financial year (1 April): per-payment and rolling
                45/60/90-day window limits from a rate card (section x payee type); crossing the window limit
                catches up untaxed payments still in the window; nothing carries over 1 April; reimbursements
                skipped unless large;
                lower-deduction certificate unless no PAN; no-PAN rate
    law         limitation periods IN DAYS from an event log of many claims: period by claim type, minor
                extension, acknowledgments and part payments restart it (only the first two ACKs; never
                earlier), court stays add their days unless they began too late, and a deadline that lands
                on a Sunday or a listed court holiday moves to the next day that is neither
    health      a day's dose log joined with a patient table and a drug card: dose by weight and age band,
                cap, kidney cut, minimum gap since the last dose of the same drug (doubled for low kidney
                function) unless the order is STAT, daily maximum that trims or cancels the dose
    logistics   trains on two rakes plus fresh rakes, from a roster: delay carried stop to stop (slack,
                doubled for priority trains; holds; dwell; crew change; never early; short dwell when very
                late) and from train to train of the same rake (turnaround), unless the rake is FRESH
    education   admissions down a merit list: age limit on a cut-off date with category and PwD relaxation,
                pass marks by category with one-subject grace, PwD seats first, then open seats (not for
                grace cases), then the applicant's own category quota; quotas fill up

Every puzzle draws its own numbers (rates, limits, periods, seats, holidays), so a model cannot lean on a
real-world rule it may have memorised. The rules are SIMPLIFIED AND MADE UP for a puzzle: they are not
legal, tax or medical advice.

Fair: ground truth is computed by `solve` below; the test table hits every branch of its rule, and the
two worked examples hit every branch between them.
"""
from __future__ import annotations

import datetime as dt
import random
import re
from dataclasses import dataclass, field
from typing import List, Optional

SEEDS = range(8)
TEST_ROWS = (250, 400)
EX_ROWS = (24, 40)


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
    train: list                     # worked examples: (rows, ctx, answer rows)
    test_in: list
    test_out: list
    ctx: dict = field(default_factory=dict)   # the side tables for the test table
    text: str = ""
    kind: str = "sector"
    chain: list = field(default_factory=list)
    steps: int = 1
    given: Optional[list] = None
    given_wrong: int = 0

    def rule(self) -> str:
        return f"{self.depth}: {self.params}"

    def solve(self, rows, ctx=None):
        return solve_table(self.depth, self.params, rows, self.ctx if ctx is None else ctx)[0]


# ---- helpers ---------------------------------------------------------------------------
def _hm(m: int) -> str:
    return f"{m // 60:02d}:{m % 60:02d}"


def _min(s: str) -> int:
    h, m = s.split(":")
    return int(h) * 60 + int(m)


def _d(s):
    return dt.date.fromisoformat(s)


def _iso(d):
    return d.isoformat()


def _csv(header, rows):
    return "\n".join([",".join(header)] + [",".join(str(v) for v in r) for r in rows])


def _bp(rate: str) -> int:
    """'3.75' -> 375 basis points (exact integer arithmetic)."""
    whole, _, frac = rate.partition(".")
    return int(whole) * 100 + int((frac + "00")[:2])


def _num(s: str) -> int:
    return int(re.sub(r"\D", "", s))


def _block(title, header, rows):
    return [title, "```csv", _csv(header, rows), "```"]


# ---- finance -------------------------------------------------------------------------------
class Finance:
    name = "finance"
    cols = ["txn", "date", "payee", "type", "section", "amount", "pan", "ldc", "memo"]
    out_cols = ["tds", "ytd_tds"]
    branches_all = {"below", "single", "single+catchup", "window-cross", "window-after", "nopan", "ldc",
                    "ldc-but-nopan", "card-rate", "reimb-skip", "reimb-big", "fy-reset"}
    SECTIONS = ("194C", "194J", "194H", "194I")

    ORDER = "date, and for the same date by txn number"

    def key(self, r):
        return (r["date"], _num(r["txn"]))

    def params(self, rng):
        return {"nopan": rng.choice([20, 25]), "ldc": rng.choice([1, 2]), "window": rng.choice([45, 60, 90])}

    def table(self, rng, p, n):
        card = []
        for sec in self.SECTIONS:
            single = rng.choice([20000, 25000, 30000])
            for typ in ("IND", "FIRM"):
                card.append((sec, typ, rng.choice(["0.75", "1", "1.5", "2", "3.75", "5", "7.5", "10"]), single,
                             single * rng.choice([2, 3])))
        flags = [("N", "N"), ("Y", "Y"), ("N", "Y")]          # (pan, ldc): no PAN, LDC, LDC without PAN
        payees = []
        for i in range(max(5, n // 10)):
            pan, ldc = flags[i] if i < 3 else ("N" if rng.random() < 0.12 else "Y", "Y" if rng.random() < 0.12 else "N")
            payees.append((f"P{i + 1:02d}", rng.choice(["IND", "FIRM"]), pan, ldc, rng.sample(self.SECTIONS, 2)))
        rng.shuffle(payees)
        lim = {(s, t): si for s, t, _, si, _ in card}
        span = (dt.date(2025, 12, 28) - dt.date(2025, 1, 2)).days
        days = sorted(rng.randint(0, span) for _ in range(n))
        rows = []
        for i, dd in enumerate(days):
            pid, typ, pan, ldc, secs = rng.choice(payees)
            sec = rng.choice(secs)
            single = lim[(sec, typ)]
            amt = rng.randint(single + 1, 2 * single) if rng.random() < 0.12 else rng.randint(single // 8, single - 1)
            memo = "REIMB" if rng.random() < 0.07 else "-"
            rows.append((f"T{i + 1:03d}", _iso(dt.date(2025, 1, 2) + dt.timedelta(days=dd)), pid, typ, sec, amt,
                         pan, ldc, memo))
        return rows, {"card": card}

    def solve(self, p, rows, ctx):
        card = {(s, t): (_bp(r), si, y) for s, t, r, si, y in ctx["card"]}
        total, untaxed, ytd, seen, out, hit = {}, {}, {}, set(), [], set()
        for r in rows:
            d, a, sec = _d(r["date"]), r["amount"], r["section"]
            fy = d.year if d.month >= 4 else d.year - 1
            rate, single, year = card[(sec, r["type"])]
            k = (r["payee"], sec, fy)
            if r["memo"] == "REIMB" and a <= single:
                out.append(("0", str(ytd.get(k, 0))))
                hit.add("reimb-skip")
                continue
            if r["memo"] == "REIMB":
                hit.add("reimb-big")
            if (r["payee"], sec, fy - 1) in seen and k not in seen:
                hit.add("fy-reset")
            seen.add(k)
            hist = total.setdefault(k, [])
            hist.append((d, a))
            win = sum(x for dd, x in hist if (d - dd).days < p["window"])
            untaxed.setdefault(k, []).append((d, a))
            untaxed[k] = [(dd, x) for dd, x in untaxed[k] if (d - dd).days < p["window"]]
            is_single, is_year = a > single, win > year
            if not (is_single or is_year):
                out.append(("0", str(ytd.get(k, 0))))
                hit.add("below")
                continue
            base = sum(x for _, x in untaxed[k])
            untaxed[k] = []
            if r["pan"] == "N":
                rt = p["nopan"] * 100
                hit.add("ldc-but-nopan" if r["ldc"] == "Y" else "nopan")
            elif r["ldc"] == "Y":
                rt = p["ldc"] * 100
                hit.add("ldc")
            else:
                rt = rate
                hit.add("card-rate")
            tds = base * rt // 10000
            ytd[k] = ytd.get(k, 0) + tds
            out.append((str(tds), str(ytd[k])))
            if is_single:
                hit.add("single+catchup" if base > a else "single")
            else:
                hit.add("window-cross" if base > a else "window-after")
        return out, hit

    def text(self, p):
        return (
            "A ledger of payments in 2025. Work out the tax deducted at source (TDS) on each row. "
            "The rate card above each table gives, for each section and payee type, the rate (%), the "
            "single-payment limit and the window limit. An account is one payee + one section.\n"
            "1. The financial year runs from 1 April to 31 March. Nothing carries across 1 April 2025: windows "
            "and catch-up only ever look at payments of the same financial year.\n"
            "2. A row with memo REIMB is a reimbursement: TDS 0 and it does not count anywhere (not in any window, "
            "not in catch-up), unless its amount is above the single-payment limit: then it is treated exactly "
            "like a normal payment.\n"
            f"3. Window: the account's window total = all its payments (this one included) dated on this row's "
            f"date or up to {p['window'] - 1} days earlier ({p['window']} days in all), in the same financial "
            "year. TDS applies if the payment is above the single-payment limit, OR the window total is above "
            "the window limit. Otherwise TDS is 0.\n"
            "4. Catch-up: when TDS applies, it is charged on this payment PLUS every earlier payment of the same "
            "account that had TDS 0 and is inside the same window (skipped REIMB rows excluded). After that those "
            "payments count as taxed; untaxed payments that fall out of the window are never caught up.\n"
            f"5. Rate: from the rate card. If ldc is Y (lower deduction certificate), {p['ldc']}% instead, unless "
            f"pan is N. If pan is N, the rate is {p['nopan']}%, whatever else applies.\n"
            "TDS = (amount it is charged on) x rate / 100, rounded DOWN to a whole rupee (rates can have decimals).\n"
            "Also give ytd_tds: the account's total TDS so far in the current financial year, this row included "
            "(for a row with TDS 0, the total so far).")

    def note(self, ctx):
        return _block("Rate card:", ["section", "type", "rate", "single_limit", "window_limit"], ctx["card"])


# ---- law -------------------------------------------------------------------------------------
class Law:
    name = "law"
    cols = ["row", "date", "claim", "type", "event", "minor"]
    out_cols = ["deadline", "days_left", "status"]
    branches_all = {"cause", "cause-minor", "ack-restart", "ack-late", "ack-third", "payment-restart",
                    "restart-keeps-later", "stay-extends", "stay-late", "timely", "barred", "on-deadline",
                    "holiday-shift", "holiday-double"}

    ORDER = "date, and for the same date by row number"

    def key(self, r):
        return (r["date"], _num(r["row"]))

    def params(self, rng):
        a, b, c = rng.sample([365, 540, 730, 1000, 1095], 3)
        return {"days": {"CONTRACT": a, "TORT": b, "RECOVERY": c}, "ext": rng.choice([180, 365])}

    def table(self, rng, p, n):
        rows, k, hol = [], 0, set()
        while len(rows) < n - 13:          # a claim has at most 14 rows: total stays <= n
            k += 1
            cid, typ = f"K{k:02d}", rng.choice(list(p["days"]))
            span = p["days"][typ]
            d = dt.date(rng.randint(2008, 2016), rng.randint(1, 12), rng.randint(1, 28))
            ev = [(d, "CAUSE", "Y" if rng.random() < 0.35 else "N")]
            first = d + dt.timedelta(days=span + (p["ext"] if ev[0][2] == "Y" else 0))
            if rng.random() < 0.35:        # the first deadline lands on a holiday (sometimes two in a row)
                hol.add(first)
                if rng.random() < 0.4:
                    hol.add(first + dt.timedelta(days=1))
            for _ in range(rng.randint(2, 6)):
                e = rng.choice(["ACK", "ACK", "ACK", "PAYMENT", "STAY"])
                d = d + dt.timedelta(days=rng.randint(span // 10, int(span * 1.2)))
                if e == "STAY":
                    ev.append((d, "STAY_START", "-"))
                    d = d + dt.timedelta(days=rng.randint(30, 400))
                    ev.append((d, "STAY_END", "-"))
                else:
                    ev.append((d, e, "-"))
            d = d + dt.timedelta(days=rng.randint(10, int(span * 1.1)))
            if rng.random() < 0.12:        # filed exactly on the deadline (claims are independent: solve this one)
                one = [dict(zip(self.cols, ("", _iso(x), cid, typ, e, m))) for x, e, m in ev]
                due = _d(self.solve(p, one, {"holidays": sorted(map(_iso, hol))})[0][-1][0])
                if due > ev[-1][0]:
                    d = due
            ev.append((d, "FILED", "-"))
            rows += [(dd, cid, typ, e, m, i) for i, (dd, e, m) in enumerate(ev)]
        for _ in range(4):                 # a few holidays that do nothing
            hol.add(dt.date(rng.randint(2009, 2020), rng.randint(1, 12), rng.randint(1, 28)))
        rows.sort(key=lambda r: (r[0], r[1], r[5]))
        return ([(f"E{i + 1:03d}", _iso(d), c, t, e, m) for i, (d, c, t, e, m, _) in enumerate(rows)],
                {"holidays": sorted(map(_iso, hol))})

    def solve(self, p, rows, ctx):
        hol = {_d(x) for x in ctx["holidays"]}
        dl, acks, stay, out, hit = {}, {}, {}, [], set()

        def shift(x):
            n = 0
            while x in hol or x.weekday() == 6:          # court holiday or Sunday
                x += dt.timedelta(days=1)
                n += 1
            if n:
                hit.add("holiday-double" if n > 1 else "holiday-shift")
            return x

        for r in rows:
            c, d, e, n = r["claim"], _d(r["date"]), r["event"], p["days"][r["type"]]
            status = "-"
            if e == "CAUSE":
                dl[c] = shift(d + dt.timedelta(days=n + (p["ext"] if r["minor"] == "Y" else 0)))
                acks[c] = 0
                hit.add("cause-minor" if r["minor"] == "Y" else "cause")
            elif e in ("ACK", "PAYMENT"):
                if e == "ACK":
                    acks[c] += 1
                if e == "ACK" and acks[c] > 2:
                    hit.add("ack-third")
                elif d > dl[c]:
                    hit.add("ack-late")
                else:
                    new = shift(d + dt.timedelta(days=n))
                    if new < dl[c]:
                        hit.add("restart-keeps-later")
                    dl[c] = max(dl[c], new)
                    hit.add("ack-restart" if e == "ACK" else "payment-restart")
            elif e == "STAY_START":
                stay[c] = d if d <= dl[c] else None
            elif e == "STAY_END":
                if stay.get(c):
                    dl[c] = shift(dl[c] + (d - stay[c]))
                    hit.add("stay-extends")
                else:
                    hit.add("stay-late")
                stay[c] = None
            elif e == "FILED":
                status = "TIMELY" if d <= dl[c] else "BARRED"
                hit.add(status.lower())
                if d == dl[c]:
                    hit.add("on-deadline")
            out.append((_iso(dl[c]), str((dl[c] - d).days), status))
        return out, hit

    def text(self, p):
        y = p["days"]
        return (
            "An event log of many claims (dates YYYY-MM-DD). After EVERY row, give that claim's current "
            "deadline, days_left = that deadline minus the row's date in days (negative if it has passed), and for "
            "FILED rows the status (TIMELY or BARRED; - on other rows). All periods are in DAYS: date + N days.\n"
            f"1. CAUSE starts the clock: deadline = date + the claim type's period (CONTRACT {y['CONTRACT']} days, "
            f"TORT {y['TORT']} days, RECOVERY {y['RECOVERY']} days); if minor is Y, add {p['ext']} more days.\n"
            "2. ACK (acknowledgment) or PAYMENT dated on or before the current deadline restarts the clock: new "
            "deadline = date + the claim type's period (no minor extra), unless that is EARLIER than the current "
            "deadline, which then stays. One dated after the current deadline changes nothing. Only the claim's "
            "first two ACK rows can restart it: from its third ACK row on (count every ACK row, even late ones), "
            "ACKs change nothing. PAYMENT rows always can.\n"
            "3. A court stay (STAY_START to STAY_END) that STARTED on or before the then-current deadline adds its "
            "length in days (STAY_END date minus STAY_START date) to the deadline, at the STAY_END row. A stay "
            "that started after the deadline changes nothing.\n"
            "4. Closed days: whenever rule 1, 2 or 3 sets a new deadline that falls on a Sunday or on a court "
            "holiday (listed above each table), it moves to the next day that is neither. In rule 2, compare "
            "AFTER this move.\n"
            "5. FILED: TIMELY if the date is on or before the current deadline, otherwise BARRED.")

    def note(self, ctx):
        return ["Court holidays: " + ", ".join(ctx["holidays"]) + "."]


# ---- health ------------------------------------------------------------------------------------
class Health:
    name = "health"
    cols = ["row", "time", "patient", "drug", "order"]
    out_cols = ["dose_mg", "day_total"]
    branches_all = {"child", "adult", "capped", "low-egfr", "gap-skip", "low-egfr-gap-skip", "stat-skips-gap",
                    "daily-trim", "daily-zero", "full", "DA", "DB"}

    ORDER = "time, and for the same time by row number"

    def key(self, r):
        return (r["time"], _num(r["row"]))

    def params(self, rng):
        return {"age": rng.choice([12, 14]), "egfr": rng.choice([30, 45]), "cut": rng.choice([50, 75]),
                "step": 25, "min": rng.choice([100, 150])}

    def table(self, rng, p, n):
        drugs = []
        for name in ("DA", "DB"):
            drugs.append((name, rng.choice([10, 15]), rng.choice([6, 7, 8]), rng.choice([500, 600, 750]),
                          rng.choice([4, 6]), rng.choice([30, 40]), rng.choice([1500, 1800, 2000])))
        pts = []
        for i in range(max(3, n // 12)):
            age = rng.randint(2, p["age"] - 1) if rng.random() < 0.4 else rng.randint(p["age"], 85)
            wt = max(10, min(130, int(rng.gauss(14 + 3 * age, 5) if age < 16 else rng.gauss(80, 22))))
            egfr = rng.randint(p["egfr"] - 20, p["egfr"] - 1) if rng.random() < 0.3 else rng.randint(p["egfr"], 120)
            pts.append((f"P{i + 1:02d}", age, wt, egfr))
        times = sorted(rng.sample(range(0, 24 * 60), n))
        rows = [(f"D{i + 1:03d}", _hm(t), rng.choice(pts)[0], rng.choice(["DA", "DB"]),
                 "STAT" if rng.random() < 0.07 else "-") for i, t in enumerate(times)]
        return rows, {"patients": pts, "drugs": drugs}

    def solve(self, p, rows, ctx):
        pts = {x[0]: x[1:] for x in ctx["patients"]}
        drugs = {x[0]: x[1:] for x in ctx["drugs"]}
        last, given, out, hit = {}, {}, [], set()
        for r in rows:
            age, wt, egfr = pts[r["patient"]]
            mg_child, mg_adult, cap, gap_h, day_child, day_adult = drugs[r["drug"]]
            key, t = (r["patient"], r["drug"]), _min(r["time"])
            child, low = age < p["age"], egfr < p["egfr"]
            dose = wt * (mg_child if child else mg_adult)
            capped = dose > cap
            dose = min(dose, cap)
            if low:
                dose = dose * p["cut"] // 100
            dose = dose // p["step"] * p["step"]
            gap = gap_h * 60 * (2 if low else 1)
            if key in last and t - last[key] < gap:
                if r["order"] == "STAT":
                    hit.add("stat-skips-gap")
                else:
                    hit.add("low-egfr-gap-skip" if low and t - last[key] >= gap_h * 60 else "gap-skip")
                    out.append(("0", str(given.get(key, 0))))
                    continue
            left = (wt * day_child if child else day_adult) - given.get(key, 0)
            if dose > left:
                dose = left // p["step"] * p["step"]
                if dose < p["min"]:
                    dose = 0
                hit.add("daily-zero" if dose == 0 else "daily-trim")
            else:
                hit.add("full")
            hit |= {"child" if child else "adult", r["drug"]} | ({"capped"} if capped else set()) | \
                ({"low-egfr"} if low else set())
            if dose:
                last[key] = t
                given[key] = given.get(key, 0) + dose
            out.append((str(dose), str(given.get(key, 0))))
        return out, hit

    def text(self, p):
        return (
            "A day's log of dose orders for two (made-up) medicines. Look up the patient in the "
            "patient table and the medicine in the drug card (both above each log). Give the dose actually given "
            "on each row (0 if none). Everything below is per patient AND per medicine; only doses actually given "
            "(more than 0) count as 'given'.\n"
            f"1. Dose: patients younger than {p['age']} get the card's child mg per kg, others the adult mg per kg "
            f"(x weight_kg). Never more than the card's cap. If egfr is below {p['egfr']}, give {p['cut']}% of that "
            f"(drop fractions). Then round DOWN to a multiple of {p['step']}.\n"
            "2. Gap: if this patient's last given dose of this medicine was less than the card's gap_h hours ago, "
            f"give 0; for a patient with egfr below {p['egfr']} the gap is twice as long. Unless the order is "
            "STAT: a STAT order ignores the gap (rule 3 still applies).\n"
            f"3. Daily maximum, from the card: patients younger than {p['age']} at most day_child mg per kg in the "
            "day, others day_adult mg. If the dose would take the day's total of this medicine above it, give only "
            f"what is left, rounded DOWN to a multiple of {p['step']}, unless that is under {p['min']} mg: then "
            "give 0.\nAlso give day_total: this patient's total given of this medicine so far today, this row included.")

    def note(self, ctx):
        return (_block("Patients:", ["patient", "age", "weight_kg", "egfr"], ctx["patients"]) +
                _block("Drug card:", ["drug", "child_mg_per_kg", "adult_mg_per_kg", "cap", "gap_h", "day_child",
                                      "day_adult"], ctx["drugs"]))


# ---- logistics ---------------------------------------------------------------------------------
class Logistics:
    name = "logistics"
    cols = ["row", "train", "stop", "sched_arr", "sched_dep", "slack", "hold", "min_dwell", "crew"]
    out_cols = ["actual_arr", "actual_dep"]
    branches_all = {"first-late", "rake-bound", "rake-on-time", "fresh-rake", "recovered", "priority-slack",
                    "hold", "on-time-dep", "dwell-bound", "crew-bound", "short-dwell"}

    ORDER = "train in roster order, and within a train by stop number (S01, S02, ...)"

    def key(self, r):
        return (_num(r["train"]), _num(r["stop"]))

    def params(self, rng):
        return {"crew": rng.choice([3, 4, 5]), "very": rng.choice([10, 15])}

    def _train(self, rng, start, m):
        t, rows, arr = start, [("S01", "-", _hm(start), "0", "0", "0", "N")], start
        for i in range(1, m):
            t += rng.randint(3, 8)
            arr, last = t, i == m - 1
            t += rng.randint(1, 3)
            hold = rng.choice([4, 6, 9, 12]) if rng.random() < 0.07 else 0
            rows.append((f"S{i + 1:02d}", _hm(arr), "-" if last else _hm(t), str(rng.choice([0, 0, 1, 1, 2, 3])),
                         str(hold), str(rng.randint(1, 3)), "Y" if rng.random() < 0.12 and not last else "N"))
        return rows, arr

    def table(self, rng, p, n):
        k = max(4, min(24, n // 16))
        rakes = "AB" if n < 100 else "ABCD"          # small example tables: 2 rakes, so trains reuse them
        sizes = [n // k] * k
        sizes[-1] += n - sum(sizes)
        free = {x: rng.randint(3 * 60, 4 * 60 + 30) for x in rakes}
        trains = []
        for j, m in enumerate(sizes):
            rake = "FRESH" if j >= len(rakes) and rng.random() < 0.15 else rng.choice(rakes)
            turn = rng.choice([10, 15, 20])
            start = (free[rake] + turn + rng.randint(-12, 15)) if rake != "FRESH" else rng.randint(6 * 60, 12 * 60)
            rows, end = self._train(rng, start, m)
            if rake != "FRESH":
                free[rake] = end
            trains.append((start, j, rows, rake, turn))
        trains.sort()
        out, roster = [], []
        for j, (start, _, rows, rake, turn) in enumerate(trains):
            tr = f"T{j + 1}"
            roster.append((tr, rake, turn, "Y" if rng.random() < 0.3 else "N"))
            out += [(tr,) + r for r in rows]
        late = {x: rng.randint(15, 40) for x in rakes}
        return [(f"R{i + 1:03d}", *r) for i, r in enumerate(out)], {"roster": roster, "late": late}

    def solve(self, p, rows, ctx):
        roster = {t: (rake, turn, pri) for t, rake, turn, pri in ctx["roster"]}
        out, hit, rake_end, dep_delay = [], set(), {}, 0
        for r in rows:
            rake, turn, pri = roster[r["train"]]
            sd = None if r["sched_dep"] == "-" else _min(r["sched_dep"])
            if r["sched_arr"] == "-":                     # first stop of a train
                if rake == "FRESH":
                    dep = sd
                    hit.add("fresh-rake")
                elif rake not in rake_end:
                    dep = sd + ctx["late"][rake]
                    hit.add("first-late")
                else:
                    dep = max(sd, rake_end[rake] + turn)
                    hit.add("rake-bound" if dep > sd else "rake-on-time")
                dep_delay = dep - sd
                out.append(("-", _hm(dep)))
                continue
            slack, hold = int(r["slack"]) * (2 if pri == "Y" else 1), int(r["hold"])
            delay = max(0, dep_delay - slack) + hold
            if dep_delay and dep_delay <= slack:
                hit.add("recovered")
            if pri == "Y" and 0 < int(r["slack"]) < dep_delay:
                hit.add("priority-slack")
            if hold:
                hit.add("hold")
            arr = _min(r["sched_arr"]) + delay
            if sd is None:
                if rake != "FRESH":
                    rake_end[rake] = arr
                out.append((_hm(arr), "-"))
                continue
            dwell = 1 if delay > p["very"] else int(r["min_dwell"])
            dep = max(sd, arr + dwell + (p["crew"] if r["crew"] == "Y" else 0))
            if dep == sd:
                hit.add("on-time-dep")
            else:
                hit.add("crew-bound" if r["crew"] == "Y" else "dwell-bound")
                if delay > p["very"] and int(r["min_dwell"]) > 1:
                    hit.add("short-dwell")
            dep_delay = dep - sd
            out.append((_hm(arr), _hm(dep)))
        return out, hit

    def text(self, p):
        return (
            "A timetable of many trains, times HH:MM on one day. The roster above each table lists the trains in the "
            "order they run and gives every train's rake (set of coaches: A, B, C, D or FRESH), its turnaround in minutes "
            "and whether it is a priority train. Give the actual arrival and departure on every row (- for the "
            "arrival at a train's first stop and the departure at its last stop).\n"
            "1. Arrival delay at a stop = the departure delay at the stop before, minus this stop's slack, never "
            "below 0; then add this stop's hold. For a priority train, slack counts double. actual_arr = "
            "sched_arr + arrival delay.\n"
            f"2. Standing time = min_dwell, plus {p['crew']} minutes if crew is Y. Exception: if the arrival delay "
            f"is more than {p['very']} minutes, min_dwell counts as 1 (the crew minutes still apply).\n"
            "3. A train never leaves before sched_dep: actual_dep = the later of sched_dep and actual_arr + "
            "standing time. The departure delay (actual_dep - sched_dep) carries to the next stop.\n"
            "4. First stop: the first train on each rake (A, B, C, D) leaves late by the minutes given above the "
            "table for that rake. Every later train on that rake leaves at the later of its sched_dep and the "
            "actual arrival of the previous train ON THE SAME RAKE at that train's last stop + THIS train's "
            "turnaround. A FRESH train leaves at sched_dep.")

    def note(self, ctx):
        return (_block("Roster:", ["train", "rake", "turnaround", "priority"], ctx["roster"]) +
                ["First train on each rake left late by: " +
                 ", ".join(f"{k} {v} minutes" for k, v in sorted(ctx["late"].items())) + "."])


# ---- education -------------------------------------------------------------------------------
class Education:
    name = "education"
    cols = ["applicant", "category", "pwd", "dob", "m1", "m2", "m3"]
    out_cols = ["result"]
    branches_all = {"PWD", "pwd-gets-open", "OPEN", "OBC", "SC", "ST", "WAIT", "REJECT", "grace-quota",
                    "grace-wait", "reserved-on-open", "age-reject", "age-relaxed", "birthday-on-cutoff"}
    RELAX = {"GEN": 0, "OBC": 3, "SC": 5, "ST": 5}

    ORDER = ("merit: higher total (m1 + m2 + m3) first; for the same total, higher m1 first; then the older "
             "applicant (earlier dob) first; then lower applicant number first")

    def key(self, r):
        return (-(r["m1"] + r["m2"] + r["m3"]), -r["m1"], r["dob"], _num(r["applicant"]))

    def params(self, rng):
        pm = rng.choice([33, 35, 40])
        return {"pass": {"GEN": pm, "OBC": pm - 3, "SC": pm - 5, "ST": pm - 5}, "grace": rng.choice([3, 5]),
                "limit": rng.choice([24, 25, 26]), "pwd_age": rng.choice([5, 10]),
                "cutoff": _iso(dt.date(2026, rng.choice([1, 7, 8]), 1))}

    @staticmethod
    def age(dob, cutoff):
        return cutoff.year - dob.year - ((cutoff.month, cutoff.day) < (dob.month, dob.day))

    def table(self, rng, p, n):
        cut = _d(p["cutoff"])
        rows = []
        for i in range(n):
            cat = rng.choice(["GEN", "GEN", "GEN", "OBC", "OBC", "SC", "ST"])
            pwd = "Y" if rng.random() < 0.12 else "N"
            marks = [max(0, min(100, int(rng.gauss(60, 18)))) for _ in range(3)]
            if rng.random() < 0.25:
                marks[rng.randrange(3)] = p["pass"][cat] + rng.randint(-p["grace"] - 3, 0)
            u = rng.random()
            if u < 0.05:                   # birthday on the cut-off date, right at the limit
                lim = p["limit"] + self.RELAX[cat] + (p["pwd_age"] if pwd == "Y" else 0)
                dob = cut.replace(year=cut.year - lim - rng.choice([0, 1]))
            elif u < 0.3:                  # close to the limit
                lim = p["limit"] + rng.randint(0, 6)
                dob = cut - dt.timedelta(days=int(365.25 * lim) + rng.randint(-200, 200))
            else:
                dob = cut - dt.timedelta(days=rng.randint(19 * 365, (p["limit"] - 1) * 365))
            rows.append([cat, pwd, _iso(dob)] + marks)
        rows.sort(key=lambda r: -sum(r[3:]))           # merit order: highest total first
        seats = {"PWD": max(1, n // 60), "OPEN": int(n * rng.uniform(0.2, 0.28)), "OBC": int(n * rng.uniform(0.08, 0.12)),
                 "SC": max(2, int(n * rng.uniform(0.04, 0.07))), "ST": max(1, int(n * rng.uniform(0.02, 0.04)))}
        return [(f"A{i + 1:03d}", *r) for i, r in enumerate(rows)], {"seats": seats}

    def solve(self, p, rows, ctx):
        cut = _d(p["cutoff"])
        left, out, hit = dict(ctx["seats"]), [], set()
        for r in rows:
            dob = _d(r["dob"])
            if (dob.month, dob.day) == (cut.month, cut.day):
                hit.add("birthday-on-cutoff")
            age = self.age(dob, cut)
            lim = p["limit"] + self.RELAX[r["category"]] + (p["pwd_age"] if r["pwd"] == "Y" else 0)
            if age > lim:
                out.append(("REJECT",))
                hit |= {"REJECT", "age-reject"}
                continue
            if age > p["limit"]:
                hit.add("age-relaxed")
            pm = p["pass"][r["category"]]
            short = [pm - r[k] for k in ("m1", "m2", "m3") if r[k] < pm]
            if len(short) > 1 or (short and short[0] > p["grace"]):
                out.append(("REJECT",))
                hit.add("REJECT")
                continue
            grace = bool(short)
            res = "WAIT"
            if r["pwd"] == "Y" and left["PWD"]:
                res = "PWD"
            elif not grace and left["OPEN"]:
                res = "OPEN"
                if r["pwd"] == "Y":
                    hit.add("pwd-gets-open")
                if r["category"] != "GEN":
                    hit.add("reserved-on-open")
            elif r["category"] != "GEN" and left[r["category"]]:
                res = r["category"]
                if grace:
                    hit.add("grace-quota")
            if res != "WAIT":
                left[res] -= 1
                res = f"{res}-{ctx['seats'][res] - left[res]}"
            elif grace:
                hit.add("grace-wait")
            hit.add(res.split("-")[0])
            out.append((res,))
        return out, hit

    def text(self, p):
        pm = p["pass"]
        return (
            "Go through the applicants once, in merit order (best first, see below), and give each one's result. "
            "The number of seats of each kind is given above each table; a seat once given is gone.\n"
            f"1. Age: on {p['cutoff']} (the cut-off date, YYYY-MM-DD) the applicant's age in completed years must be "
            f"at most {p['limit']}; OBC may be {self.RELAX['OBC']} years older, SC and ST {self.RELAX['SC']} years "
            f"older, and pwd Y adds {p['pwd_age']} more years on top. Someone whose birthday falls on the cut-off "
            "date has completed that year. Too old: REJECT.\n"
            f"2. Pass mark in EVERY subject (m1, m2, m3) by category: GEN {pm['GEN']}, OBC {pm['OBC']}, SC {pm['SC']}, "
            f"ST {pm['ST']}. Below it in exactly one subject by {p['grace']} marks or fewer is a 'grace' case and "
            "still eligible. Anyone else below a pass mark is REJECT.\n"
            "3. An eligible applicant with pwd Y takes a PWD seat if one is left.\n"
            "4. Otherwise, an eligible applicant takes an OPEN seat if one is left, unless they are a grace case "
            "(grace cases can never take OPEN seats). Any category can take OPEN seats.\n"
            "5. Otherwise, an OBC, SC or ST applicant takes a seat of their own category if one is left.\n"
            "Result: the seat taken with its number in that kind, counting from 1 down the list (PWD-1, OPEN-1, "
            "OPEN-2, ..., OBC-1, SC-1, ST-1, ...), WAIT if eligible but no seat, or REJECT.")

    def note(self, ctx):
        return ["Seats: " + ", ".join(f"{k} {v}" for k, v in ctx["seats"].items()) + "."]


SECTORS = {c.name: c for c in (Finance(), Law(), Health(), Logistics(), Education())}
ALL_BRANCHES = {k: s.branches_all for k, s in SECTORS.items()}


def solve_table(sector, p, rows, ctx):
    """Process the rows in the rule's order (the table itself is shuffled); answer in the table's order."""
    s = SECTORS[sector]
    ds = [dict(zip(s.cols, r)) for r in rows]
    order = sorted(range(len(rows)), key=lambda i: s.key(ds[i]))
    out, hit = s.solve(p, [ds[i] for i in order], ctx)
    ans = [None] * len(rows)
    for i, o in zip(order, out):
        ans[i] = (rows[i][0],) + o
    return ans, hit


def _scramble(rng, rows):
    """Shuffle the rows and hand out the ids at random, so neither the position nor the id gives the order."""
    ids = [r[0] for r in rows]
    rng.shuffle(ids)
    rows = [(i,) + tuple(r[1:]) for i, r in zip(ids, rows)]
    rng.shuffle(rows)
    return rows


def _late_night(sector, rows):
    return sector == "logistics" and max(_min(r[4]) for r in rows if r[4] != "-") + 150 > 24 * 60


def generate_sector(sector: str, seed: int, tries: int = 3000) -> SectorTask:
    s = SECTORS[sector]
    rng = random.Random(seed * 9973 + sum(map(ord, sector)) * 17 + 3)
    need = s.branches_all
    for _ in range(tries):
        p = s.params(rng)
        test, ctx = s.table(rng, p, rng.randint(*TEST_ROWS))
        if not TEST_ROWS[0] <= len(test) <= TEST_ROWS[1] or _late_night(sector, test):
            continue
        test = _scramble(rng, test)
        gold, hit = solve_table(sector, p, test, ctx)
        if not hit >= need:
            continue
        cands, ex = [], None
        for _ in range(150):                 # two example tables that between them show every branch
            rows, c = s.table(rng, p, rng.randint(*EX_ROWS))
            if _late_night(sector, rows):
                continue
            rows = _scramble(rng, rows)
            out, h = solve_table(sector, p, rows, c)
            new = (rows, c, out, h)
            pair = next(((a, new) for a in cands if a[3] | h >= need), None)
            if pair:
                ex = [x[:3] for x in pair]
                break
            cands.append(new)
        if not ex:
            continue
        return SectorTask(id=f"sector-{sector}/{seed}", seed=seed, depth=sector, size="xl", params=p, cols=s.cols,
                          out_cols=s.out_cols, train=ex, test_in=test, test_out=gold, ctx=ctx, text=s.text(p))
    raise RuntimeError(f"no {sector} puzzle for seed {seed}")


def sectors_suite(seeds=SEEDS):
    return [generate_sector(sec, s) for sec in SECTORS for s in seeds]


# ---- prompt, parsing, grading ------------------------------------------------------------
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
    if getattr(task, "chained", False):
        from .sectors_chain import prompt as chain_prompt
        return chain_prompt(task)
    if getattr(task, "hidden", False):
        from .sectors_hidden import prompt as hidden_prompt
        return hidden_prompt(task)
    s = SECTORS[task.depth]
    head = [task.cols[0]] + task.out_cols
    parts = [INTRO, "", "## Rule", "", task.text, "",
             f"The rows of every table below are SHUFFLED. Work through them in this order: {s.ORDER}. Give the "
             "answer for every row (any order is fine; rows are matched by their first column).", ""]
    for i, (x, c, y) in enumerate(task.train, 1):
        parts += [f"## Worked example {i}"] + s.note(c) + ["Table:", "```csv", _csv(task.cols, x), "```",
                                                          "Answer:", "```csv", _csv(head, y), "```", ""]
    parts += [f"## Your table ({len(task.test_in)} rows)"] + s.note(task.ctx) + [
        "Table:", "```csv", _csv(task.cols, task.test_in), "```", "",
        f"End your reply with the answer in a fenced block labelled `csv`: the header line "
        f"`{','.join(head)}`, then one line per row of the table."]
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
