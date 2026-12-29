"""Everything that walks, rolls or hangs in the Ancient Abyss, and the God Beneath. Run like characters.py."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from charlib import *
from characters import Body, joints, human_bones, limb, L, Rr, gait, hold, dead_fall
from waste_env import turn, chain
from abyss_env import pale, gold, glass, lit, hoop, slab, face_mesh, hand_parts, godskin, crystal, IVORY, IVORY2, GOLD

NIGHT, NIGHT2, PORC, STAR, SUN = '#1b1534', '#2c2352', '#d8cede', '#ffdcf4', '#fff0c0'


def night(p, w=None, seed=0):
    a, b = hexc(NIGHT), hexc('#453a78'); p.paint('#ffffff', FLESH, w, wear=.10); p.color = lambda v, n: a + (b - a) * max(0, min(1, .30 + .30 * n[2] + .8 * fbm(v, 2.4, seed))); return p


def porc(p, w=None, seed=0, c=PORC):
    a, b = hexc(c), hexc('#6a5f8a'); p.paint('#ffffff', BONE, w, wear=.12); p.color = lambda v, n: a + (b - a) * max(0, min(1, .15 - .45 * n[2] + .9 * fbm(v, 2.0, seed) - .1)); return p


def au(p, w=None, seed=0): gold(p, seed); p.w = w; return p
def star(p, w=None, c=STAR): lit(p, c); p.w = w; return p
def wt(parts, w):
    for p in parts: p.w = w
    return parts


def mask(k, n=10, m=12, thick=.03):
    G = face_mesh(k, n, m); p = thicken(G, thick); p.smooth = 70; return p


# ------------------------------------------------------------------ swarm
def nulling():
    """Runs on its hands. Where the head should be there is a hoop, and in the hoop there is somewhere else."""
    B = Body(); W = chain_weight(['body', 'chest'], [.35, 0, -.45], axis=1)
    B.add(night(tube([(0, .34, .48), (0, .16, .58), (0, -.08, .70), (0, -.26, .72)], [(.09, .08), (.12, .11), (.19, .15), (.10, .10)], seg=8), W, 1))
    for i in range(5): B.add(porc(horn([(0, .24 - .11 * i, .62 + .035 * i), (0, .29 - .11 * i, .76 + .04 * i), (0, .38 - .11 * i, .82 + .05 * i)], .030, seg=4, sub=1), 'body' if i < 3 else 'chest', i))
    B.add(night(tube([(0, -.22, .72), (0, -.34, .80), (0, -.40, .86)], [.07, .05, .05], seg=6), 'head', 2))
    B.add(porc(tube([(.225 * math.cos(a), -.45 + .05 * math.sin(a), 1.02 + .225 * math.sin(a)) for a in [k * .4488 for k in range(15)]], [(.046, .038)] * 15, seg=6, sub=1), 'head', 3)); B.add(star(rock(.058, 2, 1, 1).move(0, -.45, 1.02), 'head'))
    for i in range(6): a = i * 1.047 + .3; B.add(star(horn([(.05 * math.cos(a), -.45, 1.02 + .05 * math.sin(a)), (.15 * math.cos(a), -.45, 1.02 + .15 * math.sin(a))], .014, seg=4, sub=1), 'head'))
    s, e, h = (.17, -.16, .72), (.34, -.12, .42), (.30, -.24, .06); f = (.33, -.40, .02)
    B.both(night(tube([s, e, h], [.062, .050, .036], seg=6, sub=2), joint_weight('armU.L', 'armL.L', e, (0, 0, -1), .05)))
    for i in range(3): B.both(porc(horn([h, (h[0] - .05 + .06 * i, -.34, .06), (h[0] - .08 + .10 * i, -.46, .015)], .024, seg=4, sub=1), 'armL.L', i))
    B.both(night(tube([(.08, .30, .48), (.15, .36, .28), (.13, .28, .03)], [.060, .042, .034], seg=6, sub=2), 'leg.L'))
    bones = {'root': ((0, 0, 0), (0, 0, .2), None), 'body': ((0, .30, .5), (0, 0, .62), 'root'), 'chest': ((0, 0, .62), (0, -.24, .72), 'body'), 'head': ((0, -.24, .74), (0, -.45, 1.0), 'chest')}
    for q, m in (('.L', 1), ('.R', -1)): g = lambda p: (p[0] * m, p[1], p[2]); bones['armU' + q] = (g(s), g(e), 'chest'); bones['armL' + q] = (g(e), g(h), 'armU' + q); bones['leg' + q] = (g((.08, .30, .48)), g((.13, .28, .03)), 'body')
    def gl(ph): s = lambda o: math.sin((ph + o) * 6.283); return {'body': (9 * s(.0), 4 * s(.2), 0, 0, 0, .07 * max(0, s(.2))), 'chest': (-13 * s(.05), 0, 0), 'head': (10 * s(.0), 7 * s(.1), 0), 'armU.L': (44 * s(.25), 0, 0), 'armL.L': (-20 - 20 * s(.5), 0, 0), 'armU.R': (44 * s(.13), 0, 0), 'armL.R': (-20 - 20 * s(.38), 0, 0), 'leg.L': (-46 * s(.25), 0, 0), 'leg.R': (-46 * s(.15), 0, 0)}
    up = {'body': (-34, 0, 0, 0, .05, .05), 'chest': (-28, 0, 0), 'head': (-14, 0, 0), 'armU.L': (-120, -26, 0), 'armU.R': (-120, 26, 0), 'armL.L': (-34, 0, 0), 'armL.R': (-34, 0, 0), 'leg.L': (30, 0, 0), 'leg.R': (30, 0, 0)}
    dn = {'body': (18, 0, 0, 0, -.20, 0), 'chest': (16, 0, 0), 'head': (24, 0, 0), 'armU.L': (-48, 8, 0), 'armU.R': (-48, -8, 0), 'leg.L': (-30, 0, 0), 'leg.R': (-30, 0, 0)}
    C = {'move': [(1 + round(14 * i / 8), gl(i / 8)) for i in range(9)], 'attack': [(1, gl(0)), (9, up), (12, dn), (22, gl(0))], 'death': [(1, gl(0)), (5, {**up, 'body': (-60, 24, 0, 0, .1, .16)}), (14, {'body': (-168, 16, 24, 0, .1, -.30), 'chest': (30, 0, 0), 'head': (40, 0, 0), 'armU.L': (-60, -50, 0), 'armU.R': (-40, 60, 0), 'armL.L': (-60, 0, 0), 'armL.R': (-70, 0, 0), 'leg.L': (60, 0, 0), 'leg.R': (30, 0, 0)})]}
    return B, bones, C, 'enemies/nulling.glb', {'ao': .25, 'grime': 0}


def saint():
    """A robe with a face hung on it. It never takes a step."""
    B = Body(); W = chain_weight(['low', 'mid', 'body'], [.05, .55, 1.05, 1.8])
    fold = lambda k: (lambda v: np.array([v[0] * (1 + k * math.sin(math.atan2(v[1], v[0]) * 8) * max(0, 1.2 - v[2])), v[1] * (1 + k * math.sin(math.atan2(v[1], v[0]) * 8) * max(0, 1.2 - v[2])), v[2]]))
    B.add(pale(tube([(0, .10, .16), (0, .06, .5), (0, .02, .95), (0, .0, 1.32), (0, .0, 1.56), (0, .0, 1.68)], [(.36, .34), (.29, .27), (.20, .17), (.24, .16), (.20, .13), (.06, .06)], seg=16, sub=3).warp(fold(.16)), '#5b5480', 2, .6, CLOTH, 0)).w = W
    for i in range(9): a = i * .698; x, y = .33 * math.cos(a), .10 + .31 * math.sin(a); B.add(pale(blade([(0, .085, .012), (-.20, .06, .010), (-.42 - .10 * (i % 3), .008, .004, .03)]).rot(0, 0, math.degrees(a) + 90).move(x, y, .24), '#4a4470', i, .5, CLOTH, 0)).w = 'low'
    B.add(au(tube([(.20 * math.cos(a), -.01 + .155 * math.sin(a), 1.02 + .02 * math.sin(a * 3)) for a in [k * .5236 for k in range(13)]], [.022] * 13, seg=5, sub=1), 'mid')); B.add(au(blade([(0, .05, .01), (-.30, .055, .01), (-.52, .02, .006)]).move(0, -.19, 1.02), 'mid'))
    B.add(night(rock(.135, 3, 1.25, 2).move(0, -.02, 1.86), 'head')); B.add(porc(mask(.185, 9, 11, .018).move(0, -.045, 1.86), 'head', 1))
    for x in (-.05, .05): B.add(night(rock(.022, 2, .55, 1).move(x, -.150, 1.888), 'head')); B.add(star(horn([(x, -.160, 1.87), (x * 1.05, -.158, 1.80), (x * 1.1, -.140, 1.74)], .007, seg=4, sub=1), 'head', SUN))
    B.add(au(hoop(.335, .018, .045, tilt=(84, 0, 0), at=(0, .10, 1.94), n=26), 'halo')); B.add(au(hoop(.235, .010, .020, tilt=(84, 0, 0), at=(0, .11, 1.94), n=20), 'halo'))
    for i in range(10): a = i * .628; B.add(au(horn([(.33 * math.cos(a), .10, 1.94 + .33 * math.sin(a)), ((.43 + .05 * (i % 2)) * math.cos(a), .10, 1.94 + (.43 + .05 * (i % 2)) * math.sin(a))], .018, seg=4, sub=1), 'halo'))
    s, e, h = (.21, 0, 1.52), (.42, -.06, 1.26), (.40, -.36, 1.14)
    B.both(pale(tube([s, ((s[0] + e[0]) / 2, -.02, 1.40), e, ((e[0] + h[0]) / 2, -.20, 1.17), (h[0], -.33, 1.10)], [(.085, .08), (.08, .08), (.085, .09), (.10, .13), (.12, .19)], seg=9, sub=2), '#5b5480', 5, .5, CLOTH, 0)).w = joint_weight('armU.L', 'armL.L', e, (0, -1, 0), .05); B[-1].w = mirror(B[-2]).w
    for i in range(4): B.both(porc(horn([(h[0] - .05 + .035 * i, -.38, 1.15), (h[0] - .07 + .045 * i, -.54, 1.16 - .02 * abs(i - 1.5)), (h[0] - .08 + .05 * i, -.68, 1.08)], .019, seg=4, sub=1), 'armL.L', i))
    bones = {'root': ((0, 0, 0), (0, 0, .2), None), 'body': ((0, .02, 1.05), (0, 0, 1.65), 'root'), 'mid': ((0, .02, 1.05), (0, .06, .55), 'body'), 'low': ((0, .06, .55), (0, .1, .05), 'mid'), 'head': ((0, 0, 1.68), (0, 0, 2.0), 'body'), 'halo': ((0, .10, 1.94), (0, .10, 2.2), 'head')}
    for q, m in (('.L', 1), ('.R', -1)): g = lambda p: (p[0] * m, p[1], p[2]); bones['armU' + q] = (g(s), g(e), 'body'); bones['armL' + q] = (g(e), g(h), 'armU' + q)
    def gl(ph): s = lambda o: math.sin((ph + o) * 6.283); return {'body': (11 + 2 * s(0), 3 * s(.1), 0, 0, 0, .05 * s(0)), 'mid': (-20 + 4 * s(-.1), 0, 0), 'low': (-16 + 8 * s(-.25), 4 * s(.2), 0), 'head': (-8 + 2 * s(.3), 8 * s(.05), 0), 'halo': (0, 36 * ph, 0), 'armU.L': L(-6 + 5 * s(.2), 4), 'armU.R': Rr(-6 + 5 * s(.4), 4), 'armL.L': (4 * s(.1), 0, 0), 'armL.R': (4 * s(.3), 0, 0)}
    g = gl(0); w = {**g, 'body': (-8, 0, 0, 0, .06, .10), 'head': (12, 0, 0), 'armU.L': L(-30, 74, 20), 'armU.R': Rr(-30, 74, 20), 'armL.L': (-20, 0, 0), 'armL.R': (-20, 0, 0), 'mid': (-4, 0, 0)}; k = {**g, 'body': (26, 0, 0, 0, -.18, .02), 'head': (-14, 0, 0), 'armU.L': L(-50, -34, -30), 'armU.R': Rr(-50, -34, -30), 'mid': (-40, 0, 0), 'low': (-30, 0, 0)}
    C = {'move': [(1 + round(32 * i / 8), gl(i / 8)) for i in range(9)], 'attack': [(1, g), (13, w), (16, {**w, 'body': (-11, 0, 0, 0, .08, .12)}), (20, k), (24, k), (34, g)], 'death': [(1, g), (5, {**w, 'body': (-30, 8, 0, 0, .1, .2), 'head': (-50, 20, 0)}), (12, {**w, 'body': (-10, 20, 0, 0, 0, -.40), 'mid': (16, 0, 0), 'low': (30, 0, 0), 'head': (-20, 50, 0), 'halo': (70, 60, 0, 0, .1, .1)}), (22, {**w, 'body': (40, 40, 10, .1, -.1, -.92), 'mid': (6, 0, 0), 'low': (14, 0, 0), 'head': (70, 30, 0, 0, -.2, 0), 'halo': (90, 40, 0, .3, -.3, -.3), 'armU.L': L(-20, 80), 'armU.R': Rr(-60, 60)})]}
    return B, bones, C, 'enemies/saint.glb', {'ao': .3, 'grime': 0}


# ------------------------------------------------------------------ the ones with ideas
def starwheel():
    """Five limbs and no front. Rolls."""
    B = Body(); c = np.array([0, 0, 1.12]); bones = {'root': ((0, 0, 0), (0, 0, .2), None), 'hub': (tuple(c), (0, 0, 1.5), 'root')}
    B.add(night(rock(.36, 4, 1, 2).scale(.62, 1, 1).move(*c), 'hub', 1))
    for s in (-1, 1):
        o = c + np.array([s * .20, 0, 0]); B.add(au(tube([tuple(o + np.array([0, .26 * math.cos(a), .26 * math.sin(a)])) for a in [k * .5236 for k in range(13)]], [.036] * 13, seg=5, sub=1), 'hub')); B.add(star(rock(.17, 3, 1, 1).scale(.35, 1, 1).move(*(o + np.array([s * .01, 0, 0]))), 'hub', '#ff9ac8'))
        for i in range(10): a = i * .628; d = np.array([0, math.cos(a), math.sin(a)]); B.add(porc(horn([tuple(o + d * .24), tuple(o + d * .17 + np.array([s * .07, 0, 0])), tuple(o + d * .06 + np.array([s * .10, 0, 0]))], .026, seg=4, sub=1), 'hub', i))
    for i in range(5):
        a = i * 1.25664 + 1.5708; d = np.array([0, math.cos(a), math.sin(a)]); t = np.array([0, -math.sin(a), math.cos(a)]); p = [c + d * .26, c + d * .58, c + d * .86 + t * .03, c + d * 1.10 + t * .10]
        B.add(night(tube([tuple(q) for q in p], [(.17, .15), (.13, .12), (.09, .085), (.03, .03)], seg=8, sub=3), joint_weight(f'l{i}', f'm{i}', p[1], d, .08), i))
        for k in range(3): q = c + d * (.44 + .20 * k); B.add(porc(blade([(-.09, .10 - .018 * k, .03), (.03, .11 - .018 * k, .035), (.15, .02, .012)]).aim((0, 0, 0), tuple(d + t * .35), 90).move(*(q + t * (.10 - .02 * k))), f'l{i}' if k == 0 else f'm{i}', k))
        for s in (-1, 1): B.add(star(rock(.026, k, 1, 1).move(*(c + d * .72 + np.array([s * .10, 0, 0]))), f'm{i}', STAR))
        B.add(porc(horn([tuple(p[3] - d * .05), tuple(p[3] + d * .08 + t * .05), tuple(p[3] + d * .12 + t * .16)], .045, seg=5, sub=1), f'm{i}', 2)); bones[f'l{i}'] = (tuple(p[0]), tuple(p[1]), 'hub'); bones[f'm{i}'] = (tuple(p[1]), tuple(p[3]), f'l{i}')
    curl = lambda x, w=0: {**{f'l{i}': (x + w * math.sin(i * 2.5), 0, 0) for i in range(5)}, **{f'm{i}': (x * 1.4, 0, 0) for i in range(5)}}
    C = {'move': [(1 + 3 * i, {'hub': (18 * i, 5 * math.sin(i * 1.571), 0, 0, 0, .05 * abs(math.sin(i * .785 * 1.0))), **curl(6)}) for i in range(5)]}
    at = [(1, {'hub': (0, 0, 0), **curl(6)}), (8, {'hub': (-34, 0, 0, 0, .12, -.10), **curl(26)}), (18, {'hub': (-58, 0, 0, 0, .20, -.16), **curl(34)})]
    for i in range(1, 19): at.append((18 + round(i * 1.75), {'hub': (-58 + 57.67 * i, 0, 0, 0, 0, .10), **curl(-4)}))
    C['attack'] = at + [(58, {'hub': (1012 - 32, 0, 0, 0, 0, 0), **curl(10)})]
    C['death'] = [(1, {'hub': (0, 0, 0), **curl(6)}), (6, {'hub': (30, 20, 0, 0, 0, .25), **curl(-20)}), (15, {'hub': (60, 84, 0, .2, 0, -.86), **curl(-10, 14)}), (24, {'hub': (64, 90, 0, .2, 0, -.95), **curl(40, 20)})]
    return B, bones, C, 'enemies/starwheel.glb', {'ao': .3, 'grime': 0}


def ocule():
    """It is only looking. The looking is what does it."""
    B = Body(); c = np.array([0, -.05, 1.70]); W = chain_weight(['ball', 'n1', 'n2'], [.15, .55, 1.05, 1.9], axis=1)
    e = rock(.40, 2, 1, 3); e.V = e.V / np.linalg.norm(e.V, axis=1)[:, None] * .40; e.V += c; e.smooth = 60; a_, b_, r_ = hexc('#e4dcea'), hexc('#8a4a78'), hexc('#ffe9c8')
    e.paint('#ffffff', BONE, 'ball', wear=0); e.color = lambda v, n: a_ + (b_ - a_) * max(0, min(1, (v[1] - c[1] + .10) * 2.4 + 1.6 * fbm(v, 6, 3))); B.add(e)
    f = lambda r, d: [tuple(c + np.array([r * math.cos(a), -math.sqrt(max(0, d * d - r * r)), r * math.sin(a)])) for a in [k * .3927 for k in range(17)]]
    B.add(au(tube(f(.205, .405), [(.022, .016)] * 17, seg=5, sub=1), 'ball')); B.add(star(lathe([(.19, 0), (.15, .035), (.0, .05)], seg=14).rot(90, 0, 0).move(*(c + np.array([0, -.350, 0]))), 'ball', '#ffb45a')); B.add(night(lathe([(.085, 0), (.06, .03), (0, .035)], seg=10).scale(.55, 1.25, 1).rot(90, 0, 0).move(*(c + np.array([0, -.392, 0]))), 'ball'))
    for i in range(14):          # lashes: a gold sun round the iris
        a = i * .4488; d = np.array([math.cos(a), 0, math.sin(a)]); B.add(au(horn([tuple(c + d * .385 + np.array([0, -.12, 0])), tuple(c + d * .50 + np.array([0, -.22, 0])), tuple(c + d * (.60 + .10 * (i % 2)) + np.array([0, -.20, 0]))], .024, seg=4, sub=1), 'lash'))
    for s, q in ((1, 'lidT'), (-1, 'lidB')): B.add(night(shell([(-.43, 0, 0), (0, 0, 0), (.43, 0, 0)], [(.10, .10), (.435, .435), (.10, .10)], 0, 1, seg=2), q)) if False else None
    for i in range(7):
        a = i * .8976; r = .16 if i else 0; o = np.array([r * math.cos(a), .32, r * math.sin(a)]); ln = 1.1 + .55 * ((i * 3) % 4) / 3; P = [tuple(c + o * np.array([1, 1, 1])), tuple(c + o * np.array([1.5, 0, 1.5]) + np.array([0, .6, -.05])), tuple(c + o * np.array([1.0, 0, 1.0]) + np.array([.10 * math.sin(i), .4 + ln * .6, -.22])), tuple(c + np.array([.24 * math.cos(a * 2), .4 + ln, -.40 - .2 * math.sin(a)]))]
        B.add(night(tube(P, [.060 if i else .10, .034, .020, .004], seg=5, sub=3), W, i)); B.add(star(rock(.026, i, 1, 1).move(*P[2]), 'n2', STAR))
    bones = {'root': ((0, 0, 0), (0, 0, .2), None), 'ball': (tuple(c), tuple(c + np.array([0, -.4, 0])), 'root'), 'lash': (tuple(c), tuple(c + np.array([0, -.3, 0])), 'ball'), 'n1': (tuple(c + np.array([0, .32, 0])), tuple(c + np.array([0, .95, -.1])), 'ball'), 'n2': (tuple(c + np.array([0, .95, -.1])), tuple(c + np.array([0, 1.8, -.4])), 'n1')}
    def gl(ph): s = lambda o: math.sin((ph + o) * 6.283); return {'ball': (5 * s(0), 6 * s(.2), 9 * s(.1), 0, 0, .06 * s(0)), 'lash': (0, 8 * s(.3), 0), 'n1': (14 * s(-.1), 0, 14 * s(.1)), 'n2': (22 * s(-.3), 0, 24 * s(-.1))}
    g = gl(0); w = {'ball': (-10, 0, 0, 0, .18, .10), 'lash': (0, 30, 0), 'n1': (20, 0, 0), 'n2': (34, 0, 0)}; z = {'ball': (4, 0, 0, 0, -.12, 0), 'lash': (0, 80, 0), 'n1': (-10, 0, 0), 'n2': (-20, 0, 0)}
    C = {'move': [(1 + round(40 * i / 8), gl(i / 8)) for i in range(9)], 'attack': [(1, g), (12, w), (26, {**w, 'ball': (-6, 0, 0, 0, .10, .06), 'lash': (0, 60, 0)}), (30, z), (44, {**z, 'lash': (0, 130, 0), 'ball': (4, 0, 2, 0, -.10, .02)}), (56, g)], 'death': [(1, g), (4, {**w, 'ball': (-40, 30, 0, 0, .2, .2)}), (13, {'ball': (120, 40, 30, .1, -.1, -1.30), 'n1': (-50, 0, 20), 'n2': (-60, 0, 30), 'lash': (0, 20, 0)}), (20, {'ball': (170, 50, 30, .1, -.35, -1.34), 'n1': (-70, 0, 20), 'n2': (-40, 0, 40), 'lash': (0, 20, 0)})]}
    return B, bones, C, 'enemies/ocule.glb', {'ao': .25, 'grime': 0}


def folded():
    """Somebody folded a man out of a page. All of its edges are the outside edge."""
    B = Body(); J = joints(2.25, sh=.24, hip=.10, arm=1.25)
    def leaf(a, b, w, w2, bone, seed=0, t=.012, off=(0, 0, 0)):
        a, b = np.array(a, float), np.array(b, float); d = b - a; l = np.linalg.norm(d); p = Part([(0, -t, 0), (w, 0, l * .30), (0, t, l * .30), (-w2, 0, l * .42), (0, 0, l)], [(0, 1, 2), (0, 2, 3), (1, 4, 2), (2, 4, 3), (0, 3, 1), (1, 3, 4)]); p.smooth = 4
        p.aim((0, 0, 0), tuple(d), 0).move(*a).move(*off); c0, c1, c2 = hexc('#d9d0e2'), hexc('#7466a8'), hexc('#c09a50'); p.paint('#ffffff', BONE, bone, wear=.5); p.color = lambda v, n: c2 if (seed % 5 == 4) else c0 * (.75 + .35 * n[2]) if n[0] * (1 if seed % 2 else -1) + n[1] * .4 < .15 else c1; return p
    m = lambda a, b, t: tuple(np.array(a) * (1 - t) + np.array(b) * t)
    up = lambda p, z: (p[0], p[1], p[2] + z)
    for i in range(6): x = .10 * math.cos(i * 1.047); y = .07 * math.sin(i * 1.047); B.add(leaf((x, y, J['hips'][2] - .05), (x * 2.4, y * 2.2, J['neck'][2] + .02), .16, .13, 'spine' if i % 2 else 'chest', i))
    for i in range(5): B.add(leaf((.16 * math.cos(i * 1.256), .11 * math.sin(i * 1.256), J['hips'][2] + .16), (.30 * math.cos(i * 1.256 + .3), .22 * math.sin(i * 1.256 + .3), J['hips'][2] - .62 - .10 * (i % 2)), .17, .13, 'hips', i + 1))
    for a, b, bn, w in (('hp', 'kn', 'legU.L', .10), ('kn', 'an', 'legL.L', .075), ('sh', 'el', 'armU.L', .095), ('el', 'wr', 'armL.L', .080)): B.both(leaf(up(J[a], .06), J[b], w, w * .8, bn, 1), leaf(up(J[a], .02), m(J[a], J[b], 1.06), w * .7, w, bn, 2, off=(0, .03, 0)))
    B.both(leaf(J['an'], (J['to'][0], J['to'][1] - .12, 0), .05, .05, 'foot.L', 3))
    for i in range(3): h = J['wr']; B.both(leaf(h, (h[0] + .10 * (i - .6), h[1] - .16 + .05 * i, h[2] - 1.02 + .20 * i), .055, .04, 'hand.L', i * 4 + 1))
    z = J['head'][2]
    for s in (-1, 1): B.add(leaf((0, .05, z - .05), (s * .07, -.42, z + .06), .13, .13, 'head', s + 2), leaf((s * .03, .02, z + .02), (s * .24, .34, z + .56), .10, .08, 'head', 4 if s > 0 else 1), leaf((0, .04, z), (s * .13, -.04, z + .34), .11, .10, 'head', s + 3)); B.add(star(rock(.022, 2, 1, 1).move(s * .062, -.13, z + .085), 'head', '#ffd890'))
    B.both(leaf(up(J['sh'], .02), (J['sh'][0] + .42, .20, J['sh'][2] + .26), .16, .12, 'chest', 4), leaf(up(J['sh'], -.04), (J['sh'][0] + .24, .46, J['sh'][2] - .55), .20, .12, 'chest', 2))
    bones = human_bones(J); mv = gait(24, 34, 40, 8, .03, 14, 14, stoop=10, sway=3, twist=6); g = dict(mv[0][1])
    fold = hold(g, hips=(0, 0, 0, 0, 0, -.72), spine=(70, 0, 0), chest=(60, 0, 0), head=(50, 0, 0), legU_L=L(-120, 0), legL_L=(150, 0, 0), legU_R=Rr(-120, 0), legL_R=(150, 0, 0), armU_L=L(-60, -30), armU_R=Rr(-60, -30), armL_L=(-140, 0, 0), armL_R=(-140, 0, 0))
    w = hold(g, hips=(-4, 0, -20, 0, .05, .02), spine=(-10, 0, -24), chest=(-10, 0, -34), head=(6, 0, 50), armU_L=L(-60, 80), armU_R=Rr(-40, 110), armL_L=(-30, 0, 0), armL_R=(-20, 0, 0)); s = hold(g, hips=(14, 0, 24, 0, -.24, -.10), spine=(20, 0, 26), chest=(16, 0, 40), head=(-10, 0, -40), armU_L=L(-70, -30), armU_R=Rr(-90, -44), armL_L=(-10, 0, 0), armL_R=(-6, 0, 0), legU_L=L(-34, 4), legL_L=(30, 0, 0), legU_R=Rr(26, 4))
    C = {'move': mv, 'attack': [(1, g), (8, fold), (11, fold), (17, w), (26, w), (29, s), (36, s), (46, g)], 'death': [(1, g), (5, hold(g, chest=(-40, 0, 0), head=(-50, 0, 0), armU_L=L(-60, 90), armU_R=Rr(-60, 90))), (14, fold), (22, {**fold, 'hips': (30, 30, 60, 0, 0, -1.10)})]}
    return B, bones, C, 'enemies/folded.glb', {'ao': .3, 'grime': 0}


def cantor():
    """An organ that grew a ribcage to keep its breath in."""
    B = Body(); fold = lambda v: np.array([v[0] * (1 + .10 * math.sin(math.atan2(v[1], v[0]) * 7) * max(0, 1.1 - v[2])), v[1] * (1 + .10 * math.sin(math.atan2(v[1], v[0]) * 7) * max(0, 1.1 - v[2])), v[2]])
    B.add(pale(tube([(0, .12, .02), (0, .08, .45), (0, .05, .95), (0, .05, 1.2)], [(.42, .40), (.34, .32), (.21, .18), (.17, .14)], seg=15, sub=3).warp(fold), '#3f3868', 2, .5, CLOTH, 0)).w = chain_weight(['low', 'body'], [.0, .55, 1.3])
    B.add(night(tube([(0, .06, 1.15), (0, .06, 1.45), (0, .02, 1.75), (0, -.04, 1.92)], [(.10, .08), (.12, .10), (.10, .09), (.055, .055)], seg=8), 'body')); B.add(star(rock(.115, 4, 1.2, 1).move(0, -.02, 1.45), 'body', '#ff9ac8'))
    for i in range(6): z = 1.25 + .095 * i; w = .20 + .035 * math.sin(i * .6); B.both(porc(tube([(.02, .13, z + .05), (w, .10, z + .03), (w * 1.05, -.08, z - .02), (w * .45, -.20, z - .05)], [.014, .022, .020, .008], seg=5, sub=2), 'body', i))
    # nine pipes in a fan behind the shoulders
    for i in range(9):
        k = i - 4; h = 1.35 - .10 * abs(k) - .05 * (i % 2); a = k * 9.5; q = [au(lathe([(.030, 0), (.062, .16), (.066, h - .02), (.074, h)], seg=8), 'pipes', i), night(lathe([(.052, h - .10), (.060, h + .004)], seg=8), 'pipes'), porc(blade([(.17, .035, .01), (.23, .045, .012), (.31, .01, .006)]).move(0, -.062, 0), 'pipes', i)]
        for p in q: p.rot(-8, a, 0).move(.055 * k, .26, 1.28); B.add(p)
    B.add(au(tube([(-.42, .30, 1.95), (-.22, .30, 2.10), (0, .30, 2.15), (.22, .30, 2.10), (.42, .30, 1.95)], [.028] * 5, seg=5), 'pipes'))
    B.add(porc(tube([(0, -.05, 1.93), (0, -.08, 2.05), (0, -.07, 2.18), (0, -.04, 2.26)], [(.06, .07), (.095, .105), (.09, .10), (.03, .03)], seg=10), 'head', 2)); B.add(night(rock(.05, 3, 1.3, 1).scale(1, .5, 1).move(0, -.175, 2.00), 'head')); B.add(porc(tube([(-.055, -.12, 1.96), (0, -.20, 1.93), (.055, -.12, 1.96)], [.022, .026, .022], seg=5), 'jaw', 3))
    for x in (-.04, .04): B.add(night(rock(.024, 1, .8, 1).move(x, -.165, 2.11), 'head'))
    s, e, h = (.17, .03, 1.72), (.40, .0, 1.48), (.46, -.30, 1.40); B.both(night(tube([s, e, h], [.045, .036, .028], seg=6, sub=2), joint_weight('armU.L', 'armL.L', e, (.2, -1, 0), .04)))
    for i in range(4): B.both(porc(horn([h, (h[0] - .04 + .035 * i, -.46, 1.44), (h[0] - .06 + .05 * i, -.56, 1.36)], .016, seg=4, sub=1), 'armL.L', i))
    bones = {'root': ((0, 0, 0), (0, 0, .2), None), 'body': ((0, .06, 1.15), (0, 0, 1.85), 'root'), 'low': ((0, .06, 1.1), (0, .1, .1), 'body'), 'head': ((0, -.04, 1.93), (0, -.05, 2.25), 'body'), 'jaw': ((0, -.08, 1.98), (0, -.2, 1.94), 'head'), 'pipes': ((0, .24, 1.28), (0, .3, 2.4), 'body')}
    for q, m in (('.L', 1), ('.R', -1)): g = lambda p: (p[0] * m, p[1], p[2]); bones['armU' + q] = (g(s), g(e), 'body'); bones['armL' + q] = (g(e), g(h), 'armU' + q)
    def gl(ph): s = lambda o: math.sin((ph + o) * 6.283); return {'body': (5 + 2 * s(0), 3 * s(.25), 0, 0, 0, .04 * s(.1)), 'low': (-10 + 5 * s(-.2), 0, 0), 'head': (4 * s(.2), 0, 6 * s(0)), 'jaw': (6 + 5 * s(0), 0, 0), 'pipes': (2 * s(-.1), 0, 0), 'armU.L': L(6 * s(.1), 0), 'armU.R': Rr(6 * s(.4), 0), 'armL.L': (0, 0, 0), 'armL.R': (0, 0, 0)}
    g = gl(0); w = {**g, 'body': (18, 0, 0, 0, 0, -.12), 'head': (26, 0, 0), 'jaw': (0, 0, 0), 'pipes': (8, 0, 0), 'armU.L': L(10, -10), 'armU.R': Rr(10, -10), 'armL.L': (-60, 0, 0), 'armL.R': (-60, 0, 0)}; o = {**g, 'body': (-14, 0, 0, 0, 0, .12), 'head': (-34, 0, 0), 'jaw': (46, 0, 0), 'pipes': (-10, 0, 0), 'armU.L': L(-20, 60), 'armU.R': Rr(-20, 60), 'armL.L': (-10, 0, 0), 'armL.R': (-10, 0, 0)}
    C = {'move': [(1 + round(36 * i / 8), gl(i / 8)) for i in range(9)], 'attack': [(1, g), (16, w), (22, w), (26, o), (38, {**o, 'jaw': (40, 0, 0), 'pipes': (-7, 0, 0)}), (50, g)], 'death': [(1, g), (5, {**o, 'body': (-34, 0, 0, 0, .1, .1)}), (14, {**w, 'body': (30, 10, 0, 0, 0, -.60), 'low': (6, 0, 0), 'pipes': (50, 0, 0, 0, 0, .1)}), (24, {**w, 'body': (74, 14, 0, 0, -.2, -1.05), 'low': (8, 0, 0), 'head': (20, 0, 30), 'pipes': (80, 0, 10, 0, -.1, .2)})]}
    return B, bones, C, 'enemies/cantor.glb', {'ao': .3, 'grime': 0}


def warden():
    """Rings round a hole. It was built to show where everything goes."""
    B = Body(); c = np.array([0, 0, 1.75]); bones = {'root': ((0, 0, 0), (0, 0, .2), None), 'core': (tuple(c), tuple(c + np.array([0, 0, .5])), 'root')}
    s = rock(.40, 2, 1, 3); s.V = s.V / np.linalg.norm(s.V, axis=1)[:, None] * .42 + c; s.smooth = 60; B.add(night(s, 'core', 4)); B.add(star(hoop(.50, .018, .10, tilt=(68, 14, 0), at=tuple(c), n=30), 'core', '#ff8ab8')); B.add(star(hoop(.60, .010, .05, tilt=(68, 14, 0), at=tuple(c), n=30), 'core', SUN))
    for k, (r, t, w, h) in enumerate(((1.42, (86, 0, 0), .070, .20), (1.16, (30, 40, 0), .055, .15), (.90, (100, -36, 0), .045, .12))):
        n = f'r{k}'; bones[n] = (tuple(c), tuple(c + np.array([0, -.5, 0])), 'root'); q = [au(hoop(r, w, h, n=40), n, k)]
        for i in range(12): q.append(au(horn([((r + .02) * math.cos(i * .5236), (r + .02) * math.sin(i * .5236), 0), ((r + (.26 if i % 3 == 0 else .13)) * math.cos(i * .5236), (r + (.26 if i % 3 == 0 else .13)) * math.sin(i * .5236), 0)], .045, seg=4, sub=1), n, i)) if k == 0 else None
        for i in range(3 - k): a = i * 2.2 + k; b = porc(rock((.17, .13, .10)[k], i + 3, 1, 2).move(r * math.cos(a), r * math.sin(a), 0), n, i, ('#d8cede', '#7a8ad8', '#c89ad0')[(i + k) % 3]); q.append(b)
        for p in q: p.rot(*t).move(*c); B.add(p)
    # a face, and two arms of plates that are not joined to anything
    B.add(porc(mask(.40, 12, 14, .04).move(0, -.52, 1.86), 'mask', 1)); bones['mask'] = ((0, -.4, 1.8), (0, -.6, 2.1), 'root')
    for x in (-.107, .107): B.add(night(rock(.05, 2, .5, 1).move(x, -.735, 1.92), 'mask'))
    B.add(au(tube([(0, -.72, 2.16), (0, -.74, 2.34), (0, -.62, 2.62)], [.05, .045, .01], seg=5), 'mask'))
    for q, m in (('.L', 1), ('.R', -1)):
        S, E, H = (1.05 * m, -.10, 2.15), (1.62 * m, -.24, 1.45), (1.50 * m, -.80, .95); bones['armU' + q] = (S, E, 'root'); bones['armL' + q] = (E, H, 'armU' + q)
        for i in range(3): t = .12 + .32 * i; p = np.array(S) * (1 - t) + np.array(E) * t; B.add(porc(lathe([(.10, -.12), (.17 - .01 * i, -.02), (.15, .10), (.08, .17)], seg=8).aim((0, 0, 0), tuple(np.array(E) - S)).move(*p), 'armU' + q, i))
        for i in range(3): t = .12 + .32 * i; p = np.array(E) * (1 - t) + np.array(H) * t; B.add(porc(lathe([(.08, -.12), (.14 + .02 * i, -.02), (.14 + .02 * i, .08), (.06, .16)], seg=8).aim((0, 0, 0), tuple(np.array(H) - E)).move(*p), 'armL' + q, i + 3))
        for i in range(4): B.add(porc(horn([H, (H[0] + .11 * (i - 1.5), H[1] - .24, H[2] - .04), (H[0] + .13 * (i - 1.5), H[1] - .36, H[2] - .28)], .062, seg=5, sub=2), 'armL' + q, i))
    for i in range(6): a = i * 1.047; B.add(night(tube([(.26 * math.cos(a), .26 * math.sin(a), 1.45), (.34 * math.cos(a), .34 * math.sin(a), .95), (.20 * math.cos(a + .5), .20 * math.sin(a + .5), .45), (.05 * math.cos(a), .05 * math.sin(a), .12)], [.085, .07, .045, .01], seg=5, sub=3), 'tail', i))
    bones['tail'] = ((0, 0, 1.4), (0, 0, .3), 'core')
    def gl(ph, sp=1.0): s = lambda o: math.sin((ph + o) * 6.283); return {'core': (0, 0, 0, 0, 0, .06 * s(0)), 'r0': (0, 0, 8 * s(.1), 0, 0, .06 * s(0)), 'r1': (360 * ph * sp, 0, 0, 0, 0, .06 * s(0)), 'r2': (0, 360 * ph * sp, 0, 0, 0, .06 * s(0)), 'mask': (4 * s(.2), 0, 4 * s(0), 0, 0, .05 * s(.1)), 'tail': (14 * s(.1), 10 * s(.3), 0), 'armU.L': L(8 * s(0), 4), 'armU.R': Rr(8 * s(.5), 4), 'armL.L': (6 * s(.2), 0, 0), 'armL.R': (6 * s(.7), 0, 0)}
    at = [(1, gl(0))]
    for i in range(1, 11): k = i / 10; at.append((1 + 4 * i, {**gl(0), 'r0': (0, 72 * i, 0), 'r1': (72 * i, 0, 0), 'r2': (0, 72 * i, 0), 'mask': (-14 * k, 0, 0, 0, -.10 * k, .1 * k), 'armU.L': L(-60 * k, 40 * k), 'armU.R': Rr(-60 * k, 40 * k), 'armL.L': (-40 * k, 0, 0), 'armL.R': (-40 * k, 0, 0)}))
    bl = {**gl(0), 'core': (0, 0, 0, 0, 0, .1), 'r0': (0, 720, 0), 'r1': (740, 0, 0), 'r2': (0, 740, 0), 'mask': (20, 0, 0, 0, -.35, -.05), 'armU.L': L(-20, 100), 'armU.R': Rr(-20, 100), 'armL.L': (10, 0, 0), 'armL.R': (10, 0, 0)}
    C = {'move': [(1 + 5 * i, gl(i / 8)) for i in range(9)], 'attack': at + [(45, bl), (52, bl), (66, {**gl(0), 'r1': (720, 0, 0), 'r2': (0, 720, 0), 'r0': (0, 720, 0)})], 'death': [(1, gl(0)), (6, {**bl, 'r0': (0, 0, 0), 'r1': (40, 0, 0), 'r2': (0, 40, 0)}), (16, {'core': (0, 0, 0, 0, 0, -.8), 'tail': (60, 0, 0), 'r0': (70, 0, 0, 0, .2, -1.3), 'r1': (60, 40, 0, .4, 0, -1.2), 'r2': (0, 60, 30, -.4, 0, -1.3), 'mask': (60, 20, 0, 0, -.3, -1.5), 'armU.L': (40, 20, 0, .2, 0, -1.4), 'armU.R': (30, -20, 0, -.2, 0, -1.5), 'armL.L': (0, 0, 0), 'armL.R': (0, 0, 0)}), (26, {'core': (0, 0, 0, 0, 0, -1.4), 'tail': (90, 0, 0), 'r0': (4, 0, 0, 0, .2, -1.65), 'r1': (62, 44, 0, .4, 0, -1.6), 'r2': (-80, 40, 30, -.4, 0, -1.65), 'mask': (86, 20, 0, 0, -.3, -1.75), 'armU.L': (70, 20, 0, .2, 0, -1.7), 'armU.R': (60, -20, 0, -.2, 0, -1.75), 'armL.L': (0, 0, 0), 'armL.R': (0, 0, 0)})]}
    return B, bones, C, 'enemies/warden.glb', {'ao': .4, 'grime': 0}


# ------------------------------------------------------------------ the God Beneath
def god():
    """What the bells were holding down. Origin at the level of the pavement; it goes a long way below that."""
    B = Body(); rnd = random.Random(12); sk = lambda p, i=0, w=None: (godskin(p, i, keep=.40), setattr(p, 'w', w))[0]
    TW = chain_weight(['tail3', 'tail2', 'tail1', 'body', 'chest'], [-13, -8, -4, 0.5, 4.2, 9.0])
    B.add(sk(tube([(0, 2.2, -13), (0, 2.0, -9), (0, 1.3, -5), (0, .6, -1), (0, .3, 2.2), (0, .1, 4.6), (0, .2, 6.6), (0, .3, 7.9)], [(.3, .3), (.9, .8), (1.7, 1.4), (1.9, 1.5), (1.35, 1.1), (1.9, 1.35), (2.7, 1.55), (1.5, 1.0)], seg=22, sub=4).rough(.05, .9, 3), 1, TW))
    for i in range(14):          # the hem: it comes apart as it goes down
        a = i * .4488; r = 1.7; l = rnd.uniform(4, 8); P = [(r * math.cos(a), .9 + r * .8 * math.sin(a), -1.0), (r * 1.7 * math.cos(a + .2), 1.4 + r * 1.4 * math.sin(a + .2), -1.0 - l * .4), (r * 1.3 * math.cos(a + .5), 1.9 + r * 1.2 * math.sin(a + .5), -1.0 - l * .8), (r * 1.9 * math.cos(a + .7), 2.3 + r * 1.5 * math.sin(a + .7), -1.0 - l * 1.25)]; B.add(sk(tube(P, [.42, .34, .22, .03], seg=6, sub=4), i, TW))
    # porcelain left on it: breastplate halves, collar, spine
    for s in (-1, 1): p = shell([(0, .1, 4.4), (0, .15, 5.6), (0, .2, 6.9)], [(2.0, 1.55), (2.6, 1.72), (2.62, 1.62)], -90 + s * 6, -90 + s * 78, seg=9, thick=.14, sub=3); p.F = p.F if s > 0 else p.F; B.add(porc(p.rough(.03, 1.0, s), 'chest', 2))
    for i in range(6): z = 3.7 - .52 * i; w = 1.75 - .04 * i; B.add(au(tube([(w * math.cos(R(a)), .25 + (1.42 - .03 * i) * math.sin(R(a)), z - .22 * math.cos(R(a + 90)) ** 2) for a in range(-160, -19, 10)], [(.07, .11)] * 15, seg=5, sub=1), 'body', i))
    B.add(star(rock(.55, 3, 1.4, 2).scale(1, .45, 1).move(0, -1.38, 5.3), 'chest', '#ffd890')); B.add(au(tube([(.55 * math.cos(a), -1.52, 5.3 + .82 * math.sin(a)) for a in [k * .3927 for k in range(17)]], [.09] * 17, seg=6, sub=1), 'chest'))
    for i in range(16): a = R(-172 + 164 * i / 15); B.add(au(horn([(2.2 * math.cos(a), .2 + 1.35 * math.sin(a), 7.35), (3.0 * math.cos(a), .1 + 2.0 * math.sin(a), 7.5 + .2 * (i % 2)), (3.5 * math.cos(a), .0 + 2.5 * math.sin(a), 7.2 - .5 * (i % 2))], .14, seg=5, sub=2), 'chest', i))
    # neck and what is behind the face
    B.add(sk(tube([(0, .3, 7.6), (0, .05, 8.6), (0, -.15, 9.5)], [(1.0, .85), (.62, .58), (.75, .7)], seg=12, sub=2), 5, joint_weight('chest', 'neck', (0, .2, 8.0), (0, 0, 1), .3)))
    hc = np.array([0, -.35, 10.9]); s = rock(1.62, 6, 1.18, 3); s.V[:, 1] = np.where(s.V[:, 1] < 0, s.V[:, 1] * .55, s.V[:, 1]); B.add(sk(s.move(*(hc + np.array([0, .35, .1]))), 6, 'head'))
    e = rock(.98, 2, 1, 3); e.V = e.V / np.linalg.norm(e.V, axis=1)[:, None] * .98; e.V[:, 1] *= .62; e.smooth = 60; B.add(star(e.move(*(hc + np.array([0, -.52, 0]))), 'eye', '#fff6e0'))
    for r, c_, y in ((.50, '#ffb040', -1.02), (.30, '#ff4a2a', -1.08)): B.add(star(lathe([(r, 0), (r * .8, .06), (.0, .09)], seg=22).rot(90, 0, 0).move(*(hc + np.array([0, y, 0]))), 'eye', c_))
    B.add(night(lathe([(.17, 0), (.12, .05), (0, .06)], seg=14).scale(.5, 1.7, 1).rot(90, 0, 0).move(*(hc + np.array([0, -1.16, 0]))), 'eye'))
    # the mask, in two halves that fit
    G = face_mesh(2.05, 28, 38); half = len(G[0]) // 2; jag = [.07 * math.sin(j * 2.3) + .05 * math.sin(j * 5.1) for j in range(len(G))]
    for q, (lo, hi) in (('mask.R', (0, half + 1)), ('mask.L', (half, len(G[0])))):
        g = [[tuple(np.array(row[i]) + (np.array([jag[j], 0, 0]) if i == half else 0)) for i in range(lo, hi)] for j, row in enumerate(G)]; p = thicken(g, .10); p.smooth = 60; p.move(0, -.62, 10.95); porc(p, q, 1, '#ece4ee'); w0, w1 = hexc('#ece4ee'), hexc('#8d80a8'); p.color = lambda v, n: w0 + (w1 - w0) * max(0, min(1, .10 - .25 * n[2] + .25 * fbm(v, .8, 1))); B.add(p); m = 1 if q[-1] == 'L' else -1
        ex = .27 * 2.05 * m; B.add(night(tube([(ex - .30, -1.60, 11.18), (ex, -1.76, 11.12), (ex + .30, -1.60, 11.18)], [(.015, .02), (.05, .045), (.015, .02)], seg=5, sub=3), q))          # a closed eye
        for k in range(3): B.add(au(tube([(ex + .10 * (k - 1), -1.74, 11.02), (ex + .13 * (k - 1), -1.70 - .02 * k, 10.5 - .1 * k), (ex + .10 * (k - 1), -1.50, 9.95 + .12 * k)], [.018, .032, .010], seg=4, sub=3), q, k))      # gold tears
        for k in range(5): a = R(90 - m * (14 + 17 * k)); r = 2.05; hh = (1.9, 1.5, 1.7, 1.1, .8)[k]; x, z = .80 * r * math.cos(a), 1.02 * r * math.sin(a); B.add(au(horn([(x, -.65, 10.95 + z * .95), (x * 1.18, -.72, 10.95 + z * 1.02 + hh * .45), (x * 1.22, -.55, 10.95 + z * 1.03 + hh)], .17, seg=6, sub=2), q, k))
    # veil down the back
    B.add(sk(cloth(lambda u, v: (2.4 * (1 + .5 * v) * math.sin((u - .5) * 3.0), 1.1 + 1.1 * math.cos((u - .5) * 3.0) + 1.6 * v, 12.1 - 9.5 * v), 22, 14, .10, .45, 3, .25), 8, chain_weight(['chest', 'neck', 'head'], [3, 8.0, 9.6, 13.0])))
    # halo: a wheel of gold with open hands for spokes
    hz = np.array([0, 1.5, 10.6])
    for bn, r, w, h, n in (('halo', 4.3, .16, .46, 72), ('halo2', 3.3, .10, .26, 60)):
        q = [au(hoop(r, w, h, n=n), bn, 1)]
        if bn == 'halo':
            for i in range(12):
                a = i * 30; hd = [p.scale(.27) for p in hand_parts(curl=.10, paint=lambda p, i: porc(p, bn, i))]
                for p in hd: p.V[:, 1] *= .8; p.move(0, 0, .55).rot(0, 90, 0).rot(0, 0, a).move(r * math.cos(R(a)), r * math.sin(R(a)), 0); p.w = bn; q.append(p)
            for i in range(24): q.append(au(horn([(r * math.cos(R(15 * i + 7.5)), r * math.sin(R(15 * i + 7.5)), 0), ((r + 1.0 + .5 * (i % 2)) * math.cos(R(15 * i + 7.5)), (r + 1.0 + .5 * (i % 2)) * math.sin(R(15 * i + 7.5)), 0)], .13, seg=5, sub=1), bn, i))
        else:
            for i in range(9): c, s_ = math.cos(R(40 * i)), math.sin(R(40 * i)); q.append(star(rock(.17 if i % 3 else .28, i, 1, 2).move(r * c, r * s_, 0), bn, '#ffd890' if i % 3 else '#ff9ac8')); q.append(au(hoop(.34 if i % 3 else .48, .03, .05, tilt=(40, 0, 0), at=(r * c, r * s_, 0), n=14), bn, i))
        for p in q: p.rot(90, 0, 0).move(*hz); p.w = bn; B.add(p)
    # six arms
    bones = {'root': ((0, 0, -1), (0, 0, 0), None), 'body': ((0, .5, .5), (0, .2, 4.2), 'root'), 'chest': ((0, .2, 4.2), (0, .3, 7.8), 'body'), 'neck': ((0, .3, 7.9), (0, -.1, 9.4), 'chest'), 'head': ((0, -.1, 9.4), (0, -.3, 12.6), 'neck'), 'eye': (tuple(hc + np.array([0, -.3, 0])), tuple(hc + np.array([0, -1.2, 0])), 'head'),
             'mask.L': ((1.45, -.5, 10.9), (1.45, -.5, 12.4), 'head'), 'mask.R': ((-1.45, -.5, 10.9), (-1.45, -.5, 12.4), 'head'), 'halo': (tuple(hz), tuple(hz + np.array([0, 0, 3])), 'chest'), 'halo2': (tuple(hz), tuple(hz + np.array([0, 0, 2])), 'chest'),
             'tail1': ((0, .5, .5), (0, 1.2, -4), 'body'), 'tail2': ((0, 1.2, -4), (0, 1.8, -8), 'tail1'), 'tail3': ((0, 1.8, -8), (0, 2.2, -13), 'tail2')}
    ARM = {1: ((2.35, .2, 7.0), (4.7, .7, 4.4), (5.2, -2.6, 2.7), 1.0, .78), 2: ((2.25, .5, 6.2), (4.6, 1.3, 7.6), (5.9, -.6, 9.6), .72, .52), 3: ((2.0, .3, 5.4), (3.0, -1.2, 3.6), (1.1, -3.0, 4.6), .62, .44)}
    for k, (S, E, H, r, hs) in ARM.items():
        S, E, H = map(np.array, (S, E, H)); d = (H - E) / np.linalg.norm(H - E); m = lambda a, b, t: tuple(a * (1 - t) + b * t)
        B.both(sk(tube([tuple(S), m(S, E, .45), tuple(E), m(E, H, .4), tuple(H)], [r * .82, r * .70, r * .50, r * .58, r * .36], seg=12, sub=3).rough(.03, 1.2, k), k + 9, joint_weight(f'a{k}U.L', f'a{k}L.L', E, H - S, .35)))
        B.both(porc(shell([m(S, E, .10), m(S, E, .45), m(S, E, .80)], [r * .98, r * .86, r * .64], 20, 230, seg=9, thick=.09, sub=2), f'a{k}U.L', k)); B.both(porc(shell([m(E, H, .16), m(E, H, .5), m(E, H, .86)], [r * .74, r * .72, r * .50], -40, 200, seg=9, thick=.08, sub=2), f'a{k}L.L', k + 3))
        for t in (.12, .9): B.both(au(tube([tuple(np.array(m(E, H, t)) + (np.cross(d, [0, 0, 1.]) / np.linalg.norm(np.cross(d, [0, 0, 1.])) * math.cos(a) + np.cross(d, np.cross(d, [0, 0, 1.])) / np.linalg.norm(np.cross(d, [0, 0, 1.])) * math.sin(a)) * r * (.66 if t < .5 else .44)) for a in [j * .3927 for j in range(17)]], [.06 * r + .02] * 17, seg=5, sub=1), f'a{k}L.L', k))
        for p in hand_parts(curl={1: .22, 2: .05, 3: .02}[k], paint=lambda p, i: godskin(p, i)):
            p.scale(hs).move(0, 0, 1.0 * hs).aim((0, 0, 0), tuple(d + np.array([0, 0, {1: -.2, 2: .5, 3: 1.6}[k]])), {1: 180, 2: 0, 3: -70}[k]).move(*H); p.w = f'a{k}H.L'; B.both(p)
        for q, sg in (('.L', 1), ('.R', -1)): f = lambda p: (p[0] * sg, p[1], p[2]); bones[f'a{k}U{q}'] = (f(S), f(E), 'chest'); bones[f'a{k}L{q}'] = (f(E), f(H), f'a{k}U{q}'); bones[f'a{k}H{q}'] = (f(H), f(H + d * 1.6 * hs * 2), f'a{k}L{q}')
    for p in B:
        if p.w is None: p.w = 'chest'
    A = lambda k, u=(0, 0, 0), l=(0, 0, 0), h=(0, 0, 0): {f'a{k}U.L': u, f'a{k}U.R': (u[0], -u[1], -u[2]), f'a{k}L.L': l, f'a{k}L.R': (l[0], -l[1], -l[2]), f'a{k}H.L': h, f'a{k}H.R': (h[0], -h[1], -h[2])}
    def base(ph, **k): s = lambda o: math.sin((ph + o) * 6.283); return {'body': (4 + 2 * s(0), 2 * s(.25), 0, 0, 0, .28 * s(0)), 'chest': (4 + 2 * s(-.1), -2 * s(.2), 0), 'neck': (4, 0, 0), 'head': (4 + 3 * s(.1), 4 * s(.3), 5 * s(.05)), 'halo': (0, 30 * ph, 0), 'halo2': (0, -40 * ph, 0), 'tail1': (6 * s(-.2), 4 * s(.1), 0), 'tail2': (9 * s(-.35), 6 * s(-.1), 0), 'tail3': (12 * s(-.5), 8 * s(-.3), 0), **A(1, (4 * s(.1), 3 * s(0), 0), (4 * s(.2), 0, 0), (6 * s(.3), 0, 0)), **A(2, (0, -4 * s(.1), 0), (5 * s(.2), 0, 0), (4 * s(.1), 0, 0)), **A(3, (2 * s(.3), 0, 0), (0, 0, 0), (3 * s(.1), 0, 0)), **k}
    g = base(0); P = lambda **k: {**g, **{a.replace('__', '.'): b for a, b in k.items()}}; ar = lambda p, *q: {**p, **{a: b for d_ in q for a, b in d_.items()}}; C = {}
    opn = {'mask.L': (0, 0, 62, .55, .1, 0), 'mask.R': (0, 0, -62, -.55, .1, 0)}; brk = {'mask.L': (0, -16, 118, 1.0, .5, .2), 'mask.R': (0, 16, -118, -1.0, .5, .2)}
    C['idle'] = [(1 + 15 * i, base(i / 8)) for i in range(9)]; C['idle2'] = [(1 + 11 * i, {**base(i / 8), **brk, 'neck': (10, 0, 0), 'chest': (10 + 3 * math.sin(i * .785), 0, 0), **A(1, (-20, -20 + 5 * math.sin(i * .785), 0), (-14, 0, 0), (10, 0, 0)), **A(2, (0, -16, 0), (0, 0, 0)), **A(3, (-10, -36 + 6 * math.sin(i * .785), 0), (10, -20, 0))}) for i in range(9)]
    slp = ar(P(body=(-6, 0, 0, 0, 0, 0), chest=(-4, 0, 0), neck=(16, 0, 0), head=(24, 0, 0)), A(1, (20, 46, 20), (-60, 0, 0)), A(2, (30, 60, 0), (-40, 0, 0)), A(3, (0, 0, 0)))
    C['sleep'] = [(1, slp), (80, {**slp, 'head': (22, 4, 0), 'chest': (-2, 0, 0)}), (160, slp)]
    asc = ar(P(body=(-8, 0, 0), chest=(-14, 0, 0), neck=(-10, 0, 0), head=(-18, 0, 0)), A(1, (-10, -60, 0), (-20, 0, 0), (-20, 0, 0)), A(2, (-10, -34, 0), (10, 0, 0)), A(3, (0, 0, 0)))
    C['wake'] = [(1, slp), (50, {**slp, 'halo': (0, 40, 0)}), (90, asc), (130, {**asc, 'head': (-10, 10, 0), 'halo': (0, 90, 0), 'halo2': (0, -120, 0)}), (160, {**asc, 'head': (6, -6, 0), 'neck': (6, 0, 0), 'halo': (0, 100, 0), 'halo2': (0, -140, 0)}), (190, {**g, 'halo': (0, 120, 0), 'halo2': (0, -160, 0)})]
    # both great hands go down through the floor and come up somewhere else
    pu = ar(P(chest=(-8, 0, 0), head=(-6, 0, 0)), A(1, (-110, -20, 0), (-50, 0, 0), (20, 0, 0))); pd = ar(P(body=(18, 0, 0, 0, -.6, -.8), chest=(26, 0, 0), neck=(-14, 0, 0), head=(-16, 0, 0)), A(1, (-26, 16, 0), (-10, 0, 0), (50, 0, 0)))
    C['palms'] = [(1, g), (18, pu), (23, {**pu, 'chest': (-11, 0, 0)}), (30, pd), (84, {**pd, 'chest': (28, 0, 0)}), (108, g)]
    for s, m in (('L', 1), ('R', -1)):
        o = 'R' if s == 'L' else 'L'; q = lambda k, u, l, h=(0, 0, 0): {f'a{k}U.{s}': (u[0], u[1] * m, u[2] * m), f'a{k}L.{s}': (l[0], l[1] * m, l[2] * m), f'a{k}H.{s}': (h[0], h[1] * m, h[2] * m)}
        a = {**P(body=(0, 0, -10 * m), chest=(-10, 0, -20 * m), head=(0, 0, 26 * m)), **q(1, (-70, -70, 0), (-70, 0, 0), (-20, 0, 0)), **q(2, (0, -20, 0), (0, 0, 0))}; b = {**P(body=(12, 0, 12 * m), chest=(16, 0, 26 * m), head=(-12, 0, -30 * m)), **q(1, (-80, 14, 0), (-14, 0, 0), (24, 0, 0)), **q(2, (0, 10, 0), (0, 0, 0))}
        C['rake' + s] = [(1, g), (24, a), (32, {**a, 'chest': (-13, 0, -24 * m)}), (40, b), (56, {**b, 'chest': (16, 0, 30 * m)}), (80, g)]
    sp = ar(P(body=(-4, 0, 0, 0, 0, .4), chest=(-12, 0, 0), neck=(-4, 0, 0), head=(-8, 0, 0)), A(1, (-14, -64, 0), (-8, 0, 0), (-30, 0, 0)), A(2, (0, -34, 0), (0, 0, 0)), A(3, (-6, -40, 0), (0, -30, 0)))
    C['spin'] = [(1, g), (20, {**sp, 'halo': (0, 40, 0), 'halo2': (0, -50, 0)})] + [(20 + 12 * i, {**sp, 'halo': (0, 40 + 70 * i, 0), 'halo2': (0, -50 - 90 * i, 0), 'head': (-8, 4 * math.sin(i), 0)}) for i in range(1, 9)] + [(140, {**g, 'halo': (0, 720, 0), 'halo2': (0, -1080 + 360, 0)})]
    inn = ar(P(chest=(18, 0, 0), neck=(16, 0, 0), head=(20, 0, 0)), A(1, (-40, 40, 0), (-60, 0, 0)), A(2, (20, 40, 0), (-60, 0, 0)))
    C['cast'] = [(1, g), (16, inn), (24, inn), (32, sp), (56, {**sp, 'chest': (-9, 0, 0)}), (78, g)]
    C['dive'] = [(1, g), (14, asc), (20, asc), (44, ar(P(body=(40, 0, 0, 0, -2.0, -16.0), chest=(30, 0, 0), head=(20, 0, 0)), A(1, (60, 30, 0), (0, 0, 0)), A(2, (90, 60, 0), (0, 0, 0))))]
    C['rise'] = [(1, {**asc, 'body': (0, 0, 0, 0, 0, -16.0)}), (14, {**asc, 'body': (-10, 0, 0, 0, 0, 2.2)}), (26, {**asc, 'body': (-8, 0, 0, 0, 0, .8)}), (48, g)]
    cl = ar(P(chest=(-10, 0, 0), head=(-4, 0, 0)), A(1, (-50, -96, 0), (-20, 0, 0), (0, 0, 0))); cc = ar(P(body=(10, 0, 0), chest=(20, 0, 0), head=(-20, 0, 0)), A(1, (-86, 44, 0), (-20, 0, 0), (0, 0, 0)))
    C['clap'] = [(1, g), (26, cl), (36, {**cl, 'chest': (-13, 0, 0)}), (43, cc), (62, cc), (88, g)]
    gz = {**ar(P(chest=(10, 0, 0), neck=(8, 0, 0), head=(4, 0, 0)), A(1, (-30, -40, 0), (-20, 0, 0), (-20, 0, 0)), A(2, (10, 30, 0), (-60, 0, 0)), A(3, (-20, -30, 0), (0, 0, 0))), **opn}; C['gaze'] = [(1, g), (30, ar(P(neck=(24, 0, 0), head=(26, 0, 0), chest=(20, 0, 0)), A(1, (-60, 30, 0), (-70, 0, 0)), A(2, (20, 50, 0), (-80, 0, 0)))), (52, gz), (120, {**gz, 'head': (6, 0, 0)}), (128, {**gz, 'mask.L': (0, 0, 50, .4, .1, 0), 'mask.R': (0, 0, -50, -.4, .1, 0)}), (150, g)]
    C['stagger'] = [(1, g), (8, ar(P(chest=(-26, 10, 10), head=(-24, 14, 0), body=(-12, 0, 0, 0, .8, .2)), A(1, (20, -70, 0), (0, 0, 0)))), (36, ar(P(chest=(26, 0, 0), neck=(16, 0, 0), head=(24, 0, 0), body=(16, 0, 0, 0, 0, -1.4)), A(1, (-60, 30, 0), (-80, 0, 0)))), (62, ar(P(chest=(28, 0, 0), neck=(16, 0, 0), head=(26, 4, 0), body=(16, 0, 0, 0, 0, -1.6)), A(1, (-62, 30, 0), (-82, 0, 0)))), (84, sp), (106, {**sp, 'head': (-14, 0, 0)}), (128, g)]
    tr = ar(P(chest=(22, 0, 0), neck=(18, 0, 0), head=(14, 0, 0), body=(10, 0, 0, 0, 0, -1.0)), A(1, (-104, 40, 0), (-66, 0, 0), (0, 0, 0)))
    C['unmask'] = [(1, g), (24, tr), (60, {**tr, 'mask.L': (0, 0, 8, .06, 0, 0), 'mask.R': (0, 0, -8, -.06, 0, 0), 'head': (10, 5, 0)}), (84, {**tr, 'mask.L': (0, 0, 16, .12, 0, 0), 'mask.R': (0, 0, -16, -.12, 0, 0), 'head': (10, -5, 0)}), (92, {**asc, **brk, 'head': (-24, 0, 0)}), (130, {**asc, **brk, 'head': (-20, 6, 0)}), (160, {**C['idle2'][0][1]})]
    h2 = C['idle2'][0][1]; C['howl'] = [(1, h2), (14, {**h2, 'chest': (20, 0, 0), 'neck': (20, 0, 0), 'head': (16, 0, 0)}), (24, {**sp, **brk, 'head': (-22, 0, 0)}), (60, {**sp, **brk, 'head': (-18, 6, 0)}), (84, h2)]
    C['clap2'] = [(f, {**p, **brk}) for f, p in C['clap'][1:-1]]; C['clap2'] = [(1, h2)] + C['clap2'] + [(88, h2)]
    C['death'] = [(1, h2), (12, {**sp, **brk, 'chest': (-26, 0, 8), 'head': (-34, 8, 0)}), (60, {**ar(P(chest=(6, 0, 0), neck=(4, 0, 0), head=(10, 0, 0)), A(1, (-94, 30, 0), (-70, 0, 0)), A(2, (20, 40, 0), (-60, 0, 0))), **opn}), (120, {**ar(P(chest=(14, 0, 0), neck=(12, 0, 0), head=(16, 0, 0), body=(8, 0, 0, 0, 0, -1.5)), A(1, (-60, 40, 0), (-70, 0, 0)), A(2, (30, 50, 0), (-50, 0, 0))), 'mask.L': (0, 0, 4, 0, 0, 0), 'mask.R': (0, 0, -4, 0, 0, 0)}), (170, {**slp, 'body': (0, 0, 0, 0, 0, -3)}), (240, {**slp, 'body': (-6, 0, 0, 0, 1, -19)})]
    for k in ('idle', 'spin', 'sleep'): C[k] = [(f, {**p, 'mask.L': (0, 0, 0, 0, 0, 0), 'mask.R': (0, 0, 0, 0, 0, 0)}) for f, p in C[k]]
    return B, bones, C, 'bosses/god_beneath.glb', {'ao': 1.4, 'grime': 0}


ALL = dict(nulling=nulling, saint=saint, starwheel=starwheel, ocule=ocule, folded=folded, cantor=cantor, warden=warden, god=god)
SHOTS = dict(god=[('idle', 1), ('wake', 95), ('palms', 32), ('gaze', 60), ('idle2', 1), ('clap', 30), ('death', 120), ('rakeL', 42)], ocule=[('move', 1), ('move', 10), ('attack', 32), ('death', 20)], warden=[('move', 1), ('attack', 30), ('attack', 46), ('death', 26)], folded=[('move', 1), ('attack', 9), ('attack', 22), ('attack', 30)], cantor=[('move', 1), ('move', 10), ('attack', 28), ('death', 24)])

def swimmer(prev):
    """The face as it is seen from above through four metres of still water: rendered once, laid under the floor by the terrain shader."""
    reset(); B, bones, clips, path, opt = god(); keep = [p for p in B if p is not None and (p.w in ('head', 'mask.L', 'mask.R', 'halo', 'halo2'))]; ob, V, own = build_mesh('face', keep, ao_dist=1.2, grime_h=0)
    sc = bpy.context.scene; preview(prev, [ob], (512, 512), azim=0, elev=0, pad=1.0); sc.render.film_transparent = True; cam = bpy.data.objects['Cam']; cam.location = (0, -40, 10.75); cam.data.ortho_scale = 13.4; bpy.ops.render.render(write_still=True)

if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:]; out, prev, names = args[0], args[1], args[2:] or list(ALL)
    if names == ['face']: swimmer(os.path.join(out, 'textures/god_face.png')); names = []
    for n in names:
        reset(); B, bones, clips, path, opt = ALL[n](); B = [p for p in B if p is not None]
        ob, V, own = build_mesh(n, list(B), ao_dist=opt.get('ao', .45), grime_h=opt.get('grime', .4), grime='#241d36', uvscale=opt.get('uv', .5 if n == 'god' else 1.0))
        arm = rig(ob, V, own, B, bones); animate(arm, clips); full = os.path.join(out, path); os.makedirs(os.path.dirname(full), exist_ok=True); export(full)
        print('MODEL', n, 'tris', ob['tris'], 'bones', len(bones), 'clips', list(clips), flush=True)
        if prev != '-':
            for i, (act, fr) in enumerate(SHOTS.get(n, [('move', 1), ('move', 7), ('attack', 20), ('death', 24)])): preview(os.path.join(prev, f'{n}_{i}.png'), [ob], (480, 520) if n == 'god' else (420, 480), fr, act, arm, azim=(-24, 24, -24, -24)[i % 4] if n == 'god' else (-34, 30, -34, -34)[i % 4], elev=4 if n == 'god' else 16)
