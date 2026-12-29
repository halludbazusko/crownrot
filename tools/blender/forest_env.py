"""Cursed Forest kit: everything here is grown rather than laid. Run like environment.py."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from charlib import *
from environment import stone, masonry, voussoirs, column, rubble, pointed

BARK, BARK2, PALE, MOSS, THORN, TIP, MINT = '#3b3129', '#2c2622', '#9c927c', '#5d6b34', '#33201f', '#b0202c', '#7df0c0'
UP = np.array([0, 0, 1.0])


def bark(p, c=BARK, moss=.5, seed=0, up=.25, hi=99.0):
    """Painted wood: moss climbs what faces the sky and the north side."""
    b = hexc(c); m = hexc(MOSS)
    def f(v, n):
        k = max(0, min(1, (n[2] * .75 + n[1] * .30 + fbm(v, .8, seed) * 1.1 - up) * 2.0)) * moss * (1 if v[2] < hi else max(0, 1 - (v[2] - hi) * .3))
        return b * (1 + .45 * fbm(v, 1.3, seed + 3)) * (1 - k) + m * (1 + .4 * fbm(v, 2.5, seed)) * k
    p.paint('#ffffff', WOOD, wear=.10); p.color = f; return p


def ridged(p, amp, n, axis=(0, 0), seed=0):
    """Vertical bark ridges by angle around an axis."""
    def f(v):
        a = math.atan2(v[1] - axis[1], v[0] - axis[0]); r = math.hypot(v[0] - axis[0], v[1] - axis[1]) + 1e-6
        k = amp * (math.sin(a * n + 1.6 * fbm((v[0], v[1], v[2] * .35), .5, seed)) + .5 * math.sin(a * n * 2.3 + v[2] * .4)); return np.array([v[0] + (v[0] - axis[0]) / r * k, v[1] + (v[1] - axis[1]) / r * k, v[2]])
    return p.warp(f)


def curtain(p0, p1, drop, seed, c='#56632f'):
    """Hanging moss between two points."""
    a, b = np.array(p0, float), np.array(p1, float); n = max(5, int(np.linalg.norm(b - a) * 5))
    q = cloth(lambda u, v: tuple(a + (b - a) * u + np.array([.04 * math.sin(u * 19 + v * 3), .06 * math.sin(u * 11), -drop * v * (.55 + .45 * math.sin(u * 7 + seed) ** 2)])), n, 5, thick=.02, tatter=.85, seed=seed)
    q.paint('#ffffff', CLOTH, wear=0); col = hexc(c); q.color = lambda v, nn: col * (.7 + .5 * fbm(v, 3, seed)); return q


def leaves(c, r, n, seed, col='#3f4f27', flat=.45, size=.5):
    """A clump of canopy: overlapping leaf fans, cheap and ragged."""
    rnd = random.Random(seed); V = []; F = []; c = np.array(c, float)
    for i in range(n):
        d = np.array([rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1) * flat]); d *= r * rnd.random() ** .35 / (np.linalg.norm(d) + 1e-6); d[2] *= .7; o = c + d; a = rnd.uniform(0, 6.28); s = size * rnd.uniform(.6, 1.4); t = rnd.uniform(-.5, .5)
        x = np.array([math.cos(a), math.sin(a), t * .6]); y = np.array([-math.sin(a), math.cos(a), rnd.uniform(-.5, .5)]); k = len(V)
        for u, w in ((-1, 0), (-.45, .42), (.5, .30), (1.1, 0), (.5, -.34), (-.45, -.40)): V.append(o + x * u * s + y * w * s + UP * (-.18 * s * u * u))
        F += [(k, k + 1, k + 2, k + 3), (k, k + 3, k + 4, k + 5), (k + 3, k + 2, k + 1, k), (k + 5, k + 4, k + 3, k)]
    p = Part(V, F); p.paint('#ffffff', CLOTH, wear=0); q = hexc(col); p.color = lambda v, nn: q * (.55 + .75 * max(0, min(1, .5 + (v[2] - c[2]) / (r * .9)))) * (1 + .5 * fbm(v, .9, seed)); return p


def thorns(path, r, n, seed, L_=.32, tip=True):
    """Barbs along a path; the points are the red that means danger."""
    P = [np.array(p, float) for p in path]; rnd = random.Random(seed); out = []; m = len(P) - 1
    for i in range(n):
        t = (i + rnd.random() * .6) / n * m; k = min(int(t), m - 1); p = P[k] + (P[k + 1] - P[k]) * (t - k); d = P[k + 1] - P[k]; d /= np.linalg.norm(d) + 1e-6
        s = np.cross(d, np.array([rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-.3, 1)])); s /= np.linalg.norm(s) + 1e-6; rr = r(t / m) if callable(r) else r; l = L_ * rnd.uniform(.7, 1.25)
        q = horn([p + s * rr * .6, p + s * (rr + l * .5) + d * l * .12, p + s * (rr + l) + d * l * .42], l * .17, seg=4, sub=1); q.paint('#ffffff', BONE, wear=0); a, b = hexc(THORN), hexc(TIP if tip else '#8d8066'); o = p.copy()
        q.color = lambda v, nn, a=a, b=b, o=o, rr=rr, l=l: a + (b - a) * max(0, min(1, (np.linalg.norm(v - o) - rr - l * .15) / (l * .7))); out.append(q)
    return out


def vine(path, r0, r1=.03, n=8, seed=0, c=THORN, L_=.32, seg=6, sub=3, moss=.0):
    n_ = len(path); rad = [r0 + (r1 - r0) * (i / (n_ - 1)) ** 1.4 for i in range(n_)]; S, _ = smooth_path(path, rad, 3)
    return [bark(tube(path, rad, seg=seg, sub=sub).rough(r0 * .2, 1.4 / max(r0 * 4, .25), seed), c, moss, seed)] + thorns(S, lambda t: r0 + (r1 - r0) * t ** 1.4, n, seed, L_)


def root_flare(n, r, reach, h, seed, c=BARK, moss=.6):
    rnd = random.Random(seed); out = []
    for i in range(n):
        a = i * 2 * math.pi / n + rnd.uniform(-.25, .25); w = rnd.uniform(-.35, .35); R_ = reach * rnd.uniform(.7, 1.15); f = lambda d, z, k=0: (math.cos(a + w * k) * d, math.sin(a + w * k) * d, z)
        out.append(bark(tube([f(r * .55, h), f(r * .95, h * .5), f(r * 1.35, h * .2, .3), f(r + R_ * .55, h * .09, .7), f(r + R_, -.25, 1.2)], [(r * .30, r * .42), (r * .27, r * .40), (r * .22, r * .30), (r * .13, r * .15), .05], seg=7, sub=2).rough(r * .06, 1.1, i + seed), c, moss, seed + i))
    return out


def giant(seed, r=2.3, H=24, hollow=False):
    """The colossal trees: columns of a hall nobody built."""
    rnd = random.Random(seed); lean = rnd.uniform(-.05, .05); P = [(0, 0, -.5), (0, 0, 1.2), (lean * 5, .1, 5), (lean * 14, -.2, 11), (lean * 22, .3, 17), (lean * 30, .1, H)]
    t = ridged(tube(P, [r * 1.35, r * 1.12, r * .92, r * .84, r * .78, r * .66], seg=26, sub=3), r * .055, 9, seed=seed).rough(r * .07, .45, seed)
    if hollow:      # a door the tree did not mean to have
        def f(v):
            k = max(0, 1 - ((v[0] / (r * .55)) ** 2 + ((v[2] - 1.7) / 2.3) ** 2)); return v if v[1] > 0 or k <= 0 else np.array([v[0], v[1] + r * 1.25 * min(1, k * 1.8), v[2]])
        t.warp(f)
    out = [bark(t, BARK, .75, seed, .1, 9.0)] + root_flare(8, r, r * 1.8, 3.2, seed)
    for i in range(7):
        a = i * 2.4 + rnd.random(); z = rnd.uniform(12.5, H - 2); L_ = rnd.uniform(5, 9); c, s = math.cos(a), math.sin(a); e = (c * (r + L_), s * (r + L_), z + rnd.uniform(1.5, 4))
        out.append(bark(tube([(c * r * .5, s * r * .5, z), (c * (r + L_ * .3), s * (r + L_ * .3), z + .7), (c * (r + L_ * .65), s * (r + L_ * .65), z + rnd.uniform(.4, 2)), e], [r * .28, r * .19, r * .12, .06], seg=7, sub=2).rough(.12, .6, i), BARK, .4, seed + i))
        out.append(leaves(e, 3.6, 46, seed * 10 + i, '#33431f', .4, 1.35)); out.append(leaves((e[0] * .72, e[1] * .72, e[2] - .4), 3.0, 30, seed * 20 + i, '#3d4d24', .4, 1.2))
        if i % 2 == 0: out.append(curtain((c * (r + 1), s * (r + 1), z + .5), (c * (r + L_ * .7), s * (r + L_ * .7), z + .8), rnd.uniform(2.5, 5), i))
    out.append(leaves((lean * 30, 0, H + 1), 5.5, 90, seed + 77, '#33431f', .4, 1.5))
    for i in range(6): a = rnd.uniform(0, 6.28); z = rnd.uniform(1.2, 5); out += shelf(a, r * (1.02 - .02 * z), z, rnd.uniform(.35, .7), i)
    return out


def shelf(a, r, z, s, seed, glow=True):
    c, sn = math.cos(a), math.sin(a); o = []
    p = tube([(0, 0, 0), (0, 0, s * .16), (0, 0, s * .24)], [(s, s * .75), (s * .92, s * .70), (.05, .05)], seg=10, sub=1).rough(.03, 4, seed).rot(0, 0, math.degrees(a) + 90).move(c * r, sn * r, z); p.paint('#a08a63', FLESH, wear=.1); o.append(p)
    if glow: q = tube([(0, 0, -.02), (0, 0, .015)], [(s * .82, s * .60)] * 2, seg=10, sub=1).rot(0, 0, math.degrees(a) + 90).move(c * r, sn * r, z - .03); o.append(q.paint('#4fae88', GLOW))
    return o


def twisted(seed, h=7, moss=True):
    """Dead understorey: trunks that have been wrung out."""
    rnd = random.Random(seed); out = []; tips = []
    def br(p, d, l, r, dep):
        pts = [np.array(p, float)]; q = np.array(d, float); tw = rnd.uniform(-1, 1)
        for i in range(5):
            w = np.array([math.cos(i * 1.7 + tw * 6), math.sin(i * 1.7 + tw * 6), 0]) * .42; q = q * .8 + w * (.5 if dep else .33) + UP * (.10 if dep else .22); q /= np.linalg.norm(q); pts.append(pts[-1] + q * l / 5)
        out.append(bark(tube(pts, [r * 1.15, r * .9, r * .72, r * .55, r * .38, r * .14 if dep < 2 else .012], seg=(9, 6, 4)[dep], sub=(3, 2, 1)[dep]).rough(r * .22, 1.6 / max(r * 3, .2), seed + dep), BARK2 if dep else BARK, .7 if dep < 2 else .2, seed)); tips.append((dep, pts))
        if dep >= 2: return
        for i in range((5, 3)[dep]):
            k = rnd.randint(2, 5); a = rnd.uniform(0, 6.28); e = q * .4 + np.array([math.cos(a), math.sin(a), rnd.uniform(-.15, .45)]); br(pts[k], e / np.linalg.norm(e), l * rnd.uniform(.45, .72), r * .5 * (1.15 - .11 * k), dep + 1)
    br((0, 0, -.3), (.05, .05, 1), h * .7, h * .062, 0); out += root_flare(6, h * .06, h * .24, h * .11, seed)
    if moss:
        for dep, pts in tips:
            if dep == 1: out.append(curtain(pts[1], pts[4], rnd.uniform(.7, 1.9), rnd.randint(0, 99)))
    return out


def mushroom(h, r, seed, cap='#8d7646', glow=True):
    rnd = random.Random(seed); b = rnd.uniform(-.15, .15) * h; out = [tube([(0, 0, -.05), (b * .5, 0, h * .4), (b, 0, h * .92)], [r * .30, r * .20, r * .17], seg=8, sub=3).rough(r * .03, 4, seed).paint('#b3a486', FLESH)]
    out.append(lathe([(r * .98, h * .80), (r * 1.02, h * .84), (r * .86, h * .98), (r * .50, h * 1.10), (r * .10, h * 1.16)], seg=14).rough(r * .05, 1.6 / r, seed).move(b).paint(cap, FLESH))
    g = lathe([(r * .16, h * .86), (r * .95, h * .805), (r * .16, h * .80)], seg=14); g.F = [tuple(reversed(f)) for f in g.F]; out.append(g.move(b).paint('#5fd6a6' if glow else '#a08a63', GLOW if glow else FLESH))
    for i in range(6): a = rnd.uniform(0, 6.28); d = r * rnd.uniform(.25, .8); out.append(rock(r * .10, i, .6, 1).move(b + d * math.cos(a), d * math.sin(a), h * (1.13 - .26 * (d / r) ** 2)).paint('#d8caa2', FLESH))
    return out


def troop(seed, n, big=1.0, cap='#8d7646'):
    rnd = random.Random(seed); out = []
    for i in range(n): a = i * 2.4; d = .32 * math.sqrt(i) * big; h = rnd.uniform(.35, .95) * big * (1.15 - .06 * i); out += [p.rot(rnd.uniform(-9, 9), rnd.uniform(-9, 9), 0).move(d * math.cos(a), d * math.sin(a), 0) for p in mushroom(h, h * .42, seed + i, cap)]
    return out


def fern(seed, s=1.0):
    rnd = random.Random(seed); o = []
    for i in range(7):
        a = i * .9 + rnd.uniform(-.2, .2); L_ = s * rnd.uniform(.55, .95); h = s * rnd.uniform(.35, .6); c, sn = math.cos(a), math.sin(a); n = 6; V = []; F = []
        for k in range(n + 1):
            t = k / n; x = L_ * t; z = h * math.sin(t * 2.3) + .02; w = .15 * s * math.sin(max(.08, 1 - t) * 1.6) * (1.0 if k % 2 else .55); V += [(c * x - sn * w, sn * x + c * w, z - .04), (c * x, sn * x, z), (c * x + sn * w, sn * x - c * w, z - .04)]
        for k in range(n): b = k * 3; F += [(b, b + 1, b + 4, b + 3), (b + 1, b + 2, b + 5, b + 4)]
        q = Part(V, F); q.paint('#ffffff', CLOTH, wear=0); cc = hexc(rnd.choice(('#5f7a35', '#4b6430', '#7d8440'))); q.color = lambda v, nn, cc=cc: cc * (.35 + .9 * min(1, v[2] / (.5 * s))); o.append(q)
    return o


def tuft(seed, tall=1.0, cols=('#5f7038', '#48592c', '#8a8a48')):
    rnd = random.Random(seed); o = []
    for i in range(10):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0, .20); h = tall * rnd.uniform(.35, .8); l = rnd.uniform(.12, .34) * tall; c, s = math.cos(a), math.sin(a); w = rnd.uniform(.016, .03); x, y = r * c, r * s; px, py = -s * w, c * w
        V = [(x - px, y - py, 0), (x + px, y + py, 0), (x + c * l * .3 - px * .8, y + s * l * .3 - py * .8, h * .55), (x + c * l * .3 + px * .8, y + s * l * .3 + py * .8, h * .55), (x + c * l, y + s * l, h)]
        q = Part(V, [(0, 1, 3, 2), (2, 3, 4)]); cc = hexc(rnd.choice(cols)); q.paint('#ffffff', CLOTH, wear=0); q.color = lambda v, n, cc=cc, h=h: cc * (.35 + .9 * v[2] / h); o.append(q)
    return o


def bramble(seed, r=1.1, h=.9, n=7, L_=.26, rad=.055):
    """A waist-high knot of thorn canes: the hazard the player learns to read."""
    rnd = random.Random(seed); out = []
    for i in range(n):
        a = i * 2 * math.pi / n + rnd.uniform(-.4, .4); s = rnd.choice((-1, 1)) * rnd.uniform(.8, 1.7); d0 = r * rnd.uniform(.1, .5); H = h * rnd.uniform(.65, 1.25); f = lambda d, k, z: (math.cos(a + s * k) * d, math.sin(a + s * k) * d, z)
        out += vine([f(d0, 0, -.1), f(d0 + r * .20, .25, H * .75), f(d0 + r * .45, .6, H), f(r * .95, 1.0, H * .55), f(r * 1.05, 1.3, -.08)], rad * rnd.uniform(.8, 1.3), .014, 8, seed * 9 + i, L_=L_, seg=5, sub=2)
    return out


def briar_wall():
    rnd = random.Random(8); out = []
    for i in range(9):
        x = -3 + 6 * i / 8; H = rnd.uniform(2.6, 4.0); w = rnd.uniform(1.0, 2.2) * rnd.choice((-1, 1)); y = rnd.uniform(-.5, .5)
        out += vine([(x, y, -.3), (x + w * .15, y + .2, H * .5), (x + w * .5, y - .2, H), (x + w * .95, y + .1, H * .72), (x + w * 1.2, y - .2, -.2)], rnd.uniform(.12, .22), .05, 12, 50 + i, L_=.55, seg=6, sub=2, moss=.2)
    return out


def arch():
    A = [(-5, 0, -.6), (-4.7, .4, 3), (-2.6, .1, 6.2), (.6, -.4, 7.2), (3.6, .1, 5.4), (5.2, .5, 2), (5.6, 0, -.6)]; B = [(-5.6, -.5, -.5), (-4.4, -.6, 3.4), (-1.6, .5, 6.1), (1.6, .4, 6.5), (4.4, -.6, 4.0), (5.0, -.7, -.5)]; out = []
    for P, r0, r1, n, L_, seg, sd in ((A, .52, .30, 22, .8, 9, 1), (B, .24, .16, 14, .5, 7, 2)): out += [bark(tube(P, [r0 + (r1 - r0) * i / (len(P) - 1) for i in range(len(P))], seg=seg, sub=4).rough(r0 * .15, 1, sd), BARK2, .8, sd)] + thorns(smooth_path(P, [r0] * len(P), 3)[0], r0 * .9, n, sd, L_, False)
    for x0, x1, z in ((-3.4, -1.6, 5.9), (-.8, 1.2, 6.9), (2.0, 3.6, 5.9)): out.append(curtain((x0, 0, z), (x1, 0, z + .2), 2.2, int(z * 10)))
    return out


def root_spike():
    """What comes out of the ground when she closes her hand. Origin at the soil line."""
    o = vine([(0, 0, -.7), (.05, .05, .5), (-.08, .10, 1.4), (.10, -.10, 2.3), (.42, -.22, 3.0)], .27, .015, 12, 4, THORN, .42, 7, 3)
    for i in range(3): a = i * 2.1 + .5; o += vine([(math.cos(a) * .25, math.sin(a) * .25, -.5), (math.cos(a) * .42, math.sin(a) * .42, .5), (math.cos(a + .4) * .50, math.sin(a + .4) * .50, 1.0 + .25 * i)], .12, .01, 5, 9 + i, THORN, .24, 5, 2)
    return o


def rose(open_=1.0, r=1.0):
    """Bloom of phase two. Blood outside, a lit throat inside."""
    o = []; n = 0
    for ring, (k, tilt, rr, h) in enumerate(((3, 18, .28, .62), (5, 34, .46, .60), (6, 52, .66, .54), (7, 72, .88, .42))):
        for i in range(k):
            a = 360 * i / k + ring * 37; w = rr * 1.25
            def f(u, v, w=w, rr=rr, h=h): x = (u - .5) * 2; ww = w * (.35 + .75 * math.sin(min(1, v * 1.15) * math.pi * .62)); return (x * ww * .62, -(.10 + rr * v * .55 + .10 * v * v), h * 1.15 * v - .16 * x * x * v + .05 * math.sin(x * 5) * v)
            p = cloth(f, 6, 5, thick=.02, tatter=.10, seed=n).rot(tilt * open_ * .62, 0, 0).rot(0, 0, a); c = hexc('#8e1424'); d = hexc('#3a0510'); p.paint('#ffffff', FLESH, wear=.05); p.color = lambda v, nn, c=c, d=d: d + (c - d) * max(0, min(1, np.linalg.norm(v) * 1.35)); o.append(p.scale(r)); n += 1
    o.append(rock(.13 * r, 3, .9, 2).move(0, 0, .16 * r).paint('#ff5a48', GLOW));
    for i in range(5): a = i * 1.257; o.append(horn([(0, 0, 0), (.5 * r * math.cos(a), .5 * r * math.sin(a), -.05), (.95 * r * math.cos(a), .95 * r * math.sin(a), .12 * r)], .10 * r, seg=5).paint('#3a4a24', FLESH))
    return o


def pod():
    """Rotpod: the friendly growth. Mint, round and swollen, nothing sharp on it."""
    o = [lathe([(.30, -.05), (.52, .10), (.72, .42), (.74, .75), (.52, 1.05), (.22, 1.18), (.26, 1.28)], seg=16).rough(.05, 2.2, 3).paint('#6d7f52', FLESH)]
    for i in range(8): a = i * .785; c, s = math.cos(a), math.sin(a); o.append(tube([(c * .56, s * .56, .12), (c * .77, s * .77, .45), (c * .785, s * .785, .78), (c * .55, s * .55, 1.08)], [.03, .075, .07, .02], seg=5, sub=2).paint(MINT, GLOW))
    for i in range(5): a = i * 1.257 + .3; c, s = math.cos(a), math.sin(a); o.append(tube([(c * .2, s * .2, .1), (c * .8, s * .8, .16), (c * 1.35, s * 1.35, -.08)], [.12, .08, .02], seg=6).paint('#4a5434', FLESH))
    for i in range(4): a = i * 1.57; o.append(horn([(.12 * math.cos(a), .12 * math.sin(a), 1.2), (.32 * math.cos(a), .32 * math.sin(a), 1.46), (.50 * math.cos(a), .50 * math.sin(a), 1.40)], .07, seg=5).paint('#8fa066', FLESH))
    return o


def lantern(x, y, z, s=1.0, c='#ffd98a'):
    o = [lathe([(.02, .42), (.17, .34), (.19, .30), (.17, .28)], seg=8).paint('#3a3a38', METAL), lathe([(.16, -.02), (.18, .0), (.14, .05)], seg=8).paint('#3a3a38', METAL), lathe([(.05, .05), (.11, .12), (.10, .22), (.03, .29)], seg=7).paint(c, GLOW)]
    for i in range(4): a = i * 1.571 + .4; o.append(tube([(.155 * math.cos(a), .155 * math.sin(a), 0), (.165 * math.cos(a), .165 * math.sin(a), .31)], [.014, .014], seg=4, sub=1).paint('#3a3a38', METAL))
    return [p.scale(s).move(x, y, z) for p in o]


def lantern_post():
    o = [bark(tube([(0, 0, -.3), (.06, 0, 1.2), (-.04, .03, 2.3), (.10, 0, 2.95), (.55, 0, 3.15), (.86, 0, 2.92)], [.13, .10, .09, .075, .055, .03], seg=7, sub=3).rough(.02, 4), BARK2, .4)] + [tube([(.84, 0, 2.95), (.84, 0, 2.62)], [.012, .012], seg=4, sub=1).paint('#3a3a38', METAL)] + lantern(.84, 0, 2.2, 1.05)
    return o + root_flare(4, .12, .6, .3, 3, BARK2)


def cage(z, x, y, s=1.0, seed=0):
    o = [tube([(x, y, z + 1.5 * s), (x, y, z + 4.5)], [.018, .018], seg=4, sub=1).paint('#3a3a38', METAL)]
    for i in range(8): a = i * .785; c, sn = math.cos(a), math.sin(a); o.append(tube([(x + .10 * c * s, y + .10 * sn * s, z), (x + .42 * c * s, y + .42 * sn * s, z + .25 * s), (x + .42 * c * s, y + .42 * sn * s, z + .95 * s), (x, y, z + 1.5 * s)], [.022] * 4, seg=4, sub=2).paint('#4a4038', METAL))
    o.append(tube([(x + .42 * s * math.cos(a), y + .42 * s * math.sin(a), z + .6 * s) for a in [k * .698 for k in range(10)]], [.02] * 10, seg=4, sub=1).paint('#4a4038', METAL))
    o += [p.scale(s * .9).move(x, y, z + .28 * s) for p in (tube([(0, -.05, -.05), (0, -.02, .02), (0, .01, .10), (0, .01, .16)], [(.045, .045), (.075, .085), (.085, .10), (.02, .03)], seg=8, sub=1).paint('#c4b793', BONE), tube([(-.2, 0, -.1), (.2, .05, -.08)], [.03, .03], seg=5, sub=1).paint('#b3a684', BONE))]
    return o


def lantern_oak():
    """People hung every charm they had on the oldest oak. None of it worked."""
    rnd = random.Random(14); r = 1.7; t = ridged(tube([(0, 0, -.5), (0, 0, 1), (.2, .1, 3), (-.2, 0, 5.2), (.1, .1, 7)], [r * 1.4, r * 1.1, r * .92, r * .95, r * .7], seg=24, sub=3), .10, 8, seed=2).rough(.12, .7, 4); o = [bark(t, BARK, .6, 4)] + root_flare(8, r, 3.6, 2.4, 6)
    for i in range(8):
        a = i * .785 + rnd.uniform(-.15, .15); L_ = rnd.uniform(5.0, 7.6); c, s = math.cos(a), math.sin(a); z = 5 + (i % 3) * .9; P = [(c * .8, s * .8, z), (c * (1 + L_ * .3), s * (1 + L_ * .3), z + 1.3), (c * (1 + L_ * .65), s * (1 + L_ * .65), z + 1.5 + .4 * (i % 2)), (c * (1 + L_), s * (1 + L_), z + .9)]
        o.append(bark(tube(P, [.55, .38, .24, .05], seg=8, sub=3).rough(.08, 1, i), BARK, .6, i)); e = P[2]; q = P[3]
        o += [tube([(e[0], e[1], e[2]), (e[0], e[1], 3.2 + .5 * (i % 3))], [.013, .013], seg=4, sub=1).paint('#3a3a38', METAL)] + lantern(e[0], e[1], 2.8 + .5 * (i % 3), 1.25)
        if i % 3 == 1: o += cage(3.0, c * (1 + L_ * .42), s * (1 + L_ * .42), 1.25, i)
        if i % 2 == 0:
            m = [(P[1][k] + P[2][k]) / 2 for k in range(3)]; b = lathe([(.30, 0), (.31, .03), (.22, .2), (.17, .42), (.05, .5)], seg=10).paint('#7d6236', METAL, wear=.5); o += [tube([tuple(m), (m[0], m[1], 4.7)], [.012, .012], seg=4, sub=1).paint('#6b5a3a', CLOTH), b.move(m[0], m[1], 4.2)]
        for k in range(3): u = .35 + .25 * k; x, y = c * (1 + L_ * u), s * (1 + L_ * u); o.append(cloth(lambda a_, v, x=x, y=y, i=i: (x + (a_ - .5) * .16, y + .05 * math.sin(v * 4 + i), z + 1.2 - (1.0 + .3 * (i % 3)) * v), 2, 5, tatter=.4, seed=i * 5 + k).paint(('#7a2430', '#8d8264', '#4a5a6a')[(i + k) % 3], CLOTH))
        o.append(leaves(q, 2.0, 30, 30 + i, '#4a5226', .45, .8)); o.append(leaves((e[0], e[1], e[2] + .8), 2.0, 26, 60 + i, '#56602a', .4, .8))
    o.append(leaves((0, 0, 8.4), 3.0, 60, 99, '#4a5226', .5, 1.0)); return o


def menhir(seed, h=3.2):
    rnd = random.Random(seed); p = tube([(0, 0, -.3), (.05, 0, h * .35), (rnd.uniform(-.1, .1), .05, h * .75), (rnd.uniform(-.2, .2), 0, h)], [(.62, .42), (.60, .40), (.48, .32), (.18, .16)], seg=8, sub=2, phase=.5).rough(.10, 1.1, seed); p.smooth = 24; o = [stone(p, '#5f6660', .8, seed)]
    for i in range(3): z = h * (.30 + .19 * i); a = [(0, -.13), (.13, 0), (0, .13), (-.13, 0), (0, -.13)] if i == 1 else [(-.12, -.10), (0, .12), (.12, -.10)] if i == 0 else [(0, -.14), (0, .14)]; o.append(tube([(x, -.47 + .05 * i, z + y) for x, y in a], [.028] * len(a), seg=5, sub=1).paint(MINT, GLOW))
    return o


def altar():
    o = [stone(box(2.6, 1.5, .34, .1).rough(.05, 1.4, 1).move(0, 0, .85), '#5f6660', .7), stone(box(.6, 1.1, 1.0, .12).rough(.05, 2, 2).move(-.8, 0, -.1), '#555b58', .8), stone(box(.6, 1.1, 1.0, .12).rough(.05, 2, 3).move(.8, 0, -.1), '#555b58', .8)]
    o.append(tube([(.5 * math.cos(a), .4 * math.sin(a), 1.205) for a in [k * .4488 for k in range(15)]], [.022] * 15, seg=4, sub=1).paint(MINT, GLOW)); o += [p.scale(1.4).move(.7, -.2, 1.32) for p in (tube([(0, -.05, -.05), (0, -.02, .02), (0, .01, .10), (0, .01, .16)], [(.045, .045), (.075, .085), (.085, .10), (.02, .03)], seg=8, sub=1).paint('#c4b793', BONE),)]
    for i in range(4): a = i * 1.4; o.append(horn([(-.8 + .1 * i, .2, 1.2), (-.8 + .1 * i, .2, 1.36 + .05 * i)], .05, seg=6, sub=1).paint('#b9a887', BONE));
    return o


def fallen_giant():
    """Hollow trunk lying along X, 15 m long; both ends open."""
    L_ = 15; r = 1.9; n = 22; V = []; F = []; rnd = random.Random(5); m = 18
    for layer, k in ((1.0, 1), (.80, -1)):
        for i in range(n + 1):
            x = -L_ / 2 + L_ * i / n
            for j in range(m + 1): a = R(-62 + 304 * j / m); rr = r * layer * (1 - .12 * i / n) * (1 + .06 * math.sin(j * 2.1 + i * .3)); jag = .8 * rnd.random() if i in (0, n) else 0; V.append((x + (jag if i == 0 else -jag), rr * math.cos(a), r * .72 + rr * math.sin(a)))
    s = (n + 1) * (m + 1); q = lambda l, i, j: l * s + i * (m + 1) + j
    for i in range(n):
        for j in range(m): F += [(q(0, i, j), q(0, i, j + 1), q(0, i + 1, j + 1), q(0, i + 1, j)), (q(1, i, j), q(1, i + 1, j), q(1, i + 1, j + 1), q(1, i, j + 1))]
        F += [(q(0, i, 0), q(0, i + 1, 0), q(1, i + 1, 0), q(1, i, 0)), (q(0, i, m), q(1, i, m), q(1, i + 1, m), q(0, i + 1, m))]
    for j in range(m): F += [(q(0, 0, j), q(1, 0, j), q(1, 0, j + 1), q(0, 0, j + 1)), (q(0, n, j), q(0, n, j + 1), q(1, n, j + 1), q(1, n, j))]
    p = Part(V, F); p.smooth = 50; o = [bark(p.rough(.10, .8, 3), BARK, .95, 3, -.05)]
    for i in range(9): x = -6 + 1.5 * i; a = rnd.uniform(.6, 2.5); o += [t.rot(0, 0, 0).move(x, r * .9 * math.cos(a), r * .72 + r * .9 * math.sin(a)) for t in troop(20 + i, 3, .7, '#a88f55')] if i % 2 else [t.move(x, 0, r * 1.55) for t in fern(i, 1.3)]
    for i in range(7): a = i * .9; o.append(bark(tube([(-7.0, .9 * math.cos(a), 1.4 + .9 * math.sin(a)), (-8.6, 1.9 * math.cos(a), 1.5 + 1.8 * math.sin(a)), (-9.8, 3.0 * math.cos(a + .3), 1.6 + 2.6 * math.sin(a + .3))], [.34, .20, .04], seg=6, sub=2).rough(.06, 1.4, i), BARK2, .5, i))
    return o


def chapel():
    """The outpost chapel: two walls, a gable and the thing that is eating it."""
    front = masonry(9, 8.5, 1.0, lambda x: pointed(x, 1.5, 2.6, 2.2) if abs(x) < 1.5 else ((4.9 - math.sqrt(max(0, 1.1 - x * x)) + 1, 5.9 + math.sqrt(max(0, 1.1 - x * x))) if abs(x) < 1.05 and False else (0, 0)), lambda x: 8.6 - abs(x) * .85 - (1.6 if x > 2.4 else 0), 31, .65, 1.3, .035, moss=.75) + voussoirs(1.5, 2.6, 2.2, 1.2, .45, 7, 5)
    o = [p.move(0, -4, 0) for p in front]
    for s, top in ((-1, lambda x: 5.2 - .5 * abs(math.sin(x))), (1, lambda x: 3.4 + 1.2 * math.sin(x * .9))): o += [p.rot(0, 0, 90).move(s * 4.1, .3, 0) for p in masonry(7.6, 5.5, .85, lambda x: (1.5, pointed(abs(x) - 2, .6, 2.9, 1.0)) if abs(abs(x) - 2) < .6 else (0, 0), top, 40 + s, .6, 1.2, .035, moss=.8)]
    o += [p.move(2.4, 1.5, 0) for p in rubble(12, 2.0, 12, .7)]; rnd = random.Random(9)
    for i in (0, 1, 2, 5, 6):
        a = -2.6 + i * .85; x = -4.8 + 1.6 * i + (-.5 if i == 2 else .3 if i == 5 else 0); o.append(bark(tube([(x * 1.25, -5.8 - .6 * (i % 2), -.4), (x * 1.05, -5.0, 1.8 + .3 * i % 2), (x * .8, -4.7, 4.4), (x * .5, -4.2, 7.0 + .5 * (i % 3)), (x * .25, -2.6, 8.0)], [.42 + .08 * (i % 3), .34, .24 + .06 * (i % 2), .18, .05], seg=7, sub=3).rough(.09, 1.1, i), BARK, .6, i))
    for s in (1, -1): o.append(bark(tube([(s * 5.6, -2, -.4), (s * 4.9, -1, 3), (s * 4.0, .6, 5.4), (s * 1.6, 1.6, 6.8), (0, 1.4, 7.8)], [.6, .48, .40, .30, .12], seg=8, sub=3).rough(.09, 1, 3), BARK, .6, 7))
    o.append(leaves((0, .5, 9.0), 3.2, 60, 41, '#4a5a28', .5, .9)); o += [p.move(0, 1.6, 0) for p in (stone(box(1.6, .8, 1.0, .08).rough(.03, 2), '#8a857a', .6),)]; return o


def stump():
    r = .85; o = [bark(ridged(tube([(0, 0, -.2), (0, 0, .4), (0, 0, .85)], [r * 1.25, r, r * .95], seg=18, sub=2), .05, 7).rough(.05, 1.5), BARK, .7)] + root_flare(6, r * .8, 1.2, .8, 2); o.append(lathe([(r * .90, .84), (r * .5, .90), (.02, .88)], seg=16).rough(.04, 3).paint('#8f7d5a', WOOD))
    for i in range(5): a = i * 1.3; o.append(horn([(r * .8 * math.cos(a), r * .8 * math.sin(a), .8), (r * .85 * math.cos(a), r * .85 * math.sin(a), 1.3 + .2 * (i % 2))], .10, seg=4).paint('#7a6a4c', WOOD))
    return o + shelf(-1.4, .92, .45, .30, 1) + shelf(-1.0, .95, .25, .22, 2)


def log():
    o = [bark(ridged(tube([(0, 0, 0), (0, 0, 2), (0, .05, 4)], [.42, .38, .33], seg=12, sub=3), .025, 6).rough(.04, 1.6), BARK, 0)]; o = [p.rot(0, 90, 0).move(-2, 0, .34) for p in o]
    for p in o: bark(p, BARK, .9, 3, 0)
    return o + [p.move(.6, .1, .62) for p in troop(4, 4, .5, '#a88f55')] + [p.move(-1.0, .3, .3) for p in fern(3, .8)]


def bank(seed):
    """Mossy earth bank with exposed roots: closes the map without a wall."""
    rnd = random.Random(seed); o = []
    for i in range(6): s = rnd.uniform(3.2, 5.6); p = rock(s, seed * 5 + i, rnd.uniform(.8, 1.3), 3).rough(.5, .35, i).move(-8 + 3.2 * i, rnd.uniform(0, 3), rnd.uniform(-1.2, .5)); p.smooth = 45; stone(p, '#4a4a3c', 1.0, seed); o.append(p)
    for i in range(9): x = rnd.uniform(-8, 8); o.append(bark(tube([(x, -1.5, rnd.uniform(2.5, 4.5)), (x + rnd.uniform(-1, 1), -4.0, 2), (x + rnd.uniform(-2, 2), -5.2, .4), (x + rnd.uniform(-3, 3), -6.4, -.4)], [.30, .24, .16, .05], seg=6, sub=2).rough(.06, 1.4, i), BARK, .5, i))
    return o


def flowers(seed):
    rnd = random.Random(seed); o = tuft(seed, .6)
    for i in range(6):
        a = rnd.uniform(0, 6.28); d = rnd.uniform(.05, .35); x, y = d * math.cos(a), d * math.sin(a); h = rnd.uniform(.3, .6); o.append(horn([(x * .6, y * .6, 0), (x, y, h)], .012, seg=3, sub=1).paint('#5f7038', CLOTH))
        o.append(lathe([(.012, h - .02), (.075, h + .03), (.012, h + .035)], seg=5).move(x, y, 0).paint('#d9e6c8', CLOTH, wear=0))
    return o


def roots_big():
    o = []
    for i in range(6): a = i * 1.047; s = (-1) ** i; o.append(bark(tube([(math.cos(a) * .3, math.sin(a) * .3, -.3), (math.cos(a + .3 * s) * 1.4, math.sin(a + .3 * s) * 1.4, .9 + .25 * (i % 3)), (math.cos(a + .6 * s) * 2.7, math.sin(a + .6 * s) * 2.7, .55), (math.cos(a + .8 * s) * 3.9, math.sin(a + .8 * s) * 3.9, .12), (math.cos(a + .9 * s) * 4.8, math.sin(a + .9 * s) * 4.8, -.25)], [.36, .33, .24, .14, .04], seg=8, sub=3).rough(.07, 1.4, i), BARK, .8, i))
    return o


KIT = dict(
    giant_a=lambda: giant(3), giant_b=lambda: giant(8, 2.8, 27, True), giant_c=lambda: giant(17, 1.7, 21), twisted_a=lambda: twisted(2, 7.5), twisted_b=lambda: twisted(5, 6.0), twisted_c=lambda: twisted(9, 9.0),
    lantern_oak=lantern_oak, lantern_post=lantern_post, menhir_a=lambda: menhir(1), menhir_b=lambda: menhir(4, 2.4), altar=altar, fallen_giant=fallen_giant, chapel=chapel, arch=arch, stump=stump, log=log, roots_big=roots_big, bank_a=lambda: bank(1), bank_b=lambda: bank(2),
    briar_a=lambda: bramble(1), briar_b=lambda: bramble(2, .9, 1.15, 6, .30), briar_wall=briar_wall, root_spike=root_spike, rose=lambda: rose(), pod=pod,
    shroom_a=lambda: troop(1, 6, 1.0), shroom_b=lambda: troop(7, 5, 2.2, '#6f5a7a'), shroom_c=lambda: mushroom(3.4, 1.35, 5, '#a08a58') + [p.move(1.3, .5, 0) for p in mushroom(2.1, .8, 6, '#a08a58')] + [p.move(-.9, -.8, 0) for p in mushroom(1.2, .5, 7, '#a08a58')],
    fern_a=lambda: fern(1, 1.1), fern_b=lambda: fern(4, .8), tuft_a=lambda: tuft(1), tuft_b=lambda: tuft(2, 1.4), flowers=lambda: flowers(3), rock_a=lambda: [stone(rock(1.4, 13, .8, 3).rough(.12, 1.2), '#565c52', 1.0, 2)], rock_b=lambda: [stone(rock(.75, 19, .9, 2).rough(.07, 2), '#565c52', 1.0, 4)])
BIG = dict(giant_a=3, giant_b=3, giant_c=2.5, chapel=2.5, lantern_oak=2, fallen_giant=2, arch=1.5, bank_a=4, bank_b=4, briar_wall=1.0, twisted_c=1.2)
SOFT = ('fern', 'tuft', 'flowers', 'rose', 'briar_a', 'briar_b', 'root_spike', 'pod')

if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; out, prev = a[0], a[1]; names = a[2:] or list(KIT)
    d = os.path.join(out, 'environments/cursed_forest'); os.makedirs(d, exist_ok=True)
    for n in names:
        reset(); parts = KIT[n](); big = BIG.get(n, .7); soft = n.startswith(SOFT)
        ob, V, own = build_mesh(n, parts, ao_dist=big, grime_h=0 if soft else min(1.2, big * .7), grime='#191b10', ao_strength=.35 if soft else .8, uvscale=.25 if not soft else .6)
        export(os.path.join(d, n + '.glb'), False); print('MODEL', n, 'tris', ob['tris'], flush=True)
        if prev != '-': preview(os.path.join(prev, 'fenv_' + n + '.png'), [ob], (400, 400))
