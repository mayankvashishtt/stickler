"""Hard versions of the breadth families: a hidden detail to work out, then exact work on a big grid.

    gravity2  2-3 colours each fall in their OWN direction, one colour after another, on a
              crowded grid; shapes fall either square by square or as rigid pieces
              (hidden: the direction map, the order, and which of the two)
    mirror2   the grid is split into panels by divider lines; every panel has its OWN symmetry
              (hidden: which symmetry, panel by panel, and it changes from grid to grid)
    rays2     18-26 single squares shoot lines; other colours stop them, let them through, turn
              them or bounce them like a mirror; where two colours cross, a third colour shows
              (hidden: each source colour's direction, each obstacle colour's behaviour, the
              crossing colour; only 2 examples)
    tiling2   a tile repeats, but copies are flipped or turned by block parity, one or two copy
              types also swap colours, and the grid starts mid-tile; holes are big enough that a
              plain repeat of the doubled tile cannot fill them (hidden: tile size, offset,
              transform and colour map per copy type)
    regions   walls cut the grid into areas; each area's empty squares are filled by a
              COMBINATION of two properties (touches the edge, number of dots, dot colours)
              (hidden: the two properties, the colour table, and whether areas connect
              through corners)
    combo     two rules in a row: repair a symmetric picture, then two of its colours fall,
              each its own way, one after the other (the repaired picture is never shown)

Fairness. Each family lists every rule of its kind (the product space for combo). A listed rule
that fits every example and produces an answer for the test must produce THE answer. A listed
rule that fits the examples but cannot produce any answer for the test (it would need a case
the examples never showed, or it leaves a covered square with nothing to copy) is skipped: it
gives no competing answer. This is the same convention as the Hard board (stickler/hard.py).
The true rule always produces the answer.
"""
from __future__ import annotations

import itertools
import random
from functools import lru_cache

from .families import MIRRORS, Rule, _mirror, _orbits
from .grid import blank, dims, make, objects

D4 = {"down": (1, 0), "up": (-1, 0), "left": (0, -1), "right": (0, 1)}


def _copy(g):
    return [list(r) for r in g]


# ---- gravity2 ------------------------------------------------------------------
def _fall_cells(s, c, d):
    """Squares of colour c slide in direction d; every other colour is in the way."""
    h, w = len(s), len(s[0])
    dy, dx = D4[d]
    lines = ([[(y, x) for y in range(h)] for x in range(w)] if dx == 0
             else [[(y, x) for x in range(w)] for y in range(h)])
    for line in lines:
        if dy > 0 or dx > 0:
            line = line[::-1]
        seg = []
        for cell in line + [None]:
            if cell is None or s[cell[0]][cell[1]] not in (0, c):
                n = sum(1 for a, b in seg if s[a][b] == c)
                for i, (a, b) in enumerate(seg):
                    s[a][b] = c if i < n else 0
                seg = []
            else:
                seg.append(cell)


def _fall_rigid(s, c, d):
    """Shapes of colour c move as one piece in direction d until any square of them is blocked.
    The shape nearest the far side moves first; repeat until nothing can move."""
    h, w = len(s), len(s[0])
    dy, dx = D4[d]
    bodies = [cells for col, cells in objects(make(s)) if col == c]
    moved = True
    while moved:
        moved = False
        bodies.sort(key=lambda b: -max(y * dy + x * dx for y, x in b))
        for i, b in enumerate(bodies):
            while True:
                own = set(b)
                nb = [(y + dy, x + dx) for y, x in b]
                if not all(0 <= y < h and 0 <= x < w and (s[y][x] == 0 or (y, x) in own) for y, x in nb):
                    break
                for y, x in b:
                    s[y][x] = 0
                for y, x in nb:
                    s[y][x] = c
                b = nb
                bodies[i] = nb
                moved = True


def _gravity2(g, dmap, rigid):
    """The listed colours fall one after another, each its own way; colours not listed stay put."""
    s = _copy(g)
    for c, d in dmap:
        (_fall_rigid if rigid else _fall_cells)(s, c, d)
    return make(s)


def gravity2_rule(dmap, rigid):
    dmap = tuple(dmap)
    how = "each shape moves as one rigid piece" if rigid else "square by square"
    txt = ", then ".join(f"{c} falls {d}" for c, d in dmap)
    return Rule("gravity2", (dmap, rigid), f"first {txt} ({how}); every other colour stays put and blocks",
                lambda g: _gravity2(g, dmap, rigid))


def gravity2_candidates(train):
    cols = sorted({v for a, _ in train for r in a for v in r if v})
    moved = sorted({a[y][x] for a, b in train for y in range(len(a)) for x in range(len(a[0]))
                    if a[y][x] != b[y][x] and a[y][x]})
    still = [c for c in cols if c not in moved]
    out = []
    # a colour that never moved might still be a mover that happened to be settled already
    for extra in [()] + [((c, d),) for c in still for d in D4]:
        for dirs in itertools.product(D4, repeat=len(moved)):
            for order in itertools.permutations(tuple(zip(moved, dirs)) + extra):   # who moves first
                for rigid in (False, True):
                    out.append(gravity2_rule(order, rigid))
    return out


def gravity2_make(rng, h, w):
    from .gen import _blob, _place
    k = rng.choice([2, 3, 3])
    cols = rng.sample(range(1, 10), k + 1)
    movers, wall = cols[:k], cols[k]
    dirs = rng.sample(list(D4), k)
    rigid = rng.random() < 0.75
    rule = gravity2_rule(tuple(zip(movers, dirs)), rigid)

    def grid():
        g = blank(h, w)
        for y in range(h):
            for x in range(w):
                if rng.random() < 0.05:
                    g[y][x] = wall
        for _ in range(rng.randint(h * w // 16, h * w // 10)):     # crowded: shapes touch and stack
            _place(rng, g, _blob(rng, rng.randint(1, 5) if rigid else rng.randint(1, 3)),
                   rng.choice(movers), margin=0, tries=20)
        return make(g)
    return rule, grid


# ---- mirror2 -------------------------------------------------------------------
def _panels(g, dv):
    """Split by full rows/columns of the divider colour; return panel rectangles (y0, x0, ph, pw)."""
    h, w = dims(g)
    rows = [y for y in range(h) if all(v == dv for v in g[y])]
    colsd = [x for x in range(w) if all(g[y][x] == dv for y in range(h))]

    def spans(cuts, n):
        out, start = [], 0
        for c in cuts + [n]:
            if c > start:
                out.append((start, c - start))
            start = c + 1
        return out
    return [(y0, x0, ph, pw) for y0, ph in spans(rows, h) for x0, pw in spans(colsd, w)]


def _repair_panel(g, out, y0, x0, ph, pw, mask, kinds):
    sub = [list(g[y][x0:x0 + pw]) for y in range(y0, y0 + ph)]
    if not any(mask in r for r in sub):
        return True
    fills = set()
    for k in kinds:
        if k in ("diagonal", "quarter-turn") and ph != pw:
            continue
        maps = _orbits(ph, pw, k)
        ok = True
        for y in range(ph):                        # every visible square must agree with its images
            for x in range(pw):
                v = sub[y][x]
                if v == mask:
                    continue
                for f in maps:
                    a, b = f(y, x)
                    if sub[a][b] != mask and sub[a][b] != v:
                        ok = False
                        break
                if not ok:
                    break
            if not ok:
                break
        if not ok:
            continue
        r = _mirror(make(sub), k, mask)
        if r is not None:
            fills.add(r)
    if len(fills) != 1:
        return False                               # no symmetry repairs it, or two disagree
    r = fills.pop()
    for y in range(ph):
        out[y0 + y][x0:x0 + pw] = r[y]
    return True


def _mirror2(g, mask, dv, kinds=MIRRORS):
    out = _copy(g)
    for y0, x0, ph, pw in _panels(g, dv):
        if not _repair_panel(g, out, y0, x0, ph, pw, mask, kinds):
            return None
    return make(out)


def mirror2_rule(mask, dv):
    return Rule("mirror2", (mask, dv), f"lines of colour {dv} cut the grid into panels; each panel has its own "
                f"symmetry (left-right, top-bottom, half-turn, both mirrors, diagonal or quarter-turn); "
                f"repaint every square of colour {mask} from its mirror image inside its panel",
                lambda g: _mirror2(g, mask, dv))


def mirror2_candidates(train):
    masks = {v for a, b in train for ra, rb in zip(a, b) for v, u in zip(ra, rb) if v != u}
    cols = {v for a, _ in train for r in a for v in r} | {None}
    out = [mirror2_rule(m, d) for m in masks for d in cols if d != m]          # dv=None: one panel
    out += [Rule("mirror", (k, m), f"global {k}", (lambda g, k=k, m=m: _mirror(g, k, m)))
            for k in MIRRORS for m in masks]
    return out


def _split(rng, n, parts, lo):
    """n squares into `parts` panels of at least lo, with a 1-square divider between them."""
    free = n - (parts - 1) - parts * lo
    if free < 0:
        return None
    cuts = sorted(rng.randint(0, free) for _ in range(parts - 1))
    sizes = [a - b for a, b in zip(cuts + [free], [0] + cuts)]
    return [s + lo for s in sizes]


def _sym_fill(rng, ph, pw, kind, cols):
    g = [[None] * pw for _ in range(ph)]
    for y in range(ph):
        for x in range(pw):
            if g[y][x] is None:
                v = rng.choice(cols)
                g[y][x] = v
                for f in _orbits(ph, pw, kind):
                    a, b = f(y, x)
                    g[a][b] = v
    return g


def mirror2_make(rng, h, w):
    R, C = rng.choice([(3, 3), (3, 4), (4, 3), (3, 3)])
    mask, dv = rng.sample(range(1, 10), 2)
    rule = mirror2_rule(mask, dv)

    def grid():
        hs, ws = _split(rng, h, R, 4), _split(rng, w, C, 4)
        if not hs or not ws:
            return None
        if rng.random() < 0.5:                         # make some panels square
            s = min(hs[0], ws[0])
            hs[0], ws[0] = s, s
            hs[-1] += h - (R - 1) - sum(hs)
            ws[-1] += w - (C - 1) - sum(ws)
            if min(hs + ws) < 4:
                return None
        full = blank(h, w, dv)
        y0 = 0
        for ph in hs:
            x0 = 0
            for pw in ws:
                kinds = [k for k in MIRRORS if k not in ("diagonal", "quarter-turn") or ph == pw]
                if ph == pw:
                    kinds += ["diagonal", "quarter-turn"]
                cols = rng.sample([c for c in range(0, 10) if c not in (mask, dv)], rng.randint(3, 5))
                kinds += ["both mirrors"] * 2 + (["quarter-turn"] * 2 if ph == pw else [])
                p = _sym_fill(rng, ph, pw, rng.choice(kinds), cols)
                for y in range(ph):
                    full[y0 + y][x0:x0 + pw] = p[y]
                x0 += pw + 1
            y0 += ph + 1
        g = _copy(full)
        for y0, x0, ph, pw in _panels(make(full), dv):    # cover each panel until it can be repaired
            if rng.random() < 0.1:
                continue
            target = rng.uniform(0.3, 0.55) * ph * pw       # grow the cover patch by patch
            for _ in range(60):
                if sum(g[r][c] == mask for r in range(y0, y0 + ph) for c in range(x0, x0 + pw)) >= target:
                    break
                trial = _copy(g)
                a, b = rng.randint(2, max(2, ph // 2 + 1)), rng.randint(2, max(2, pw // 2 + 1))
                yy, xx = y0 + rng.randint(0, ph - a), x0 + rng.randint(0, pw - b)
                for r in range(yy, yy + a):
                    for c in range(xx, xx + b):
                        trial[r][c] = mask
                out = _copy(trial)
                if (_repair_panel(make(trial), out, y0, x0, ph, pw, mask, MIRRORS)
                        and all(out[r][x0:x0 + pw] == full[r][x0:x0 + pw] for r in range(y0, y0 + ph))):
                    g = trial
        if _mirror2(make(g), mask, dv) == make(full) and g != full:
            return [make(g), make(full)]
        return None
    return rule, grid


# ---- rays2 ---------------------------------------------------------------------
from .families import DIRS8  # noqa: E402

RING = ("up", "up-right", "right", "down-right", "down", "down-left", "left", "up-left")
CW = {d: RING[(i + 2) % 8] for i, d in enumerate(RING)}                      # a quarter turn
CCW = {v: k for k, v in CW.items()}
_VEC = {v: k for k, v in DIRS8.items()}
SLASH = {d: _VEC[(-dx, -dy)] for d, (dy, dx) in DIRS8.items()}              # like a '/' mirror
BACKSLASH = {d: _VEC[(dx, dy)] for d, (dy, dx) in DIRS8.items()}            # like a '\' mirror
BEHAVIOURS = ("stop", "through", "turn clockwise", "turn anticlockwise", "/ mirror", "\\ mirror")


def _rays2(g, dmap, bmap, cross=None):
    h, w = dims(g)
    out = _copy(g)
    paint = {}
    for y in range(h):
        for x in range(w):
            c = g[y][x]
            if c not in dmap:
                continue
            d, a, b, seen = dmap[c], y, x, set()
            while True:
                if (a, b, d) in seen:
                    return None                        # the ray loops forever
                seen.add((a, b, d))
                dy, dx = DIRS8[d]
                na, nb = a + dy, b + dx
                if not (0 <= na < h and 0 <= nb < w):
                    break
                v = g[na][nb]
                if v == 0:
                    paint.setdefault((na, nb), set()).add(c)
                    a, b = na, nb
                    continue
                beh = bmap.get(v, "stop") if v not in dmap else "stop"
                if beh is None:
                    return None                        # a colour whose behaviour is unknown
                if beh == "stop":
                    break
                if beh == "through":
                    a, b = na, nb
                    continue
                d = {"turn clockwise": CW, "turn anticlockwise": CCW, "/ mirror": SLASH,
                     "\\ mirror": BACKSLASH}[beh][d]
    for (a, b), cs in paint.items():
        if len(cs) > 1 and cross is None:
            return None                                # lines of two colours cross: unknown colour
        out[a][b] = cross if len(cs) > 1 else cs.pop()
    return make(out)


def rays2_rule(dmap, bmap, cross=None):
    dmap, bmap = tuple(sorted(dmap)), tuple(sorted(bmap))
    txt = "; ".join([f"{c} shoots {d}" for c, d in dmap] + [f"colour {c}: {b}" for c, b in bmap])
    xt = f"; where lines of two colours cross the square becomes {cross}" if cross else ""
    return Rule("rays2", (dmap, bmap, cross), "each square of a shooting colour draws a line until the edge; "
                "a line that reaches another colour reacts by that colour's behaviour (stop, pass through, "
                f"turn before it, or bounce like a mirror); lines stop at shooting squares: {txt}{xt}",
                lambda g: _rays2(g, dict(dmap), dict(bmap), cross))


def rays2_candidates(train):
    cols = sorted({v for a, _ in train for r in a for v in r if v})
    shooters = [c for c in cols if any(rb.count(c) > ra.count(c) for a, b in train for ra, rb in zip(a, b))]
    others = [c for c in cols if c not in shooters]
    # a colour that appears in an output but in no input is the crossing colour
    new = sorted({v for a, b in train for r in b for v in r if v} - set(cols))
    # a shooter's direction must paint (or cross) the square next to each of its squares
    dirs_ok = []
    for c in shooters:
        ok = []
        for d, (dy, dx) in DIRS8.items():
            if all(not (0 <= y + dy < len(a) and 0 <= x + dx < len(a[0])) or a[y + dy][x + dx]
                   or b[y + dy][x + dx] in [c] + new
                   for a, b in train for y in range(len(a)) for x in range(len(a[0])) if a[y][x] == c):
                ok.append(d)
        dirs_ok.append(ok)
    out = []
    for dirs in itertools.product(*dirs_ok):
        for behs in itertools.product(BEHAVIOURS, repeat=len(others)):
            for x in (new or [None]):
                out.append(rays2_rule(tuple(zip(shooters, dirs)), tuple(zip(others, behs)), x))
    return out


def rays2_make(rng, h, w):
    k = 2
    m = rng.choice([2, 3, 3])
    cols = rng.sample(range(1, 10), k + m + 1)
    shooters, obst, cross = cols[:k], cols[k:k + m], cols[-1]
    behs = rng.sample(BEHAVIOURS[1:], m - 1) + [rng.choice(BEHAVIOURS)]
    rng.shuffle(behs)
    rule = rays2_rule(tuple(zip(shooters, rng.sample(RING, 2))), tuple(zip(obst, behs)), cross)

    def grid():
        g = blank(h, w)
        for y in range(h):
            for x in range(w):
                if rng.random() < 0.06:
                    g[y][x] = rng.choice(obst)
        for _ in range(rng.randint(18, 26)):
            y, x = rng.randrange(h), rng.randrange(w)
            g[y][x] = rng.choice(shooters)
        return make(g)
    return rule, grid


# ---- tiling2 -------------------------------------------------------------------
FLIPS = ("same", "left-right", "top-bottom", "half-turn")
TURNS = FLIPS + ("diagonal", "anti-diagonal", "quarter-turn", "three-quarter-turn")   # square tiles only


def _tkey(y, x, py, px, oy, ox, T):
    Y, X = y + oy, x + ox
    t = T[(Y // py) % 2 * 2 + (X // px) % 2]
    a, b = Y % py, X % px
    if t == "same":
        return a, b
    if t == "left-right":
        return a, px - 1 - b
    if t == "top-bottom":
        return py - 1 - a, b
    if t == "half-turn":
        return py - 1 - a, px - 1 - b
    if t == "diagonal":
        return b, a
    if t == "anti-diagonal":
        return px - 1 - b, py - 1 - a
    if t == "quarter-turn":
        return px - 1 - b, a
    return b, py - 1 - a


def _tiling2(g, py, px, oy, ox, T, S=None):
    """S[t]: colour map for copies of block type t (type 0 is the reference copy, map = identity).
    A colour a map does not cover is unknown, so the rule gives no answer if it needs one."""
    h, w = dims(g)
    S = S or ({}, None, None, None)
    maps = [None] + [None if m is None else dict(m) for m in S[1:]]          # type 0: as it is
    inv = [None if m is None else {v: k for k, v in m.items()} for m in maps]
    seen = {}
    for y in range(h):
        for x in range(w):
            v = g[y][x]
            if not v:
                continue
            Y, X = y + oy, x + ox
            t = (Y // py) % 2 * 2 + (X // px) % 2
            if inv[t] is not None:                    # None: that copy shows colours as they are
                if v not in inv[t]:
                    return None
                v = inv[t][v]
            if seen.setdefault(_tkey(y, x, py, px, oy, ox, T), v) != v:
                return None
    out = _copy(g)
    for y in range(h):
        for x in range(w):
            if not g[y][x]:
                k = _tkey(y, x, py, px, oy, ox, T)
                if k not in seen:
                    return None
                v = seen[k]
                Y, X = y + oy, x + ox
                t = (Y // py) % 2 * 2 + (X // px) % 2
                if maps[t] is not None:
                    if v not in maps[t]:
                        return None
                    v = maps[t][v]
                out[y][x] = v
    return make(out)


PARITY = ("even row, even col", "even row, odd col", "odd row, even col", "odd row, odd col")


def tiling2_rule(py, px, oy, ox, T, S=((), None, None, None)):
    S = tuple(None if m is None else tuple(sorted(m)) for m in S)
    txt = ", ".join(f"{n}: {t}" for n, t in zip(PARITY, T))
    cols = "; ".join(f"{n} copies recolour " + ", ".join(f"{a}->{b}" for a, b in m if a != b)
                     for n, m in zip(PARITY, S) if m and any(a != b for a, b in m))
    cols = f"; {cols}" if cols else ""
    return Rule("tiling2", (py, px, oy, ox, T, S), f"a {py}x{px} tile repeats (grid starts {oy} rows, {ox} columns "
                f"into the tiling); each copy is flipped or turned by its block parity ({txt}){cols}; "
                "fill the empty squares", lambda g: _tiling2(g, py, px, oy, ox, T,
                                                            [None if m is None else dict(m) for m in S]))


def _ptype(y, x, py, px, oy, ox):
    return (y + oy) // py % 2 * 2 + (x + ox) // px % 2


def tiling2_candidates(train):
    """Every tile size, start offset, flip/turn per copy type, and colour map per copy type that
    makes all example outputs one tiling. The copy types are independent once the reference
    copies (even row, even col) fix the tile, so they are learned one type at a time."""
    out = []
    outs = [b for _, b in train]
    same = ("same",) * 4
    for py in range(1, 13):
        for px in range(1, 13):
            if py > 6 or px > 6:                          # plain repeats up to 12: no flips, no recolouring
                if _tiling2(outs[0], py, px, 0, 0, same) is not None:
                    out.append(tiling2_rule(py, px, 0, 0, same))
                continue
            for oy in range(py):
                for ox in range(px):
                    bases = []
                    for full in outs:
                        base = {}
                        for y, row in enumerate(full):
                            for x, v in enumerate(row):
                                if _ptype(y, x, py, px, oy, ox) == 0 and \
                                        base.setdefault((y + oy) % py * 100 + (x + ox) % px, v) != v:
                                    base = None
                                    break
                            if base is None:
                                break
                        if base is None:
                            break
                        bases.append(base)
                    if len(bases) != len(outs):
                        continue
                    valid = []
                    for t in (1, 2, 3):
                        opts = []
                        for tr in (TURNS if py == px else FLIPS):
                            T = tuple(tr if i == t else "same" for i in range(4))
                            m, ok = {}, True
                            for full, base in zip(outs, bases):
                                for y, row in enumerate(full):
                                    for x, v in enumerate(row):
                                        if _ptype(y, x, py, px, oy, ox) != t:
                                            continue
                                        a, b = _tkey(y, x, py, px, oy, ox, T)
                                        k = base.get(a * 100 + b)
                                        if k is None or m.setdefault(k, v) != v:
                                            ok = False
                                            break
                                    if not ok:
                                        break
                                if not ok:
                                    break
                            if ok and len(set(m.values())) == len(m):
                                opts.append((tr, tuple(sorted(m.items()))))
                        valid.append(opts)
                    for combo in itertools.product(*valid):
                        T = ("same",) + tuple(c[0] for c in combo)
                        out.append(tiling2_rule(py, px, oy, ox, T, [()] + [c[1] for c in combo]))
    return out


def tiling2_make(rng, h, w):
    py = rng.randint(4, 6)
    px = py if rng.random() < 0.6 else rng.randint(4, 6)
    while True:
        T = ("same",) + tuple(rng.choice(TURNS if py == px else FLIPS) for _ in range(3))
        if len(set(T)) >= 3:
            break
    oy, ox = rng.randrange(py), rng.randrange(px)
    pal = rng.sample(range(1, 10), rng.randint(4, 6))
    S = [()]
    for t in range(1, 4):                              # one or two copy types also recolour
        S.append(())
    for t in rng.sample(range(1, 4), rng.choice([1, 2])):
        perm = pal[:]
        while perm == pal:
            perm = rng.sample(pal, len(pal))
        S[t] = tuple(zip(pal, perm))
    S = [tuple(m) if m else tuple((c, c) for c in pal) for m in S]
    rule = tiling2_rule(py, px, oy, ox, T, S)
    maps = [dict(m) for m in S]

    def grid():
        tile = [[rng.choice(pal) for _ in range(px)] for _ in range(py)]
        full = [[maps[(y + oy) // py % 2 * 2 + (x + ox) // px % 2][tile[a][b]]
                 for x in range(w) for a, b in [_tkey(y, x, py, px, oy, ox, T)]] for y in range(h)]
        g = _copy(full)
        for _ in range(rng.randint(7, 10)):
            ph, pw = rng.randint(3, max(3, h // 3)), rng.randint(3, max(3, w // 3))
            y0, x0 = rng.randint(0, h - ph), rng.randint(0, w - pw)
            for y in range(y0, y0 + ph):
                for x in range(x0, x0 + pw):
                    g[y][x] = 0
        return [make(g), make(full)]
    return rule, grid


# ---- regions --------------------------------------------------------------------
def _regions(g, wall, conn8):
    """The areas walls cut the grid into: connected groups of non-wall squares."""
    h, w = dims(g)
    steps = [(1, 0), (-1, 0), (0, 1), (0, -1)] + ([(1, 1), (1, -1), (-1, 1), (-1, -1)] if conn8 else [])
    seen, out = set(), []
    for y in range(h):
        for x in range(w):
            if g[y][x] == wall or (y, x) in seen:
                continue
            seen.add((y, x))
            stack, cells = [(y, x)], []
            while stack:
                a, b = stack.pop()
                cells.append((a, b))
                for dy, dx in steps:
                    n = (a + dy, b + dx)
                    if 0 <= n[0] < h and 0 <= n[1] < w and n not in seen and g[n[0]][n[1]] != wall:
                        seen.add(n)
                        stack.append(n)
            out.append(cells)
    return out


RFEATS = {
    "touches the edge": lambda g, cells, h, w: any(y in (0, h - 1) or x in (0, w - 1) for y, x in cells),
    "number of dots": lambda g, cells, h, w: sum(1 for y, x in cells if g[y][x]),
    "dot colours": lambda g, cells, h, w: tuple(sorted({g[y][x] for y, x in cells if g[y][x]})),
    "size": lambda g, cells, h, w: len(cells),
    "height": lambda g, cells, h, w: max(y for y, _ in cells) - min(y for y, _ in cells) + 1,
    "width": lambda g, cells, h, w: max(x for _, x in cells) - min(x for _, x in cells) + 1,
}


def _rkey(feats, g, cells):
    h, w = dims(g)
    return tuple(RFEATS[f](g, cells, h, w) for f in feats)


def _regions_fill(g, wall, conn8, feats, table):
    out = _copy(g)
    for cells in _regions(g, wall, conn8):
        k = _rkey(feats, g, cells)
        if k not in table:
            return None
        for y, x in cells:
            if g[y][x] == 0:
                out[y][x] = table[k]
    return make(out)


def regions_rule(wall, conn8, feats, table):
    table = tuple(sorted(table, key=str))
    how = "side or corner" if conn8 else "side only (corners do not connect)"
    txt = "; ".join(f"{dict(zip(feats, k))} -> {v}" for k, v in table)
    return Rule("regions", (wall, conn8, feats, table), f"walls of colour {wall} cut the grid into areas "
                f"(squares connect by {how}); fill the empty squares of each area by ({' + '.join(feats)}): {txt}",
                lambda g: _regions_fill(g, wall, conn8, feats, dict(table)))


def regions_candidates(train):
    cols = sorted({v for a, _ in train for r in a for v in r if v})
    out = []
    for wall in cols:
        for conn8 in (False, True):
            regs = [(a, b, _regions(a, wall, conn8)) for a, b in train]
            for n in (1, 2):
                for feats in itertools.combinations(RFEATS, n):
                    t, ok = {}, True
                    for a, b, rs in regs:
                        for cells in rs:
                            vals = {b[y][x] for y, x in cells if a[y][x] == 0}
                            if len(vals) > 1:
                                ok = False
                                break
                            if vals and t.setdefault(_rkey(feats, a, cells), min(vals)) != min(vals):
                                ok = False
                                break
                        if not ok:
                            break
                    if ok:
                        out.append(regions_rule(wall, conn8, feats, tuple(t.items())))
    return out


def regions_make(rng, h, w):
    wall, *dots = rng.sample(range(1, 10), 3)
    dots = dots[:rng.choice([1, 2])]
    conn8 = rng.random() < 0.5
    feats = rng.choice([("touches the edge", "number of dots"), ("touches the edge", "dot colours"),
                        ("number of dots", "dot colours")] if len(dots) > 1 else
                       [("touches the edge", "number of dots")])
    outcols = rng.sample([c for c in range(1, 10) if c != wall and c not in dots], 4) + [0]
    vals = {"touches the edge": (False, True), "number of dots": range(0, 8),
            "dot colours": [()] + [(c,) for c in dots] + ([tuple(sorted(dots))] if len(dots) > 1 else [])}
    keys = list(itertools.product(*[vals[f] for f in feats]))
    rule = regions_rule(wall, conn8, feats, tuple((k, rng.choice(outcols)) for k in keys))

    def grid():
        g = blank(h, w)
        for _ in range(rng.randint(h * w // 22, h * w // 14)):      # wall segments
            y, x = rng.randrange(h), rng.randrange(w)
            dy, dx = rng.choice([(0, 1), (1, 0)])
            for i in range(rng.randint(3, 12)):
                if 0 <= y + i * dy < h and 0 <= x + i * dx < w:
                    g[y + i * dy][x + i * dx] = wall
        for _ in range(rng.randint(h * w // 60, h * w // 35)):
            y, x = rng.randrange(h), rng.randrange(w)
            if g[y][x] == 0:
                g[y][x] = rng.choice(dots)
        return make(g)
    return rule, grid


# ---- combo: mirror repair, then gravity -----------------------------------------
_mirror_c = lru_cache(maxsize=20000)(_mirror)


def _combo(g, kind, mask, dmap, order):
    if order == "repair, then fall":
        r = _mirror_c(g, kind, mask)
        return None if r is None else _gravity2(r, dmap, False)
    r = _gravity2(g, dmap, False)                     # the other order: fall first, covers stay put
    return _mirror_c(r, kind, mask)


def combo_rule(kind, mask, dmap, order="repair, then fall"):
    dmap = tuple(dmap)
    txt = ", then ".join(f"{c} falls {d}" for c, d in dmap)
    return Rule("combo", (kind, mask, dmap, order), f"{order}: the picture is symmetric ({kind}); repaint every "
                f"square of colour {mask} from its mirror image; then, square by square, first {txt} as far "
                "as it can (other colours stay put and block)", lambda g: _combo(g, kind, mask, dmap, order))


def combo_candidates(train):
    cols = sorted({v for a, _ in train for r in a for v in r if v})
    outcols = {v for _, b in train for r in b for v in r if v}
    masks = [c for c in cols if c not in outcols] or cols    # the cover colour is gone after repair
    out = []
    for k in MIRRORS:
        for m in masks:
            pic = [c for c in cols if c != m]
            for n in (1, 2):
                for movers in itertools.permutations(pic, n):        # who falls, and who goes first
                    for dirs in itertools.product(D4, repeat=n):
                        for o in ("repair, then fall", "fall, then repair"):
                            out.append(combo_rule(k, m, tuple(zip(movers, dirs)), o))
    return out


def combo_make(rng, h, w):
    kind = rng.choice(MIRRORS)
    if kind in ("diagonal", "quarter-turn"):
        w = h
    mask = rng.randint(1, 9)
    cols = rng.sample([c for c in range(1, 10) if c != mask], rng.randint(3, 4))
    rule = combo_rule(kind, mask, tuple(zip(cols[:2], rng.sample(list(D4), 2))))
    dens = rng.uniform(0.3, 0.45)

    def grid():
        full = _sym_fill_from(rng, h, w, kind, cols, dens)
        x = _copy(full)
        for _ in range(rng.randint(3, 5)):
            ph, pw = rng.randint(2, max(2, h // 4)), rng.randint(2, max(2, w // 4))
            y0, x0 = rng.randint(0, h - ph), rng.randint(0, w - pw)
            for y in range(y0, y0 + ph):
                for xx in range(x0, x0 + pw):
                    x[y][xx] = mask
        return make(x)
    return rule, grid


def _sym_fill_from(rng, h, w, kind, cols, dens):
    g = [[None] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if g[y][x] is None:
                v = rng.choice(cols) if rng.random() < dens else 0
                g[y][x] = v
                for f in _orbits(h, w, kind):
                    a, b = f(y, x)
                    g[a][b] = v
    return g


# ---- "the hidden detail matters on the test" checks -------------------------------
def _diff(a, b):
    if a is None or b is None:
        return 10 ** 6
    return sum(u != v for ra, rb in zip(a, b) for u, v in zip(ra, rb))


def gravity2_check(rule, ti, to):
    dm, rigid = rule.params
    return _diff(gravity2_rule(dm, not rigid).apply(ti), to) >= 3


def mirror2_check(rule, ti, to):
    mask, dv = rule.params
    busy = [p for p in _panels(ti, dv) if any(ti[y][x] == mask for y in range(p[0], p[0] + p[2])
                                              for x in range(p[1], p[1] + p[3]))]
    covered = sum(v == mask for r in ti for v in r) / (len(ti) * len(ti[0]))
    return len(busy) >= 6 and covered >= 0.25


def rays2_check(rule, ti, to):
    dm, bm, x = rule.params
    return _diff(rays2_rule(dm, tuple((c, "stop") for c, _ in bm), x).apply(ti), to) >= 12


def tiling2_check(rule, ti, to):
    """The flips are needed: a plain repeat of the doubled tile cannot fill the holes."""
    py, px, oy, ox, T, S = rule.params
    return _tiling2(ti, 2 * py, 2 * px, 0, 0, ("same",) * 4) is None


def regions_check(rule, ti, to):
    wall, conn8, feats, table = rule.params
    return (len({v for r in to for v in r} - {v for r in ti for v in r}) >= 3
            and _diff(regions_rule(wall, not conn8, feats, table).apply(ti), to) >= 5)


# ---- generator -----------------------------------------------------------------
HARD_FAMILIES = {"gravity2": (gravity2_make, gravity2_candidates, gravity2_check),
                 "mirror2": (mirror2_make, mirror2_candidates, mirror2_check),
                 "rays2": (rays2_make, rays2_candidates, rays2_check),
                 "tiling2": (tiling2_make, tiling2_candidates, tiling2_check),
                 "regions": (regions_make, regions_candidates, regions_check),
                 "combo": (combo_make, combo_candidates, None)}


def fair(family, train, test_in, test_out, truth=None) -> bool:
    cands = HARD_FAMILIES[family][1]
    if truth is not None and truth.apply(test_in) != test_out:
        return False
    seen_true = False
    for r in cands(train):
        if any(r.apply(a) != b for a, b in train):
            continue
        p = r.apply(test_in)
        if p is None:
            continue              # fits the examples but gives no answer for the test: no rival
        if p != test_out:
            return False          # fits the examples but gives a different answer
        seen_true = True
    return seen_true


N_TRAIN = {"mirror2": 2, "rays2": 2}       # fewer examples: the hidden detail is harder to pin down


def generate_hardfam(seed: int, family: str, size: str = "l", n_train: int = None, max_tries: int = 400):
    from .gen import SIZES, Task
    n_train = n_train or N_TRAIN.get(family, 3)
    make_rule, _, check = HARD_FAMILIES[family]
    rng = random.Random(seed * 6151 + sum(map(ord, family)) * 37 + sum(map(ord, size)))
    lo, hi = SIZES[size]
    for _ in range(max_tries):
        rule, grid = make_rule(rng, rng.randint(lo, hi), rng.randint(lo, hi))
        pairs = []
        for _ in range(n_train + 1):
            x = grid()
            if x is None:
                break
            y = None
            if isinstance(x, list):                    # [covered, full]
                x, y = x
            out = rule.apply(x)
            if out is None or out == x or (y is not None and out != y):
                break
            pairs.append((x, out))
        if len(pairs) != n_train + 1:
            continue
        train, (ti, to) = pairs[:-1], pairs[-1]
        if check and not check(rule, ti, to):
            continue
        if not fair(family, train, ti, to, rule):
            continue
        return Task(id=f"{family}-{size}/{seed}", seed=seed, depth=family, size=size, chain=[rule],
                    train=train, test_in=ti, test_out=to, effective_depth=0)
    raise RuntimeError(f"no fair {family} task for seed {seed}")
