"""Ancient Abyss kit: drowned heaven. Pale worked stone, tarnished gold, black glass, and what is left of the statues. Run like environment.py."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from charlib import *
from waste_env import turn, chain, bellshape

IVORY, IVORY2, DUSK, GOLD, VOID, BLUE, CORONA = '#a49db2', '#857d98', '#3c3550', '#b8924a', '#120d20', '#7ed4ff', '#ffe2a8'


def pale(p, c=IVORY, seed=0, stain=.55, mat=STONE, wear=.35):
    """Stone that has lain under still water for a very long time: pale on top, stained violet where it faces down."""
    a = hexc(c); b = hexc(DUSK)
    def f(v, n):
        k = max(0, min(1, .55 - n[2] * .5 + fbm(v, .7, seed) * .9)) * stain
        return a * (1 + .30 * fbm(v, .9, seed + 4)) * (1 - k) + b * k
    p.paint('#ffffff', mat, wear=wear); p.color = f; return p


def gold(p, seed=0, wear=.6):
    a, b = hexc(GOLD), hexc('#4a3a3a'); p.paint('#ffffff', METAL, wear=wear); p.color = lambda v, n: a + (b - a) * max(0, min(1, .35 + 1.6 * fbm(v, 1.3, seed))); return p


def glass(p, seed=0, edge='#6a4fc0'):
    a, b = hexc(VOID), hexc(edge); p.paint('#ffffff', METAL, wear=.7); p.smooth = 10; p.color = lambda v, n: a + (b - a) * max(0, .18 + .30 * n[2] + .6 * fbm(v, .8, seed)); return p


def lit(p, c=BLUE): return p.paint(c, GLOW)


def hoop(r, w, h, a0=0, a1=360, n=40, tilt=(0, 0, 0), at=(0, 0, 0), sq=5, seg=6):
    """A flat band bent into a circle in XY, then tilted."""
    P = [(r * math.cos(R(a)), r * math.sin(R(a)), 0) for a in np.linspace(a0, a1, n + 1)]
    return tube(P, [(w, h)] * len(P), seg=seg, sub=1, sq=sq, cap=a1 - a0 < 359, ref=(0, 0, 1)).rot(*tilt).move(*at)


def slab(w, d, h, seed, cut=.12):
    """A paving stone: an irregular polygon with a chipped upper edge."""
    rnd = random.Random(seed); n = rnd.randint(5, 7); A = sorted(rnd.uniform(-.25, .25) + k * 6.283 / n for k in range(n)); rr = [rnd.uniform(.82, 1.08) for _ in A]; V = []; F = []
    for z, k in ((-h, .72), (-h * .35, .98), (-.05, 1.0), (0, 1 - cut * .5)): V += [(math.cos(a) * w * q * k, math.sin(a) * d * q * k, z) for a, q in zip(A, rr)]
    for i in range(3): F += [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for k in range(n)]
    F += [tuple(reversed(range(n))), tuple(3 * n + k for k in range(n))]; p = Part(V, F); p.smooth = 20; return p


def isle(seed, r, deep):
    """A piece of the pavement with everything that was under it still hanging on."""
    rnd = random.Random(seed); o = []
    for i in range(int(6 + r * 1.6)): a = i * 2.399; d = r * .80 * math.sqrt((i + .3) / (6 + r * 1.6)); o.append(pale(slab(r * .34, r * .32, .5, seed * 7 + i).rot(rnd.uniform(-3, 3), rnd.uniform(-3, 3), rnd.uniform(0, 90)).move(math.cos(a) * d, math.sin(a) * d, rnd.uniform(-.12, .1)), IVORY if i % 3 else IVORY2, i, .3))
    for i in range(int(8 + r * 1.4)):
        a = i * 2.399 + 1; d = r * .72 * math.sqrt(i / (8 + r * 1.4)); l = deep * (1 - (d / r) ** 1.3 * .8) * rnd.uniform(.5, 1)
        o.append(pale(tube([(0, 0, 0), (rnd.uniform(-.2, .2) * r * .3, 0, -l * .45), (rnd.uniform(-.3, .3) * r * .3, .1, -l)], [r * .30, r * .20, .04], seg=6, sub=2).rough(r * .05, .9 / max(r * .4, .5), i).move(math.cos(a) * d, math.sin(a) * d, -.35), '#5a5170', i, .8, STONE, .15))
    return o


def pylon():
    """A vigil: three gold arms holding a lamp that is not in any hurry."""
    o = [pale(slab(1.15, 1.15, .5, 3).move(0, 0, .16), IVORY, 1, .3), pale(lathe([(.62, 0), (.66, .18), (.42, .30), (.36, .8), (.30, 1.7), (.36, 1.82), (.40, 1.95), (.20, 2.05)], seg=8), IVORY, 2, .4)]
    for i in range(3):
        a = i * 120 + 30; o.append(gold(tube([(.30, 0, 1.85), (.72, 0, 2.15), (.78, 0, 2.75), (.36, 0, 3.20), (.05, 0, 3.32)], [.055, .06, .055, .045, .03], seg=6, sub=3).rot(0, 0, a), i)); o.append(gold(horn([(.74, 0, 2.7), (1.0, 0, 2.95), (.95, 0, 3.35)], .05, seg=5).rot(0, 0, a), i))
    o.append(gold(hoop(.80, .03, .07, tilt=(0, 0, 0), at=(0, 0, 2.45), n=24), 5)); return o


def flame_core():
    """What burns in it. Kept apart so that it can go out."""
    return [lit(rock(.26, 3, 1.5, 2).move(0, 0, 2.55), BLUE), lit(rock(.13, 5, 1.7, 1).move(.05, .02, 2.98), '#c8f0ff')]


def column(seed, h, broken=True, r=.62):
    rnd = random.Random(seed); o = [pale(slab(1.15, 1.15, .4, seed).move(0, 0, .12), IVORY, seed, .3), pale(turn([(r * 1.35, 0), (r * 1.42, .16), (r * 1.15, .30), (r * 1.28, .42), (r * 1.02, .58)], 18), IVORY, seed, .4)]
    n = 18; z = .5; V = []; F = []; rows = int(h / .55)
    for i in range(rows + 1):
        t = i / rows
        for k in range(n): q = 6.283 * k / n; rr = r * (1 - .14 * t) * (1 if k % 2 else .90); top = z + h * t if i < rows or not broken else z + h + .7 * math.sin(q + seed) * fbm((k, seed, 0), .4, 2) * 2 + .5 * math.cos(q * 2 + seed); V.append((math.cos(q) * rr, math.sin(q) * rr, top))
    for i in range(rows): F += [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for k in range(n)]
    c = len(V); V.append((0, 0, z + h - (.25 if broken else 0))); F += [(rows * n + k, rows * n + (k + 1) % n, c) for k in range(n)]; p = Part(V, F); p.smooth = 34; o.append(pale(p, IVORY, seed, .45))
    for k in (.33, .70): o.append(gold(hoop(r * (1 - .14 * k) * 1.02, .035, .10, at=(0, 0, z + h * k), n=20), seed))
    if not broken: o += [pale(turn([(r * .9, 0), (r * 1.05, .1), (r * 1.0, .25), (r * 1.5, .62), (r * 1.5, .85)], 18).move(0, 0, z + h), IVORY, seed, .4), pale(box(r * 3.1, r * 3.1, .3, .1).move(0, 0, z + h + .85), IVORY, seed, .4)]
    else:
        for i in range(3): a = rnd.uniform(0, 6.28); d = rnd.uniform(1.1, 1.7); o.append(pale(rock(rnd.uniform(.18, .42), seed + i, .8, 2).move(math.cos(a) * d, math.sin(a) * d, .1), IVORY2, i, .4))
    return o


def fallen_column():
    o = []
    for i, (x, l) in enumerate(((-1.9, 1.5), (0, 1.7), (2.0, 1.3))):
        n = 16; V = []; F = []
        for t in (0, 1): V += [(math.cos(6.283 * k / n) * .6 * (1 if k % 2 else .9), math.sin(6.283 * k / n) * .6 * (1 if k % 2 else .9), t * l + .12 * math.sin(k * 2.1 + i)) for k in range(n)]
        F = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)] + [tuple(reversed(range(n))), tuple(range(n, 2 * n))]; p = Part(V, F); p.smooth = 30; o.append(pale(p.rot(0, 90, 0).move(x - l / 2, .1 * i, .42).rot(0, 0, (-9, 4, 14)[i], at=(x, 0, 0)), IVORY, i, .5))
    return o


def arch():
    """Two piers and most of what they used to carry. The missing stones have not finished falling."""
    o = []
    for s in (-1, 1):
        for i in range(8): o.append(pale(box(1.15 + .05 * (i % 2), 1.25, .74, .10).rough(.03, 2, i).rot(0, 0, s * 2 * (i % 3)).move(s * 2.6, 0, i * .75 - .1), IVORY if i % 2 else IVORY2, i + s, .45))
        o.append(gold(box(1.32, 1.42, .16, .2).move(s * 2.6, 0, 5.9), s))
    for i in range(13):
        a = R(14 * i + 6); x, z = -2.6 * math.cos(a), 6.1 + 2.6 * math.sin(a); f = 0
        if i in (8, 9): f = 1
        p = pale(box(.72, 1.15, .86, .10).rough(.03, 2, i).move(0, 0, -.43).rot(0, math.degrees(a) - 90, 0).move(x + f * .5, 0, z + f * (.9 + .4 * (i - 8))), IVORY, i, .45)
        if f: p.rot(12, 18, 9, at=(x, 0, z))
        o.append(p)
    return o


def monolith(seed):
    """A slab with writing on it that nobody was meant to be able to finish reading."""
    rnd = random.Random(seed); h = rnd.uniform(3.2, 4.6); o = [glass(blade([(-.4, .95, .30), (h * .5, .85, .27), (h * .9, .62, .20), (h, .30, .10, .12)]).rough(.03, 1.2, seed), seed)]
    for i in range(int(h / .42) - 2):
        z = .7 + .40 * i; n = rnd.randint(2, 4)
        for k in range(n): x = (-.45 + .9 * (k + .5) / n) * (1 - z / h * .35); o.append(gold(box(rnd.uniform(.06, .22), .03, rnd.uniform(.05, .20), .2).move(x, -.29 + .05 * z / h, z), k))
    for i in range(4): a = i * 1.6 + seed; o.append(pale(rock(rnd.uniform(.2, .4), i, .6, 2).move(math.cos(a) * .95, math.sin(a) * .7, .03), IVORY2, i, .4))
    return o


def choir(seed):
    """Kneeling, robed, hooded. The hoods have nothing in them and never did."""
    rnd = random.Random(seed); lean = rnd.uniform(6, 16)
    body = tube([(0, .25, -.1), (0, .2, .5), (0, .08, 1.15), (0, .0, 1.75), (0, -.05, 2.15), (0, -.12, 2.45)], [(.85, 1.0), (.80, .92), (.60, .62), (.56, .42), (.42, .34), (.24, .24)], seg=16, sub=3); body.warp(lambda v: np.array([v[0] * (1 + .07 * math.sin(math.atan2(v[1], v[0]) * 9) * max(0, 1 - v[2] / 2)), v[1] * (1 + .07 * math.sin(math.atan2(v[1], v[0]) * 9) * max(0, 1 - v[2] / 2)), v[2]]))
    o = [pale(body, IVORY, seed, .55)]
    hood = tube([(0, .10, 2.25), (0, .02, 2.55), (0, -.10, 2.85), (0, -.10, 3.12), (0, .02, 3.28)], [(.30, .30), (.36, .38), (.36, .40), (.24, .28), (.06, .06)], seg=14, sub=2); o.append(pale(hood, IVORY, seed + 1, .5)); o.append(glass(rock(.27, seed, 1.15, 2).move(0, -.33, 2.78), 1))
    o.append(pale(tube([(0, -.40, 3.02), (-.25, -.46, 2.80), (-.22, -.44, 2.52), (0, -.40, 2.40), (.22, -.44, 2.52), (.25, -.46, 2.80), (0, -.40, 3.02)], [.06] * 7, seg=6, sub=3), IVORY, 4, .3))
    for s in (-1, 1): o.append(pale(tube([(s * .50, 0, 2.05), (s * .62, -.35, 1.60), (s * .30, -.80, 1.72), (s * .05, -.92, 2.05)], [(.20, .20), (.20, .20), (.17, .15), (.07, .06)], seg=9, sub=3), IVORY, seed + 3, .5))
    if seed % 2: o.append(gold(hoop(.62, .05, .035, 25, 320, tilt=(82, 0, 40), at=(0, .16, 2.95), n=26), 3))
    for p in o: p.rot(lean * .5, rnd.uniform(-2, 2), 0)
    return o


def face_mesh(k=1.0, n=30, m=36):
    """A calm face as a height field over an oval: x across, z up, looking down -Y. Shared with the god."""
    g = lambda x, z, cx, cz, sx, sz: math.exp(-((x - cx) / sx) ** 2 - ((z - cz) / sz) ** 2); G = []
    for j in range(m + 1):
        v = -1 + 2 * j / m; row = []
        for i in range(n + 1):
            u = -1 + 2 * i / n; w = math.sqrt(max(0, 1 - v * v)) if v > 0 else (1 - abs(v) ** 2.3) ** .62; x = u * w * .74; z = v * 1.0; ax = abs(x)
            d = .52 * math.sqrt(max(0, 1 - u * u * .96)) * (.55 + .45 * w)
            d += .235 * g(x, z, 0, -.03, .085, .20) + .13 * g(x, z, 0, .20, .07, .20) + .055 * g(ax, z, .07, -.13, .05, .05)          # nose
            d += .07 * g(ax, z, .25, .30, .20, .055) - .115 * g(ax, z, .27, .13, .15, .085) + .075 * g(ax, z, .27, .125, .125, .05)       # brow, socket, lid
            d += .055 * g(ax, z, .32, -.14, .14, .14) - .03 * g(x, z, 0, -.25, .035, .05) + .078 * g(x, z, 0, -.335, .15, .030) + .085 * g(x, z, 0, -.415, .12, .036) - .07 * g(x, z, 0, -.372, .17, .013)
            d += .075 * g(x, z, 0, -.66, .14, .12) - .03 * g(x, z, 0, -.52, .16, .05); row.append((x * k, -d * k, z * k))
        G.append(row)
    return G


def fallen_face():
    """The head of a statue nobody could have finished in one lifetime, lying on its cheek."""
    G = face_mesh(4.4, 34, 40); p = thicken(G, .5); p.smooth = 60; o = [pale(p, IVORY, 2, .5)]; rnd = random.Random(4)
    back = rock(3.5, 9, 1.18, 3).move(0, 1.0, .2); back.V[:, 1] = np.maximum(back.V[:, 1], -.4); o.append(pale(back, IVORY2, 5, .6))
    for i in range(11): a = R(200 + i * 14); o.append(gold(horn([(3.15 * math.cos(a), .2, -3.9 * math.sin(a) * .9), (3.6 * math.cos(a), .1, -4.6 * math.sin(a) * .95), (3.9 * math.cos(a), .2, -5.6 * math.sin(a))], .22, seg=5, sub=2), i))
    crack = [(-.6, 2.9), (-.25, 1.7), (-.7, .6), (.2, -.5), (-.1, -1.6)]
    for i in range(4): a, b = crack[i], crack[i + 1]; q = tube([(a[0], -3.25 - .3 * (i == 1), a[1]), ((a[0] + b[0]) / 2 + .2, -3.3, (a[1] + b[1]) / 2), (b[0], -3.2, b[1])], [.05, .10, .05], seg=5, sub=2); o.append(glass(q, i))
    for q in o: q.rot(24, -68, 18).move(0, 0, 1.6)
    for i in range(20): a = rnd.uniform(0, 6.28); d = rnd.uniform(4.2, 6.2); o.append(pale(rock(rnd.uniform(.25, .8), i, .6, 2).move(math.cos(a) * d, math.sin(a) * d, -.05), IVORY2, i, .4))
    return o


def hand_parts(col=IVORY, curl=0.0, spread=1.0, paint=None):
    """A colossal left hand, palm toward -Y, wrist at the origin, reaching up. curl 0 open .. 1 shut."""
    P = paint or (lambda p, i: pale(p, col, i, .5)); o = [P(tube([(0, .1, -2.6), (0, .05, -.9), (0, 0, 0), (.05, -.02, 1.1), (.08, -.05, 2.1), (.05, -.1, 2.7)], [(.95, .80), (.85, .66), (.92, .55), (1.28, .52), (1.42, .46), (1.25, .36)], seg=16, sub=3).rough(.05, .9, 2), 1)]
    for f, (x, l, a) in enumerate(((-1.12, .82, 11), (-.38, 1.02, 3), (.38, 1.0, -4), (1.10, .86, -12))):
        c = R(16 + 66 * curl); d = R(8 + 4 * f); p = np.array([x, -.10, 2.5]); Q = [p.copy()]; ang = 0
        for s in (1.55, 1.15, .85): ang += c * (1 if s < 1.5 else .85); step = np.array([math.sin(R(-a * spread)) * math.cos(ang), -math.sin(ang), math.cos(ang)]) * s * l; p = p + step; Q.append(p.copy())
        o.append(P(tube([tuple(q) for q in Q], [(.40, .36), (.34, .32), (.29, .27), (.17, .16)], seg=10, sub=4), f + 2))
        for q in Q[1:3]: o.append(P(rock(.38 - .02 * f, f, .8, 2).move(q[0], q[1] + .08, q[2]), f + 7))
    c = R(20 + 50 * curl); o.append(P(tube([(1.0, -.15, .45), (1.75, -.45, 1.15), (2.15 - .9 * curl, -.80 - .9 * curl, 1.95), (2.15 - 1.5 * curl, -1.1 - 1.2 * curl, 2.75 - .5 * curl)], [(.52, .46), (.44, .40), (.34, .31), (.17, .16)], seg=10, sub=4), 9)); return o


def stone_hand():
    o = [p.scale(1.35).rot(-14, 6, 0).move(0, 0, 1.2) for p in hand_parts(curl=.28)]; rnd = random.Random(8)
    o.append(gold(hoop(1.32, .14, .34, tilt=(-14, 6, 0), at=(0, .1, .35), n=28), 2)); o.append(gold(hoop(.62, .09, .14, tilt=(20, 4, 0), at=(-.50, -.95, 5.55), n=18), 2))
    for i in range(16): a = i * .3927; d = rnd.uniform(1.9, 2.9); o.append(pale(slab(rnd.uniform(.6, 1.0), rnd.uniform(.5, .8), .4, i).rot(0, rnd.uniform(24, 58), 0).rot(0, 0, math.degrees(a) + 180).move(math.cos(a) * d, math.sin(a) * d, .25), IVORY if i % 2 else IVORY2, i, .4))
    return o


def orrery_base():
    o = [pale(turn([(4.2, -.4), (4.2, .25), (3.7, .30), (3.7, .60), (3.1, .66), (3.1, .95), (.2, 1.0)], 28), IVORY, 1, .35)]
    for i in range(3): a = i * 120; o.append(gold(tube([(2.9, 0, .8), (3.9, 0, 3.0), (3.6, 0, 5.6), (2.6, 0, 6.8)], [(.26, .20), (.22, .18), (.18, .15), (.10, .10)], seg=7, sub=3).rot(0, 0, a), i)); o.append(pale(box(1.0, 1.2, .8, .15).move(2.9, 0, .8).rot(0, 0, a), IVORY2, i, .4))
    for i in range(24): a = i * 15; o.append(gold(box(.5 if i % 6 == 0 else .25, .06, .05, .2).move(3.4, 0, .62).rot(0, 0, a), i))
    return o


def orrery_ring(k):
    """One of the turning rings, centred on its own middle."""
    r = (3.5, 2.75, 2.0)[k]; o = [gold(hoop(r, .10, .26, n=56), k)]
    for i in range(24): o.append(gold(box(.16, .05, .34 if i % 4 == 0 else .18, .2).move(r, 0, -.12).rot(0, 0, i * 15), i))
    for i, (a, s) in enumerate(((20, .42), (150, .26), (265, .33))[:3 - k // 2]): c, q = math.cos(R(a + 40 * k)), math.sin(R(a + 40 * k)); o.append(pale(rock(s, i + k, 1, 2).move(c * r, q * r, 0), (IVORY, '#5a4a9a', '#3a7a8a')[(i + k) % 3], i, .3)); o.append(gold(hoop(s * 1.5, .03, .03, tilt=(30, 20, 0), at=(c * r, q * r, 0), n=16), i))
    return o


def last_bell():
    """The bell under which the thing was put. It hangs mouth upward and nothing holds it."""
    o = [p.rot(180, 0, 0).move(0, 0, 9.5) for p in bellshape(3.4, 5.6, 34, '#8a6c3e', '#2a2230', 3)]
    for i in range(8): a = i * 45; o.append(gold(tube([(3.55, 0, 9.4), (4.1, 0, 9.9), (4.0, 0, 10.7)], [.16, .13, .04], seg=6, sub=2).rot(0, 0, a), i))
    for i in range(9): a = R(i * 40); o.append(glass(blade([(0, .30, .1), (1.2, .22, .08), (2.4 + .5 * (i % 3), .02, .01, .2)]).rot(0, 24, 0).rot(0, 0, i * 40).move(2.0 * math.cos(a), 2.0 * math.sin(a), 8.8), i))
    for i in range(4): a = R(i * 90 + 45); [o.append(q) for q in chain((1.9 * math.cos(a), 1.9 * math.sin(a), 5.0), (4.6 * math.cos(a), 4.6 * math.sin(a), .2), .9, i, .14)]; o.append(pale(slab(.9, .9, .7, i).move(4.6 * math.cos(a), 4.6 * math.sin(a), .35), IVORY, i, .4))
    o.append(gold(horn([(0, 0, 4.0), (0, 0, 2.6), (.1, 0, 1.3)], .42, seg=7), 5)); return o


def stair():
    """Steps, in the order in which they were climbed, with nothing under them."""
    o = []; rnd = random.Random(6)
    for i in range(9): o.append(pale(box(4.6 - .1 * (i % 3), 1.25, .42, .10).rough(.03, 1.5, i).rot(rnd.uniform(-2, 2), rnd.uniform(-2, 2), rnd.uniform(-3, 3)).move(rnd.uniform(-.12, .12), -i * 1.05, -i * .62 - .42), IVORY if i % 2 else IVORY2, i, .4)); o.append(pale(rock(.7 + .2 * (i % 3), i, 1.3, 2).move(rnd.uniform(-1, 1), -i * 1.05, -i * .62 - 1.0), '#5a5170', i, .8))
    return o


def crystal(seed, n, h):
    rnd = random.Random(seed); o = []
    for i in range(n):
        s = 1 if i == 0 else rnd.uniform(.3, .75); a = rnd.uniform(0, 6.28); d = 0 if i == 0 else rnd.uniform(.3, .8) * h * .22; l = lathe([(.09 * h * s, -.3), (.13 * h * s, h * s * .35), (.11 * h * s, h * s * .72), (.005, h * s)], seg=6); l.smooth = 8
        o.append(glass(l.rot(rnd.uniform(4, 26) * (i > 0) + 3, 0, 0).rot(0, 0, math.degrees(a) + 90).move(math.cos(a) * d, math.sin(a) * d, 0), seed + i, '#7a5ae0' if i % 2 else '#3a8ab0'))
    for i in range(4): a = i * 1.5; o.append(pale(rock(.18 + .06 * (i % 3), i, .6, 1).move(math.cos(a) * h * .24, math.sin(a) * h * .24, .02), IVORY2, i, .4))
    return o


def halo_shard():
    """A length of some enormous ring, stuck in the floor where it landed."""
    o = [gold(hoop(6.0, .34, .62, 8, 108, tilt=(90, 0, 0), at=(-1.5, 0, -1.4), n=22), 3)]
    for i in range(7): a = R(18 + 13 * i); o.append(gold(horn([(-1.5 + 6.3 * math.cos(a), 0, -1.4 + 6.3 * math.sin(a)), (-1.5 + 7.1 * math.cos(a), 0, -1.4 + 7.1 * math.sin(a)), (-1.5 + (7.9 + .7 * (i % 2)) * math.cos(a + .03), 0, -1.4 + (7.9 + .7 * (i % 2)) * math.sin(a + .03))], .20, seg=5, sub=1), i))
    for i in range(7): a = i * .9; o.append(pale(slab(.7, .6, .35, i).rot(0, 30, 0).rot(0, 0, i * 51).move(4.4 + 1.0 * math.cos(a), 1.0 * math.sin(a), .12), IVORY2, i, .4))
    return o


def altar():
    o = [pale(box(2.6, 1.3, .3, .1).move(0, 0, 0), IVORY, 1, .4), pale(box(2.0, .9, .8, .06).move(0, 0, .28), IVORY2, 2, .5), pale(box(2.4, 1.2, .22, .12).move(0, 0, 1.05), IVORY, 3, .35)]
    for i in range(7): x = -1.0 + .33 * i; h = .18 + .16 * ((i * 5) % 3); o.append(tube([(x, .1 * (i % 2), 1.26), (x, .1 * (i % 2), 1.27 + h)], [.055, .045], seg=6, sub=1).paint('#cfc6b0', BONE)); o.append(lit(rock(.035, i, 1.9, 1).move(x, .1 * (i % 2), 1.34 + h), '#ffc060'))
    o.append(gold(turn([(.05, 1.27), (.2, 1.30), (.28, 1.45), (.25, 1.46), (.1, 1.33)], 12), 1)); return o


def wedge(seed):
    """Broken pavement tipped on edge: what the map's rim is made of."""
    rnd = random.Random(seed); o = []
    for i in range(7): o.append(pale(slab(rnd.uniform(1.5, 2.6), rnd.uniform(1.3, 2.0), .75, seed * 5 + i).rot(rnd.uniform(-34, 34), rnd.uniform(-40, 40), rnd.uniform(0, 360)).move(-5 + 1.7 * i, rnd.uniform(-.6, .8), rnd.uniform(.1, 1.3)), IVORY if i % 2 else IVORY2, i, .5))
    for i in range(5): o.append(glass(blade([(-.3, .4, .25), (1.2, .4, .25), (rnd.uniform(2.2, 4.0), .03, .02, .2)]).rot(rnd.uniform(-14, 14), rnd.uniform(-14, 14), i * 50).move(-4 + 2 * i, .6, 0), i))
    return o


def lily(seed, tall=1.0):
    """The only thing that grows here. It opens toward whatever is below."""
    rnd = random.Random(seed); V = []; F = []; C = []
    def tri(a, b, c, k): i = len(V); V.extend([a, b, c]); F.append((i, i + 1, i + 2)); C.extend([k] * 3)
    for i in range(5):
        a = rnd.uniform(0, 6.28); d = rnd.uniform(.05, .34); x, y = math.cos(a) * d, math.sin(a) * d; h = tall * rnd.uniform(.25, .62); w = .012; tri(np.array([x - w, y, 0]), np.array([x + w, y, 0]), np.array([x, y, h]), 0)
        for k in range(5): q = k * 1.2566 + a; s = .085; tri(np.array([x, y, h - .02]), np.array([x + math.cos(q - .4) * s, y + math.sin(q - .4) * s, h + .045]), np.array([x + math.cos(q + .4) * s, y + math.sin(q + .4) * s, h + .045]), 1)
    p = Part(V, F); c0, c1 = hexc('#2a4a5a'), hexc('#c8bfe8'); at = {tuple(np.round(v, 5)): C[i] for i, v in enumerate(V)}; p.paint('#ffffff', CLOTH, wear=0); p.color = lambda v, n: c1 if at.get(tuple(np.round(v, 5)), 0) else c0; return [p]


def chips(seed):
    rnd = random.Random(seed); return [pale(slab(rnd.uniform(.08, .22), rnd.uniform(.06, .18), .08, seed + i).rot(rnd.uniform(-20, 20), rnd.uniform(-20, 20), i * 40).move(math.cos(i) * rnd.uniform(.1, .55), math.sin(i) * rnd.uniform(.1, .55), .05), IVORY if i % 2 else IVORY2, i, .4) for i in range(6)]


KIT = dict(pylon=pylon, vigil=flame_core, column_a=lambda: column(1, 5.2), column_b=lambda: column(2, 2.4), column_c=lambda: column(3, 7.4, False), fallen=fallen_column, arch=arch, mono_a=lambda: monolith(1), mono_b=lambda: monolith(6), choir_a=lambda: choir(1), choir_b=lambda: choir(2),
    face=fallen_face, hand=stone_hand, orrery=orrery_base, ring_0=lambda: orrery_ring(0), ring_1=lambda: orrery_ring(1), ring_2=lambda: orrery_ring(2), last_bell=last_bell, stair=stair, crystal_a=lambda: crystal(3, 7, 3.4), crystal_b=lambda: crystal(8, 6, 1.9), halo=halo_shard, altar=altar,
    wedge_a=lambda: wedge(1), wedge_b=lambda: wedge(4), isle_a=lambda: isle(1, 5.5, 8), isle_b=lambda: isle(4, 3.2, 5), rock_a=lambda: [pale(slab(1.5, 1.1, .7, 5).rot(8, 12, 0).move(0, 0, .45), IVORY, 1, .4), pale(slab(1.0, .9, .6, 9).rot(-14, 22, 40).move(.5, .3, .85), IVORY2, 2, .4)],
    rock_b=lambda: [pale(slab(.7, .6, .4, 7).rot(10, -8, 0).move(0, 0, .2), IVORY2, 3, .4)], lily_a=lambda: lily(1), lily_b=lambda: lily(5, .7), chips=lambda: chips(3), shard=lambda: [pale(slab(.8, .65, .5, 11), IVORY, 1, .5), pale(rock(.5, 4, 1.3, 1).move(0, 0, -.6), '#5a5170', 2, .8)],
    palm=lambda: hand_parts(curl=.10, paint=lambda p, i: godskin(p, i)), claw=lambda: hand_parts(curl=.55, paint=lambda p, i: godskin(p, i)))


def godskin(p, seed=0, lo='#0d0a1c', hi='#3a2f6a', keep=.24):
    """The god's flesh: night, with a skin of porcelain left on it here and there."""
    a, b, c = hexc(lo), hexc(hi), hexc('#cfc4d8')
    def f(v, n):
        k = fbm(v, .55, seed * .3 + 2); q = max(0, min(1, (k - keep) * 14)); return (a + (b - a) * max(0, .3 + .5 * fbm(v, 1.7, seed))) * (1 - q) + c * (.75 + .4 * fbm(v, 1.2, 3)) * q
    p.paint('#ffffff', FLESH, wear=.12); p.color = f; return p


BIG = dict(face=2.5, hand=1.6, orrery=1.5, last_bell=2.5, arch=1.4, halo=1.4, isle_a=2, isle_b=1.4, wedge_a=1.5, wedge_b=1.5, stair=1.4, palm=1.2, claw=1.2)
SOFT = ('lily', 'chips', 'vigil', 'ring', 'shard', 'palm', 'claw')

if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; out, prev = a[0], a[1]; names = a[2:] or list(KIT)
    d = os.path.join(out, 'environments/ancient_abyss'); os.makedirs(d, exist_ok=True)
    for n in names:
        reset(); parts = [p for p in KIT[n]() if p is not None]; big = BIG.get(n, .7); soft = n.startswith(SOFT)
        ob, V, own = build_mesh(n, parts, ao_dist=big, grime_h=0 if soft or n.startswith(('isle', 'stair')) else min(.7, big * .5), grime='#241d36', ao_strength=.35 if soft else .8, uvscale=.25 if not soft else .6)
        export(os.path.join(d, n + '.glb'), False); print('MODEL', n, 'tris', ob['tris'], flush=True)
        if prev != '-': preview(os.path.join(prev, 'aenv_' + n + '.png'), [ob], (400, 400))
