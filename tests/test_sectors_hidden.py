"""sectors (hidden rule): the induction oracle recovers the hidden numbers uniquely from the examples alone,
every branch shows up in the examples, ground truth is the rule engine, and a few rows are checked by hand."""
import unittest
from collections import Counter

from stickler.agents import CopyAgent, OracleAgent
from stickler.episode import GridEnv, prompt
from stickler.sectors_hidden import SECTORS, TEST_ROWS, grid, induce, sectors_suite, solve_table


def col(sector, p, rows, ctx, i=1):
    return [r[i] for r in solve_table(sector, p, rows, ctx)[0]]


class HandChecked(unittest.TestCase):
    def test_finance(self):
        p = {"single": 30000, "window": 30, "limit": 60000, "nopan": 20, "floor": 2500}
        ctx = {"card": [("194C", 1), ("194J", 10)]}
        rows = [("T1", "2025-04-01", "P1", "194C", 25000, "Y", "-"),       # 0
                ("T2", "2025-04-10", "P1", "194C", 20000, "Y", "REIMB"),   # skipped
                ("T3", "2025-04-20", "P1", "194C", 30000, "Y", "-"),       # window 55000: 0
                ("T4", "2025-05-05", "P1", "194C", 10000, "Y", "-"),       # T1 left (34 days): window 40000: 0
                ("T5", "2025-05-06", "P1", "194C", 25000, "Y", "-"),       # 65000: 1% of 30000 + 10000 + 25000
                ("T6", "2025-05-07", "P2", "194J", 31000, "N", "-"),       # single, no PAN: 20%
                ("T7", "2025-05-08", "P2", "194J", 35000, "Y", "REIMB"),   # big REIMB: treated as normal, 10%
                ("T8", "2025-05-09", "P1", "194C", 2400, "Y", "-"),        # under the floor: ignored
                ("T9", "2025-05-10", "P1", "194C", 2500, "Y", "-")]        # window 30000+10000+25000+2500: 1% of 2500
        self.assertEqual(col("finance", p, rows, ctx), ["0", "0", "0", "0", "650", "6200", "3500", "0", "25"])

    def test_health(self):
        p = {"age": 14, "egfr": 45, "cut": 50, "gap": 6, "step": 25, "doses": 2}
        ctx = {"patients": [("P1", 10, 30, 90), ("P2", 60, 90, 30)], "drugs": [("DA", 15, 8, 600)]}
        rows = [("D1", "01:00", "P1", "DA", "-"),      # 450
                ("D2", "05:00", "P1", "DA", "-"),      # 4 h < 6 h: 0
                ("D3", "05:30", "P1", "DA", "STAT"),   # STAT: 450
                ("D4", "06:00", "P2", "DA", "-"),      # 720 -> cap 600 -> 50% 300
                ("D5", "11:59", "P2", "DA", "-"),      # 5 h 59 min: 0
                ("D6", "20:00", "P1", "DA", "-")]      # third dose of the day for P1: capped at 2, 0
        self.assertEqual(col("health", p, rows, ctx), ["450", "0", "450", "300", "0", "0"])

    def test_law(self):
        ctx = {"periods": [("TORT", 365)]}
        rows = [("E1", "2015-01-05", "K1", "TORT", "CAUSE", "Y"),    # +365 +90 = 2016-04-04 (a Monday)
                ("E2", "2015-03-01", "K1", "TORT", "ACK", "-"),      # ack mode: 2016-02-29 is earlier, keep
                ("E3", "2016-01-10", "K1", "TORT", "ACK", "-")]      # second ACK over the cap of 1: nothing
        p = {"ext": 90, "acks": 1, "sunday": True, "mode": "ack"}
        self.assertEqual(col("law", p, rows, ctx), ["2016-04-04"] * 3)
        p = {"ext": 90, "acks": 2, "sunday": True, "mode": "extend"}
        # extend mode: old deadline + 365 = 2017-04-04; then 2018-04-04
        self.assertEqual(col("law", p, rows, ctx), ["2016-04-04", "2017-04-04", "2018-04-04"])

    def test_education(self):
        p = {"pass": 35, "relax": (5, 10), "grace": 2, "grace_open": False}
        ctx = {"seats": {"PWD": 1, "OPEN": 1, "OBC": 1, "SC": 1, "ST": 1}}
        rows = [("A1", "GEN", "N", 90, 90, 90),   # OPEN
                ("A2", "GEN", "Y", 80, 80, 80),   # PWD
                ("A3", "OBC", "N", 31, 70, 70),   # OBC pass 30: OBC
                ("A4", "SC", "N", 24, 60, 60),    # SC pass 25, short 1: grace, SC seat
                ("A5", "ST", "N", 22, 23, 60),    # two short: REJECT
                ("A6", "GEN", "N", 34, 70, 70)]   # grace, no OPEN for grace, GEN: WAIT
        self.assertEqual(col("education", p, rows, ctx), ["OPEN", "PWD", "OBC", "SC", "REJECT", "WAIT"])


class Suite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks = sectors_suite()

    def test_shape(self):
        self.assertEqual(len(self.tasks), 40)
        for t in self.tasks:
            self.assertTrue(TEST_ROWS[0] <= len(t.test_in) <= TEST_ROWS[1], t.id)
            self.assertGreaterEqual(len(t.train), 4)

    def test_induction_oracle_recovers_the_rule_uniquely(self):
        for t in self.tasks:
            found = induce(t.depth, t.train)
            self.assertEqual(found, [t.params], t.id)
            self.assertGreater(len(grid(t.depth)), 1)

    def test_every_branch_in_examples_twice_and_in_test(self):
        for t in self.tasks:
            need = SECTORS[t.depth].branches_all
            ex = Counter()
            for x, c, _ in t.train:
                ex += solve_table(t.depth, t.params, x, c)[1]
            self.assertTrue(all(ex[b] >= 2 for b in need), (t.id, {b: ex[b] for b in need}))
            self.assertTrue(set(solve_table(t.depth, t.params, t.test_in, t.ctx)[1]) >= need, t.id)

    def test_oracle_solves_copy_fails(self):
        for t in self.tasks:
            for agent, want in ((OracleAgent(), True), (CopyAgent(), False)):
                agent.reset(t)
                env = GridEnv(t)
                env.reset()
                self.assertEqual(env.step(agent.act(""))[3]["solved"], want, (t.id, agent.name))

    def test_prompt_has_no_rule_text(self):
        for t in self.tasks:
            p = prompt(t)
            self.assertIn("ONE hidden rule", p)
            self.assertNotIn(SECTORS[t.depth].describe(t.params), p)
            self.assertEqual(p.count("## Example"), len(t.train))


if __name__ == "__main__":
    unittest.main()
