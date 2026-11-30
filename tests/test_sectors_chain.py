"""sectors_chain: multi-period hidden rules. Induction oracle uniqueness, branch coverage, oracle/copy, hand checks."""
import unittest
from collections import Counter

from stickler.agents import CopyAgent, OracleAgent
from stickler.episode import GridEnv, prompt
from stickler.sectors_chain import SECTORS, induce, sectors_chain_suite, solve_table


class HandChecked(unittest.TestCase):
    def test_finance(self):
        p = {"free": 2000, "fee": 250, "minpct": 20}
        ctx = {"tiers": [("C1", "B")], "rates": [("B", 3)]}
        rows = [("R1", 1, "C1", 10000, 1000),    # due 10000, paid 10% < 20%: fee; 10000 - 1000 + 250 = 9250
                ("R2", 2, "C1", 0, 5000),        # interest (9250 - 2000) x 3% = 217; 9250 - 5000 + 217 = 4467
                ("R3", 3, "C1", 0, 6000)]        # interest 2467 x 3% = 74; 4467 - 6000 + 74 = -1459 (credit)
        self.assertEqual([r[1] for r in solve_table("finance", p, rows, ctx)[0]], ["9250", "4467", "-1459"])

    def test_law(self):
        p = {"penalty": 100, "free_adj": 1, "dismiss": 2, "reset": True}
        ctx = {"courts": [("K1", "DC")], "fees": [("DC", 200)]}
        rows = [("R1", 1, "K1", "ADJ"),      # 200, first ADJ free
                ("R2", 2, "K1", "ADJ"),      # +200 +100 x 1 = 500
                ("R3", 3, "K1", "HEARD"),    # +200 = 700, ADJ count reset
                ("R4", 4, "K1", "ADJ"),      # +200, free again = 900
                ("R5", 5, "K1", "NOSHOW"),   # +200 = 1100
                ("R6", 6, "K1", "NOSHOW"),   # +200 = 1300, dismissed
                ("R7", 7, "K1", "HEARD")]    # stays 1300, DISMISSED
        got = solve_table("law", p, rows, ctx)[0]
        self.assertEqual([r[1] for r in got], ["200", "500", "700", "900", "1100", "1300", "1300"])
        self.assertEqual([r[2] for r in got], ["ACTIVE"] * 5 + ["DISMISSED"] * 2)

    def test_health(self):
        p = {"lo": 3, "hi": 7, "step": 50, "crit": 10}
        ctx = {"patients": [("P1", 100, 200)]}
        rows = [("R1", 1, "P1", 2),    # up: 150
                ("R2", 2, "P1", 1),    # up: 200 (max)
                ("R3", 3, "P1", 1),    # up, capped at 200
                ("R4", 4, "P1", 11),   # hold: 0
                ("R5", 5, "P1", 8),    # down from the last given 200: 150
                ("R6", 6, "P1", 5)]    # same: 150
        self.assertEqual([r[1] for r in solve_table("health", p, rows, ctx)[0]], ["150", "200", "200", "0", "150", "150"])

    def test_logistics(self):
        p = {"limit": 20, "extra": 10, "spoil": 5}
        ctx = {"sites": [("W1", 50)]}
        rows = [("R1", 1, "W1", 80, "N"),   # ship 50, backlog 30 (> 20: overtime next)
                ("R2", 2, "W1", 40, "N"),   # spoil 5: 25 + 40 = 65, cap 60: ship 60, backlog 5
                ("R3", 3, "W1", 10, "Y")]   # spoil 5: 0 + 10, closed: ship 0, backlog 10
        got = solve_table("logistics", p, rows, ctx)[0]
        self.assertEqual([r[1:] for r in got], [("50", "30"), ("60", "5"), ("0", "10")])

    def test_education(self):
        p = {"pass": 40, "relax": 10, "drop": 2, "bump": 5, "grace": 5}
        ctx = {"students": [("S1", "RES")]}
        rows = [("R1", 1, "S1", 32),   # pass mark 30: PASS (category relief)
                ("R2", 2, "S1", 27),   # short 3, grace 5 -> 2 left: PASS
                ("R3", 3, "S1", 26),   # short 4 > 2: FAIL (probation next)
                ("R4", 4, "S1", 34),   # pass mark 35 on probation, short 1, grace 2 -> 1: PASS
                ("R5", 5, "S1", 20),   # FAIL (second): dropped from now on
                ("R6", 6, "S1", 90)]   # DROPPED
        self.assertEqual([r[1] for r in solve_table("education", p, rows, ctx)[0]],
                         ["PASS", "PASS", "FAIL", "PASS", "FAIL", "DROPPED"])


class Suite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks = sectors_chain_suite()

    def test_shape(self):
        self.assertEqual(len(self.tasks), 40)
        for t in self.tasks:
            self.assertEqual(len(t.train), 4)
            self.assertGreaterEqual(len(t.test_in), 100, t.id)

    def test_induction_oracle_recovers_the_rule_uniquely(self):
        for t in self.tasks:
            self.assertEqual(induce(t.depth, t.train), [t.params], t.id)

    def test_every_branch_in_examples_twice_and_in_test(self):
        for t in self.tasks:
            need = SECTORS[t.depth].branches_all
            ex = Counter()
            for x, c, _ in t.train:
                ex += solve_table(t.depth, t.params, x, c)[1]
            self.assertTrue(all(ex[b] >= 2 for b in need), t.id)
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
            self.assertIn("period by period", p)
            self.assertNotIn(SECTORS[t.depth].describe(t.params), p)


if __name__ == "__main__":
    unittest.main()
