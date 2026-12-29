"""Everything that walks in the Ashen Wasteland, and the Ashen Colossus. Run like characters.py."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from charlib import *
from characters import Body, joints, human_bones, limb, L, Rr, gait, hold, dead_fall
from waste_env import burnt, glow, turn, chain, bellshape, shard, hexcol, ASH, BASALT, GLASS, BRICK, IRON, CHAR, BRONZE, HOT, HOTTER

EYE = '#ffb02e'


def wt(parts, w):
    for p in parts: p.w = w
    return parts


def crust(path, rad, step, seed, w, c='#2b2526', ash=.35, cover=.80, detail=1, skip=None, flat=.42, jitter=.25, up=.45):
    """Plates of cooled slag laid over a swept tube. Every plate is rigid, so the seams open when the limb bends."""
    P, rd = smooth_path(path, rad, 4); P, T, X, Y = frames(P); rnd = random.Random(seed); o = []; s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); n = max(1, int(s[-1] / step))
    for i in range(n + 1):
        d = s[-1] * i / n; k = min(int(np.searchsorted(s, d, 'right')) - 1, len(P) - 2); k = max(k, 0); t = (d - s[k]) / max(s[k + 1] - s[k], 1e-6); p = P[k] + (P[k + 1] - P[k]) * t; r = rd[k] + (rd[k + 1] - rd[k]) * t; m = max(3, int(round(2 * math.pi * (r[0] + r[1]) * .5 / step)))
        for j in range(m):
            a = 2 * math.pi * (j + .5 * (i % 2) + rnd.uniform(-jitter, jitter)) / m; nn = X[k] * math.cos(a) + Y[k] * math.sin(a); q = p + X[k] * math.cos(a) * r[0] + Y[k] * math.sin(a) * r[1] + T[k] * rnd.uniform(-jitter, jitter) * step
            if skip and skip(q): continue
            z = rock(step * .62 * cover * rnd.uniform(.85, 1.2), seed * 31 + i * 13 + j, 1, detail).scale(1, 1, flat * rnd.uniform(.8, 1.3)); z.rot(0, 0, rnd.uniform(0, 360)); z.aim((0, 0, 0), nn).move(*q); burnt(z, c, ash, i + j, up, STONE, .22)
            wd = w if isinstance(w, str) else (lambda v, d=w(q): d); z.w = wd; o.append(z)
    return o


# ------------------------------------------------------------------ swarm
def cinderling():
    """A coal that learned to use its fists."""
    B = Body(); c = (0, -.02, .50)
    B.add(glow(rock(.235, 3, .95, 2).move(*c), HOT)).w = 'body'
    B.add(*crust([(0, .22, .44), (0, .05, .52), (0, -.18, .50)], [(.17, .16), (.28, .26), (.20, .19)], .17, 3, 'body', '#241f22', .15, 1.12))
    B.both(glow(rock(.040, 2, .7, 1).move(.085, -.285, .57), EYE)).w = 'body'; B[-1].w = 'body'; B.add(glow(tube([(-.10, -.30, .44), (0, -.325, .42), (.10, -.30, .44)], [.014, .028, .014], seg=5), EYE)).w = 'body'
    for i in range(4): B.add(*wt([burnt(horn([(.07 * (i - 1.5), .02, .70), (.10 * (i - 1.5), .06, .84), (.12 * (i - 1.5), .14, .92 - .04 * abs(i - 1.5))], .045, seg=5, sub=1), '#1d191c', .1, i)], 'body'))
    a, b, h = (.24, -.06, .56), (.40, -.10, .34), (.40, -.24, .10)
    B.both(tube([a, b, h], [.075, .075, .10], seg=6, sub=2).rough(.01, 8).paint('#2b2425', FLESH, joint_weight('armU.L', 'armL.L', b, (0, -.2, -1), .05)))
    B.both(glow(rock(.10, 5, 1, 1).move(*h), HOT)).w = 'armL.L'; B[-1].w = 'armL.R'
    for i in range(5): t = i * 1.256; B.both(burnt(rock(.085, i, .9, 1).move(h[0] + .075 * math.cos(t), h[1] - .02 + .06 * math.sin(t * 2), h[2] + .075 * math.sin(t)), '#1f1b1d', .1, i)).w = 'armL.L'; B[-1].w = 'armL.R'
    B.both(tube([(.12, .14, .40), (.17, .12, .22), (.16, .10, .03)], [.075, .055, .065], seg=6, sub=1).paint('#2b2425', FLESH, 'leg.L'))
    bones = {'root': ((0, 0, 0), (0, 0, .2), None), 'body': ((0, .05, .45), (0, -.2, .5), 'root')}
    for s, m in (('.L', 1), ('.R', -1)): f = lambda p: (p[0] * m, p[1], p[2]); bones['armU' + s] = (f(a), f(b), 'body'); bones['armL' + s] = (f(b), f(h), 'armU' + s); bones['leg' + s] = (f((.12, .14, .40)), f((.16, .10, .03)), 'body')
    def sc(ph):
        s = lambda o: math.sin((ph + o) * 6.283); return {'body': (14 * s(.05), 5 * s(.25), 0, 0, 0, .09 * max(0, s(.3))), 'armU.L': (-44 * s(0), -6, 0), 'armL.L': (-14 - 14 * s(.2), 0, 0), 'armU.R': (-44 * s(.10), 6, 0), 'armL.R': (-14 - 14 * s(.3), 0, 0), 'leg.L': (46 * s(.08), 0, 0), 'leg.R': (46 * s(-.02), 0, 0)}
    up = {'body': (-30, 0, 0, 0, .06, .12), 'armU.L': (-165, -14, 0), 'armU.R': (-165, 14, 0), 'armL.L': (-20, 0, 0), 'armL.R': (-20, 0, 0), 'leg.L': (18, 0, 0), 'leg.R': (18, 0, 0)}
    C = {'move': [(1 + round(13 * i / 8), sc(i / 8)) for i in range(9)], 'attack': [(1, sc(0)), (9, up), (12, {'body': (34, 0, 0, 0, -.18, -.04), 'armU.L': (-70, 0, 0), 'armU.R': (-70, 0, 0), 'leg.L': (-20, 0, 0), 'leg.R': (-20, 0, 0)}), (22, sc(0))],
         'death': [(1, sc(0)), (5, {'body': (-50, 20, 0, 0, .1, .22), 'armU.L': (-60, -60, 0), 'armU.R': (-60, 60, 0)}), (14, {'body': (-110, 30, 40, 0, .2, -.30), 'armU.L': (-20, -80, 0), 'armU.R': (-30, 70, 0), 'leg.L': (-40, 0, 0), 'leg.R': (30, 0, 0)})]}
    return B, bones, C, 'enemies/cinderling.glb', {'ao': .25, 'grime': .06}


def stakebound():
    """Still chained to it. The arms are lashed along the beam: he turns, and the beam comes round."""
    B = Body(); J = joints(1.95, sh=.22, hip=.10, arm=1.0); bk, em = '#2a211f', '#ff7a1e'
    # arms out along the beam: rebuild the arm joints as a cross
    J['sh'] = (.20, .02, 1.56); J['el'] = (.52, .08, 1.60); J['wr'] = (.86, .10, 1.62); J['ha'] = (.98, .09, 1.60)
    limb(B, 'legU.L', 'legL.L', J['hp'], J['kn'], J['an'], [.085, .070, .050, .052, .034], seg=7, col=bk, mat=FLESH)
    B.both(tube([(J['an'][0], .04, .07), (J['an'][0] + .01, -.10, .05), (J['an'][0] + .02, -.21, .02)], [.045, .05, .02], seg=6, sub=1).paint(bk, FLESH, 'foot.L'))
    B.add(tube([(0, .0, .95), (0, .02, 1.08), (0, .02, 1.22), (0, .03, 1.40), (0, .03, 1.56), (0, .0, 1.68)], [(.125, .10), (.095, .08), (.10, .08), (.155, .12), (.15, .10), (.055, .055)], seg=10).rough(.014, 7).paint(bk, FLESH, chain_weight(['hips', 'spine', 'chest'], [.95, 1.12, 1.33, 1.7])))
    B.add(glow(tube([(0, -.075, 1.24), (0, -.105, 1.38), (0, -.08, 1.50)], [(.05, .03), (.10, .045), (.05, .02)], seg=8), em)).w = 'chest'
    for i in range(5): z = 1.52 - .065 * i; B.both(tube([(.015, -.115, z + .01), (.10, -.125, z), (.165, -.03, z + .03), (.13, .09, z + .06)], [.012, .018, .017, .010], seg=5, sub=2).paint('#6b5648' if i % 2 else bk, BONE, 'chest'))
    limb(B, 'armU.L', 'armL.L', J['sh'], J['el'], J['wr'], [.062, .050, .042, .042, .030], seg=7, col=bk, mat=FLESH, bend=.04)
    for i in range(3): B.both(horn([(.88, .09, 1.61), (.96, .02 + .03 * i, 1.57 - .02 * i), (.99, -.02 + .04 * i, 1.46 - .03 * i)], .020, seg=4, sub=2).paint(bk, FLESH, 'hand.L'))
    # head thrown back, mouth burned open
    B.add(tube([(0, -.03, 1.70), (0, -.05, 1.79), (0, -.04, 1.90), (0, -.01, 1.96)], [(.055, .06), (.085, .095), (.085, .095), (.03, .03)], seg=9).rough(.01, 8).paint('#3a2d28', BONE, 'head'))
    B.both(glow(rock(.021, 2, 1, 1).move(.036, -.140, 1.850), EYE)).w = 'head'; B[-1].w = 'head'; B.add(glow(tube([(0, -.128, 1.785), (0, -.140, 1.755), (0, -.118, 1.725)], [(.02, .012), (.032, .02), (.015, .01)], seg=6, sub=1), em)).w = 'head'
    # the stake: upright down the back, beam across
    B.add(burnt(tube([(.02, .20, .55), (0, .19, 1.2), (-.02, .18, 1.9), (.01, .19, 2.72)], [.075, .085, .080, .035], seg=7, sub=2).rough(.02, 4, 1), CHAR, .25, 1, .5, WOOD)).w = 'chest'
    B.add(burnt(tube([(-1.34, .20, 1.66), (-.6, .18, 1.70), (0, .17, 1.71), (.6, .18, 1.69), (1.34, .20, 1.62)], [.060, .080, .088, .080, .055], seg=7, sub=2).rough(.02, 4, 2), CHAR, .55, 2, .35, WOOD)).w = 'chest'
    for x in (-1.34, 1.34): B.add(glow(rock(.085, 3, 1, 1).move(x, .20, 1.64), HOT)).w = 'chest'; [B.add(burnt(rock(.05, i, 1, 1).move(x + .03 * math.cos(i * 2), .20 + .06 * math.sin(i * 2), 1.64 + .06 * math.cos(i * 3)), '#17120f', 0, i)).__setattr__('w', 'chest') for i in range(4)]
    B.add(glow(rock(.06, 4, 1.4, 1).move(.01, .19, 2.68), HOT)).w = 'chest'
    for z, r in ((1.18, .15), (1.42, .20), (1.10, .14)): B.add(tube([(r * math.cos(t), .05 + (r * .95) * math.sin(t), z + .03 * math.sin(3 * t)) for t in [k * .5236 for k in range(13)]], [.017] * 13, seg=4, sub=1).paint(IRON, METAL, 'chest' if z > 1.2 else 'spine', wear=.5))
    for x in (.42, .80): B.both(tube([(x, .13 + .10 * math.cos(t), 1.66 + .11 * math.sin(t)) for t in [k * .7854 for k in range(9)]], [.016] * 9, seg=4, sub=1).paint(IRON, METAL, 'chest', wear=.5))
    for q in chain((-.95, .12, 1.58), (-1.02, .02, .75), 0, 1, .020): B.add(q).w = 'chest'
    B.both(cloth(lambda u, v: ((.13 + .03 * v) * math.cos(R(-88 + 178 * u)), .01 + (.11 + .04 * v) * math.sin(R(-88 + 178 * u)), 1.0 - .38 * v), 8, 4, tatter=.7, seed=5).paint('#3b2c26', CLOTH, lambda v: {'hips': .6, 'legU.L': .4} if v[2] < .85 else {'hips': 1}))
    bones = human_bones(J); fix = {}
    mv = gait(26, 30, 46, 16, .035, 0, 0, stoop=8, sway=9, twist=5)
    for _, p in mv:
        for k in ('armU.L', 'armU.R', 'armL.L', 'armL.R'): p[k] = (0, 0, 0)
        p['head'] = (-22, 0, p['head'][2]); p['spine'] = (p['spine'][0] + 4, 5 * math.sin(p['chest'][2]), p['spine'][2])
    g = dict(mv[0][1]); wind = hold({k: v for k, v in g.items() if not k.startswith(('leg', 'foot'))}, hips=(8, 0, -22, 0, 0, -.06), spine=(6, 0, -30), chest=(8, 6, -34), head=(-10, 0, 50), legU_L=L(-22, 6), legL_L=(34, 0, 0), legU_R=Rr(12, 6), legL_R=(22, 0, 0))
    sw = hold(wind, hips=(12, 0, 24, 0, -.10, -.08), spine=(12, 0, 34), chest=(12, -8, 44), head=(-10, 0, -40)); end = hold(sw, hips=(12, 0, 34, 0, -.12, -.10), spine=(12, 0, 42), chest=(14, -10, 58))
    C = {'move': mv, 'attack': [(1, g), (13, wind), (16, hold(wind, chest=(4, 8, -40))), (20, sw), (24, end), (36, g)], 'death': [(1, g), (6, hold(g, chest=(-24, 10, 0), spine=(-14, 0, 0), head=(-40, 0, 0))), (14, {**hold(g, hips=(20, 0, 10, 0, 0, -.42), chest=(20, 0, 0), legU_L=L(-60, 6), legL_L=(110, 0, 0), legU_R=Rr(-50, 6), legL_R=(120, 0, 0))}), (24, {**hold(g, hips=(84, 8, 0, 0, -.25, -.80), chest=(6, 0, 0), head=(10, 0, 0), legU_L=L(-10, 10), legL_L=(20, 0, 0), legU_R=Rr(6, 10), legL_R=(24, 0, 0))})]}
    return B, bones, C, 'enemies/stakebound.glb', {'ao': .35, 'grime': .35}


def ashkite():
    """A sheet of skin that the updraught never let go of. It carries something for you."""
    B = Body(); sk, mb = '#3a2d2c', '#7a5648'
    B.add(tube([(0, .70, 1.74), (0, .35, 1.80), (0, -.05, 1.84), (0, -.40, 1.82), (0, -.62, 1.78)], [(.03, .025), (.07, .05), (.12, .08), (.10, .07), (.03, .03)], seg=9).rough(.014, 7).paint(sk, FLESH, chain_weight(['body', 'body'], [1, 0, -1], axis=1)))
    for i in range(6): B.add(horn([(0, -.30 + .16 * i, 1.89 - .012 * i), (0, -.26 + .16 * i, 2.02 - .015 * i), (0, -.14 + .16 * i, 2.08 - .02 * i)], .028, seg=4, sub=1).paint('#8d7c68', BONE, 'body'))
    B.both(horn([(.05, -.56, 1.80), (.14, -.78, 1.80), (.10, -.98, 1.76)], .036, seg=5).paint('#8d7c68', BONE, 'body')); B.both(glow(rock(.026, 1, 1, 1).move(.055, -.56, 1.835), EYE)).w = 'body'; B[-1].w = 'body'
    W = chain_weight(['wing1.L', 'wing2.L'], [.08, .85, 1.9], axis=0); lead = [(.08, -.46, 1.84), (.70, -.40, 1.92), (1.35, -.12, 1.88), (1.95, .34, 1.78)]; tr = [(.05, .66, 1.74), (.42, .92, 1.72), (.95, .84, 1.74), (1.45, .72, 1.74), (1.95, .34, 1.78)]
    def cr(P, u): t = u * (len(P) - 1); i = min(int(t), len(P) - 2); f = t - i; return np.array(P[i]) * (1 - f) + np.array(P[i + 1]) * f
    B.both(tube(lead, [.040, .034, .026, .008], seg=6, sub=3).paint(sk, FLESH, W))
    for i, (a, b) in enumerate((((.10, -.30, 1.85), tr[1]), ((.70, -.38, 1.91), tr[2]), ((1.1, -.24, 1.90), tr[3]))): B.both(horn([a, tuple((np.array(a) + b) / 2 + np.array([0, 0, .04])), b], .022, seg=4).paint(sk, FLESH, W))
    q = cloth(lambda u, v: cr(lead, u) * (1 - v) + cr(tr, u) * v + np.array([0, 0, .05 * math.sin(v * 3.14)]), 20, 7, tatter=.30, seed=8, thick=.012); q.paint('#ffffff', FLESH, W, wear=0); c0, c1, c2 = hexc(mb), hexc('#3a2a28'), hexc('#ff7a1e')
    q.color = lambda v, n: (c0 + (c1 - c0) * max(0, min(1, .5 + 1.5 * fbm(v, 2.2, 3)))) if v[1] < .55 + .2 * fbm(v, 4, 2) else c1 * .6 + c2 * .25; B.both(q)
    for i in range(8): u = .12 + .11 * i; p = cr(tr, u); B.both(glow(rock(.022, i, 1, 1).move(p[0], p[1] - .12, p[2] + .005), HOT)).w = W; B[-1].w = B[-2].w and mirror(B[-2]).w
    tl = chain_weight(['tail1', 'tail2'], [.6, 1.3, 2.2], axis=1); B.add(tube([(0, .66, 1.74), (.03, 1.1, 1.68), (-.03, 1.6, 1.70), (0, 2.15, 1.66)], [.026, .018, .014, .005], seg=5, sub=3).paint(sk, FLESH, tl))
    for i in range(4): y = .95 + .32 * i; B.add(cloth(lambda u, v, y=y: (-.12 + .24 * u, y + .10 * v, 1.70 - .02 * v), 3, 2, tatter=.6, seed=i).paint('#6b4a3e', CLOTH, tl))
    # the pot it carries
    B.both(horn([(.05, -.05, 1.76), (.10, -.12, 1.58), (.05, -.10, 1.46)], .022, seg=5).paint(sk, FLESH, 'body')); B.add(*wt([burnt(lathe([(.05, 1.12), (.15, 1.22), (.17, 1.32), (.09, 1.44), (.11, 1.48)], seg=9).move(0, -.10, 0), '#6b4a3a', .1, 1), glow(rock(.085, 2, .7, 1).move(0, -.10, 1.46), HOTTER)], 'pot'))
    bones = {'root': ((0, 0, 0), (0, 0, .2), None), 'body': ((0, .2, 1.8), (0, -.3, 1.84), 'root'), 'pot': ((0, -.10, 1.5), (0, -.10, 1.2), 'body'), 'tail1': ((0, .66, 1.74), (0, 1.3, 1.69), 'body'), 'tail2': ((0, 1.3, 1.69), (0, 2.1, 1.66), 'tail1')}
    for s, m in (('.L', 1), ('.R', -1)): bones['wing1' + s] = ((.08 * m, 0, 1.84), (.8 * m, 0, 1.88), 'body'); bones['wing2' + s] = ((.8 * m, 0, 1.88), (1.9 * m, .3, 1.80), 'wing1' + s)
    def fp(ph, k=1.0):
        s = lambda o: math.sin((ph + o) * 6.283); return {'body': (4 * s(.2), 6 * s(.5), 0, 0, 0, -.05 * s(0)), 'pot': (12 * s(.4), 0, 0), 'wing1.L': (0, (-6 - 15 * s(0)) * k, 0), 'wing1.R': (0, (6 + 15 * s(0)) * k, 0), 'wing2.L': (0, (4 - 24 * s(-.18)) * k, 0), 'wing2.R': (0, (-4 + 24 * s(-.18)) * k, 0), 'tail1': (8 * s(.3), 0, 12 * s(.2)), 'tail2': (12 * s(.1), 0, 18 * s(0))}
    gl = {'body': (10, 0, 0, 0, 0, .1), 'wing1.L': (0, 12, 0), 'wing1.R': (0, -12, 0), 'wing2.L': (0, 16, 0), 'wing2.R': (0, -16, 0), 'pot': (-20, 0, 0)}
    C = {'move': [(1 + round(26 * i / 8), fp(i / 8)) for i in range(9)], 'attack': [(1, fp(0)), (8, {'body': (-24, 0, 0, 0, .1, .3), 'wing1.L': (0, -44, 0), 'wing1.R': (0, 44, 0), 'wing2.L': (0, -30, 0), 'wing2.R': (0, 30, 0)}), (16, gl), (34, {**gl, 'pot': (30, 0, 0), 'body': (6, 0, 0, 0, 0, .1)}), (44, fp(0))],
         'death': [(1, fp(0)), (6, {'body': (-40, 30, 0, 0, 0, -.1), 'wing1.L': (0, -80, 0), 'wing1.R': (0, 80, 0), 'wing2.L': (0, -70, 0), 'wing2.R': (0, 70, 0)}), (17, {'body': (24, 200, 50, 0, 0, -1.70), 'wing1.L': (0, -30, 0), 'wing1.R': (0, 60, 0), 'wing2.L': (0, -60, 0), 'wing2.R': (0, 80, 0), 'tail1': (30, 0, 30)})]}
    return B, bones, C, 'enemies/ashkite.glb', {'ao': .3, 'grime': 0}


def lamprey():
    """Seen as a ridge in the ash, and then not seen, and then very well seen."""
    B = Body(); fl, dk, bn = '#8a6f66', '#3a2b2a', '#d8c8a8'
    H = [-1.2, -.3, .45, 1.10, 1.65, 2.15]; P = [(0, 0, -1.2), (0, .10, -.3), (0, .18, .45), (0, .12, 1.10), (0, -.02, 1.65), (0, -.22, 2.10)]; W = chain_weight(['b1', 'b2', 'b3', 'b4', 'b5'], [-1.2, -.3, .45, 1.1, 1.65, 2.4])
    body = tube(P, [.40, .42, .40, .36, .33, .36], seg=13, sub=4); body.warp(lambda v: np.array([v[0] * (1 + .07 * math.sin(v[2] * 26)), v[1], v[2]])).rough(.02, 4); a, b = hexc(fl), hexc(dk); body.paint('#ffffff', FLESH, W, wear=.1); body.color = lambda v, n: a * (.75 + .35 * math.sin(v[2] * 26)) if n[1] < .1 + .3 * fbm(v, 2, 1) else b; B.add(body)
    # crown: the mouth opens forward and up
    o = np.array([0, -.36, 2.24]); f = np.array([0, -.80, .60]); u = np.array([0, .60, .80]); x = np.array([1., 0, 0])
    B.add(tube([tuple(o - f * .30), tuple(o), tuple(o + f * .16), tuple(o + f * .20)], [.34, .45, .50, .44], seg=16, sub=2).rough(.015, 5).paint(fl, FLESH, 'b5')); B.add(tube([tuple(o + f * .21), tuple(o + f * .12)], [.42, .40], seg=16, sub=1).paint('#3a0f0c', FLESH, 'b5', wear=0)); B.add(glow(rock(.20, 2, .5, 2).move(*(o + f * .10)), HOT)).w = 'b5'
    for r, n, l, t in ((.44, 15, .26, .0), (.31, 11, .18, .2)):
        for i in range(n): q = i * 6.283 / n + t; d = x * math.cos(q) + u * math.sin(q); s = o + f * .17 + d * r; B.add(horn([s, s + f * l * .7 + d * .05, s + f * l - d * .12], .040 if r > .4 else .028, seg=4, sub=1).paint(bn, BONE, 'b5'))
    for i in range(4): B.both(glow(rock(.030, i, 1, 1).move(.34 - .02 * i, -.10 + .03 * i, 2.18 - .16 * i), EYE)).w = 'b5' if i < 2 else 'b4'; B[-1].w = B[-2].w
    for i in range(7): z = 2.05 - .30 * i; y = [.02, .18, .32, .44, .53, .57, .56][i]; B.add(burnt(blade([(0, .02, .10), (.18, .03, .10), (.42, .005, .02, 0)]).rot(-52, 0, 0).move(0, y - .10, z), '#2a2224', .3, i)).w = W
    # the hole it makes, and the ridge it swims under
    for i in range(12): q = i * .5236; B.add(burnt(rock(.17 + .05 * (i % 3), i, .7, 1).move(.62 * math.cos(q), .1 + .60 * math.sin(q), .02), ASH if i % 3 else BASALT, .8, i, .1)).w = 'hole'
    for i in range(6): y = -.75 + .32 * i; s = 1 - .13 * abs(i - 1.6); B.add(*wt([burnt(blade([(-.2, .16 * s, .05), (.12, .15 * s, .045), (.52 * s, .01, .01, 0)]).rot(0, 0, 90).rot(-24, 0, 0).move(0, y, 0), '#2a2224', .35, i)], 'ridge'))
    for i in range(12): B.add(burnt(rock(.20 - .010 * i, i, .55, 1).move(.24 * (-1) ** i * (1 - .03 * i), -.85 + .18 * i, .03), ASH, .6, i, 0)).w = 'ridge'
    bones = {'root': ((0, 0, 0), (0, 0, .2), None), 'ridge': ((0, 0, .1), (0, -.4, .1), 'root'), 'hole': ((0, 0, .05), (0, -.3, .05), 'root')}; pr = 'root'
    for i in range(5): bones[f'b{i+1}'] = (P[i], P[i + 1], pr); pr = f'b{i+1}'
    dn = {'b1': (0, 0, 0, 0, 0, -3.3), 'hole': (0, 0, 0, 0, 0, -.6)}
    def mv(ph): s = lambda o: math.sin((ph + o) * 6.283); return {**dn, 'ridge': (4 * s(0), 9 * s(.2), 8 * s(0), 0, 0, .05 * s(.3))}
    rg = {'ridge': (0, 0, 0, 0, 0, -1.0)}; st = lambda a, b=0, z=0.0, op=0: {**rg, 'hole': (0, 0, 0, 0, 0, 0), 'b1': (0, b * .3, 0, 0, 0, z), 'b2': (a * .4, b * .5, 0), 'b3': (a * .7, b, 0), 'b4': (a, b, 0), 'b5': (a + op, b * .6, 0)}
    C = {'move': [(1 + round(18 * i / 8), mv(i / 8)) for i in range(9)],
         'attack': [(1, mv(0)), (8, {**dn, **rg}), (22, {**dn, **rg}), (26, st(-6, 0, -.9, -30)), (29, st(-4, 0, .25, -44)), (36, st(10, 6, 0, 10)), (46, st(4, -10, 0, 0)), (57, st(12, 9, 0, 8)), (68, st(6, -8, 0, -6)), (77, st(-4, 0, -.1, -10)), (85, {**dn, **rg})],
         'death': [(1, st(4)), (6, st(-22, 14, .05, -40)), (14, st(16, 30, -.15, 10)), (24, {**rg, 'hole': (0, 0, 0), 'b1': (0, 10, 0, 0, 0, -.35), 'b2': (24, 14, 0), 'b3': (40, 20, 0), 'b4': (36, 12, 0), 'b5': (20, 0, 0)})]}
    return B, bones, C, 'enemies/lamprey.glb', {'ao': .35, 'grime': 0}


def stoker():
    """The bellows are bigger than he is. He has not put them down in a hundred years."""
    B = Body(); J = joints(1.85, sh=.27, hip=.13, arm=1.0); sk, lt = '#6b4a3c', '#3f2a22'
    limb(B, 'legU.L', 'legL.L', J['hp'], J['kn'], J['an'], [.125, .105, .075, .085, .060], col='#332624', mat=CLOTH); B.both(tube([(J['an'][0], .05, .06), (J['an'][0], -.08, .06), (J['an'][0] + .02, -.23, .035)], [(.07, .07), (.075, .07), (.05, .03)], seg=7, sub=1).paint('#241c1a', CLOTH, 'foot.L'))
    B.add(tube([(0, .0, .90), (0, -.03, 1.04), (0, -.04, 1.20), (0, .0, 1.38), (0, .05, 1.52)], [(.19, .16), (.24, .21), (.23, .20), (.26, .17), (.15, .12)], seg=12, sq=2.3).rough(.015, 5).paint(sk, FLESH, chain_weight(['hips', 'spine', 'chest'], [.9, 1.1, 1.3, 1.6])))
    B.add(cloth(lambda u, v: (-.22 + .44 * u, -.26 - .05 * math.sin(u * 3.14) + .04 * v, 1.30 - .95 * v), 7, 7, tatter=.25, seed=3, folds=.01).paint(lt, CLOTH, chain_weight(['spine', 'hips'], [1.3, 1.0, .3])))
    limb(B, 'armU.L', 'armL.L', J['sh'], J['el'], J['wr'], [.095, .090, .068, .080, .050], col=sk, mat=FLESH); B.both(tube([J['wr'], J['ha'], (J['ha'][0], J['ha'][1] - .05, J['ha'][2] - .04)], [.055, .07, .04], seg=7).paint('#241c1a', CLOTH, 'hand.L'))
    B.add(burnt(lathe([(.13, 1.46), (.155, 1.56), (.150, 1.70), (.10, 1.80), (.02, 1.83)], seg=10), IRON, .7, 1, .5, METAL, .5)).w = 'head'; B.add(glow(tube([(-.085, -.135, 1.635), (0, -.165, 1.63), (.085, -.135, 1.635)], [.012, .020, .012], seg=5), EYE)).w = 'head'
    for i in range(3): B.both(tube([(.035 + .035 * i, -.15 + .015 * i, 1.585), (.03 + .035 * i, -.15 + .015 * i, 1.49)], [.010, .010], seg=4, sub=1).paint('#15100e', METAL, 'head'))
    # bellows: a fixed board against the spine, a hinged board above, leather between
    def board(z0, th, w, l): 
        V = []; pts = [(0, -.05), (.16, 0), (.42 * w, .28 * l), (.52 * w, .62 * l), (.40 * w, .92 * l), (.0, 1.0 * l)]; ring = pts + [(-x, y) for x, y in pts[-2:0:-1]]; n = len(ring)
        for z in (z0, z0 + th): V += [(x, y, z) for x, y in ring]
        F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]; p = Part(V, F); p.smooth = 20; return p
    pose = lambda p: p.rot(34, 0, 0).move(0, .26, 1.12)
    B.add(burnt(pose(board(-.03, .06, 1.15, 1.35)), '#4a3226', .3, 1, .4, WOOD)).w = 'chest'; top = burnt(pose(board(.52, .07, 1.15, 1.35)), '#553a2a', .6, 2, .35, WOOD); top.w = 'bag'; B.add(top)
    for k in range(5):   # pleats, each a little closer to the moving board
        t = (k + .5) / 5; V = []; pts = [(.16, 0), (.42, .28), (.52, .62), (.40, .92), (.0, 1.0)]; ring = pts + [(-x, y) for x, y in pts[-2::-1]]; z = .03 + .49 * t; path = [(x * 1.12 * (1.06 if k % 2 else .92), y * 1.32 * (1.03 if k % 2 else .96), z) for x, y in ring]; q = pose(tube(path, [(.06, .055)] * len(path), seg=6, sub=2)); q.paint('#6e4632' if k % 2 else '#4e3024', CLOTH); q.w = (lambda v, t=t: {'chest': 1 - t, 'bag': t}); B.add(q)
    for s in (-1, 1): B.add(pose(tube([(s * .18, .5, -.06), (s * .22, .3, -.30), (s * .24, .1, -.34)], [.03, .03, .03], seg=5)).paint(lt, CLOTH, 'chest'))
    for i in range(6): a = i * 1.05; B.add(pose(rock(.035, i, .7, 1).move(.38 * math.cos(a), .66 + .45 * math.sin(a), .60)).paint('#8a6c3c', METAL, 'bag', wear=.7))
    # hose and nozzle
    h = J['ha']; n0 = np.array([-h[0] * .55, h[1] - .12, h[2] + .20]); B.add(tube([(.0, .14, 1.12), (-.34, .22, 1.00), (-.42, .02, .84), tuple(n0)], [.075, .07, .065, .065], seg=8, sub=4).paint('#3a2620', CLOTH, chain_weight(['chest', 'weapon'], [1.2, .95, .7])))
    B.add(*wt([turn([(.065, 0), (.075, .10), (.055, .30), (.07, .42), (.12, .58), (.10, .59), (.05, .45)], 10).rot(80, 0, 0).move(*n0).paint('#8a6c3c', METAL, wear=.7), glow(rock(.06, 1, 1, 1).move(*(n0 + np.array([0, -.52, .09]))), HOT)], 'weapon'))
    bones = human_bones(J, extra={'bag': ((0, .26, 1.12), (0, 1.2, 1.80), 'chest')}); bones['weapon'] = (tuple(n0), tuple(n0 + np.array([0, -.4, 0])), 'chest')
    ar = dict(armR=(Rr(-20, 2, 30), (-58, 0, 0)), armL=(L(-34, -14, 30), (-62, 0, 0)))
    mv = gait(34, 24, 38, 26, .035, 0, 0, stoop=22, sway=8, twist=6, **ar)
    for i, (_, p) in enumerate(mv): p['bag'] = (6 * math.sin(i * 1.57), 0, 0)
    g = mv[0][1]; b = {k: v for k, v in g.items()}; inh = hold(b, chest=(-6, 0, 0), spine=(2, 0, 0), bag=(30, 0, 0), head=(-4, 0, 0), hips=(4, 0, 0, 0, .05, -.06), legU_L=L(-26, 6), legL_L=(30, 0, 0), legU_R=Rr(14, 6), legL_R=(20, 0, 0))
    blow = lambda k: hold(inh, chest=(16, 0, 0), spine=(14, 0, 0), bag=(26 - 52 * k, 0, 0), head=(-20, 0, 0), hips=(8, 0, 0, 0, -.08, -.12), weapon=(-6 + 4 * math.sin(k * 20), 0, 0))
    C = {'move': mv, 'attack': [(1, g), (18, inh), (24, inh)] + [(27 + round(39 * i / 6), blow(i / 6)) for i in range(7)] + [(75, g)], 'death': [(1, g), (8, hold(g, chest=(-20, 0, 0), bag=(30, 0, 0))), (18, hold(g, hips=(-20, 0, 0, 0, .1, -.45), chest=(-20, 0, 0), bag=(34, 0, 0), legU_L=L(-60, 8), legL_L=(100, 0, 0), legU_R=Rr(-50, 8), legL_R=(110, 0, 0))), (28, hold(g, hips=(-70, 10, 0, 0, .3, -.72), chest=(-10, 0, 0), bag=(-20, 0, 0), legU_L=L(-20, 10), legL_L=(40, 0, 0), legU_R=Rr(10, 10)))]}
    return B, bones, C, 'enemies/stoker.glb', {'ao': .4, 'grime': .35}


def ladler():
    """The Ladle-Priest: a helm with no holes. He has done this so often he does not need to look."""
    B = Body(); J = joints(2.15, sh=.24, hip=.11, arm=1.05); rb, tr = '#4a3a3e', '#a8763a'
    def robe(u, v): a = R(-90 + 360 * u); w = .20 + .28 * v ** 1.3; return (w * math.cos(a), .02 + (w * .82) * math.sin(a), 1.42 - 1.34 * v)
    q = cloth(robe, 26, 10, tatter=.18, seed=4, folds=.02); q.paint('#ffffff', CLOTH, chain_weight(['chest', 'hips', 'skirt'], [1.5, 1.2, .8, 0]), wear=0); a, b = hexc(rb), hexc('#241b1d'); e = hexc('#ff7a1e'); q.color = lambda v, n, a=a, b=b, e=e: a * (1.15 if math.sin(math.atan2(v[1], v[0]) * 9) > 0 else .75) if v[2] > .28 + .10 * fbm(v, 4, 2) else b * .8 + e * .16; B.add(q)
    B.add(tube([(0, 0, 1.25), (0, .01, 1.48), (0, .02, 1.70), (0, .02, 1.82)], [(.20, .16), (.25, .18), (.24, .16), (.08, .08)], seg=12).paint(rb, CLOTH, 'chest'))
    B.add(cloth(lambda u, v: (-.11 + .22 * u, -.20 - .16 * v ** 1.5 - .02, 1.66 - 1.35 * v), 5, 9, tatter=.3, seed=2).paint(tr, CLOTH, chain_weight(['chest', 'hips', 'skirt'], [1.6, 1.2, .8, 0])))
    B.both(shell([(.10, .02, 1.84), (.26, .02, 1.78), (.40, .02, 1.62)], [(.10, .16), (.15, .19), (.17, .20)], -20, 200, seg=8, thick=.025, ref=(0, 0, 1)).paint('#5a4a44', METAL, 'armU.L'))
    limb(B, 'armU.L', 'armL.L', J['sh'], J['el'], J['wr'], [(.08, .08), .085, .075, (.10, .12), (.13, .16)], col=rb, seg=9); B.both(tube([J['wr'], J['ha'], (J['ha'][0], J['ha'][1] - .06, J['ha'][2] - .05)], [.045, .055, .025], seg=7).paint('#2b2120', FLESH, 'hand.L'))
    z = J['head'][2]; B.add(tube([(0, -.02, z - .10), (0, -.02, z + .06), (0, .0, z + .26), (0, .02, z + .50), (0, .05, z + .66)], [(.10, .11), (.125, .14), (.115, .13), (.075, .085), (.02, .02)], seg=12, sq=2.5).paint('#6f5f55', METAL, 'head', wear=.6)); B.add(tube([(0, -.165, z + .22), (0, -.175, z + .06), (0, -.145, z - .08)], [(.010, .014), (.016, .018), (.010, .010)], seg=5, sub=1).paint(tr, METAL, 'head', wear=.8)); B.add(tube([(-.13, -.06, z + .13), (0, -.17, z + .13), (.13, -.06, z + .13)], [.014, .018, .014], seg=5).paint(tr, METAL, 'head', wear=.8))
    for i in range(6): a = i * 1.05 + .5; B.add(tube([(.12 * math.cos(a), .12 * math.sin(a), z - .08), (.17 * math.cos(a), .16 * math.sin(a), z - .22)], [.012, .006], seg=4, sub=1).paint(tr, METAL, 'head'))
    for i in range(3): B.add(*wt(chain((-.20 + .1 * i, -.22, 1.22), (-.10 + .1 * i, -.25, 1.18), .10, i, .014), 'hips'))
    # the ladle, carried upright
    hx, hy, hz = -J['ha'][0], J['ha'][1], J['ha'][2]; W = [tube([(0, 0, -1.10), (0, 0, .6), (0, -.02, 1.95), (0, -.10, 2.15)], [.026, .030, .030, .034], seg=6, sub=2).paint(IRON, METAL, wear=.5)]
    c = np.array([0, -.42, 2.02]); bw = turn([(.05, -.26), (.22, -.20), (.31, -.03), (.33, .10), (.30, .10), (.27, -.02), (.18, -.14), (.03, -.18)], 14).move(*c); W += [bw.paint('#4d4240', METAL, wear=.7), glow(lathe([(.285, .05), (.02, .075)], seg=12).move(*c), HOTTER), glow(horn([tuple(c + np.array([.05, -.32, .08])), tuple(c + np.array([.05, -.36, -.12])), tuple(c + np.array([.05, -.34, -.45]))], .045, seg=5), HOT)]
    for q in W: B.add(q.move(hx, hy, hz)).w = 'weapon'
    bones = human_bones(J, extra={'skirt': ((0, 0, .8), (0, 0, .1), 'hips')})
    for s in ('.L', '.R'):
        for n in ('foot', 'legL', 'legU'): del bones[n + s]
    pin = (Rr(-26, 12), (-50, 0, 0), (76, 0, 0)); keys = []
    for i in range(5): s = math.sin(i * 1.571); c_ = math.cos(i * 1.571); keys.append((1 + 10 * i, {'hips': (4, 4 * s, 4 * c_, 0, 0, .02 * abs(s)), 'skirt': (6 * s, 0, 6 * c_), 'chest': (3, -3 * s, -4 * c_), 'head': (4, 0, 4 * c_), 'armU.R': pin[0], 'armL.R': pin[1], 'weapon': pin[2], 'armU.L': L(10 * s, 10), 'armL.L': (-30, 0, 0)}))
    g = keys[0][1]; C = {'move': keys, 'attack': [(1, g), (14, hold(g, chest=(-16, 0, -30), spine=(-8, 0, -14), head=(-6, 0, 20), armU_R=Rr(24, 26), armL_R=(-30, 0, 0), weapon=(30, 0, 0), armU_L=L(-50, 20))), (20, hold(g, chest=(-20, 0, -34), spine=(-10, 0, -16), armU_R=Rr(30, 28), armL_R=(-34, 0, 0), weapon=(24, 0, 0), armU_L=L(-60, 24))), (25, hold(g, chest=(24, 0, 20), spine=(16, 0, 10), head=(-14, 0, -10), armU_R=Rr(-150, 4), armL_R=(-10, 0, 0), weapon=(80, 0, 0), armU_L=L(30, 30))), (32, hold(g, chest=(26, 0, 26), spine=(18, 0, 12), armU_R=Rr(-110, 0), armL_R=(-14, 0, 0), weapon=(104, 0, 0), armU_L=L(34, 30))), (46, g)],
         'death': [(1, g), (8, hold(g, chest=(-20, 0, 0), head=(-30, 0, 0), armU_R=Rr(-60, 60), armU_L=L(-60, 60))), (22, hold(g, hips=(40, 10, 20, 0, -.1, -.75), skirt=(-50, 0, 0), chest=(34, 0, 0), head=(30, 0, 0), armU_R=Rr(-40, 50), armU_L=L(-40, 40), weapon=(150, 0, 30)))]}
    return B, bones, C, 'enemies/ladler.glb', {'ao': .45, 'grime': .15}


def crucible():
    """A melting pot that was never turned off, and got up to look for more."""
    B = Body(); z0 = 1.15
    B.add(burnt(turn([(.55, z0 - .05), (1.05, z0 + .12), (1.32, z0 + .62), (1.36, z0 + 1.10), (1.22, z0 + 1.42), (1.34, z0 + 1.58), (1.30, z0 + 1.66), (1.12, z0 + 1.60), (1.06, z0 + 1.30)], 22, 2).rough(.03, 1.6), IRON, .35, 1, .55, METAL, .4)).w = 'body'; B.add(glow(lathe([(1.12, z0 + 1.40), (.7, z0 + 1.47), (.05, z0 + 1.50)], seg=18), HOTTER)).w = 'body'
    for i in range(5): a = i * 1.7; B.add(burnt(rock(.26, i, .5, 1).move(.65 * math.cos(a), .65 * math.sin(a), z0 + 1.48), '#1f1a1c', .1, i)).w = 'body'
    for z, r in ((.35, 1.22), (1.02, 1.40)): B.add(tube([(r * math.cos(a), r * math.sin(a), z0 + z) for a in [k * .2618 for k in range(25)]], [(.05, .09)] * 25, seg=5, sub=1).paint('#4d4240', METAL, 'body', wear=.7))
    for k in range(16): a = k * .3927; B.add(rock(.07, k, .8, 1).move(1.44 * math.cos(a), 1.44 * math.sin(a), z0 + 1.02).paint('#6a5a50', METAL, 'body', wear=.7))
    # furnace door for a face
    B.add(glow(tube([(-.42, -1.14, z0 + .62), (0, -1.36, z0 + .58), (.42, -1.14, z0 + .62)], [(.06, .10), (.10, .22), (.06, .10)], seg=8, sub=3), HOT)).w = 'body'
    for i in range(7): x = -.45 + .15 * i; y = -1.50 + .9 * x * x; B.add(horn([(x, y + .12, z0 + .92), (x, y, z0 + .62), (x * .95, y + .16, z0 + .28)], .042, r1=.03, seg=5).paint(IRON, METAL, 'body', wear=.6))
    B.both(glow(rock(.085, 2, .6, 1).move(.42, -1.27, z0 + 1.20), EYE)).w = 'body'; B[-1].w = 'body'; B.both(tube([(.20, -1.42, z0 + 1.26), (.44, -1.40, z0 + 1.38), (.68, -1.22, z0 + 1.30)], [.05, .075, .04], seg=6).paint('#4d4240', METAL, 'body', wear=.6))
    for i in range(5): a = R(-150 + 75 * i); r = 1.34; B.add(glow(horn([(r * math.cos(a), r * math.sin(a), z0 + 1.62), (r * 1.05 * math.cos(a), r * 1.05 * math.sin(a), z0 + 1.15), (r * 1.03 * math.cos(a), r * 1.03 * math.sin(a), z0 + .5 + .2 * (i % 2))], .075, seg=5), HOT)).w = 'body'
    B.both(tube([(1.30, 0, z0 + 1.0), (1.75, .0, z0 + 1.5), (1.60, 0, z0 + 2.2), (.9, 0, z0 + 2.65), (0, 0, z0 + 2.8)], [.09, .10, .10, .09, .09], seg=7, sub=3).paint(IRON, METAL, 'body', wear=.5)); B.add(*wt(chain((0, 0, z0 + 2.75), (0, .1, z0 + 1.75), 0, 1, .06), 'body'))
    bones = {'root': ((0, 0, 0), (0, 0, .2), None), 'body': ((0, 0, 1.4), (0, -.6, 1.4), 'root')}
    for nm, y, fy in (('F', -.62, -1.15), ('B', .62, 1.15)):
        a, b, c = (.75, y, 1.35), (1.55, (y + fy) * .55, 1.55), (1.60, fy, .0); W = joint_weight(f'u{nm}.L', f'l{nm}.L', b, (.1, 0, -1), .08)
        B.both(burnt(tube([a, b], [(.17, .17), (.15, .15)], seg=7, sub=2, sq=4), IRON, .5, 1, .5, METAL, .5)).w = f'u{nm}.L'; B[-1].w = f'u{nm}.R'; B.both(burnt(tube([b, (1.62, fy * .85, .8), c], [(.17, .17), (.13, .13), (.17, .17)], seg=7, sub=2, sq=4), IRON, .4, 2, .5, METAL, .5)).w = f'l{nm}.L'; B[-1].w = f'l{nm}.R'
        B.both(rock(.23, 4, 1, 1).move(*b).paint('#5a4d48', METAL, f'l{nm}.L', wear=.6)); B.both(burnt(rock(.30, 5, .5, 2).move(c[0], c[1], .08), IRON, .5, 3, .5, METAL)).w = f'l{nm}.L'; B[-1].w = f'l{nm}.R'
        for s, m in (('.L', 1), ('.R', -1)): f = lambda p: (p[0] * m, p[1], p[2]); bones[f'u{nm}{s}'] = (f(a), f(b), 'body'); bones[f'l{nm}{s}'] = (f(b), f(c), f'u{nm}{s}')
    def wk(ph):
        s = lambda o: math.sin((ph + o) * 6.283); d = {'body': (3 * s(.1), 5 * s(0), 3 * s(.25), 0, 0, .05 * abs(s(.0)))}
        for nm, o in (('F.L', 0), ('B.R', .06), ('F.R', .5), ('B.L', .56)): m = -1 if nm.endswith('L') else 1; d['u' + nm] = (22 * s(o), m * 16 * max(0, s(o + .25)), 0); d['l' + nm] = (-8 * s(o), 0, 0)
        return d
    rr = {'body': (-26, 0, 0, 0, .25, .45), 'uF.L': (-50, -34, 0), 'uF.R': (-50, 34, 0), 'lF.L': (-30, 0, 0), 'lF.R': (-30, 0, 0), 'uB.L': (22, 0, 0), 'uB.R': (22, 0, 0)}; sl = {'body': (16, 0, 0, 0, -.25, -.42), 'uF.L': (-20, 16, 0), 'uF.R': (-20, -16, 0), 'lF.L': (10, 0, 0), 'lF.R': (10, 0, 0), 'uB.L': (-10, 14, 0), 'uB.R': (-10, -14, 0)}
    C = {'move': [(1 + round(36 * i / 8), wk(i / 8)) for i in range(9)], 'attack': [(1, wk(0)), (20, rr), (25, rr), (29, sl), (40, sl), (56, wk(0))],
         'death': [(1, wk(0)), (10, {'body': (-10, 14, 0, 0, 0, .1), 'uF.L': (0, 20, 0), 'uF.R': (0, -30, 0)}), (24, {'body': (34, -16, 10, 0, -.3, -.95), 'uF.L': (-30, -40, 0), 'uF.R': (-20, 46, 0), 'uB.L': (30, -30, 0), 'uB.R': (30, 30, 0)}), (40, {'body': (72, -20, 16, 0, -.6, -1.10), 'uF.L': (-60, -50, 0), 'uF.R': (-50, 56, 0), 'uB.L': (40, -40, 0), 'uB.R': (40, 40, 0)})]}
    return B, bones, C, 'enemies/crucible.glb', {'ao': .7, 'grime': .4}


# ------------------------------------------------------------------ the Ashen Colossus
def colossus():
    """Fourteen metres above the lake and as much again below it. Its head is the first bell; its crown is its own chimneys.
    Origin at the lake's surface."""
    B = Body(); rnd = random.Random(41); core = '#ff8420'; TW = chain_weight(['hips', 'spine', 'chest'], [-2, 1.6, 4.4, 9.5])
    tp, tr = [(0, .4, -3.5), (0, .3, 0), (0, .1, 2.6), (0, .1, 5.0), (0, .4, 7.4), (0, .7, 9.0)], [(4.6, 3.6), (4.4, 3.4), (4.3, 3.0), (5.2, 3.5), (5.6, 3.8), (3.4, 2.8)]
    q = glow(tube(tp, [(a * .93, b * .93) for a, b in tr], seg=22, sub=3).rough(.10, .8), core); q.w = TW; B.add(q)
    for r_, z_, n_ in ((4.7, 7.9, 15), (3.6, 8.6, 12), (2.5, 9.0, 9)):      # the yoke: what the shoulders hang from
        for i in range(n_):
            a = i * 6.283 / n_ + r_; x, y = r_ * math.cos(a), .5 + r_ * .74 * math.sin(a)
            B.add(burnt(rock(rnd.uniform(1.05, 1.35), int(r_ * 10) + i, 1, 2).scale(1, 1, .42).aim((0, 0, 0), (math.cos(a) * .55, math.sin(a) * .45, 1)).move(x, y, z_), '#2c2627', .85, i, .35, STONE, .25)).w = 'chest'
    # the breast is a furnace mouth: ribs of iron over a hole
    hole = lambda p: p[1] < -1.2 and abs(p[0]) < 1.75 and 3.9 < p[2] < 7.0
    B.add(*crust(tp, tr, 1.62, 5, TW, '#2c2627', .75, 1.16, 2, hole, .42, .16, .40)); B.add(*crust(tp, [(a * .97, b * .97) for a, b in tr], 1.70, 9, TW, '#1e1a1c', .2, .62, 1, hole, .5, .4, .6))
    B.add(glow(tube([(0, -2.9, 3.8), (0, -3.35, 5.0), (0, -3.3, 6.1), (0, -2.95, 7.0)], [(.8, .4), (1.6, .6), (1.55, .6), (.7, .4)], seg=14), HOTTER)).w = 'chest'
    for i in range(5): z = 4.1 + .68 * i; w = 1.85 - .12 * abs(i - 2); B.add(burnt(tube([(-w, -3.05, z + .1), (-w * .5, -3.85, z - .05), (0, -4.05, z), (w * .5, -3.85, z - .05), (w, -3.05, z + .1)], [(.27, .22)] * 5, seg=6, sub=3, sq=3).rough(.04, 1.4, i), IRON, .4, i, .45, METAL, .5)).w = 'chest'
    for s in (-1, 1): B.add(burnt(tube([(s * 1.85, -2.95, 3.6), (s * 2.1, -3.35, 5.3), (s * 1.75, -3.05, 7.2)], [(.42, .4), (.46, .42), (.36, .36)], seg=7, sq=3).rough(.05, 1.2, s), IRON, .4, s, .45, METAL, .5)).w = 'chest'
    # shoulders: two broken hills
    sh, el, wr = np.array([6.1, .3, 8.6]), np.array([8.9, .9, 2.7]), np.array([9.5, -2.5, -4.1])
    B.both(glow(rock(2.45, 5, .85, 2).move(5.9, .5, 8.7), core)).w = 'armU.L'; B[-1].w = 'armU.R'
    for i in range(26):
        a = i * 2.399; z = 1 - (i + .5) / 26 * 1.55; r = math.sqrt(max(0, 1 - z * z)); d = np.array([math.cos(a) * r, math.sin(a) * r, z]); 
        if d[0] < -.55: continue
        p = burnt(rock(rnd.uniform(1.0, 1.40), i, 1, 2).scale(1, 1, .55).aim((0, 0, 0), d), '#2c2627', .85, i, .35, STONE, .25).move(*(np.array([5.9, .5, 8.7]) + d * np.array([2.5, 2.5, 2.2]))); B.both(p).w = 'armU.L'; B[-1].w = 'armU.R'
    for i in range(7): a = i * .9; B.both(burnt(hexcol(.36, rnd.uniform(1.0, 2.3), i + 3, rnd.uniform(-10, 10)).rot(0, 14).scale(1.25).move(6.1 + 1.1 * math.cos(a), .6 + 1.0 * math.sin(a), 10.2), BASALT, .8, i)).w = 'armU.L'; B[-1].w = 'armU.R'
    # arms: longer than they should be
    AW = joint_weight('armU.L', 'armL.L', el, wr - sh, .5); ap, ar = [tuple(sh), tuple((sh + el) / 2 + np.array([.3, .1, 0])), tuple(el), tuple((el + wr) / 2 + np.array([.3, .1, 0])), tuple(wr)], [1.75, 1.70, 1.45, 2.10, 1.65]
    q = glow(tube(ap, [r * .90 for r in ar], seg=12, sub=3), core); q.w = AW; B.both(q)
    for q in crust(ap, [(r, r) for r in ar], 1.40, 12, AW, '#2c2627', .5, 1.18, 2, None, .42, .15, .45): B.both(q)
    for i in range(5): t = i / 5; p = el + (wr - el) * (t * .8 + .05); B.both(shard(2.8 - .3 * i, .42, i, (0, 0)).rot(-30 - 8 * i, 62, 0).move(p[0] + 1.6, p[1] + .5, p[2])).w = 'armL.L'; B[-1].w = 'armL.R'
    # hands: a palm like a millstone
    hd = np.array([9.55, -3.3, -6.1]); B.both(glow(rock(1.85, 7, .8, 2).move(*hd), core)).w = 'hand.L'; B[-1].w = 'hand.R'
    for i in range(20):
        a = i * 2.399; z = 1 - (i + .5) / 20 * 2; r = math.sqrt(max(0, 1 - z * z)); d = np.array([math.cos(a) * r, math.sin(a) * r, z]); B.both(burnt(rock(rnd.uniform(.98, 1.25), i + 50, 1, 2).scale(1, 1, .55).aim((0, 0, 0), d), '#2c2627', .5, i, .4, STONE, .25).move(*(hd + d * np.array([1.90, 1.75, 1.50])))).w = 'hand.L'; B[-1].w = 'hand.R'
    for f in range(4):
        x = hd[0] - 1.45 + .98 * f; P = [(x, hd[1] - 1.2, hd[2] - .6), (x + .05 * (f - 1.5), hd[1] - 2.3, hd[2] - 1.4), (x + .08 * (f - 1.5), hd[1] - 2.35, hd[2] - 2.9)]; w = joint_weight('hand.L', 'fing.L', P[0], np.array(P[1]) - np.array(P[0]), .3); q = glow(tube(P, [.40, .38, .20], seg=7, sub=2), core); q.w = w; B.both(q)
        for k, p in enumerate((P[0], tuple((np.array(P[0]) + P[1]) / 2), P[1], tuple((np.array(P[1]) + P[2]) / 2), P[2])): B.both(burnt(rock(.74 - .05 * k, f * 5 + k, 1, 2).move(*p), '#2c2627', .45, k, .4, STONE, .25)).w = 'hand.L' if k == 0 else 'fing.L'; B[-1].w = 'hand.R' if k == 0 else 'fing.R'
    P = [(hd[0] - 1.7, hd[1] - .3, hd[2] - .3), (hd[0] - 2.6, hd[1] - 1.2, hd[2] - 1.2), (hd[0] - 2.4, hd[1] - 2.0, hd[2] - 2.0)]
    for k, p in enumerate(P): B.both(burnt(rock(.85 - .10 * k, 80 + k, 1, 2).move(*p), '#2c2627', .4, k, .4, STONE, .25)).w = 'hand.L' if k < 1 else 'fing.L'; B[-1].w = 'hand.R' if k < 1 else 'fing.R'
    # back: the kilns it swallowed
    for (x, y, z, h, r, tl) in ((-2.0, 2.9, 8.2, 5.4, .95, -10), (.4, 3.4, 8.0, 6.8, 1.10, -14), (2.7, 2.8, 8.0, 4.6, .85, -9), (-3.9, 2.1, 7.9, 3.4, .72, -12)):
        k = 0; zz = 0
        while zz < h:
            m = 9; rr = r * (1 - .035 * zz)
            for i in range(m):
                a = (i + .5 * (k % 2)) * 6.283 / m
                if zz > h - 1.1 and math.sin(a + x * 3) > .15 + (h - zz) * .5: continue
                B.add(burnt(box(.30, 6.283 * rr / m - .02, .46, .12).rot(0, 0, math.degrees(a)).move(math.cos(a) * rr, math.sin(a) * rr, zz).rot(tl, x * 3).move(x, y, z), BRICK if k % 4 else '#43261f', .5, i + k, .5)).w = 'chest'
            zz += .48; k += 1
        B.add(glow(rock(r * .75, 3, .5, 1).move(0, 0, h - .9).rot(tl, x * 3).move(x, y, z), HOT)).w = 'chest'
    for i in range(9): a = R(20 + 17.5 * i); B.add(burnt(hexcol(.42, rnd.uniform(1.4, 3.0), i, 0).rot(-34 + rnd.uniform(-8, 8), 0, math.degrees(a) - 90).scale(1.3).move(4.6 * math.cos(a), .5 + 3.1 * math.sin(a), 6.0 + rnd.uniform(-.8, 1.0)), BASALT, .8, i)).w = 'chest'
    for (x, y, z, t) in ((-3.2, 1.6, 6.0, 40), (2.8, 2.6, 5.0, -30), (-1.0, 3.2, 5.8, 12)):   # stakes, still standing in it
        for q in (tube([(0, 0, -.5), (0, 0, 2.8)], [.16, .09], seg=6, sub=1), tube([(-.8, 0, 2.0), (.8, 0, 2.05)], [.08, .07], seg=5, sub=1)): B.add(burnt(q.rot(-38, 0, t).move(x, y, z), CHAR, .5, 1, .4, WOOD)).w = 'chest'
    # head: the first bell, worn as a helm, split from lip to brow
    hw = []; S = [(1.0, 0), (1.05, .05), (.93, .13), (.78, .34), (.70, .60), (.60, .83), (.42, .95), (.06, 1.0)]; HR, HH = 1.72, 3.1
    for a0, a1 in ((-80, 82), (98, 260)):
        P, r = smooth_path([(0, 0, z * HH) for _, z in S], [k * HR for k, _ in S], 2); g = []
        for p, w in zip(P, r):
            row = []
            for k in range(13): j = (.10 * math.sin(p[2] * 5.0) + (.10 if p[2] < 1.7 else -.05)) * (1 if k == 0 else -1) if k in (0, 12) and a0 < 0 and k == 0 or (k == 12 and a0 > 0) else 0; a = R(a0 + (a1 - a0) * k / 12) + j / max(w[0], .4); row.append((w[0] * math.cos(a), w[0] * math.sin(a), p[2]))
            g.append(row)
        hw.append(thicken(g, .16))
    for z, r in ((.15, .945), (.57, .735), (.80, .645)): hw.append(tube([(HR * r * math.cos(R(a)), HR * r * math.sin(R(a)), HH * z) for a in np.linspace(-72, 252, 30)], [.065] * 30, seg=5, sub=1))
    a_, b_ = hexc('#7d6134'), hexc('#2b2320')
    for p in hw: p.paint('#ffffff', METAL, wear=.55); p.color = lambda v, n: a_ + (b_ - a_) * max(0, min(1, .5 + 1.7 * fbm(v, 1.0, 3)))
    face = [glow(tube([(0, 0, .15), (0, 0, 1.2), (0, 0, 2.2)], [1.15, .95, .6], seg=14), HOTTER)]
    for s in (-1, 1): face.append(glow(tube([(s * .44, -1.32, 1.55), (s * .72, -1.18, 1.70), (s * .98, -.92, 1.62)], [(.05, .06), (.10, .10), (.04, .05)], seg=6), '#fff0b0'))
    for i in range(9): x = -.72 + .18 * i; face.append(horn([(x, -1.52 + .55 * x * x, .32), (x * .97, -1.60 + .55 * x * x, .0), (x * .9, -1.44 + .5 * x * x, -.42 - .12 * (i % 2))], .095, seg=5, sub=1).paint('#1e1a1c', BONE))
    for q in hw + face: q.rot(16, 0, 0).move(0, -2.5, 8.95); q.w = 'head'; B.add(q)
    jaw = [glow(rock(1.0, 3, .45, 2).move(0, -2.8, 8.75), core)] + [burnt(rock(.55, 60 + i, .8, 2).move(-1.1 + .55 * i, -3.2 - .35 * math.sin((i + .5) / 5 * 3.14), 8.62), '#2c2627', .3, i) for i in range(5)] + [horn([(-.7 + .28 * i, -3.75 + .3 * abs(i - 2.5) * .5, 8.7), (-.7 + .28 * i, -3.8 + .3 * abs(i - 2.5) * .5, 9.2)], .10, seg=5, sub=1).paint('#1e1a1c', BONE) for i in range(6)]
    for q in jaw: q.w = 'jaw'; B.add(q)
    B.add(*crust([(0, .3, 8.6), (0, -.8, 9.2), (0, -1.6, 9.5)], [(2.6, 2.2), (2.0, 1.8), (1.3, 1.3)], 1.2, 77, 'neck', '#2c2627', .6, 1.25, 2)); B.add(glow(tube([(0, .3, 8.6), (0, -.8, 9.2), (0, -1.7, 9.5)], [2.2, 1.6, 1.0], seg=12), core)).w = 'neck'
    B.both(*[p for p in chain((1.3, -3.3, 9.2), (4.4, -2.4, 8.0), .6, 1, .16)])
    for p in B:
        if p.w is None: p.w = 'chest'
    bones = {'root': ((0, 0, -4), (0, 0, -3), None), 'hips': ((0, .3, -.5), (0, .2, 2.0), 'root'), 'spine': ((0, .2, 2.0), (0, .1, 4.8), 'hips'), 'chest': ((0, .1, 4.8), (0, .5, 8.4), 'spine'), 'neck': ((0, .4, 8.4), (0, -1.8, 9.2), 'chest'), 'head': ((0, -1.9, 9.1), (0, -2.5, 11.6), 'neck'), 'jaw': ((0, -1.9, 8.85), (0, -3.5, 8.5), 'neck')}
    for s, m in (('.L', 1), ('.R', -1)): f = lambda p: (p[0] * m, p[1], p[2]); bones['armU' + s] = (f(sh), f(el), 'chest'); bones['armL' + s] = (f(el), f(wr), 'armU' + s); bones['hand' + s] = (f(wr), f(hd), 'armL' + s); bones['fing' + s] = (f((hd[0], hd[1] - 1.2, hd[2] - .6)), f((hd[0], hd[1] - 2.35, hd[2] - 2.9)), 'hand' + s)
    g = {'hips': (4, 0, 0), 'spine': (10, 0, 0), 'chest': (10, 0, 0), 'neck': (-6, 0, 0), 'head': (-4, 0, 0), 'armU.L': L(-34, 14), 'armL.L': (-44, 0, 0), 'fing.L': (-20, 0, 0), 'armU.R': Rr(-28, 16), 'armL.R': (-38, 0, 0), 'fing.R': (-20, 0, 0)}
    G = lambda **k: hold(g, **k); C = {}
    C['idle'] = [(1, g), (30, G(hips=(4, 3, 2), spine=(12, 2, 2), chest=(13, 2, 3), head=(-2, -5, -5), armU_L=L(-38, 17), armU_R=Rr(-24, 13))), (62, G(hips=(4, -3, -2), spine=(9, -2, -2), chest=(8, -2, -3), head=(-6, 5, 5), armU_L=L(-30, 12), armU_R=Rr(-33, 18))), (92, g)]
    sl = {'hips': (26, 0, 0, 0, 1.0, -5.2), 'spine': (30, 0, 0), 'chest': (26, 0, 0), 'neck': (26, 0, 0), 'head': (22, 0, 0), 'armU.L': L(-70, 30), 'armL.L': (-60, 0, 0), 'armU.R': Rr(-60, 34), 'armL.R': (-70, 0, 0)}
    C['sleep'] = [(1, sl), (70, {**sl, 'chest': (28, 0, 0), 'hips': (26, 0, 0, 0, 1.0, -5.35)}), (140, sl)]
    rr = G(hips=(-6, 0, 0), spine=(-12, 0, 0), chest=(-18, 0, 0), neck=(-20, 0, 0), head=(-26, 0, 0), jaw=(34, 0, 0), armU_L=L(-50, 66), armL_L=(-50, 0, 0), armU_R=Rr(-50, 66), armL_R=(-50, 0, 0), fing_L=(10, 0, 0), fing_R=(10, 0, 0))
    C['wake'] = [(1, sl), (24, {**sl, 'neck': (4, 0, 0), 'head': (-6, 0, 0)}), (44, {**sl, 'neck': (-6, 0, 0), 'head': (-22, 14, 0), 'chest': (20, 0, 0)}), (78, G(hips=(20, 0, 0, 0, .4, -2.0), spine=(20, 0, 0), chest=(20, -8, 0), head=(4, 0, 0), armU_L=L(-96, 24), armL_L=(-30, 0, 0), armU_R=Rr(-40, 30), armL_R=(-60, 0, 0))), (112, G(hips=(8, 0, 0, 0, 0, .3), spine=(16, 0, 0), chest=(22, 0, 0), head=(16, 0, 0), armU_L=L(-60, 20), armU_R=Rr(-60, 20))), (130, rr), (146, {**rr, 'head': (-28, 6, 0)}), (160, {**rr, 'head': (-26, -6, 0)}), (188, g)]
    C['roar'] = [(1, g), (14, G(spine=(20, 0, 0), chest=(24, 0, 0), head=(20, 0, 0))), (28, rr), (42, {**rr, 'head': (-29, 6, 0)}), (56, {**rr, 'head': (-26, -6, 0)}), (76, g)]
    # the arms are steered in the engine; these clips carry the weight of the body behind them
    for s, k, m in (('L', L, 1), ('R', Rr, -1)):
        o = 'R' if s == 'L' else 'L'; ko = Rr if s == 'L' else L
        C['fist' + s] = [(1, g), (24, {**G(spine=(-6, 0, -10 * m), chest=(-14, -6 * m, -16 * m), head=(4, 0, 18 * m)), 'armU.' + s: k(-150, 24), 'armL.' + s: (-50, 0, 0), 'fing.' + s: (-70, 0, 0), 'armU.' + o: ko(-10, 26)}), (30, {**G(spine=(-8, 0, -10 * m), chest=(-16, -6 * m, -18 * m), head=(6, 0, 18 * m)), 'armU.' + s: k(-156, 24), 'armL.' + s: (-54, 0, 0), 'fing.' + s: (-76, 0, 0), 'armU.' + o: ko(-6, 28)}),
                         (36, {**G(hips=(16, 0, 6 * m, 0, -.8, -.6), spine=(28, 0, 10 * m), chest=(30, 4 * m, 14 * m), head=(-30, 0, -10 * m)), 'armU.' + s: k(-88, 6), 'armL.' + s: (-20, 0, 0), 'fing.' + s: (-80, 0, 0), 'armU.' + o: ko(10, 34)}), (92, {**G(hips=(16, 0, 6 * m, 0, -.8, -.7), spine=(28, 0, 10 * m), chest=(31, 4 * m, 14 * m), head=(-28, 0, -8 * m)), 'armU.' + s: k(-88, 6), 'armL.' + s: (-20, 0, 0), 'fing.' + s: (-80, 0, 0), 'armU.' + o: ko(8, 32)}), (120, g)]
        C['sweep' + s] = [(1, g), (26, {**G(spine=(18, 0, -22 * m), chest=(20, 0, -34 * m), head=(-14, 0, 34 * m)), 'armU.' + s: k(-40, 80), 'armL.' + s: (-20, 0, 0), 'fing.' + s: (8, 0, 0)}), (32, {**G(spine=(18, 0, -24 * m), chest=(20, 0, -36 * m), head=(-14, 0, 34 * m)), 'armU.' + s: k(-38, 84), 'armL.' + s: (-20, 0, 0), 'fing.' + s: (8, 0, 0)}), (54, {**G(hips=(14, 0, 8 * m, 0, -.6, -.4), spine=(26, 0, 20 * m), chest=(26, 0, 38 * m), head=(-24, 0, -24 * m)), 'armU.' + s: k(-84, -26), 'armL.' + s: (-24, 0, 0), 'fing.' + s: (4, 0, 0)}), (66, {**G(hips=(12, 0, 8 * m), spine=(20, 0, 20 * m), chest=(20, 0, 40 * m), head=(-20, 0, -24 * m)), 'armU.' + s: k(-70, -34), 'armL.' + s: (-40, 0, 0)}), (90, g)]
        C['fling' + s] = [(1, g), (22, {**G(hips=(10, 0, 0, 0, 0, -1.0), spine=(20, 0, 24 * m), chest=(16, 0, 26 * m), head=(-10, 0, -40 * m)), 'armU.' + s: k(10, 40), 'armL.' + s: (-20, 0, 0), 'fing.' + s: (-50, 0, 0)}), (34, {**G(spine=(-8, 0, 14 * m), chest=(-14, 0, 20 * m), head=(0, 0, -20 * m)), 'armU.' + s: k(-140, 50), 'armL.' + s: (-70, 0, 0), 'fing.' + s: (-50, 0, 0)}), (42, {**G(hips=(12, 0, 0, 0, -.5, 0), spine=(22, 0, -14 * m), chest=(26, 0, -26 * m), head=(-22, 0, 24 * m)), 'armU.' + s: k(-96, 10), 'armL.' + s: (-10, 0, 0), 'fing.' + s: (12, 0, 0)}), (54, {**G(spine=(20, 0, -14 * m), chest=(24, 0, -28 * m), head=(-20, 0, 24 * m)), 'armU.' + s: k(-70, -8), 'armL.' + s: (-16, 0, 0)}), (78, g)]
    bt = G(spine=(-10, 0, 0), chest=(-20, 0, 0), head=(4, 0, 0), armU_L=L(-160, 22), armL_L=(-50, 0, 0), armU_R=Rr(-160, 22), armL_R=(-50, 0, 0), fing_L=(-70, 0, 0), fing_R=(-70, 0, 0)); bd = G(hips=(18, 0, 0, 0, -1.0, -.8), spine=(30, 0, 0), chest=(32, 0, 0), head=(-34, 0, 0), armU_L=L(-88, 4), armL_L=(-18, 0, 0), armU_R=Rr(-88, 4), armL_R=(-18, 0, 0), fing_L=(-80, 0, 0), fing_R=(-80, 0, 0))
    C['both'] = [(1, g), (28, bt), (36, {**bt, 'chest': (-23, 0, 0)}), (42, bd), (86, {**bd, 'chest': (33, 0, 0)}), (114, g)]
    lean = G(hips=(16, 0, 0, 0, -.8, -.4), spine=(24, 0, 0), chest=(20, 0, 0), neck=(-14, 0, 0), head=(-20, 0, 0), jaw=(30, 0, 0), armU_L=L(-70, 30), armL_L=(-20, 0, 0), armU_R=Rr(-70, 30), armL_R=(-20, 0, 0)); inh = G(spine=(-6, 0, 0), chest=(-14, 0, 0), neck=(-10, 0, 0), head=(10, 0, 0), jaw=(8, 0, 0), armU_L=L(-40, 40), armU_R=Rr(-40, 40))
    C['breath'] = [(1, g), (30, inh), (38, inh), (46, lean), (74, {**lean, 'head': (-20, 0, 4)}), (102, {**lean, 'head': (-20, 0, -4)}), (128, lean), (150, g)]
    C['spit'] = [(1, g)] + [k for i in range(3) for k in ((12 + 22 * i, G(chest=(0, 0, 0), neck=(-16, 0, 0), head=(6, 0, 0), jaw=(4, 0, 0))), (18 + 22 * i, G(spine=(16, 0, 0), chest=(20, 0, 0), neck=(6, 0, 0), head=(-14, 0, 0), jaw=(34, 0, 0))), (24 + 22 * i, G(spine=(15, 0, 0), chest=(18, 0, 0), jaw=(16, 0, 0))))] + [(88, g)]
    ht = G(hips=(24, 0, 0, 0, 0, -1.2), spine=(34, 0, 0), chest=(34, 0, 0), neck=(20, 0, 0), head=(20, 0, 0), armU_L=L(-60, 30), armL_L=(-70, 0, 0), armU_R=Rr(-60, 30), armL_R=(-70, 0, 0)); C['heave'] = [(1, g), (20, ht), (30, ht), (37, G(hips=(-6, 0, 0, 0, .2, .7), spine=(-12, 0, 0), chest=(-20, 0, 0), head=(-10, 0, 0), jaw=(24, 0, 0), armU_L=L(-40, 60), armU_R=Rr(-40, 60))), (54, G(chest=(-8, 0, 0), jaw=(10, 0, 0))), (80, g)]
    up = G(hips=(-4, 0, 0, 0, .3, .6), spine=(-12, 0, 0), chest=(-22, 0, 0), neck=(-16, 0, 0), head=(-14, 0, 0), jaw=(30, 0, 0), armU_L=L(-150, 50), armL_L=(-24, 0, 0), armU_R=Rr(-150, 50), armL_R=(-24, 0, 0), fing_L=(10, 0, 0), fing_R=(10, 0, 0)); C['pour'] = [(1, g), (30, G(hips=(24, 0, 0, 0, 0, -2.2), spine=(24, 0, 0), chest=(20, 0, 0), armU_L=L(-20, 50), armU_R=Rr(-20, 50))), (62, up), (120, {**up, 'chest': (-24, 0, 0)}), (130, bd), (150, bd), (180, g)]
    lg = G(hips=(20, 0, 0, 0, -1.6, -.6), spine=(26, 0, 0), chest=(22, 0, 0), neck=(-16, 0, 0), head=(-20, 0, 0), armU_L=L(-78, 22), armL_L=(-24, 0, 0), armU_R=Rr(-78, 22), armL_R=(-24, 0, 0), fing_L=(10, 0, 0), fing_R=(10, 0, 0)); C['lean'] = [(1, lg), (34, {**lg, 'chest': (25, 3, 3), 'head': (-22, -5, -6)}), (68, {**lg, 'chest': (21, -3, -3), 'head': (-19, 5, 6)}), (100, lg)]
    C['stagger'] = [(1, g), (8, G(hips=(-4, 6, 10), spine=(-10, 0, 0), chest=(-24, 10, 16), head=(-10, 12, 0), jaw=(20, 0, 0), armU_L=L(-20, 50), armU_R=Rr(-90, 50), armL_R=(-80, 0, 0))), (34, G(hips=(20, 0, 0, 0, 0, -2.4), spine=(26, 0, 0), chest=(28, 0, 0), head=(26, 0, 0), armU_L=L(-60, 20), armU_R=Rr(-60, 20))), (60, G(hips=(22, 0, 0, 0, 0, -2.6), spine=(28, 0, 0), chest=(30, 0, 0), head=(30, 0, 0), armU_L=L(-64, 20), armU_R=Rr(-64, 20))), (80, rr), (104, {**rr, 'head': (-29, 5, 0)}), (124, g)]
    C['death'] = [(1, g), (14, G(chest=(-20, 0, 10), head=(-20, 0, 0), jaw=(30, 0, 0), armU_L=L(-60, 60), armU_R=Rr(-40, 70))), (50, G(hips=(4, 0, 0), spine=(6, 0, 0), chest=(2, 0, 0), head=(-20, 0, 0), jaw=(20, 0, 0), armU_L=L(-96, 12), armL_L=(-30, 0, 0), armU_R=Rr(-20, 30))), (100, G(hips=(14, 0, 0, 0, 0, -1.6), spine=(20, 0, 0), chest=(14, 0, 0), head=(-10, 0, 0), jaw=(10, 0, 0), armU_L=L(-90, 10), armL_L=(-34, 0, 0), armU_R=Rr(-36, 24))), (170, {**sl, 'hips': (20, 6, 0, 0, .8, -4.6), 'head': (16, 0, 0)}), (190, {**sl, 'hips': (21, 7, 0, 0, .8, -4.8), 'head': (24, 0, 0)})]
    return B, bones, C, 'bosses/ashen_colossus.glb', {'ao': 1.6, 'grime': 0}


ALL = dict(cinderling=cinderling, stakebound=stakebound, ashkite=ashkite, lamprey=lamprey, stoker=stoker, ladler=ladler, crucible=crucible, colossus=colossus)
SHOTS = dict(colossus=[('idle', 1), ('sleep', 1), ('fistL', 26), ('sweepR', 50), ('wake', 140), ('breath', 60), ('lean', 1), ('death', 190)], lamprey=[('move', 1), ('attack', 29), ('attack', 46), ('death', 24)], stoker=[('move', 1), ('attack', 20), ('attack', 60), ('death', 26)], ashkite=[('move', 1), ('move', 10), ('attack', 20), ('death', 16)])

if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:]; out, prev, names = args[0], args[1], args[2:] or list(ALL)
    for n in names:
        reset(); B, bones, clips, path, opt = ALL[n]()
        ob, V, own = build_mesh(n, list(B), ao_dist=opt.get('ao', .45), grime_h=opt.get('grime', .4), grime='#6f675f', uvscale=opt.get('uv', .5 if n == 'colossus' else 1.0))
        arm = rig(ob, V, own, B, bones); animate(arm, clips); full = os.path.join(out, path); os.makedirs(os.path.dirname(full), exist_ok=True); export(full)
        print('MODEL', n, 'tris', ob['tris'], 'bones', len(bones), 'clips', list(clips), flush=True)
        if prev != '-':
            for i, (act, fr) in enumerate(SHOTS.get(n, [('move', 1), ('move', 7), ('attack', 20), ('death', 24)])): preview(os.path.join(prev, f'{n}_{i}.png'), [ob], (420, 480), fr, act, arm, azim=(-34, 30, -34, -34)[i % 4], elev=10 if n == 'colossus' else 16)
