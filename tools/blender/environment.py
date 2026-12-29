"""Forgotten Kingdom ruin kit. Every object is laid stone by stone, then broken. Run like characters.py."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from charlib import *

ST, ST2, DK, MOSS, IRON, GOLD = '#77797a', '#8a857a', '#4d5158', '#565f3c', '#3a3b40', '#9b7d42'


def stone(p, c=ST, moss=.35, seed=0):
    base = hexc(c); m = hexc(MOSS)
    def f(v, n):
        k = max(0, min(1, (fbm(v, .9, seed) + n[2] * .55 - .28) * 2.4)) * moss; b = base * (1 + .30 * fbm(v, .7, seed + 5))
        return b * (1 - k) + m * k
    p.paint('#ffffff', STONE, wear=.28); p.color = f; return p


def pointed(x, w, h, rise):
    """Height of a pointed-arch opening of half-width w, springing at h, at offset x; -1 outside."""
    x = abs(x)
    if x > w: return -1
    r = (w * w + rise * rise) / (2 * w); return h + math.sqrt(max(0, r * r - (x + r - w) ** 2))


def masonry(w, h, d, opening=None, top=None, seed=0, bh=.55, bl=1.15, jit=.035, c=ST, moss=.35):
    """Coursed wall in XZ, centred on x. opening(x)->height of void, or tuple(lo,hi); top(x)->broken height."""
    rnd = random.Random(seed); out = []; z = -.15; row = 0
    while z < h:
        hh = bh * rnd.uniform(.88, 1.12); x = -w / 2 - (row % 2) * bl * .5
        while x < w / 2:
            l = bl * rnd.uniform(.75, 1.25); a, b = max(x, -w / 2), min(x + l, w / 2); x += l
            if b - a < .18: continue
            cx, cz = (a + b) / 2, z + hh / 2
            if top and cz > top(cx) + rnd.uniform(-.25, .15): continue
            segs = [(a, b)]
            if opening:
                ns = []
                for s0, s1 in segs:
                    n = 6; run = None
                    for i in range(n):
                        q0, q1 = s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n; o = opening((q0 + q1) / 2); lo, hi = o if isinstance(o, tuple) else (-9, o); free = not (lo < cz < hi)
                        if free: run = (run[0], q1) if run else (q0, q1)
                        elif run: ns.append(run); run = None
                    if run: ns.append(run)
                segs = ns
            for a, b in segs:
                if b - a < .12: continue
                p = box(b - a - .02, d * rnd.uniform(.94, 1.06), hh - .02, .10); j = jit
                p.rot(rnd.uniform(-1, 1) * 40 * j, rnd.uniform(-1, 1) * 40 * j, rnd.uniform(-1, 1) * 50 * j).move((a + b) / 2, rnd.uniform(-j, j) * 1.5, z)
                p.rough(.025, 2.2, rnd.random() * 9); out.append(stone(p, rnd.choice((c, c, ST2 if c == ST else c)), moss, rnd.random() * 3))
        z += hh; row += 1
    return out


def voussoirs(w, h, rise, d, t=.55, n=8, seed=0, keep=lambda i, s: True, c=ST2):
    out = []; r = (w * w + rise * rise) / (2 * w); amax = math.atan2(rise, r - w); rnd = random.Random(seed)
    for s in (1, -1):
        for i in range(n):
            if not keep(i, s): continue
            a = amax * (i + .5) / n; cx = -(r - w) + (r + t / 2) * math.cos(a); cz = h + (r + t / 2) * math.sin(a); L_ = amax * (r + t) / n
            p = box(t, d, L_ - .03, .10).move(0, 0, -L_ / 2).rot(0, -math.degrees(a), 0).rough(.02, 2.5, i).move(cx, rnd.uniform(-.03, .03), cz)
            if s < 0: p = p.scale(-1, 1, 1); p.F = [tuple(reversed(f)) for f in p.F]
            out.append(stone(p, c, .3, i))
    return out


def column(h, r, seed=0, broken=False, c=ST2):
    out = [stone(tube([(0, 0, -.1), (0, 0, .25), (0, 0, .30), (0, 0, .5)], [(r * 1.75, r * 1.75), (r * 1.75, r * 1.75), (r * 1.55, r * 1.55), (r * 1.3, r * 1.3)], seg=8, sub=1, phase=.5).rough(.03, 2, seed), c)]
    n = max(3, int(h / 1.1)); z = .5
    for i in range(n):
        hh = (h - .5) / n; k = 16; prof = [(z + .02, .97), (z + .06, 1), (z + hh - .06, 1), (z + hh - .02, .97)]
        if broken and i == n - 1: prof = [(z, 1), (z + hh * .5, 1)]
        V = []; F = []
        for (zz, m) in prof:
            for j in range(k): a = 2 * math.pi * j / k; rr = r * m * (1.06 if j % 2 else .90); V.append((rr * math.cos(a), rr * math.sin(a), zz))
        for q in range(len(prof) - 1):
            for j in range(k): j2 = (j + 1) % k; F.append((q * k + j, q * k + j2, (q + 1) * k + j2, (q + 1) * k + j))
        F.append(tuple(reversed(range(k)))); F.append(tuple((len(prof) - 1) * k + j for j in range(k)))
        p = Part(V, F); p.smooth = 30
        if broken and i == n - 1: p.warp(lambda v: v + np.array([0, 0, (.5 * v[0] / r + .3 * math.sin(v[1] * 9)) * hh * .7 if v[2] > z + .1 else 0]))
        p.rough(.03, 2.5, seed + i).rot(0, 0, 9 * i); out.append(stone(p, c, .3, seed + i)); z += hh
    if not broken:
        out.append(stone(tube([(0, 0, h), (0, 0, h + .2), (0, 0, h + .55), (0, 0, h + .75)], [(r * 1.05, r * 1.05), (r * 1.2, r * 1.2), (r * 1.8, r * 1.8), (r * 1.85, r * 1.85)], seg=8, sub=1, phase=.5).rough(.02, 3, seed), c))
        for j in range(8): a = j * math.pi / 4; out.append(stone(horn([(r * 1.05 * math.cos(a), r * 1.05 * math.sin(a), h + .02), (r * 1.5 * math.cos(a), r * 1.5 * math.sin(a), h + .28), (r * 1.95 * math.cos(a), r * 1.95 * math.sin(a), h + .40)], .12, seg=5), c, 0))
    return out


def rubble(n, r, seed, big=.5):
    rnd = random.Random(seed); out = []
    for i in range(n):
        a = rnd.uniform(0, 6.28); d = r * rnd.random() ** .7; s = big * rnd.uniform(.35, 1.1) * (1.2 - d / r * .6); h = max(0, (1 - d / r)) * r * .32
        p = (box(s * rnd.uniform(.9, 1.6), s, s * .8, .14).rough(.05, 2, i) if rnd.random() < .6 else rock(s * .6, i + seed, .8, 1)).rot(rnd.uniform(-40, 40), rnd.uniform(-40, 40), rnd.uniform(0, 360)).move(d * math.cos(a), d * math.sin(a), h * rnd.random())
        out.append(stone(p, rnd.choice((ST, ST2, DK)), .5, i))
    return out


def tree(seed, h=7, spread=1.0):
    rnd = random.Random(seed); out = []; bark = '#3a322d'
    def br(p, d, l, r, dep):
        pts = [np.array(p, float)]; q = np.array(d, float)
        for i in range(4): q = q + np.array([rnd.uniform(-.38, .38), rnd.uniform(-.38, .38), rnd.uniform(-.12, .22)]); q /= np.linalg.norm(q); pts.append(pts[-1] + q * l / 4)
        out.append(tube(pts, [r, r * .82, r * .62, r * .45, r * .26 if dep < 3 else .01], seg=(9, 7, 5, 4)[min(dep, 3)], sub=(3, 2, 1, 1)[min(dep, 3)]).rough(r * .22, 2.5 / max(r * 3, .2), seed + dep).paint(bark, WOOD))
        if dep >= 3: return
        for i in range((5, 4, 3)[dep]):
            k = rnd.randint(2, 4) if dep else rnd.randint(2, 4); a = rnd.uniform(0, 6.28); e = q * .5 + np.array([math.cos(a), math.sin(a), rnd.uniform(-.1, .55)]) * spread; br(pts[k], e / np.linalg.norm(e), l * rnd.uniform(.45, .68), r * (.55, .5, .5)[dep] * (1.1 - .12 * k), dep + 1)
    br((0, 0, -.3), (.10, .05, 1), h * .62, h * .062, 0)
    for i in range(7): a = i * .9 + rnd.random(); L_ = rnd.uniform(.9, 1.9); c, s = math.cos(a), math.sin(a); out.append(tube([(0, 0, .65), (c * .45, s * .45, .22), (c * L_ * .8, s * L_ * .8, .06), (c * L_ * 1.3, s * L_ * 1.3, -.15)], [h * .042, h * .034, h * .02, .02], seg=6, sub=2).rough(.04, 3, i).paint(bark, WOOD))
    return out


def saint(broken=False, H=5.0):
    """A hooded mourner leaning on a sword: the kingdom's grave-saints line every road."""
    k = H / 2.2; out = [stone(box(1.9, 1.9, .45, .1).rough(.03, 2), DK), stone(box(1.5, 1.5, .75, .08).move(0, 0, .42).rough(.03, 2, 3), ST)]; B = []
    B.append(cloth(lambda u, v: ((.17 + .20 * v + .02 * math.sin(u * 6.283 * 9) * v) * math.cos(6.283 * u), (.15 + .19 * v + .02 * math.sin(u * 6.283 * 9) * v) * math.sin(6.283 * u) + .03 * v, 1.55 - 1.55 * v), 36, 9, thick=.03, tatter=0))
    B.append(tube([(0, 0, .2), (0, 0, 1.0), (0, 0, 1.5)], [.28, .2, .16], seg=10))
    if not broken:
        B.append(tube([(-.34, 0, 1.30), (-.24, 0, 1.50), (0, .01, 1.60), (.24, 0, 1.50), (.34, 0, 1.30)], [(.10, .12), (.13, .15), (.13, .15), (.13, .15), (.10, .12)], seg=9, ref=(0, 0, 1)))
        B.append(shell([(0, .04, 2.02), (0, .0, 1.93), (0, -.06, 1.78), (0, -.03, 1.60)], [(.02, .03), (.12, .15), (.155, .19), (.17, .17)], -58, 238, seg=14, thick=.045)); B.append(tube([(0, -.03, 1.62), (0, -.06, 1.76), (0, -.03, 1.90)], [(.09, .09), (.095, .10), (.04, .04)], seg=8))
    else: B.append(rock(.20, 5, .5, 1).move(0, 0, 1.5))
    for s in (1, -1): B.append(tube([(.33 * s, 0, 1.36), (.36 * s, -.10, 1.10), (.05 * s, -.34, 1.05)], [(.09, .11), (.12, .13), (.06, .06)], seg=8, sub=3))
    B.append(blade([(0, .045, .015), (.9, .055, .016), (.95, .055, .016)]).move(0, -.36, .02)); B.append(tube([(-.18, -.36, .95), (0, -.36, .93), (.18, -.36, .95)], [.025, .035, .025], seg=6)); B.append(tube([(0, -.36, .94), (0, -.36, 1.15)], [.025, .035], seg=6, sub=1))
    for p in B: out.append(stone(p.scale(k).rough(.02, 1.6, 2).move(0, 0, 1.15), ST2, .3, 2))
    if broken: out.append(stone(shell([(0, .04, 2.02), (0, .0, 1.93), (0, -.06, 1.78), (0, -.03, 1.60)], [(.02, .03), (.12, .15), (.155, .19), (.17, .17)], -58, 238, seg=14, thick=.05).move(0, 0, -1.8).scale(k).rot(80, 20, 0).move(1.7, -1.2, .35), ST2))
    return out


def grave(kind, seed):
    if kind == 0: prof = [(.42, 0), (.42, .7), (.36, 1.0), (.20, 1.22), (.01, 1.30)]
    elif kind == 1: prof = [(.34, 0), (.36, .9), (.46, .95), (.44, 1.12), (.01, 1.45)]
    V = []
    if kind == 2:
        out = [stone(box(.24, .22, 1.75, .12).rough(.02, 3, seed), ST2), stone(box(.95, .20, .24, .12).move(0, 0, 1.12).rough(.02, 3, seed), ST2)]
        out.append(stone(tube([(.33 * math.cos(a), 0, 1.24 + .33 * math.sin(a)) for a in [i * .3927 for i in range(17)]], [.05] * 17, seg=5, sub=1), ST2))
    else:
        g = [[(x * (1 - 2 * j / 6), 0, z) for j in range(7)] for x, z in prof]; out = [stone(thicken(g, .20).rough(.02, 3, seed), (ST, ST2)[seed % 2], .6, seed)]
        out.append(stone(tube([(0, -.13, .45), (0, -.13, 1.0)], [.03, .03], seg=5, sub=1), DK)); out.append(stone(tube([(-.17, -.13, .82), (.17, -.13, .82)], [.03, .03], seg=5, sub=1), DK))
    out.append(stone(box(1.1, .5, .22, .15).move(0, 0, -.06).rough(.03, 3), DK)); return out


def sword_grave():
    o = [blade([(-.3, .07, .02), (.9, .085, .022), (1.35, .09, .022)]).paint('#6d6a66', METAL), tube([(-.32, 0, 1.46), (0, 0, 1.36), (.32, 0, 1.46)], [.03, .055, .03], seg=6).paint(GOLD, METAL), lathe([(.03, 1.38), (.032, 1.72), (.06, 1.76), (.02, 1.84)], seg=7).paint('#3d2c22', WOOD), cloth(lambda u, v: (.05 - .30 * v + .1 * u, .04 + .10 * u, 1.42 - .7 * v), 4, 5, tatter=.6, seed=3).paint('#6d1f2a', CLOTH)]
    return [p.rot(6, 9, 0) for p in o] + rubble(6, .5, 3, .25)


def brazier():
    o = [lathe([(.10, 1.18), (.34, 1.25), (.52, 1.42), (.58, 1.60), (.52, 1.60), (.30, 1.42)], seg=12).paint(IRON, METAL)]
    for i in range(3): a = i * 2.094; c, s = math.cos(a), math.sin(a); o.append(tube([(.50 * c, .50 * s, 0), (.12 * c, .12 * s, .75), (.38 * c, .38 * s, 1.35)], [.035, .045, .03], seg=5, sub=3).paint(IRON, METAL))
    for i in range(6): a = i * 1.047; o.append(horn([(.55 * math.cos(a), .55 * math.sin(a), 1.55), (.66 * math.cos(a), .66 * math.sin(a), 1.68), (.62 * math.cos(a), .62 * math.sin(a), 1.86)], .035, seg=5).paint(IRON, METAL))
    for i in range(7): a = i * .9; o.append(rock(.13, i, .8, 1).move(.24 * math.cos(a), .24 * math.sin(a), 1.52).paint('#ff7a22' if i % 2 else '#7a2a10', GLOW))
    return o


def bell():
    """The Ninth Bell: fell the night the king would not die."""
    p = lathe([(1.55, 0), (1.62, .12), (1.45, .35), (1.18, .9), (1.02, 1.6), (.90, 2.2), (.62, 2.55), (.12, 2.65)], seg=26); i = lathe([(1.45, .02), (1.30, .35), (1.05, .9), (.88, 1.6), (.6, 2.3), (.05, 2.4)], seg=26); i.F = [tuple(reversed(f)) for f in i.F]
    o = [p.rough(.03, 1.5), i.rough(.02, 1.5)]
    for z, r in ((.42, 1.42), (1.5, 1.06), (2.05, .955)): o.append(tube([(r * math.cos(a), r * math.sin(a), z) for a in [k * 6.2832 / 26 for k in range(27)]], [.05] * 27, seg=5, sub=1))
    o.append(tube([(-.25, 0, 2.6), (-.28, 0, 2.95), (0, 0, 3.12), (.28, 0, 2.95), (.25, 0, 2.6)], [.09, .10, .11, .10, .09], seg=7))
    gr = hexc('#4f7565'); br = hexc('#7d6236')
    for q in o:
        q.paint('#ffffff', METAL, wear=.4); q.color = lambda v, n: br + (gr - br) * max(0, min(1, .5 + 1.6 * fbm(v, 1.1, 4)))
        q.scale(1.35).rot(64, 0, 20).move(0, 0, 1.55)
    return o + rubble(16, 3.4, 8, .55)


def fence():
    o = []
    for i in range(9): x = -1.6 + i * .4; h = 1.5 + .1 * math.sin(i * 7); t = (i * 37 % 11 - 5) * .9; o.append(tube([(x, 0, -.1), (x + t * .01, 0, h * .6), (x + t * .02, t * .008, h)], [.024, .022, .02], seg=5, sub=1).paint(IRON, METAL)); o.append(blade([(h - .02, .012, .012), (h + .07, .055, .018), (h + .26, .002, .002)]).move(x + t * .02, t * .008, 0).paint(IRON, METAL))
    for z in (.35, 1.2): o.append(tube([(-1.7, 0, z), (0, .02, z - .03), (1.7, 0, z)], [.028] * 3, seg=5).paint(IRON, METAL))
    return o


def grass(seed, tall=1.0):
    rnd = random.Random(seed); o = []
    for i in range(11):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0, .22); h = tall * rnd.uniform(.35, .8); l = rnd.uniform(.1, .32) * tall; c, s = math.cos(a), math.sin(a); w = rnd.uniform(.014, .026); x, y = r * c, r * s; px, py = -s * w, c * w
        P = [(x, y, 0), (x + c * l * .3, y + s * l * .3, h * .55), (x + c * l, y + s * l, h)]
        V = [(P[0][0] - px, P[0][1] - py, 0), (P[0][0] + px, P[0][1] + py, 0), (P[1][0] - px * .8, P[1][1] - py * .8, P[1][2]), (P[1][0] + px * .8, P[1][1] + py * .8, P[1][2]), P[2]]
        q = Part(V, [(0, 1, 3, 2), (2, 3, 4)]); cc = hexc(rnd.choice(('#6b6a45', '#54603f', '#8a7c50'))); q.paint('#ffffff', CLOTH, wear=0); q.color = lambda v, n, cc=cc: cc * (.35 + .9 * v[2] / h); o.append(q)
    return o


def bones_pile():
    o = []; rnd = random.Random(3)
    for i in range(12): a = rnd.uniform(0, 6.28); d = rnd.uniform(0, .7); l = rnd.uniform(.2, .45); o.append(tube([(0, 0, 0), (0, 0, l * .15), (0, 0, l * .85), (0, 0, l)], [.045, .022, .022, .045], seg=5, sub=1).rot(90 + rnd.uniform(-15, 15), 0, rnd.uniform(0, 360)).move(d * math.cos(a), d * math.sin(a), .06 + rnd.random() * .12).paint('#b3a684', BONE))
    for i in range(4): a = i * 1.7; o.append(tube([(0, -.05, -.05), (0, -.02, .02), (0, .01, .10), (0, .01, .16)], [(.045, .045), (.075, .085), (.085, .10), (.02, .03)], seg=8, sub=1).scale(1.3).rot(rnd.uniform(-60, 20), 0, i * 80).move(.45 * math.cos(a), .45 * math.sin(a), .14).paint('#c4b793', BONE))
    return o


def throne():
    o = []
    for i, (w, z) in enumerate(((9.5, 0), (7.6, .3), (5.8, .6))): o += [stone(tube([(0, 0, z - .1), (0, 0, z + .26), (0, 0, z + .3)], [(w / 2, w / 2), (w / 2, w / 2), (w / 2 - .06, w / 2 - .06)], seg=20, sub=1).rough(.05, 1.2, i), (DK, ST, ST2)[i], .5, i)]
    o += [stone(box(2.6, 1.7, 1.3, .06).move(0, .7, .9), ST2), stone(box(.5, 2.0, 2.3, .1).move(1.35, .6, .9), ST), stone(box(.5, 2.0, 2.3, .1).move(-1.35, .6, .9), ST)]
    g = [[((1 - 2 * j / 8) * w, 1.5, z) for j in range(9)] for w, z in ((1.5, .9), (1.55, 3.6), (1.35, 5.2), (.75, 6.6), (.02, 7.7))]; o.append(stone(thicken(g, .5).rough(.05, 1.4), ST2))
    for s in (1, -1):
        for i in range(5): o.append(horn([(s * (1.2 + .1 * i), 1.5, 2.2 + i), (s * (2.1 + .15 * i), 1.6, 2.9 + 1.1 * i), (s * (2.0 + .1 * i), 1.5, 4.2 + 1.15 * i)], .20, seg=6).paint(GOLD if i % 2 else IRON, METAL))
    o.append(tube([(.62 * math.cos(a), 1.12, 5.0 + .62 * math.sin(a)) for a in [k * .3927 for k in range(17)]], [.09] * 17, seg=6, sub=1).paint(GOLD, METAL)); return o


def cathedral():
    """West front of the Drowned Cathedral: rose window, three portals, one tower standing and one fallen."""
    def op(x):
        for cx, w, h, r in ((0, 2.6, 5.5, 4.2), (-7, 1.5, 3.8, 2.6), (7, 1.5, 3.8, 2.6)):
            q = pointed(x - cx, w, h, r)
            if q > 0: return q
        return -1
    o = masonry(26, 11.5, 1.6, op, None, 3, .95, 2.0, .02)
    def rose(x): return (17.2 - math.sqrt(max(0, 16 - x * x)), 17.2 + math.sqrt(max(0, 16 - x * x))) if abs(x) < 4 else (0, 0)
    up = masonry(16, 13.5, 1.4, lambda x: tuple(z - 11.5 for z in rose(x)) if abs(x) < 4 else (0, 0), lambda x: 13 - abs(x) * .62 - (3.5 if x > 5 else 0), 5, .95, 2.0, .02)
    for p in up: p.move(0, .1, 11.5)
    o += up
    for k in range(12): a = k * math.pi / 6; o.append(stone(tube([(1.0 * math.cos(a), 0, 17.2 + 1.0 * math.sin(a)), (3.9 * math.cos(a), 0, 17.2 + 3.9 * math.sin(a))], [.16, .13], seg=5, sub=1), ST2))
    for r, t in ((1.05, .18), (2.7, .13), (4.0, .34)): o.append(stone(tube([(r * math.cos(a), 0, 17.2 + r * math.sin(a)) for a in [k * 6.2832 / 28 for k in range(29)]], [t] * 29, seg=6, sub=1), ST2))
    for cx, w, h, r in ((0, 2.6, 5.5, 4.2), (-7, 1.5, 3.8, 2.6), (7, 1.5, 3.8, 2.6)):
        for dd, g in ((-.9, 0), (-1.5, .45)): o += [p.move(cx, dd, 0) for p in voussoirs(w + g, h, r + g, .7, .5, 9, 2)]
        for s in (1, -1):
            for q in range(2): o += [p.scale(1, 1, h / 5.2).move(cx + s * (w + .35 + .5 * q), -.9 - .6 * q, 0) for p in column(5.2 - .75, .20, q)]
    for sx, H, seed in ((-15.5, 31, 7), (15.5, 15, 9)):
        for face, (dx, dy, rz) in enumerate(((0, -3, 0), (3, 0, 90), (0, 3, 0), (-3, 0, 90))):
            wn = lambda x, H=H: (H * .52, H * .52 + 5 + (1 - abs(x) / 1.1) * 1.8) if abs(x) < 1.1 else (0, 0)
            o += [p.rot(0, 0, rz).move(sx + dx, dy + 1, 0) for p in masonry(6.4, H, .9, wn, (lambda x, H=H, f=face: H - 1.6 * abs(math.sin(x * 1.3 + f)) - (0 if H > 20 else 2.5 * (f % 2))), seed + face, 1.1, 2.3, .02)]
        if H > 20:
            o.append(stone(tube([(sx, 1, H - 1), (sx, 1, H + 5), (sx, 1, H + 12)], [(4.2, 4.2), (2.2, 2.2), (.08, .08)], seg=8, sub=1, phase=.5).rough(.15, .6), DK, .2))
            for q in range(4): a = math.pi / 4 + q * math.pi / 2; o.append(stone(horn([(sx + 4.2 * math.cos(a), 1 + 4.2 * math.sin(a), H - 2), (sx + 4.2 * math.cos(a), 1 + 4.2 * math.sin(a), H + 1), (sx + 4.2 * math.cos(a), 1 + 4.2 * math.sin(a), H + 6)], .8, seg=5), ST2, .2))
    for s in (1, -1):
        for y in range(3): o += [p.move(s * 9.4, 6 + y * 6, 0) for p in column(9 - 2 * y, .7, y, y == 2 or s == 1)]
    return o


def aqueduct():
    o = []
    for s in (-1, 1): o += [p.move(s * 5, 0, 0) for p in masonry(2.6, 9, 2.8, None, None, 11 + s, .9, 1.5, .03)]
    o += [p.move(0, 0, 0) for p in voussoirs(3.7, 9, 3.7, 2.7, .8, 9, 4, lambda i, s: not (s > 0 and i > 5))]
    o += [p.move(0, 0, 0) for p in masonry(13, 15, 2.5, lambda x: pointed(x, 4.5, 9, 4.5) if abs(x) < 4.5 else 8.9, lambda x: 14.6 - (0 if x < 1 else (x - 1) * 1.5 if x < 4 else 4.6), 21, .85, 1.7, .03)]
    return o + [p.move(3, -1, 0) for p in rubble(14, 3, 5, .9)]


def tower():
    o = []; rnd = random.Random(4); z = 0; r = 4.2
    while z < 17:
        n = 14; h = 1.0
        for i in range(n):
            a = (i + (int(z) % 2) * .5) * 2 * math.pi / n
            if z > 11 + 4 * math.sin(a * 1 + 1) + rnd.uniform(-.5, .5): continue
            if 5 < z < 8.2 and i % 5 == 0: continue
            if z < 3.4 and i in (10,): continue
            o.append(stone(box(2 * math.pi * r / n * .985, .9, h - .03, .08).rough(.05, 1.2, i).rot(0, 0, math.degrees(a) + 90 + rnd.uniform(-1, 1)).move(r * math.cos(a), r * math.sin(a), z), rnd.choice((ST, ST2, DK)), .4, i))
        z += h
    return o + [p.move(4, -3, 0) for p in rubble(16, 3.2, 9, .9)]


def cliff(seed):
    o = []; rnd = random.Random(seed)
    for i in range(7): s = rnd.uniform(3.5, 6.5); o.append(rock(s, seed * 7 + i, rnd.uniform(1.2, 1.9), 3).rough(.5, .35, i).move(-9 + 3 * i + rnd.uniform(-1, 1), rnd.uniform(-1, 3), rnd.uniform(-1, 1.5)))
    for p in o: stone(p, '#4b4f57', .35, seed)
    return o


def banner():
    o = [tube([(0, 0, -.2), (.03, 0, 2.4), (0, 0, 5.0)], [.06, .05, .045], seg=6).paint('#3a2c22', WOOD), tube([(-.75, 0, 4.75), (0, 0, 4.82), (.75, 0, 4.70)], [.035] * 3, seg=5).paint('#3a2c22', WOOD), blade([(4.95, .02, .02), (5.1, .10, .03), (5.5, .002, .002)]).paint(GOLD, METAL)]
    o.append(cloth(lambda u, v: (-.68 + 1.36 * u, -.05 - .28 * math.sin(v * 2.6) - .05 * math.sin(u * 9 + v * 3), 4.72 - 2.9 * v), 12, 10, tatter=.42, seed=12, folds=.04).paint('#6a1f2b', CLOTH))
    o.append(tube([(.30 * math.cos(a), -.20, 3.75 + .30 * math.sin(a)) for a in [k * .449 for k in range(15)]], [.035] * 15, seg=4, sub=1).paint(GOLD, CLOTH)); 
    for i in range(5): x = -.26 + .13 * i; o.append(horn([(x, -.19, 3.95), (x * 1.2, -.19, 4.18 + .08 * (i % 2 == 0))], .04, seg=4, sub=1).paint(GOLD, CLOTH))
    return o


def candles():
    rnd = random.Random(6); o = []
    for i in range(9): a = i * 2.4; d = .10 * math.sqrt(i) * 1.5; h = rnd.uniform(.10, .38); o.append(lathe([(.055, 0), (.045, h * .7), (.05, h), (.02, h)], seg=7).rough(.008, 12, i).move(d * math.cos(a), d * math.sin(a), 0).paint('#b9a887', BONE)); o.append(horn([(d * math.cos(a), d * math.sin(a), h), (d * math.cos(a), d * math.sin(a), h + .11)], .024, seg=5, sub=2).paint('#ffb04a', GLOW))
    return o


def tomb():
    o = [stone(box(1.5, 2.9, .3, .1).rough(.03, 2), DK), stone(box(1.2, 2.5, .8, .06).move(0, 0, .28).rough(.02, 2), ST)]
    for s in (1, -1):
        for i in range(4): o.append(stone(tube([(s * .62, -.95 + .63 * i, .35), (s * .62, -.95 + .63 * i, .95)], [.06, .05], seg=6, sub=1), ST2))
    o.append(stone(box(1.4, 2.7, .22, .15).rough(.02, 2).rot(0, 4, 9).move(.12, 0, 1.08), ST2))
    fig = [tube([(0, 1.05, 1.40), (0, .85, 1.42), (0, .4, 1.40), (0, -.4, 1.38), (0, -1.05, 1.36)], [(.10, .10), (.15, .14), (.28, .16), (.22, .14), (.14, .14)], seg=9), blade([(0, .04, .02), (1.3, .05, .02)]).rot(90).move(0, .3, 1.56)]
    return o + [stone(p.rot(0, 0, 9).move(.12, 0, 0), ST2, .2) for p in fig]


def roots(): return [tube([(math.cos(a) * .2, math.sin(a) * .2, -.2), (math.cos(a + .4) * 1.2, math.sin(a + .4) * 1.2, .42 + .1 * (i % 3)), (math.cos(a + .9) * 2.3, math.sin(a + .9) * 2.3, .16), (math.cos(a + 1.1) * 3.2, math.sin(a + 1.1) * 3.2, -.2)], [.20, .17, .11, .03], seg=6, sub=3).rough(.05, 2, i).paint('#39302a', WOOD) for i, a in enumerate([k * 1.257 for k in range(5)])]


KIT = dict(
    wall_window=lambda: masonry(7, 7.5, .95, lambda x: (1.6, pointed(x, 1.35, 3.6, 2.2)) if abs(x) < 1.35 else (0, 0), lambda x: 7.3 - .25 * abs(x + 1.5) ** 1.5, 1) + voussoirs(1.35, 3.6, 2.2, 1.1, .35, 7, 1) + [stone(tube([(0, 0, 1.5), (0, 0, 5.4)], [.09, .09], seg=6, sub=1), ST2)] + [stone(tube([(.62 * math.cos(a), 0, 4.3 + .62 * math.sin(a)) for a in [k * .449 for k in range(15)]], [.08] * 15, seg=5, sub=1), ST2)],
    wall_broken=lambda: masonry(7, 5.5, .95, None, lambda x: 2.2 + 1.8 * math.sin(x * .8 + 1) + .5 * math.sin(x * 2.7), 2) + [p.move(1.5, -1.3, 0) for p in rubble(9, 1.6, 2, .6)],
    wall_low=lambda: masonry(6, 1.8, .85, None, lambda x: 1.2 + .5 * math.sin(x * 1.3), 4, .45, .95),
    gate=lambda: [q for s in (-1, 1) for q in [p.move(s * 3.6, 0, 0) for p in masonry(1.9, 6, 1.9, None, None, 6 + s, .7, 1.1, .02)]] + voussoirs(2.7, 6, 3.4, 1.7, .9, 9, 3) + [p.move(0, 0, 0) for p in masonry(9, 11.5, 1.3, lambda x: pointed(x, 3.5, 6, 4.2) if abs(x) < 3.5 else 5.9, lambda x: 10.8 - .7 * abs(x) ** .9 - (1.2 if x > 2 else 0), 8, .7, 1.3, .02)] + [q for s in (-1, 1) for q in [p.move(s * 3.6, -1.15, 0) for p in column(5.2, .28, 3)]],
    pillar=lambda: column(6.2, .55, 1), pillar_broken=lambda: column(3.6, .55, 2, True) + [p.move(.9, -.8, 0) for p in rubble(6, .9, 4, .4)],
    pillar_fallen=lambda: [p.rot(90, 0, 0).move(0, 3, .55).rot(0, 0, 8 * i) for i, p in enumerate(column(6, .55, 5, True)[:5])] + rubble(7, 1.8, 6, .45),
    saint=lambda: saint(), saint_broken=lambda: saint(True), grave_a=lambda: grave(0, 1), grave_b=lambda: grave(1, 2), grave_c=lambda: grave(2, 3), tomb=tomb, sword_grave=sword_grave, fence=fence, brazier=brazier, bell=bell, banner=banner, candles=candles, bones=bones_pile,
    tree_a=lambda: tree(3, 8.5, 1.0), tree_b=lambda: tree(11, 6.5, 1.3), roots=roots, rubble_a=lambda: rubble(18, 2.2, 1, .7), rubble_b=lambda: rubble(9, 1.1, 7, .4),
    rock_a=lambda: [stone(rock(1.5, 3, .8, 3).rough(.12, 1.2), DK, .6)], rock_b=lambda: [stone(rock(.8, 9, .9, 2).rough(.07, 2), DK, .6)], grass_a=lambda: grass(1), grass_b=lambda: grass(2, 1.5), grass_c=lambda: grass(5, .7),
    throne=throne, cathedral=cathedral, aqueduct=aqueduct, tower=tower, cliff_a=lambda: cliff(1), cliff_b=lambda: cliff(2))
BIG = {'cathedral': 4, 'aqueduct': 3, 'tower': 3, 'cliff_a': 5, 'cliff_b': 5, 'throne': 1.6, 'gate': 2, 'wall_window': 1.4, 'wall_broken': 1.4, 'saint': 1.2, 'saint_broken': 1.2}

if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; out, prev = a[0], a[1]; names = a[2:] or list(KIT)
    for n in names:
        reset(); parts = KIT[n](); big = BIG.get(n, .7)
        ob, V, own = build_mesh(n, parts, ao_dist=big, grime_h=.0 if n.startswith(('grass', 'brazier', 'candles')) else min(1.4, big * .9), grime='#1d2016', ao_strength=.35 if n.startswith('grass') else .85, uvscale=.25)
        d = os.path.join(out, 'environments/forgotten_kingdom'); os.makedirs(d, exist_ok=True); export(os.path.join(d, n + '.glb'), False)
        print('MODEL', n, 'tris', ob['tris'], flush=True)
        if prev != '-': preview(os.path.join(prev, 'env_' + n + '.png'), [ob], (360, 360))
