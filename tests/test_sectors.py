"""sectors: hand-checked rows per sector, branch coverage, oracle/copy, and the CSV grader."""
import unittest

from stickler.agents import CopyAgent, OracleAgent
from stickler.episode import GridEnv, prompt
from stickler.sectors import ALL_BRANCHES, SECTORS, _solve_table, generate_sector, grade, sectors_suite


def solve_rows(sector, p, rows):
    return _solve_table(sector, p, rows)[0]


class HandChecked(unittest.TestCase):
    """Answers worked out by hand from the rule text."""

    def test_finance(self):
        p = {"c_ind": 1, "c_firm": 2, "j": 10, "i": 10, "nopan": 20,
             "th": {"194C": 30000, "194J": 30000, "194I": 50000}}
        rows = [("T1", "IND", "194C", 30000, "Y"),    # at threshold -> 0
                ("T2", "IND", "194C", 30001, "Y"),    # 1% of 30001 = 300.01 -> 300
                ("T3", "FIRM", "194C", 45555, "Y"),   # 2% -> 911.1 -> 911
                ("T4", "IND", "194J", 40000, "N"),    # no PAN: max(10, 20) = 20% -> 8000
                ("T5", "FIRM", "194I", 49999, "N"),   # below threshold, PAN irrelevant -> 0
                ("T6", "FIRM", "194I", 60000, "Y")]   # 10% -> 6000
        self.assertEqual([r[1] for r in solve_rows("finance", p, rows)], ["0", "300", "911", "8000", "0", "6000"])

    def test_law(self):
        p = {"years": {"CONTRACT": 3, "TORT": 1, "RECOVERY": 5}, "ext": 2}
        rows = [("C1", "CONTRACT", "2012-05-10", "N", "-", "2015-05-10"),          # deadline 2015-05-10, on it
                ("C2", "TORT", "2012-05-10", "Y", "-", "2015-05-11"),              # 1+2 -> 2015-05-10, a day late
                ("C3", "TORT", "2012-05-10", "N", "2013-01-01", "2013-12-31"),     # ack in time -> 2014-01-01
                ("C4", "TORT", "2012-05-10", "N", "2013-06-01", "2013-12-31"),     # ack after 2013-05-10: ignored
                ("C5", "RECOVERY", "2010-02-28", "Y", "2016-01-01", "2020-12-31")]  # 5+2 -> 2017-02-28; ack ok -> 2021-01-01
        self.assertEqual(solve_rows("law", p, rows), [
            ("C1", "2015-05-10", "TIMELY"), ("C2", "2015-05-10", "BARRED"), ("C3", "2014-01-01", "TIMELY"),
            ("C4", "2013-05-10", "BARRED"), ("C5", "2021-01-01", "TIMELY")])

    def test_health(self):
        p = {"age": 12, "child": 15, "adult": 8, "cap": 750, "egfr": 45, "cut": 75, "step": 25}
        rows = [("P1", 6, 20, 90),      # 300
                ("P2", 11, 60, 90),     # 900 -> cap 750
                ("P3", 12, 70, 90),     # adult 560 -> 550
                ("P4", 40, 99, 30),     # 792 -> 750 -> 75% 562 -> 550
                ("P5", 40, 50, 45),     # egfr not below 45: 400
                ("P6", 8, 23, 44)]      # 345 -> 75% 258 -> 250
        self.assertEqual([r[1] for r in solve_rows("health", p, rows)], ["300", "750", "550", "550", "400", "250"])

    def test_logistics(self):
        p = {"late": 10, "crew": 5}
        rows = [("S01", "-", "06:00", "0", "0", "0", "N"),
                ("S02", "06:20", "06:25", "3", "0", "1", "N"),   # arr +7 06:27, dep max(06:25, 06:28) = 06:28 (+3)
                ("S03", "06:40", "06:50", "2", "0", "2", "N"),   # arr +1 06:41, dep 06:50 on time (+0)
                ("S04", "07:00", "07:02", "0", "6", "1", "Y"),   # arr +6 07:06, dep 07:06+6 = 07:12 (+10)
                ("S05", "07:30", "-", "4", "0", "1", "N")]       # arr +6 07:36
        self.assertEqual(solve_rows("logistics", p, rows), [
            ("S01", "-", "06:10"), ("S02", "06:27", "06:28"), ("S03", "06:41", "06:50"),
            ("S04", "07:06", "07:12"), ("S05", "07:36", "-")])

    def test_education(self):
        p = {"pass": {"GEN": 35, "OBC": 32, "SC": 30, "ST": 30}, "att": 75, "grace": 3, "a": 240, "b": 180}
        rows = [("R1", "GEN", 90, 90, 90, 74),     # DETAINED despite marks
                ("R2", "GEN", 90, 80, 70, 75),     # 240 -> A
                ("R3", "OBC", 32, 80, 70, 80),     # passes at 32 (OBC); 182 -> B
                ("R4", "GEN", 32, 80, 70, 80),     # short by 3 in one -> GRACE
                ("R5", "SC", 26, 80, 70, 80),      # short by 4 -> FAIL
                ("R6", "ST", 29, 29, 90, 80),      # two short -> FAIL
                ("R7", "GEN", 35, 35, 35, 99)]     # 105 -> C
        self.assertEqual([r[1] for r in solve_rows("education", p, rows)],
                         ["DETAINED", "A", "B", "GRACE", "FAIL", "FAIL", "C"])


class Suite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks = sectors_suite()

    def test_shape(self):
        self.assertEqual(len(self.tasks), 40)
        for t in self.tasks:
            self.assertTrue(30 <= len(t.test_in) <= 60, t.id)
            self.assertEqual(len(t.train), 2)

    def test_every_branch_in_test(self):
        for t in self.tasks:
            hit = _solve_table(t.depth, t.params, t.test_in)[1]
            self.assertTrue(hit >= ALL_BRANCHES[t.depth], (t.id, ALL_BRANCHES[t.depth] - hit))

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
        bad = body.replace("TIMELY", "BARRED", 1)
        r = grade(t, f"```csv\n{head}\n{bad}\n```")
        self.assertFalse(r["solved"])
        self.assertAlmostEqual(r["cell_acc"], 1 - 1 / len(t.test_out), places=3)
        self.assertFalse(grade(t, f"```csv\n{head}\n" + "\n".join(body.splitlines()[:-1]) + "\n```")["solved"])

    def test_prompt(self):
        for t in self.tasks:
            p = prompt(t)
            self.assertIn("made-up rules", p)
            self.assertIn("```csv", p)


if __name__ == "__main__":
    unittest.main()
