"""trap2: trap puzzles and their controls are fair, matched in size, and the old 12 are unchanged."""
import json
import os
import unittest

from stickler.agents import OracleAgent
from stickler.episode import GridEnv, prompt
from stickler.hard import CONWAY, LocalRule, TRAP_HINT, conway_distance, fair
from stickler.runner import trap2_suite, trap_suite


def rule_sets(t):
    p = dict(t.chain[0].params)
    return p["born"], p["stay"], p["c"]


class Trap2(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks = trap2_suite()
        cls.arm = {}
        for t in cls.tasks:
            cls.arm.setdefault(t.depth, []).append(t)

    def test_sizes(self):
        self.assertEqual({k: len(v) for k, v in self.arm.items()},
                         {"trap": 48, "far": 48, "conway": 24, "traphint": 24})
        self.assertEqual(len({t.id for t in self.tasks}), len(self.tasks))

    def test_old_twelve_unchanged(self):
        old = {t.id: t for t in trap_suite()}
        new = {t.id: t for t in self.arm["trap"]}
        for i, t in old.items():
            self.assertEqual((t.train, t.test_in, t.test_out), (new[i].train, new[i].test_in, new[i].test_out))
        path = os.path.join(os.path.dirname(__file__), "..", "results", "fable-trap", "results.jsonl")
        if os.path.exists(path):          # stored runs still match the generator
            for line in open(path):
                r = json.loads(line)
                self.assertEqual(json.loads(json.dumps(new[r["id"]].test_out)), r["expected"], r["id"])

    def test_distance_from_conway(self):
        for t in self.arm["trap"] + self.arm["traphint"]:
            self.assertEqual(conway_distance(*rule_sets(t)[:2]), 1, t.id)
        for t in self.arm["far"]:
            self.assertGreaterEqual(conway_distance(*rule_sets(t)[:2]), 3, t.id)
        for t in self.arm["conway"]:
            self.assertEqual(rule_sets(t)[:2], CONWAY, t.id)

    def test_fair_and_oracle(self):
        for t in self.tasks:
            self.assertTrue(fair("life", t.train, t.test_in, t.test_out), t.id)
            self.assertEqual(t.test_out, t.chain[0].apply(t.test_in), t.id)
            env = GridEnv(t, max_turns=1)
            agent = OracleAgent()
            agent.reset(t)
            _, r, _, _ = env.step(agent.act(env.reset()))
            self.assertEqual(r, 1.0, t.id)

    def test_conway_answer_is_wrong_on_traps(self):
        for t in self.arm["trap"] + self.arm["far"]:
            c = LocalRule("life", (("born", CONWAY[0]), ("stay", CONWAY[1]), ("c", rule_sets(t)[2])))
            self.assertNotEqual(c.apply(t.test_in), t.test_out, t.id)

    def test_hint_is_same_puzzle_plus_one_sentence(self):
        trap = {t.seed: t for t in self.arm["trap"]}
        for t in self.arm["traphint"]:
            base = trap[t.seed]
            self.assertEqual((t.train, t.test_in, t.test_out), (base.train, base.test_in, base.test_out))
            self.assertEqual(prompt(t).replace(TRAP_HINT + "\n\n", ""), prompt(base))
        for t in self.arm["trap"] + self.arm["far"] + self.arm["conway"]:
            self.assertNotIn("Note:", prompt(t))


if __name__ == "__main__":
    unittest.main()
