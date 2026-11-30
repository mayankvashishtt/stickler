"""steps_curve: same puzzle at every k, ground truth from the rule engine, no shortcuts."""
import unittest

from stickler.agents import OracleAgent
from stickler.episode import GridEnv, prompt
from stickler.hard import CURVE_KS, curve_base, fair, generate_curve
from stickler.runner import steps_curve_suite


def apply_k(rule, g, k):
    for _ in range(k):
        g = rule.apply(g)
    return g


class StepsCurve(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks = steps_curve_suite()

    def test_size(self):
        self.assertEqual(len(self.tasks), 8 * len(CURVE_KS))
        self.assertEqual(sorted({t.steps for t in self.tasks}), list(CURVE_KS))

    def test_same_puzzle_across_k(self):
        by_seed = {}
        for t in self.tasks:
            by_seed.setdefault(t.seed, []).append(t)
        for seed, ts in by_seed.items():
            self.assertEqual(len(ts), len(CURVE_KS))
            for t in ts[1:]:
                self.assertEqual(t.train, ts[0].train)
                self.assertEqual(str(t.chain[0]), str(ts[0].chain[0]))
            big = [t for t in ts if t.steps >= 3]
            self.assertEqual(len({t.test_in for t in big}), 1)
            self.assertEqual(len({t.test_in for t in ts if t.steps <= 2}), 1)

    def test_truth_is_rule_engine_k_times(self):
        for t in self.tasks:
            self.assertEqual(t.test_out, apply_k(t.chain[0], t.test_in, t.steps), t.id)

    def test_truth_independent_life(self):
        # a separate implementation, written from the rule's parameters and the README's neighbourhoods
        hoods = {"n4": [(-1, 0), (1, 0), (0, -1), (0, 1)],
                 "diag": [(-1, -1), (-1, 1), (1, -1), (1, 1)],
                 "knight": [(a, b) for a in (-2, -1, 1, 2) for b in (-2, -1, 1, 2) if abs(a) != abs(b)],
                 "hline": [(0, -2), (0, -1), (0, 1), (0, 2)],
                 "vline": [(-2, 0), (-1, 0), (1, 0), (2, 0)]}

        def step(g, born, stay, c, offs):
            h, w = len(g), len(g[0])
            out = []
            for y in range(h):
                row = []
                for x in range(w):
                    n = sum(1 for dy, dx in offs if 0 <= y + dy < h and 0 <= x + dx < w and g[y + dy][x + dx])
                    row.append(c if (n in stay if g[y][x] else n in born) else 0)
                out.append(tuple(row))
            return tuple(out)
        for t in self.tasks:
            p = dict(t.chain[0].params)
            g = t.test_in
            for _ in range(t.steps):
                g = step(g, set(p["born"]), set(p["stay"]), p["c"], hoods[p["hood"]])
            self.assertEqual(g, t.test_out, t.id)

    def test_grid_sizes(self):
        for t in self.tasks:
            if t.steps >= 3:
                self.assertGreaterEqual(min(len(t.test_in), len(t.test_in[0])), 30, t.id)
            else:
                self.assertLessEqual(max(len(t.test_in), len(t.test_in[0])), 16, t.id)

    def test_oracle_solves_copy_fails(self):
        for t in self.tasks:
            o = OracleAgent()
            o.reset(t)
            env = GridEnv(t)
            env.reset()
            self.assertTrue(env.step(o.act(""))[3]["solved"], t.id)
            self.assertNotEqual(t.test_out, t.test_in)

    def test_no_cycles_and_fair_every_step(self):
        for s in range(8):
            t, traj, small = curve_base(s)
            self.assertEqual(len(set(traj)), len(traj), f"seed {s} repeats a grid")
            key = "hood:" + dict(t.chain[0].params)["hood"]
            for i in range(1, len(traj) - 1):
                self.assertTrue(fair(key, t.train, traj[i], traj[i + 1]), (s, i))
            for i in range(2):
                self.assertTrue(fair(key, t.train, small[i], small[i + 1]), (s, "small", i))

    def test_prompt_mentions_k(self):
        t = generate_curve(0, 8)
        self.assertIn("apply the rule 8 times", prompt(t))
        self.assertIn("What is the output grid?", prompt(generate_curve(0, 1)))


if __name__ == "__main__":
    unittest.main()
