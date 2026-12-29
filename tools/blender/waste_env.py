"""Ashen Wasteland kit: basalt, black glass, burnt brick and the ironwork of a foundry. Run like environment.py."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from charlib import *
from environment import stone, masonry, voussoirs, rubble

ASH, BASALT, GLASS, BRICK, IRON, CHAR, BRONZE = '#b0a79b', '#2f2b31', '#1c1a22', '#7a4432', '#3b3535', '#241d1b', '#6f5a3a'
HOT, HOTTER, COLD = '#ff8a1c', '#ffc24a', '#8fd8f0'


def burnt(p, c=BASALT, ash=.7, seed=0, up=.35, mat=STONE, wear=.12):
    """Anything that stood in the fire: dark underneath, ash lying wherever it could settle."""
    b = hexc(c); a = hexc(ASH)
    def f(v, n):
        k = max(0, min(1, (n[2] * 1.05 + fbm(v, .9, seed) * .7 - up) * 2.2)) * ash
        return b * (1 + .5 * fbm(v, 1.1, seed + 3)) * (1 - k) + a * (1 + .25 * fbm(v, 2.0, seed)) * k
    p.paint('#ffffff', mat, wear=wear); p.color = f; return p


def turn(prof, seg=16, sub=1):
    """Solid of revolution whose profile may fold back on itself (rims, bowls)."""
    P, _ = smooth_path([(r, 0, z) for r, z in prof], [.1] * len(prof), sub); V = []; F = []; n = len(P)
    for q in P: V += [(max(q[0], .001) * math.cos(a), max(q[0], .001) * math.sin(a), q[2]) for a in [k * 2 * math.pi / seg for k in range(seg)]]
    for i in range(n - 1): F += [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for k in range(seg)]
    F.append(tuple(reversed(range(seg)))); return Part(V, F)


def glow(p, c=HOT): return p.paint(c, GLOW)


def hexcol(r, h, seed, tilt=0.0):
    """One basalt column with a stepped, chipped top."""
    p = lathe([(r, -.4), (r * 1.01, h * .3), (r * .98, h * .7), (r * .97, h - .06 * r), (r * .86, h)], seg=6); p.rot(tilt, tilt * .6, seed * 37 % 60).rough(r * .05, 1.6 / max(r, .2), seed); p.smooth = 18; return p


def columns(seed, n, R_, H, r=.42, fall=1.0, lean=4):
    """A cluster of basalt columns, tallest in the middle."""
    rnd = random.Random(seed); o = []; q = r * 1.74; k = int(R_ / q) + 1
    for i in range(-k, k + 1):
        for j in range(-k, k + 1):
            x = q * (i + .5 * (j % 2)); y = q * .87 * j; d = math.hypot(x, y) / R_
            if d > 1 + rnd.uniform(-.15, .1): continue
            h = H * (1 - d ** 1.5 * .8 * fall) * rnd.uniform(.72, 1.08)
            if h < .25: continue
            o.append(burnt(hexcol(r * .98, h, seed * 10 + i * 7 + j, rnd.uniform(-lean, lean) * .3).move(x, y, 0), BASALT if rnd.random() < .7 else '#3a343a', .85, i + j))
    return o


def shard(h, r, seed, lean=(0, 0), c=GLASS):
    """Obsidian: a leaning blade of black glass."""
    rnd = random.Random(seed); p = blade([(-.4, r * 1.0, r * .62), (h * .3, r * 1.08, r * .66, .02 * h), (h * .72, r * .62, r * .36, .06 * h), (h, r * .04, r * .04, .13 * h)]); p.rot(lean[0], lean[1], rnd.uniform(0, 360)); p.smooth = 8
    b, e = hexc(c), hexc('#5a5a78'); p.paint('#ffffff', METAL, wear=.8); p.color = lambda v, n: b + (e - b) * max(0, .35 + n[2] * .3 + .5 * fbm(v, .8, seed)); return p


def obsidian(seed, n, h):
    rnd = random.Random(seed); o = []
    for i in range(n):
        a = rnd.uniform(0, 6.28); d = rnd.uniform(.0, .9) * h * .28 * (i > 0); s = 1 if i == 0 else rnd.uniform(.35, .75); o.append(shard(h * s, h * .13 * s, seed * 9 + i, (rnd.uniform(4, 26) * (1 if i else .3), 0)).rot(0, 0, math.degrees(a) + 90).move(math.cos(a) * d, math.sin(a) * d))
    for i in range(5): a = i * 1.3; o.append(burnt(rock(rnd.uniform(.2, .42), seed + i, .6, 2).move(math.cos(a) * h * .3, math.sin(a) * h * .3, .02), BASALT, .9, i))
    return o


def chain(a, b, sag, seed=0, r=.035):
    a, b = np.array(a, float), np.array(b, float); o = []; n = max(4, int(np.linalg.norm(b - a) / (r * 5)))
    for i in range(n):
        t = (i + .5) / n; f = lambda t: a + (b - a) * t + np.array([0, 0, -sag * 4 * t * (1 - t)]); p, q = f(t - .62 / n), f(t + .62 / n); s = np.array([r * 1.2, 0, 0]) if i % 2 else np.array([0, r * 1.2, 0])
        o.append(tube([p, p * .7 + q * .3 + s, p * .3 + q * .7 + s, q, p * .3 + q * .7 - s, p * .7 + q * .3 - s, p], [r * .42] * 7, seg=4, sub=1, cap=False).paint(IRON, METAL, wear=.5))
    return o


def stake(seed, body=False):
    """Where they burned people before there were kilns."""
    rnd = random.Random(seed); H = rnd.uniform(3.2, 4.4); l = rnd.uniform(-7, 7)
    o = [burnt(tube([(0, 0, -.4), (.02, 0, 1), (-.03, .03, H * .6), (.02, 0, H)], [.17, .15, .14, .07], seg=7, sub=3).rough(.03, 3, seed), CHAR, .25, seed, .5, WOOD), burnt(tube([(-.95, -.10, H * .74), (0, -.14, H * .76), (.95, -.08, H * .72)], [.07, .095, .06], seg=6, sub=2).rough(.02, 4, seed), CHAR, .7, seed + 1, .3, WOOD)]
    for i in range(11): a = rnd.uniform(0, 6.28); d = rnd.uniform(.5, 1.25); o.append(burnt(tube([(math.cos(a) * d, math.sin(a) * d, -.05), (math.cos(a) * d * .5 + rnd.uniform(-.2, .2), math.sin(a) * d * .5, .28), (math.cos(a + .4) * .16, math.sin(a + .4) * .16, .62)], [.07, .075, .05], seg=5, sub=1).rough(.015, 4, i), CHAR, .55, i, .4, WOOD))
    for k in range(3): z = H * .42 + .16 * k; o.append(tube([(.20 * math.cos(t), .20 * math.sin(t), z + .05 * math.sin(t * 2)) for t in [j * .785 for j in range(9)]], [.028] * 9, seg=5, sub=1).paint(IRON, METAL, wear=.5))
    o += chain((.9, -.08, H * .72), (1.25, -.1, .15), -.05, seed)
    for i in range(4): a = i * 1.7; o.append(glow(rock(.08, i, .5, 1).move(math.cos(a) * .4, math.sin(a) * .4, .10)))
    for p in o: p.rot(l, l * .7)
    return o


def urns(seed):
    """Nobody came for them."""
    rnd = random.Random(seed); o = []
    for i in range(9):
        a = i * 2.4; d = .34 * math.sqrt(i + .3) * 1.25; s = rnd.uniform(.75, 1.25); br = i % 4 == 2
        p = lathe([(.10, 0), (.16, .05), (.24, .22), (.25, .36), (.15, .52), (.11, .57), (.15, .62)] if not br else [(.10, 0), (.16, .05), (.24, .22), (.26, .34)], seg=10).rough(.012, 5, i); p.scale(s)
        if i % 3 == 1: p.rot(80, 0, rnd.uniform(0, 360)).move(0, 0, .2 * s)
        o.append(burnt(p.move(math.cos(a) * d, math.sin(a) * d), rnd.choice(('#7d5a44', '#6b4a3a', '#8a7460')), .75, i, .45))
        if br: o.append(burnt(rock(.2 * s, i, .5, 1).move(math.cos(a) * d, math.sin(a) * d, .30 * s), ASH, 1, i, 0))
    return o


def kiln():
    """A beehive oven for people. The door faces -Y."""
    o = []; rnd = random.Random(4); R0 = 2.3; H = 3.9; n = 11
    for k in range(n):
        z = H * (k / n) ** .92; z2 = H * ((k + 1) / n) ** .92; r = R0 * math.sqrt(max(.03, 1 - (z / (H * 1.02)) ** 2.1)); m = max(5, int(2 * math.pi * r / .62)); 
        for i in range(m):
            a = (i + .5 * (k % 2)) * 2 * math.pi / m; x, y = math.cos(a) * r, math.sin(a) * r
            if y < 0 and abs(x) < .74 and z < 1.9: continue
            if k > 7 and 1.2 < a < 2.6: continue
            t = 2 * math.pi * r / m; b = box(.42, t - .03, z2 - z + .03, .14).rot(0, -math.degrees(math.asin(min(.9, z / (H * 1.25)))) * .75, math.degrees(a) + rnd.uniform(-2, 2)).move(x * .97, y * .97, z).rough(.02, 3, rnd.random() * 9); o.append(burnt(b, rnd.choice((BRICK, BRICK, '#5a3529', '#8a5238')), .75, rnd.random() * 4, .45))
    for i in range(7):   # door arch
        a = math.pi * (i + .5) / 7; o.append(burnt(box(.36, .7, .42, .12).move(0, 0, -.21).rot(0, 90 - math.degrees(a) + 90).move(math.cos(a) * .90, -2.05, 1.15 + math.sin(a) * .88), '#5a3529', .5, i))
    for s in (-1, 1): o.append(burnt(box(.36, .7, 1.2, .1).move(s * .90, -2.05, -.05), '#5a3529', .4, s))
    o.append(glow(tube([(0, -1.35, .15), (0, -1.45, .9), (0, -1.40, 1.75)], [(.80, .15), (.78, .15), (.35, .1)], seg=12, sub=2), '#ff7a18')); o.append(glow(rock(.55, 3, .4, 2).move(0, -1.75, .12), HOTTER))
    for i in range(6): o.append(tube([(-.62 + .25 * i, -2.22, .05), (-.62 + .25 * i, -2.24, 1.0), (-.62 + .25 * i, -2.2, 1.3 + .5 * math.sin((i + .5) / 6 * 3.14))], [.035] * 3, seg=5, sub=1).paint(IRON, METAL, wear=.4))
    o.append(tube([(-.85, -2.26, .8), (.85, -2.26, .8)], [.04, .04], seg=5, sub=1).paint(IRON, METAL)); o.append(burnt(lathe([(.42, H - .5), (.36, H + .25), (.44, H + .32), (.40, H + .45)], seg=10).rough(.02, 3), '#4a2d24', .7, 3))
    for i in range(9): a = rnd.uniform(0, 6.28); o.append(burnt(rock(rnd.uniform(.15, .4), i, .6, 1).move(math.cos(a) * 2.7, math.sin(a) * 2.7, 0), BRICK, .9, i))
    return o


def chimney():
    """A stack that outlived its furnace."""
    o = []; rnd = random.Random(9); H = 13.5; z = -.3; k = 0
    while z < H:
        r = 1.45 - .055 * z; h = .52; m = 11; lean = .012 * z * z * .25
        for i in range(m):
            a = (i + .5 * (k % 2)) * 2 * math.pi / m; 
            if z > H - 2.6 and math.sin(a + .6) > .1 + (H - z) * .32: continue
            o.append(burnt(box(.40, 2 * math.pi * r / m - .02, h - .02, .1).rot(0, 0, math.degrees(a)).move(math.cos(a) * r + lean, math.sin(a) * r, z), BRICK if (k // 5) % 3 else '#4a2d26', .5, i + k, .5))
        z += h; k += 1
    for q in (3.2, 7.4): r = 1.70 - .055 * q; o.append(tube([(r * math.cos(t) + .003 * q * q, r * math.sin(t), q) for t in [j * .3927 for j in range(17)]], [(.07, .12)] * 17, seg=5, sub=1).paint(IRON, METAL, wear=.4))
    o.append(glow(rock(1.0, 5, .3, 2).move(.45, 0, H - 3.4), HOT)); return o + [burnt(p, BRICK, .9, 2) for p in rubble(12, 2.6, 5, .4)]


def bellshape(R_, H, seg=26, c0=BRONZE, c1='#3a3230', seed=0, cold=False):
    S = [(1, 0), (1.05, .045), (.94, .13), (.76, .34), (.66, .60), (.58, .83), (.40, .96), (.08, 1)]
    p = lathe([(R_ * a, H * b) for a, b in S], seg=seg); i = lathe([(R_ * a * .92, H * b * .96 + .02) for a, b in S], seg=seg); i.F = [tuple(reversed(f)) for f in i.F]; o = [p, i]
    for z, r in ((.16, .91), (.57, .675), (.78, .61)): o.append(tube([(R_ * r * math.cos(a), R_ * r * math.sin(a), H * z) for a in [k * 6.2832 / seg for k in range(seg + 1)]], [R_ * .032] * (seg + 1), seg=5, sub=1))
    a, b = hexc(c0), hexc(c1)
    for q in o: q.paint('#ffffff', METAL, wear=.5); q.color = lambda v, n: a + (b - a) * max(0, min(1, .5 + 1.5 * fbm(v, 1.4 / R_, seed)))
    return o


def bell_cold():
    """Quenched, hung, and never rung. Hangs from z = 0 so that it can swing."""
    o = [p.move(0, 0, -1.55) for p in bellshape(.72, 1.25, 20, '#56707c', '#2f4450', 3)]
    o.append(tube([(-.16, 0, -.32), (-.18, 0, -.12), (0, 0, .02), (.18, 0, -.12), (.16, 0, -.32)], [.06] * 5, seg=6).paint(IRON, METAL)); o += [horn([(0, 0, -.5), (0, 0, -1.2), (0, 0, -1.72)], .05, r1=.05).paint(IRON, METAL), rock(.13, 2, 1, 2).move(0, 0, -1.72).paint(COLD, GLOW)]
    for i in range(9): a = i * .7; o.append(tube([(.705 * math.cos(a), .705 * math.sin(a), -1.40), (.70 * math.cos(a + .22), .70 * math.sin(a + .22), -1.28), (.60 * math.cos(a + .1), .60 * math.sin(a + .1), -1.18 + .05 * (i % 2))], [.014, .02, .010], seg=4, sub=1).paint(COLD, GLOW))
    return o


def gallows():
    """The iron frame a cold bell hangs in."""
    o = []
    for s in (-1, 1):
        o.append(burnt(tube([(s * 1.45, 0, -.3), (s * 1.38, 0, 1.6), (s * 1.30, 0, 3.05)], [(.14, .16), (.12, .14), (.11, .13)], seg=6, sub=1, sq=5), IRON, .3, s, .6, METAL)); o.append(tube([(s * 1.42, 0, 1.0), (s * 1.75, 0, -.1)], [.07, .07], seg=5, sub=1).paint(IRON, METAL))
        for y in (-1, 1): o.append(tube([(s * 1.38, 0, 1.5), (s * 1.45, y * .8, -.1)], [.06, .07], seg=5, sub=1).paint(IRON, METAL))
        o.append(burnt(box(.62, .62, .34, .15).move(s * 1.45, 0, -.12), BASALT, .9, s))
    o.append(burnt(tube([(-1.75, 0, 3.02), (0, 0, 3.16), (1.75, 0, 3.02)], [(.13, .15), (.15, .17), (.13, .15)], seg=6, sub=2, sq=5), IRON, .8, 2, .3, METAL)); return o


def great_bell():
    """The First Casting. Cracked from lip to crown; you walk in through the crack."""
    o = []; R_, H, seg = 4.6, 7.6, 40; S = [(1.0, 0), (1.05, .045), (.96, .12), (.82, .30), (.72, .55), (.64, .80), (.46, .94), (.10, 1.0)]
    def wall(a0, a1, n):
        P, r = smooth_path([(0, 0, z * H) for _, z in S], [q * R_ for q, _ in S], 2); g = []
        for q, w in zip(P, r):
            row = []
            for k in range(n + 1): j = .22 * math.sin(q[2] * 2.3 + (k > 0) * 2) + .12 * math.sin(q[2] * 5.1) if k in (0, n) else 0; a = R(a0 + (a1 - a0) * k / n) + j / max(w[0], .5); row.append((w[0] * math.cos(a), w[0] * math.sin(a), q[2]))
            g.append(row)
        return thicken(g, .42)
    for a0, a1, n in ((-66, 72, 15), (108, 246, 15)): o.append(wall(a0, a1, n))
    for z, r in ((.135, .965), (.52, .745), (.76, .665)):
        for a0, a1 in ((-60, 66), (114, 240)): o.append(tube([(R_ * r * math.cos(R(a)), R_ * r * math.sin(R(a)), H * z) for a in np.linspace(a0, a1, 14)], [.14] * 14, seg=6, sub=1))
    b, g = hexc('#6f5630'), hexc('#2c2523')
    for p in o: p.paint('#ffffff', METAL, wear=.45); p.color = lambda v, n: b + (g - b) * max(0, min(1, .55 + 1.7 * fbm(v, .5, 3)))
    for k in range(12): a = R(-58 + 28 * k); r = .885 * R_; c = tube([(r * math.cos(a), r * math.sin(a), 1.75), (r * .985 * math.cos(a + .03), r * .985 * math.sin(a + .03), 2.6)], [(.05, .13), (.04, .09)], seg=6, sub=1); o.append(c.paint('#8a6c3c', METAL, wear=.6))
    for p in o: p.rot(5, -7).move(0, 0, -.7)
    rnd = random.Random(3)
    for i in range(26): a = rnd.uniform(0, 6.28); d = rnd.uniform(4.6, 6.4); (o.append(burnt(rock(rnd.uniform(.3, .85), i, .55, 2).move(math.cos(a) * d, math.sin(a) * d, -.1), BASALT, .95, i)) if abs(math.cos(a)) > .45 else None)
    return o


def ladle():
    """A casting ladle the size of a house, lying where they dropped it, still pouring."""
    o = []; S = [(1.6, 0), (2.4, .25), (2.75, 1.4), (2.95, 3.2), (3.1, 3.9)]; p = lathe(S, seg=28, sub=2); i = lathe([(1.3, .3), (2.1, .5), (2.5, 1.5), (2.7, 3.2), (2.9, 3.92)], seg=28, sub=2); i.F = [tuple(reversed(f)) for f in i.F]
    o += [burnt(p.rough(.05, .8), IRON, .55, 1, .5, METAL, .4), i.rough(.06, 1).paint('#4a2015', METAL, wear=.1)]
    for z, r in ((.9, 2.68), (2.3, 2.94), (3.8, 3.18)): o.append(tube([(r * math.cos(a), r * math.sin(a), z) for a in [k * 6.2832 / 28 for k in range(29)]], [(.12, .20)] * 29, seg=6, sub=1).paint('#4d4240', METAL, wear=.6))
    for k in range(20): a = k * .314; o.append(rock(.12, k, .8, 1).move(3.04 * math.cos(a), 3.04 * math.sin(a), 2.3).paint('#5a4d48', METAL, wear=.6))
    for s in (-1, 1): o.append(lathe([(.62, 0), (.62, .5), (.45, .62), (.45, 1.0)], seg=12).rot(0, s * 90).move(s * 2.85, 0, 2.6).paint(IRON, METAL, wear=.5))
    o.append(tube([(-3.7, 0, 2.6), (-3.9, .1, 5.2), (-2.4, .1, 7.2), (0, .1, 7.9), (2.4, .1, 7.2), (3.9, .1, 5.2), (3.7, 0, 2.6)], [(.26, .34)] * 7, seg=7, sub=3).paint(IRON, METAL, wear=.5))
    o.append(tube([(0, -2.9, 3.5), (0, -3.6, 3.95), (0, -4.1, 4.05)], [(1.0, .5), (.7, .3), (.5, .15)], seg=8, sub=1).paint(IRON, METAL, wear=.5)); o.append(glow(lathe([(2.6, 2.9), (2.55, 3.02), (.05, 3.10)], seg=24), HOTTER))
    for q in o: q.rot(68, 0, 0).move(0, 2.0, 2.4)
    o.append(glow(tube([(0, -1.6, 1.0), (0, -2.9, .42), (.3, -4.6, .16), (.1, -6.4, .02)], [(1.7, .35), (1.5, .22), (1.7, .16), (1.0, .06)], seg=12, sub=3), HOTTER))
    rnd = random.Random(2)
    for k in range(22): a = rnd.uniform(0, 6.28); o.append(burnt(rock(rnd.uniform(.25, .7), k, .5, 2).move(math.cos(a) * 3.6, 1.6 + math.sin(a) * 3.4, -.05), BASALT, .9, k)) if not (math.sin(a) < -.6) else None
    return o


def ribs():
    """Something that came to eat the ash."""
    o = []; bn = '#8d8272'
    for i in range(9):
        y = -7 + 1.7 * i; s = math.sin((i + 1.2) / 10.4 * math.pi); h = 1.6 + 3.4 * s; w = 1.0 + 2.1 * s
        for m in (-1, 1):
            if (i, m) in ((3, 1), (6, -1)): h2 = h * .5; P = [(m * .2, y, h + .3), (m * w * .7, y + .1, h + .35)]; r = [.22, .12]
            else: P = [(m * .2, y, h + .3), (m * w * .75, y + .1, h + .45), (m * w * 1.15, y + .15, h * .55), (m * w * .95, y - .1, -.35)]; r = [.22, .23, .19, .10]
            o.append(burnt(tube(P, r, seg=7, sub=3).rough(.04, 1.5, i), bn, .8, i, .3))
        o.append(burnt(rock(.46, i, .9, 2).scale(1, 1.25, 1).move(0, y, h + .35).rough(.05, 2, i), bn, .9, i, .2)); o.append(burnt(horn([(0, y, h + .5), (0, y + .15, h + 1.3), (0, y + .5, h + 1.75)], .16, seg=5), bn, .7, i))
    o.append(burnt(tube([(0, -8.2, 1.8), (0, -9.4, 1.55), (0, -11.0, 1.0), (0, -12.4, .55)], [(.8, .7), (1.05, .85), (.75, .55), (.30, .22)], seg=12, sub=3).rough(.06, 1.2), bn, .85, 3, .2))
    for m in (-1, 1):
        o.append(tube([(m * .62, -9.9, 1.75), (m * .80, -10.05, 1.65), (m * .72, -10.4, 1.45)], [.10, .22, .08], seg=7).paint('#120d0b', BONE, wear=0)); o.append(burnt(horn([(m * .6, -8.8, 2.1), (m * 1.5, -8.0, 2.9), (m * 1.9, -6.6, 3.0)], .30, seg=7), bn, .7, 5))
        o.append(burnt(tube([(m * .75, -9.0, .9), (m * .72, -10.6, .35), (m * .25, -12.2, .02)], [.22, .18, .08], seg=6), bn, .5, 6))
        for k in range(7): o.append(horn([(m * (.62 - .07 * k), -10.7 - .26 * k, .95 - .07 * k), (m * (.64 - .07 * k), -10.75 - .26 * k, .45 - .05 * k)], .08, seg=5, sub=1).paint('#c9bda3', BONE))
    for i in range(6): t = i / 5; o.append(burnt(rock(.42 - .05 * i, i, .8, 2).move(.3 * i, 8.6 + 1.0 * i, 1.4 - .28 * i), bn, .9, i, .2))
    return o


def runner():
    """A casting channel on piers. Metal still runs in it. 8 m along X."""
    o = []; rnd = random.Random(6)
    for x in (-2.6, 2.6): 
        for k in range(5): o.append(burnt(box(1.25 - .06 * k, 1.35 - .06 * k, .56, .1).rot(0, 0, rnd.uniform(-3, 3)).move(x, 0, -.2 + .55 * k).rough(.02, 2, k), BRICK if k % 2 else '#5a3529', .5, k + x, .5))
    for s in (-1, 1):
        for i in range(8): o.append(burnt(box(.98, .34, .62, .12).rot(rnd.uniform(-2, 2), 0, rnd.uniform(-2, 2)).move(-3.5 + i, s * .56, 2.60), BASALT, .8, i))
    for i in range(8): o.append(burnt(box(.98, 1.3, .28, .1).move(-3.5 + i, 0, 2.42), BASALT, .3, i))
    o.append(glow(tube([(-4, 0, 2.88), (-1, .02, 2.90), (1.5, -.02, 2.87), (4, 0, 2.88)], [(.40, .10)] * 4, seg=8, sub=2), HOTTER))
    for x in (-1.2, .9): o.append(glow(horn([(x, -.72, 2.86), (x + .02, -.80, 2.4), (x, -.78, 1.75)], .07, seg=5), HOT))
    return o


def cone():
    """A small volcano for the skyline."""
    rnd = random.Random(12); p = tube([(0, 0, -2), (0, 0, 3), (.3, 0, 9), (.2, .3, 15), (0, .2, 19), (0, .2, 20.5)], [19, 14.5, 9, 5.2, 3.2, 2.6], seg=30, sub=3); p.rough(1.1, .16, 4).rough(.35, .5, 7); p.smooth = 50; o = [burnt(p, BASALT, .75, 2, .42)]
    o.append(glow(lathe([(2.3, 20.0), (.1, 20.3)], seg=14).move(0, .2, 0), HOTTER))
    for i in range(6):
        a = i * 1.05 + .3; P = []
        for z, r in ((20.6, 2.6), (17.5, 4.2), (13, 6.6), (8.5, 9.6 + rnd.random()), (4 + 3 * (i % 2), 13.0 - 2.4 * (i % 2))): a += rnd.uniform(-.10, .10); P.append((math.cos(a) * r, math.sin(a) * r + .1, z))
        o.append(glow(tube(P, [.55, .5, .45, .35, .08], seg=5, sub=3), HOT))
    return o


def crag(seed):
    """Perimeter: a broken wall of basalt."""
    rnd = random.Random(seed); o = []; r = .95
    for i in range(-6, 7):
        for j in range(4):
            x = r * 1.74 * (i + .5 * (j % 2)); h = (2.2 + 2.6 * j + 2.4 * fbm((i * .3, j * .2, 0), 1, seed)) * rnd.uniform(.8, 1.15)
            if h > .6: o.append(burnt(hexcol(r, h, seed * 10 + i * 5 + j, rnd.uniform(-1.5, 1.5)).move(x, j * r * 1.5 - 1.5, -.6), BASALT if (i + j) % 3 else '#3a343a', .85, i * j))
    for i in range(8): o.append(burnt(rock(rnd.uniform(.5, 1.4), seed + i, .6, 2).move(rnd.uniform(-9, 9), rnd.uniform(-4, -2.4), 0), BASALT, .95, i))
    return o


def shorewall():
    """The rim that rises when the fight begins: seven metres of standing basalt with fire behind it."""
    rnd = random.Random(31); o = []; r = .46
    for i in range(-4, 5): 
        for j in range(2): x = r * 1.74 * (i + .5 * j); h = rnd.uniform(1.3, 2.7) + .5 * j; o.append(burnt(hexcol(r, h, i * 3 + j + 40, rnd.uniform(-5, 5)).move(x, j * .75, -.3), BASALT, .6, i))
    for i in range(6): x = -2.9 + 1.15 * i; o.append(glow(tube([(x, -.05, -.2), (x + .1, -.12, .5), (x + .05, .1, 1.2)], [(.12, .3), (.09, .25), .02], seg=5, sub=1), HOT))
    return o


def jag():
    """What the ground pushes up: glass with the metal still running off it. Origin at the soil line."""
    rnd = random.Random(5); o = [shard(2.6, .42, 1, (3, 0))]
    for i in range(6): a = i * 1.05; o.append(shard(rnd.uniform(1.1, 1.9), .27, 5 + i, (rnd.uniform(16, 30), 0)).rot(0, 0, math.degrees(a) + 90).move(math.cos(a) * .32, math.sin(a) * .32))
    for i in range(5): a = i * 1.26 + .4; o.append(glow(horn([(math.cos(a) * .40, math.sin(a) * .40, -.2), (math.cos(a) * .36, math.sin(a) * .36, .5), (math.cos(a) * .22, math.sin(a) * .22, 1.15)], .10, seg=5), '#ff5a1c'))
    return o


def bomb():
    """A stone off the hill's back."""
    o = [glow(rock(.44, 3, 1, 2), HOTTER)]; rnd = random.Random(3)
    for i in range(13): d = np.array([rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)]); d /= np.linalg.norm(d); o.append(burnt(rock(rnd.uniform(.18, .27), i, .8, 1).move(*(d * .36)), '#1f1a1c', 0, i))
    return o


def slagheap(seed):
    rnd = random.Random(seed); o = []
    for i in range(12): a = rnd.uniform(0, 6.28); d = rnd.uniform(0, 1.6); o.append(burnt(rock(rnd.uniform(.35, .85) * (1.3 - d * .4), seed + i, .65, 2).move(math.cos(a) * d, math.sin(a) * d, .5 - d * .3), '#37302f' if i % 3 else '#4a3a34', .8, i))
    for i in range(4): a = i * 1.7; o.append(glow(rock(.18, i, .6, 1).move(math.cos(a) * .9, math.sin(a) * .9, .32), HOT))
    return o


def cart():
    """An ash cart that never got back."""
    o = []; W = '#3a2a22'
    for i in range(6): o.append(burnt(box(2.3, .24, .08, .1).move(0, -.62 + .25 * i, .75), W, .8, i, .3, WOOD))
    for s in (-1, 1):
        for k in range(2): o.append(burnt(box(2.3, .08, .24, .1).move(0, s * .76, .84 + .27 * k), W, .5, k, .4, WOOD))
        o.append(tube([(.35 + .62 * math.cos(a), s * .92, .55 + .62 * math.sin(a)) for a in [k * .5236 for k in range(13)]], [(.05, .06)] * 13, seg=5, sub=1).paint(W, WOOD))
        for k in range(6): a = k * 1.047; o.append(tube([(.35, s * .92, .55), (.35 + .6 * math.cos(a), s * .92, .55 + .6 * math.sin(a))], [.035, .03], seg=4, sub=1).paint(W, WOOD))
        o.append(burnt(tube([(-1.1, s * .5, .75), (-2.5, s * .42, .35), (-2.9, s * .4, .06)], [.05, .05, .04], seg=5, sub=1), W, .5, s, .4, WOOD))
    o.append(burnt(rock(.85, 4, .5, 2).scale(1.15, .8, .8).move(.1, 0, .98), ASH, 1, 2, -.5))
    for i, a in enumerate((.3, 1.9, 4.0)): p = lathe([(.07, 0), (.12, .04), (.10, .10), (.03, .12)], seg=8).scale(1.4).move(.1 + .4 * math.cos(a), .35 * math.sin(a), 1.28); o.append(p.paint('#b5a88c', BONE))
    return o


def brazier_iron():
    """Road lamp: a slag pot on a pole."""
    o = [burnt(tube([(0, 0, -.2), (0, 0, 1.2), (0, 0, 1.75)], [.09, .06, .06], seg=6, sub=1), IRON, .3, 1, .6, METAL), turn([(.10, 1.7), (.30, 1.82), (.38, 2.05), (.34, 2.08), (.25, 1.95)], 10).paint(IRON, METAL, wear=.5), glow(rock(.27, 2, .6, 2).move(0, 0, 2.03), HOTTER)]
    for i in range(3): a = i * 2.094; o.append(tube([(0, 0, .5), (.32 * math.cos(a), .32 * math.sin(a), .1), (.42 * math.cos(a), .42 * math.sin(a), -.1)], [.045, .04, .04], seg=5).paint(IRON, METAL))
    return o


def stubble(seed, tall=1.0):
    rnd = random.Random(seed); V = []; F = []; C = [hexc(c) for c in ('#4a3d38', '#6a5a4e', '#2f2726')]
    for i in range(9):
        a = rnd.uniform(0, 6.28); d = rnd.uniform(.02, .3); x, y = math.cos(a) * d, math.sin(a) * d; h = tall * rnd.uniform(.3, .85); w = .022; l = rnd.uniform(-.3, .3); k = len(V); n = np.array([-math.sin(a), math.cos(a), 0]) * w
        o = np.array([x, y, 0.]); m = np.array([x + l * .3, y + l * .2, h * .6]); t = np.array([x + l, y + l * .5, h]); V += [o - n, o + n, m + n * .8, m - n * .8, t]; F += [(k, k + 1, k + 2, k + 3), (k + 3, k + 2, k + 4)]
    p = Part(V, F); p.paint('#ffffff', CLOTH, wear=0); p.color = lambda v, n: C[int(abs(v[0] * 77 + v[1] * 31)) % 3] * (.7 + .6 * v[2]); return [p]


def clinker(seed):
    rnd = random.Random(seed); o = []
    for i in range(6): a = i * 1.05; d = rnd.uniform(.1, .5); o.append(burnt(rock(rnd.uniform(.05, .15), seed + i, .7, 1).move(math.cos(a) * d, math.sin(a) * d, .01), BASALT, .6, i, .5))
    for p in o: p.mat = STONE
    return o


KIT = dict(
    spire_a=lambda: columns(1, 0, 1.9, 7.0), spire_b=lambda: columns(4, 0, 1.4, 4.2, .36), spire_c=lambda: columns(9, 0, 2.7, 10.5, .52), stump_col=lambda: columns(6, 0, 1.5, 1.3, .38, .5),
    obsidian_a=lambda: obsidian(2, 7, 4.2), obsidian_b=lambda: obsidian(5, 6, 2.4), stake_a=lambda: stake(1), stake_b=lambda: stake(4), stake_c=lambda: stake(8), urns=lambda: urns(3), kiln=kiln, chimney=chimney, gallows=gallows, bell_cold=bell_cold,
    great_bell=great_bell, ladle=ladle, ribs=ribs, runner=runner, cone=cone, crag_a=lambda: crag(1), crag_b=lambda: crag(3), shorewall=shorewall, jag=jag, bomb=bomb, slag_a=lambda: slagheap(1), slag_b=lambda: slagheap(7), cart=cart, lamp=brazier_iron,
    rock_a=lambda: [burnt(rock(1.4, 23, .75, 3).rough(.14, 1.1), BASALT, .95, 2)], rock_b=lambda: [burnt(rock(.7, 29, .8, 2).rough(.07, 2), BASALT, .95, 4)], stubble_a=lambda: stubble(1), stubble_b=lambda: stubble(2, .7), clinker=lambda: clinker(3))
BIG = dict(cone=5, crag_a=2.5, crag_b=2.5, great_bell=2.5, ladle=2, chimney=1.2, kiln=1.2, ribs=1.5, spire_c=1.4, runner=1.0)
SOFT = ('stubble', 'clinker', 'jag', 'bomb', 'bell_cold')

if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; out, prev = a[0], a[1]; names = a[2:] or list(KIT)
    d = os.path.join(out, 'environments/ashen_wasteland'); os.makedirs(d, exist_ok=True)
    for n in names:
        reset(); parts = [p for p in KIT[n]() if p is not None]; big = BIG.get(n, .7); soft = n.startswith(SOFT)
        ob, V, own = build_mesh(n, parts, ao_dist=big, grime_h=0 if soft else min(.8, big * .5), grime='#8d857b', ao_strength=.35 if soft else .8, uvscale=.25 if not soft else .6)
        export(os.path.join(d, n + '.glb'), False); print('MODEL', n, 'tris', ob['tris'], flush=True)
        if prev != '-': preview(os.path.join(prev, 'wenv_' + n + '.png'), [ob], (400, 400))
