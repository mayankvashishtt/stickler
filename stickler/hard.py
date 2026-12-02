"""Execution-heavy puzzle families: easy to state, long to apply exactly.

Each family's rule is a lookup table keyed by a local feature of a cell or object.
Fairness check (replaces the chain library's ambiguity filter):

  * the true table must cover every key the test input needs (no unseen cases), and
  * every *other* natural feature table that is consistent with all train pairs and
    covers the test must give the same test output.

So the examples always pin the answer down; what is hard is applying it to every cell.
"""
from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Callable, Dict, List, Optional, Tuple

from .grid import Grid, blank, dims, make, objects


# ---- features -----------------------------------------------------------------
def _n(g, y, x, offs):
    h, w = dims(g)
    return sum(1 for dy, dx in offs if 0 <= y + dy < h and 0 <= x + dx < w and g[y + dy][x + dx])


N8 = [(dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dy, dx) != (0, 0)]
N4 = [(-1, 0), (1, 0), (0, -1), (0, 1)]
ND = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
NK = [(dy, dx) for dy in (-2, -1, 1, 2) for dx in (-2, -1, 1, 2) if abs(dy) != abs(dx)]   # knight moves
NH = [(0, -2), (0, -1), (0, 1), (0, 2)]                                                  # 2 left, 2 right
NV = [(-2, 0), (-1, 0), (1, 0), (2, 0)]                                                  # 2 up, 2 down
HOODS = {"n4": N4, "diag": ND, "knight": NK, "hline": NH, "vline": NV}

CELL_FEATURES: Dict[str, Callable] = {
    "alive+n8": lambda g, y, x: (bool(g[y][x]), _n(g, y, x, N8)),
    "alive+n4": lambda g, y, x: (bool(g[y][x]), _n(g, y, x, N4)),
    "alive+diag": lambda g, y, x: (bool(g[y][x]), _n(g, y, x, ND)),
    "alive+n4+diag": lambda g, y, x: (bool(g[y][x]), _n(g, y, x, N4), _n(g, y, x, ND)),
    "alive+knight": lambda g, y, x: (bool(g[y][x]), _n(g, y, x, NK)),
    "alive+hline": lambda g, y, x: (bool(g[y][x]), _n(g, y, x, NH)),
    "alive+vline": lambda g, y, x: (bool(g[y][x]), _n(g, y, x, NV)),
}


def _cells(g):
    h, w = dims(g)
    return [(y, x) for y in range(h) for x in range(w)]


def _cell_table(feat, pairs):
    """Learn key -> output value from train pairs; None if contradictory."""
    t = {}
    for x, y in pairs:
        if dims(x) != dims(y):
            return None
        for r, c in _cells(x):
            k = feat(x, r, c)
            if t.setdefault(k, y[r][c]) != y[r][c]:
                return None
    return t


def _apply_cell_table(feat, table, g) -> Optional[Grid]:
    h, w = dims(g)
    out = blank(h, w)
    for r, c in _cells(g):
        k = feat(g, r, c)
        if k not in table:
            return None
        out[r][c] = table[k]
    return make(out)


OBJ_FEATURES: Dict[str, Callable] = {
    "size": lambda cells: len(cells),
    "height": lambda cells: max(y for y, _ in cells) - min(y for y, _ in cells) + 1,
    "width": lambda cells: max(x for _, x in cells) - min(x for _, x in cells) + 1,
    "bbox_area": lambda cells: ((max(y for y, _ in cells) - min(y for y, _ in cells) + 1)
                                * (max(x for _, x in cells) - min(x for _, x in cells) + 1)),
}


def _obj_table(feat, pairs):
    t = {}
    for x, y in pairs:
        if dims(x) != dims(y):
            return None
        for _, cells in objects(x):
            vals = {y[r][c] for r, c in cells}
            if len(vals) != 1:
                return None
            k = feat(cells)
            if t.setdefault(k, vals.pop()) != y[cells[0][0]][cells[0][1]]:
                return None
    return t


def _apply_obj_table(feat, table, g):
    out = [list(r) for r in g]
    for _, cells in objects(g):
        k = feat(cells)
        if k not in table:
            return None
        for r, c in cells:
            out[r][c] = table[k]
    return make(out)


# ---- rules --------------------------------------------------------------------
@dataclass(frozen=True)
class LocalRule:
    """Duck-types Prim: apply(), describe(), str()."""
    family: str
    params: Tuple

    def apply(self, g: Grid) -> Grid:
        p = dict(self.params)
        if self.family == "life":
            born, stay, c = set(p["born"]), set(p["stay"]), p["c"]
            h, w = dims(g)
            out = blank(h, w)
            for y, x in _cells(g):
                n = _n(g, y, x, N8)
                out[y][x] = c if ((g[y][x] and n in stay) or (not g[y][x] and n in born)) else 0
            return make(out)
        if self.family == "hood":
            born, stay, c, offs = set(p["born"]), set(p["stay"]), p["c"], HOODS[p["hood"]]
            h, w = dims(g)
            out = blank(h, w)
            for y, x in _cells(g):
                n = _n(g, y, x, offs)
                out[y][x] = c if ((g[y][x] and n in stay) or (not g[y][x] and n in born)) else 0
            return make(out)
        if self.family == "count":
            cmap = dict(p["map"])
            h, w = dims(g)
            out = [list(r) for r in g]
            for y, x in _cells(g):
                if not g[y][x]:
                    out[y][x] = cmap[_n(g, y, x, N4)]
            return make(out)
        if self.family == "sizecolor":
            cmap = dict(p["map"])
            out = [list(r) for r in g]
            for _, cells in objects(g):
                for y, x in cells:
                    out[y][x] = cmap[len(cells)]
            return make(out)
        raise ValueError(self.family)

    def describe(self) -> str:
        p = dict(self.params)
        if self.family == "life":
            return (f"one step of a Life-like automaton: empty cell with {sorted(p['born'])} live "
                    f"neighbours is born, live cell with {sorted(p['stay'])} survives (8 neighbours)")
        if self.family == "hood":
            return (f"Life-like automaton on a hidden neighbourhood ({p['hood']}): empty cell with "
                    f"{sorted(p['born'])} live neighbours is born, live cell with {sorted(p['stay'])} survives")
        if self.family == "count":
            return "each empty cell is coloured by its number of filled side-neighbours: " + \
                ", ".join(f"{k}->{v}" for k, v in sorted(dict(p["map"]).items()))
        return "each shape is recoloured by its cell count: " + \
            ", ".join(f"{k}->{v}" for k, v in sorted(dict(p["map"]).items()))

    def __str__(self):
        return f"{self.family}{self.params}"


def _rand_grid(rng, h, w, density, colour):
    return make([[colour if rng.random() < density else 0 for _ in range(w)] for _ in range(h)])


def _shapes_grid(rng, h, w, colour, sizes):
    from .gen import _blob, _place
    g = blank(h, w)
    for _ in range(rng.randint(h * w // 30, h * w // 18)):
        _place(rng, g, _blob(rng, rng.choice(sizes)), colour, margin=1, tries=30)
    return make(g)


def fair(family: str, train, test_in, test_out) -> bool:
    if family.startswith("hood:"):
        feats, learn, use = CELL_FEATURES, _cell_table, _apply_cell_table
        true_key = "alive+" + family[5:]
    elif family in ("life", "count"):
        feats = CELL_FEATURES
        learn, use = _cell_table, _apply_cell_table
    else:
        feats = OBJ_FEATURES
        learn, use = _obj_table, _apply_obj_table
    if not family.startswith("hood:"):
        true_key = "alive+n8" if family == "life" else ("alive+n4" if family == "count" else "size")
    ok_true = False
    for name, f in feats.items():
        t = learn(f, train)
        if t is None:
            continue
        pred = use(f, t, test_in)
        if pred is None:          # this feature leaves some test case unseen
            if name == true_key:
                return False
            continue
        if pred != test_out:
            return False          # another natural rule fits the examples but disagrees
        if name == true_key:
            ok_true = True
    return ok_true


def generate_hard(seed: int, family: str, size: str = "l", n_train: int = 4, max_tries: int = 3000):
    from .gen import SIZES, Task
    rng = random.Random(seed * 104729 + sum(map(ord, family)) * 13 + sum(map(ord, size)))
    lo, hi = SIZES[size]
    for _ in range(max_tries):
        colour = rng.randint(1, 9)
        if family == "life":
            born = tuple(sorted(rng.sample(range(1, 9), rng.randint(1, 3))))
            stay = tuple(sorted(rng.sample(range(0, 9), rng.randint(2, 4))))
            rule = LocalRule("life", (("born", born), ("stay", stay), ("c", colour)))
            make_in = lambda: _rand_grid(rng, rng.randint(lo, hi), rng.randint(lo, hi),
                                         rng.uniform(0.25, 0.45), colour)
        elif family == "hood":
            hood = rng.choice(sorted(HOODS))
            top = len(HOODS[hood])
            born = tuple(sorted(rng.sample(range(1, top + 1), rng.randint(1, 2))))
            stay = tuple(sorted(rng.sample(range(0, top + 1), rng.randint(1, 3))))
            rule = LocalRule("hood", (("born", born), ("stay", stay), ("c", colour), ("hood", hood)))
            make_in = lambda: _rand_grid(rng, rng.randint(lo, hi), rng.randint(lo, hi),
                                         rng.uniform(0.25, 0.45), colour)
        elif family == "count":
            cols = rng.sample([c for c in range(1, 10) if c != colour], 4)
            rule = LocalRule("count", (("map", ((0, 0),) + tuple((k, cols[k - 1]) for k in range(1, 5))),))
            make_in = lambda: _rand_grid(rng, rng.randint(lo, hi), rng.randint(lo, hi),
                                         rng.uniform(0.3, 0.5), colour)
        else:
            sizes = list(range(1, 7))
            cols = [rng.choice([c for c in range(1, 10) if c != colour]) for _ in sizes]
            rule = LocalRule("sizecolor", (("map", tuple(zip(sizes, cols))),))
            make_in = lambda: _shapes_grid(rng, rng.randint(lo, hi), rng.randint(lo, hi), colour, sizes)
        grids = [make_in() for _ in range(n_train + 1)]
        outs = [rule.apply(g) for g in grids]
        if any(x == y for x, y in zip(grids, outs)) or not any(any(r) for r in outs[-1]):
            continue
        train = list(zip(grids[:-1], outs[:-1]))
        key = f"hood:{dict(rule.params)['hood']}" if family == "hood" else family
        if not fair(key, train, grids[-1], outs[-1]):
            continue
        return Task(id=f"{family}-{size}/{seed}", seed=seed, depth=family, size=size, chain=[rule],
                    train=train, test_in=grids[-1], test_out=outs[-1], effective_depth=0)
    raise RuntimeError(f"no fair {family} task for seed {seed}")


def generate_steps(seed: int, size: str = "m", k: int = 3, n_train: int = 4, busy: float = 0.0):
    """'Many steps' layer: a fair Life puzzle whose test asks for k steps instead of one.

    Every intermediate grid must only need neighbour cases the examples show, so the
    examples still pin the answer down; what grows is the work, and errors compound.
    """
    for s in range(seed * 1000, seed * 1000 + 400):
        try:
            t = generate_hard(s, "life", size, n_train)
        except RuntimeError:
            continue
        rule, g, ok = t.chain[0], t.test_in, True
        h, w = dims(g)
        for i in range(k):
            nxt = rule.apply(g)
            if i and not fair("life", t.train, g, nxt):
                ok = False
                break
            # busy: every step must keep enough squares lit and change enough of them
            live = sum(1 for r in nxt for v in r if v) / (h * w)
            changed = sum(1 for ra, rb in zip(g, nxt) for a, b in zip(ra, rb) if a != b) / (h * w)
            if busy and (live < busy or changed < busy * 0.6):
                ok = False
                break
            g = nxt
        if not ok or not any(any(r) for r in g) or g == rule.apply(t.test_in):
            continue
        t.id, t.seed, t.depth, t.steps, t.test_out = f"steps{k}-{size}/{seed}", seed, f"steps{k}", k, g
        return t
    raise RuntimeError(f"no fair {k}-step task for seed {seed}")


CONWAY = ((3,), (2, 3))      # born, stay: the famous Game of Life


def generate_trap(seed: int, size: str = "m", n_train: int = 4, min_evidence: int = 4, min_diff: float = 0.08):
    """'Trap' layer: a Life rule one number away from Conway's famous B3/S23.

    The examples must show the difference at least `min_evidence` times, and applying
    Conway's rule to the test must get at least `min_diff` of the squares wrong. So a
    model that pattern-matches to the rule it memorised fails, one that reads the
    examples does not.
    """
    from .gen import SIZES, Task
    rng = random.Random(seed * 7907 + 99991 + sum(map(ord, size)))
    lo, hi = SIZES[size]
    for _ in range(5000):
        born, stay = set(CONWAY[0]), set(CONWAY[1])
        which, n = rng.choice([("born", 2), ("born", 4), ("born", 6), ("stay", 1), ("stay", 4),
                               ("stay", 2), ("stay", 3)])
        (born if which == "born" else stay).symmetric_difference_update({n})
        colour = rng.randint(1, 9)
        rule = LocalRule("life", (("born", tuple(sorted(born))), ("stay", tuple(sorted(stay))), ("c", colour)))
        conway = LocalRule("life", (("born", CONWAY[0]), ("stay", CONWAY[1]), ("c", colour)))
        grids = [_rand_grid(rng, rng.randint(lo, hi), rng.randint(lo, hi), rng.uniform(0.3, 0.45), colour)
                 for _ in range(n_train + 1)]
        outs = [rule.apply(g) for g in grids]
        train = list(zip(grids[:-1], outs[:-1]))
        if any(x == y for x, y in train) or not fair("life", train, grids[-1], outs[-1]):
            continue
        key = (which == "stay", n)
        evidence = sum(1 for x, _ in train for y, xx in _cells(x)
                       if (bool(x[y][xx]), _n(x, y, xx, N8)) == key)
        h, w = dims(grids[-1])
        diff = sum(1 for ra, rb in zip(outs[-1], conway.apply(grids[-1])) for a, b in zip(ra, rb) if a != b) / (h * w)
        if evidence < min_evidence or diff < min_diff:
            continue
        return Task(id=f"trap-{size}/{seed}", seed=seed, depth="trap", size=size, chain=[rule],
                    train=train, test_in=grids[-1], test_out=outs[-1], effective_depth=0)
    raise RuntimeError(f"no trap task for seed {seed}")


TRAP_FLIPS = [("born", 2), ("born", 4), ("born", 6), ("stay", 1), ("stay", 4), ("stay", 2), ("stay", 3)]
TRAP_HINT = ("Note: the rule may be different from any rule you already know, even if it looks familiar. "
             "Go only by the examples.")


def conway_distance(born, stay) -> int:
    """How many numbers differ from Conway's B3/S23."""
    return len(set(born) ^ set(CONWAY[0])) + len(set(stay) ^ set(CONWAY[1]))


def generate_trap_control(seed: int, arm: str, size: str = "m", n_train: int = 4, min_live: float = 0.10):
    """Controls for the trap suite, same grid sizes and densities as generate_trap.

    arm "conway": the rule IS Conway's B3/S23 (can the model execute the famous rule at this size?).
    arm "far": a Life rule with the same number of born and stay values as a trap rule, but at least
    3 numbers away from Conway (is a one-off rule harder than an unfamiliar rule of the same shape?).
    The test output must keep at least `min_live` of its squares lit, so the control is not trivially empty.
    """
    from .gen import SIZES, Task
    assert arm in ("conway", "far")
    rng = random.Random(seed * 6151 + 424243 + sum(map(ord, arm + size)))
    lo, hi = SIZES[size]
    for _ in range(20000):
        colour = rng.randint(1, 9)
        if arm == "conway":
            born, stay = CONWAY
        else:
            b, s = set(CONWAY[0]), set(CONWAY[1])
            which, n = rng.choice(TRAP_FLIPS)             # copy the shape (set sizes) of a trap rule
            (b if which == "born" else s).symmetric_difference_update({n})
            born = tuple(sorted(rng.sample(range(1, 9), len(b))))
            stay = tuple(sorted(rng.sample(range(0, 9), len(s))))
            if conway_distance(born, stay) < 3:
                continue
        rule = LocalRule("life", (("born", tuple(born)), ("stay", tuple(stay)), ("c", colour)))
        grids = [_rand_grid(rng, rng.randint(lo, hi), rng.randint(lo, hi), rng.uniform(0.3, 0.45), colour)
                 for _ in range(n_train + 1)]
        outs = [rule.apply(g) for g in grids]
        train = list(zip(grids[:-1], outs[:-1]))
        if any(x == y for x, y in train) or not fair("life", train, grids[-1], outs[-1]):
            continue
        h, w = dims(grids[-1])
        if sum(1 for r in outs[-1] for v in r if v) / (h * w) < min_live:
            continue
        return Task(id=f"{arm}-{size}/{seed}", seed=seed, depth=arm, size=size, chain=[rule],
                    train=train, test_in=grids[-1], test_out=outs[-1], effective_depth=0)
    raise RuntimeError(f"no {arm} control task for seed {seed}")


def generate_trap_hint(seed: int, size: str = "m"):
    """The same trap puzzle, plus one sentence telling the model not to rely on a rule it knows."""
    t = generate_trap(seed, size)
    t.id, t.depth, t.note = f"traphint-{size}/{seed}", "traphint", TRAP_HINT
    return t


CURVE_KS = (1, 2, 3, 5, 8, 12)


def _frac_diff(a, b):
    h, w = dims(a)
    return sum(1 for ra, rb in zip(a, b) for u, v in zip(ra, rb) if u != v) / (h * w)


def curve_base(seed: int, size: str = "xxl", kmax: int = max(CURVE_KS), n_train: int = 4,
               min_live: float = 0.08, min_change: float = 0.05, family: str = "hood"):
    """One fair puzzle plus its test trajectory, good for every step count up to kmax.

    Default: a Hard-board rule (Life-like, on a hidden neighbourhood: 4 sides, diagonals only, knight
    moves, 2 along a row or column) on a 30-34 square grid. The same base (rule, examples, test input)
    is used for every k on the steps curve, so only the step count changes. Kept only if, for every
    step 1..kmax:
      * the grid only needs neighbour cases the examples show, and no rival rule disagrees
        (the same fairness check as the Hard board and the 'many steps' layer), and
      * it never repeats an earlier grid (no fixed point, no cycle: k=12 is not a shortcut
        through a period), keeps at least `min_live` of squares lit, and differs from both
        the previous grid and the one two steps back on at least `min_change` of squares
        (so the answer is not 'same as two steps ago', the blinker shortcut).
    Returns (task, trajectory) where trajectory[i] is the test grid after i steps.
    """
    for s in range(50000 + seed * 1000, 50000 + seed * 1000 + 1000):
        try:
            t = generate_hard(s, family, size, n_train)
        except RuntimeError:
            continue
        rule, traj, ok = t.chain[0], [t.test_in], True
        key = f"hood:{dict(rule.params)['hood']}" if family == "hood" else family
        h, w = dims(t.test_in)
        for i in range(kmax):
            nxt = rule.apply(traj[-1])
            if i and not fair(key, t.train, traj[-1], nxt):
                ok = False
                break
            live = sum(1 for r in nxt for v in r if v) / (h * w)
            if nxt in traj or live < min_live or _frac_diff(nxt, traj[-1]) < min_change or \
                    (len(traj) >= 2 and _frac_diff(nxt, traj[-2]) < min_change):
                ok = False
                break
            traj.append(nxt)
        if ok:
            small = _small_test(t, key, seed)
            if small:
                return t, traj, small
    raise RuntimeError(f"no steps-curve base for seed {seed}")


SMALL = (12, 16)       # k = 1 and 2 use a smaller test grid (same rule, same examples) so the curve starts high


def _small_test(t, key, seed, tries=400):
    """A 12-16 square test grid for k = 1, 2: same rule and examples; both steps fair and non-trivial."""
    rng = random.Random(seed * 31337 + 7)
    rule = t.chain[0]
    c = dict(rule.params)["c"]
    for _ in range(tries):
        g0 = _rand_grid(rng, rng.randint(*SMALL), rng.randint(*SMALL), rng.uniform(0.25, 0.45), c)
        g1 = rule.apply(g0)
        g2 = rule.apply(g1)
        if g1 in (g0, g2) or g2 == g0 or not any(any(r) for r in g2):
            continue
        if fair(key, t.train, g0, g1) and fair(key, t.train, g1, g2):
            return [g0, g1, g2]
    return None


def generate_curve(seed: int, k: int, size: str = "xxl", base=None):
    """The steps-curve puzzle for one seed at k steps. Ground truth = the rule engine applied k times.
    k = 1, 2 ask on a smaller (12-16 square) test grid; k >= 3 on the big one. Rule and examples never change."""
    t, traj, small = base or curve_base(seed, size)
    from copy import copy
    t = copy(t)
    path = small if k <= 2 else traj
    t.test_in = path[0]
    t.id, t.seed, t.depth, t.steps, t.test_out = f"curve-k{k:02d}-{size}/{seed}", seed, f"k{k:02d}", k, path[k]
    return t
