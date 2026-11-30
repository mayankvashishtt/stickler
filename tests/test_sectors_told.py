"""sectors: hand-checked rows per sector, branch coverage, oracle/copy, and the CSV grader."""
import datetime as dt
import unittest

from stickler.agents import CopyAgent, OracleAgent
from stickler.episode import GridEnv, prompt
from stickler.sectors import ALL_BRANCHES, SECTORS, TEST_ROWS, generate_sector, grade, sectors_suite, solve_table


def col(sector, p, rows, ctx=None, i=1):
    return [r[i] for r in solve_table(sector, p, rows, ctx or {})[0]]


D = dt.date.fromisoformat


class HandChecked(unittest.TestCase):
    """Answers worked out by hand from the rule text (date sums with datetime, nothing from the solver)."""

    def test_finance(self):
        p = {"nopan": 20, "ldc": 1, "window": 60}
        card = [("194C", "IND", "1", 30000, 100000), ("194C", "FIRM", "2", 30000, 100000),
                ("194J", "IND", "10", 30000, 50000), ("194J", "FIRM", "3.75", 30000, 50000)]
        rows = [("T1", "2025-01-10", "P01", "IND", "194C", 20000, "Y", "N", "-"),      # 0
                ("T2", "2025-02-10", "P01", "IND", "194C", 35000, "Y", "N", "-"),      # single + catch-up: 1% of 55000
                ("T3", "2025-03-10", "P01", "IND", "194C", 25000, "Y", "N", "-"),      # window (59 days back) 80000: 0
                ("T4", "2025-04-02", "P01", "IND", "194C", 25000, "Y", "N", "-"),      # new FY: window 25000: 0
                ("T5", "2025-04-03", "P01", "IND", "194C", 10000, "Y", "N", "REIMB"),  # skipped: 0
                ("T6", "2025-05-01", "P01", "IND", "194C", 40000, "Y", "N", "REIMB"),  # big REIMB: 1% of 25000 + 40000
                ("T7", "2025-06-01", "P02", "FIRM", "194J", 25000, "N", "Y", "-"),     # 0
                ("T8", "2025-06-02", "P02", "FIRM", "194J", 26000, "N", "Y", "-"),     # window 51000, no PAN: 20%
                ("T9", "2025-06-03", "P03", "FIRM", "194J", 31000, "Y", "Y", "-"),     # single, LDC 1%
                ("T10", "2025-06-04", "P04", "FIRM", "194C", 31000, "Y", "N", "-"),    # card 2%
                ("T11", "2025-06-05", "P05", "FIRM", "194J", 29999, "Y", "N", "-"),    # 0
                ("T12", "2025-06-06", "P05", "FIRM", "194J", 31001, "Y", "N", "-"),    # 3.75% of 61000 = 2287.5 -> 2287
                ("T13", "2025-07-01", "P06", "IND", "194J", 29000, "Y", "N", "-"),     # 0
                ("T14", "2025-09-15", "P06", "IND", "194J", 29000, "Y", "N", "-"),     # T13 left the window: 0
                ("T15", "2025-09-20", "P06", "IND", "194J", 29000, "Y", "N", "-")]     # 58000: 10% of T14 + T15 only
        ctx = {"card": card}
        tds = ["0", "550", "0", "0", "0", "650", "0", "10200", "310", "620", "0", "2287", "0", "0", "5800"]
        self.assertEqual(col("finance", p, rows, ctx), tds)
        # ytd per account and financial year: P01/194C had 550 before April, then a fresh year
        self.assertEqual(col("finance", p, rows, ctx, 2), ["0", "550", "550"] + tds[3:])

    def test_law(self):
        p = {"days": {"CONTRACT": 1000, "TORT": 365, "RECOVERY": 730}, "ext": 180}
        day = dt.timedelta
        first = D("2010-01-10") + day(1180)                      # minor: 1000 + 180
        pay = D("2015-01-01") + day(1000)
        hol = [first.isoformat(), pay.isoformat(), (pay + day(1)).isoformat()]

        def adv(x):                                              # past holidays and Sundays
            while x.isoformat() in hol or x.strftime("%A") == "Sunday":
                x += day(1)
            return x
        rows = [("E1", "2010-01-10", "K01", "CONTRACT", "CAUSE", "Y"),   # first is a holiday: moves
                ("E2", "2010-03-01", "K01", "CONTRACT", "ACK", "-"),     # 2010-03-01 + 1000 is earlier: keep
                ("E3", "2012-06-01", "K01", "CONTRACT", "ACK", "-"),     # restart
                ("E4", "2014-01-01", "K01", "CONTRACT", "ACK", "-"),     # third ACK: nothing
                ("E5", "2015-01-01", "K01", "CONTRACT", "PAYMENT", "-"),  # restart, lands on 2 holidays: moves
                ("E6", adv(pay).isoformat(), "K01", "CONTRACT", "FILED", "-"),   # on the deadline
                ("E7", "2012-05-05", "K02", "TORT", "CAUSE", "N"),
                ("E8", "2013-05-01", "K02", "TORT", "STAY_START", "-"),
                ("E9", "2013-05-21", "K02", "TORT", "STAY_END", "-"),    # +20 days
                ("E10", "2013-05-28", "K02", "TORT", "FILED", "-")]
        self.assertGreater(adv(first), first)
        self.assertLess(adv(D("2010-03-01") + day(1000)), adv(first))
        k1 = [adv(first)] * 2 + [adv(D("2012-06-01") + day(1000))] * 2 + [adv(pay)] * 2
        k2a = adv(D("2012-05-05") + day(365))
        k2 = [k2a] * 2 + [adv(k2a + day(20))] * 2
        got = solve_table("law", p, rows, {"holidays": hol})[0]
        self.assertEqual([r[1] for r in got], [x.isoformat() for x in k1 + k2])
        self.assertEqual([int(r[2]) for r in got], [(x - D(row[1])).days for x, row in zip(k1 + k2, rows)])
        self.assertEqual(got[5][2], "0")
        self.assertEqual([r[3] for r in got][:6], ["-"] * 5 + ["TIMELY"])
        self.assertEqual(got[9][3], "TIMELY" if D("2013-05-28") <= k2[-1] else "BARRED")

    def test_health(self):
        p = {"age": 12, "egfr": 45, "cut": 50, "step": 25, "min": 100}
        ctx = {"patients": [("P01", 6, 20, 90), ("P02", 50, 100, 90), ("P03", 70, 70, 30)],
               "drugs": [("DA", 15, 8, 600, 4, 30, 1500), ("DB", 10, 6, 500, 6, 40, 2000)]}
        rows = [("D1", "00:00", "P01", "DA", "-"),     # 300
                ("D2", "00:10", "P02", "DA", "-"),     # 800 -> cap 600
                ("D3", "00:20", "P02", "DB", "-"),     # other medicine: 600 -> cap 500
                ("D4", "01:00", "P03", "DA", "-"),     # 560 -> 50% 280 -> 275
                ("D5", "02:00", "P01", "DA", "-"),     # gap: 0
                ("D6", "02:30", "P01", "DA", "STAT"),  # STAT ignores the gap: 300 (day total 600 = 30 x 20)
                ("D7", "04:10", "P02", "DA", "-"),     # 600 (1200)
                ("D8", "06:00", "P03", "DA", "-"),     # 5 h < 8 h: 0
                ("D9", "06:30", "P01", "DA", "-"),     # 4 h after the STAT dose, but nothing left: 0
                ("D10", "08:10", "P02", "DA", "-"),    # 300 left: 300
                ("D11", "09:00", "P03", "DA", "-")]    # 8 h: 275
        self.assertEqual(col("health", p, rows, ctx), ["300", "600", "500", "275", "0", "300", "600", "0", "0", "300", "275"])
        self.assertEqual(col("health", p, rows, ctx, 2),
                         ["300", "600", "500", "275", "300", "600", "1200", "275", "600", "1500", "550"])

    def test_logistics(self):
        p = {"crew": 5, "very": 10}
        ctx = {"roster": [("T1", "A", 15, "N"), ("T2", "B", 10, "Y"), ("T3", "A", 15, "N"), ("T4", "FRESH", 10, "N")],
               "late": {"A": 20, "B": 5}}
        rows = [("R1", "T1", "S01", "-", "06:00", "0", "0", "0", "N"),       # 20 late: 06:20
                ("R2", "T1", "S02", "06:10", "06:12", "2", "0", "3", "N"),   # +18 06:28; very late: dwell 1 -> 06:29
                ("R3", "T1", "S03", "06:20", "-", "0", "0", "1", "N"),       # +17 06:37
                ("R4", "T2", "S01", "-", "06:30", "0", "0", "0", "N"),       # first B: 5 late 06:35
                ("R5", "T2", "S02", "06:40", "06:45", "2", "0", "2", "Y"),   # priority slack 4: +1 06:41; 2 + 5 -> 06:48
                ("R6", "T2", "S03", "06:55", "-", "1", "0", "1", "N"),       # +3 - 2 = +1 06:56
                ("R7", "T3", "S01", "-", "06:45", "0", "0", "0", "N"),       # rake A: 06:37 + 15 = 06:52
                ("R8", "T3", "S02", "07:00", "-", "0", "4", "1", "N"),       # +7 +4 -> 07:11
                ("R9", "T4", "S01", "-", "07:00", "0", "0", "0", "N"),       # FRESH: 07:00
                ("R10", "T4", "S02", "07:10", "-", "0", "0", "1", "N")]      # 07:10
        got = solve_table("logistics", p, rows, ctx)[0]
        self.assertEqual([r[1:] for r in got], [
            ("-", "06:20"), ("06:28", "06:29"), ("06:37", "-"), ("-", "06:35"), ("06:41", "06:48"), ("06:56", "-"),
            ("-", "06:52"), ("07:11", "-"), ("-", "07:00"), ("07:10", "-")])

    def test_education(self):
        p = {"pass": {"GEN": 35, "OBC": 32, "SC": 30, "ST": 30}, "grace": 3, "limit": 25, "pwd_age": 10,
             "cutoff": "2026-07-01"}
        ctx = {"seats": {"PWD": 1, "OPEN": 2, "OBC": 1, "SC": 1, "ST": 0}}
        rows = [("A1", "GEN", "N", "2001-07-01", 90, 90, 90),   # turns 25 on the cut-off: OK, OPEN-1
                ("A2", "OBC", "Y", "1995-01-01", 85, 85, 85),   # 31 <= 25 + 3 + 10: PWD-1
                ("A3", "SC", "N", "2000-01-01", 80, 80, 80),    # OPEN-2 (last one)
                ("A4", "GEN", "Y", "2000-01-01", 80, 80, 70),   # PWD and OPEN gone, GEN has no quota: WAIT
                ("A5", "OBC", "N", "2000-01-01", 33, 70, 70),   # 173, ties with A11 on total and m1; A11 is older
                ("A6", "SC", "N", "2003-01-01", 28, 70, 70),    # grace (short 2): SC-1
                ("A7", "GEN", "N", "2001-06-30", 70, 70, 70),   # 25: WAIT
                ("A8", "GEN", "N", "2000-07-01", 70, 70, 70),   # 26: too old, REJECT
                ("A9", "ST", "N", "2002-01-01", 60, 60, 60),    # no ST seats: WAIT
                ("A10", "GEN", "N", "2002-01-01", 30, 30, 90),  # two short: REJECT
                ("A11", "OBC", "N", "1999-01-01", 33, 70, 70)]  # 27 (OBC relaxed), older than A5: OBC-1
        shuffled = [rows[i] for i in (7, 2, 10, 0, 5, 9, 3, 1, 8, 6, 4)]
        got = dict(r for r in solve_table("education", p, shuffled, ctx)[0])
        self.assertEqual([got[r[0]] for r in rows],
                         ["OPEN-1", "PWD-1", "OPEN-2", "WAIT", "WAIT", "SC-1", "WAIT", "REJECT", "WAIT", "REJECT", "OBC-1"])


class Suite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks = sectors_suite()

    def test_shape(self):
        self.assertEqual(len(self.tasks), 40)
        for t in self.tasks:
            self.assertTrue(TEST_ROWS[0] <= len(t.test_in) <= TEST_ROWS[1], (t.id, len(t.test_in)))
            self.assertEqual(len(t.train), 2)

    def test_every_branch_in_test_and_examples(self):
        for t in self.tasks:
            need = ALL_BRANCHES[t.depth]
            hit = solve_table(t.depth, t.params, t.test_in, t.ctx)[1]
            self.assertTrue(hit >= need, (t.id, need - hit))
            ex = set().union(*(solve_table(t.depth, t.params, x, c)[1] for x, c, _ in t.train))
            self.assertTrue(ex >= need, (t.id, need - ex))

    def test_examples_are_solved_by_the_same_code(self):
        for t in self.tasks:
            for x, c, y in t.train:
                self.assertEqual(t.solve(x, c), y)

    def test_shuffled_and_answer_does_not_depend_on_row_order(self):
        import random
        for t in self.tasks:
            ids = [r[0] for r in t.test_in]
            self.assertNotEqual(ids, sorted(ids), t.id)          # the table really is shuffled
            rows = list(t.test_in)
            random.Random(1).shuffle(rows)
            self.assertEqual(sorted(t.solve(rows)), sorted(t.test_out), t.id)

    def test_oracle_solves_copy_fails(self):
        for t in self.tasks:
            for agent, want in ((OracleAgent(), True), (CopyAgent(), False)):
                agent.reset(t)
                env = GridEnv(t)
                env.reset()
                self.assertEqual(env.step(agent.act(""))[3]["solved"], want, (t.id, agent.name))

    def test_grader(self):
        t = generate_sector("law", 0)
        head = ",".join([t.cols[0]] + t.out_cols)
        body = "\n".join(",".join(r) for r in t.test_out)
        self.assertTrue(grade(t, f"blah\n```csv\n{head}\n{body}\n```")["solved"])
        self.assertTrue(grade(t, f"```\n{body.lower()}\n```")["solved"])          # no header, lower case: fine
        i = next(i for i, r in enumerate(t.test_out) if r[3] == "TIMELY")
        bad = [list(r) for r in t.test_out]
        bad[i][3] = "BARRED"
        r = grade(t, f"```csv\n{head}\n" + "\n".join(",".join(x) for x in bad) + "\n```")
        self.assertFalse(r["solved"])
        self.assertAlmostEqual(r["cell_acc"], 1 - 1 / len(t.test_out), places=3)
        self.assertFalse(grade(t, f"```csv\n{head}\n" + "\n".join(body.splitlines()[:-1]) + "\n```")["solved"])

    def test_prompt(self):
        for t in self.tasks:
            p = prompt(t)
            self.assertIn("made-up rules", p)
            self.assertIn("```csv", p)
            if t.depth == "education":
                self.assertIn("Seats: PWD", p)
            if t.depth == "finance":
                self.assertEqual(p.count("Rate card:"), 3)


if __name__ == "__main__":
    unittest.main()
