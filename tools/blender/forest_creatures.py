"""Everything alive in the Cursed Forest, and the Mother of Thorns. Run like characters.py."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from charlib import *
from characters import Body, joints, human_bones, limb, L, Rr, gait, hold, dead_fall
from forest_env import bark, vine, thorns, curtain, leaves, lantern, ridged, shelf, BARK, BARK2, MOSS, THORN, TIP

EYE = '#ff4a34'


def wt(parts, w):
    for p in parts: p.w = w
    return parts


def skull(s=1.0): return tube([(0, -.05, -.05), (0, -.02, .02), (0, .01, .10), (0, .01, .16)], [(.045, .045), (.075, .085), (.085, .10), (.02, .03)], seg=8, sub=1).scale(s).paint('#b8ab8a', BONE)


# ------------------------------------------------------------------ swarm
def briarling():
    """A knot of thorn cane that learned to walk: four stilts, two eyes, no plan."""
    B = Body(); rnd = random.Random(3)
    B.add(bark(rock(.17, 4, 1.0, 2).rough(.03, 6).move(0, 0, .52), BARK2, .3)).w = 'body'
    for i in range(7):
        a = i * .9; t = rnd.uniform(-1.1, 1.1); P = [(.24 * math.cos(a + k * .62) * math.cos(t * math.sin(k * .5 + i)), .24 * math.sin(a + k * .62), .52 + .20 * math.sin(k * .8 + i * 1.7)) for k in range(6)]
        B.add(*wt(vine(P, .034, .014, 5, i, THORN, .13, 5, 2), 'body'))
    B.both(rock(.042, 3, 1, 1).move(.075, -.205, .56).paint(EYE, GLOW, 'body')); B.add(tube([(-.09, -.225, .44), (0, -.25, .425), (.09, -.225, .44)], [.012, .02, .012], seg=5).paint(EYE, GLOW, 'body'))
    for i in range(5): B.add(horn([(.05 * (i - 2), .05, .66), (.09 * (i - 2), .10, .82), (.13 * (i - 2), .22, .94 - .03 * abs(i - 2))], .022, seg=4, sub=2).paint('#5a2a22', WOOD, 'body'))
    bones = {'root': ((0, 0, 0), (0, 0, .2), None), 'body': ((0, 0, .5), (0, -.2, .5), 'root')}
    for nm, y, fy in (('F', -.10, -.34), ('B', .10, .34)):
        a, b, c = (.13, y, .50), (.33, (y + fy) / 2, .62), (.40, fy, .0); B.both(tube([a, b, c], [.034, .030, .008], seg=5, sub=3).paint(THORN, WOOD, joint_weight(f'u{nm}.L', f'l{nm}.L', b, (.2, 0, -1), .05)))
        for s, m in (('.L', 1), ('.R', -1)): f = lambda p: (p[0] * m, p[1], p[2]); bones[f'u{nm}{s}'] = (f(a), f(b), 'body'); bones[f'l{nm}{s}'] = (f(b), f(c), f'u{nm}{s}')
    def sc(ph):
        s = lambda o: math.sin((ph + o) * 6.283); d = {'body': (6 * s(.1), 7 * s(0), 5 * s(0), 0, 0, .03 * abs(s(0)))}
        for nm, o in (('uF.L', 0), ('uB.R', .05), ('uF.R', .5), ('uB.L', .55)): d[nm] = (34 * s(o), (12 if nm.endswith('L') else -12) * max(0, s(o + .25)), 0)
        return d
    J = {'body': (-24, 0, 0, 0, .10, -.06), 'uF.L': (-60, 0, 0), 'uF.R': (-60, 0, 0)}
    C = {'move': [(1 + round(12 * i / 8), sc(i / 8)) for i in range(9)], 'attack': [(1, sc(0)), (8, J), (12, {'body': (38, 0, 0, 0, -.30, .16), 'uF.L': (-80, -20, 0), 'uF.R': (-80, 20, 0), 'uB.L': (50, 0, 0), 'uB.R': (50, 0, 0)}), (22, sc(0))],
         'death': [(1, sc(0)), (5, {'body': (-30, 30, 0, 0, 0, .2), 'uF.L': (-40, -50, 0), 'uF.R': (-40, 50, 0), 'uB.L': (40, -50, 0), 'uB.R': (40, 50, 0)}), (14, {'body': (20, 150, 60, 0, 0, -.34), 'uF.L': (-70, -60, 0), 'uF.R': (-60, 60, 0), 'uB.L': (60, -60, 0), 'uB.R': (70, 50, 0)})]}
    return B, bones, C, 'enemies/briarling.glb', {'ao': .25, 'grime': .1}


def woodsman():
    """Rooted Woodsman: the forest grew through him while he was still swinging."""
    B = Body(); J = joints(1.95, sh=.27, hip=.12, arm=1.12); skin, rag = '#6f6d52', '#463f30'
    limb(B, 'legU.L', 'legL.L', J['hp'], J['kn'], J['an'], [.10, .09, .062, .07, .05], seg=7, col='#3c352a'); f = J['an']
    for i in range(4): a = R(-150 + 42 * i); B.both(horn([(f[0], f[1], .12), (f[0] + .12 * math.cos(a), f[1] + .13 * math.sin(a), .06), (f[0] + .24 * math.cos(a), f[1] + .26 * math.sin(a), 0)], .04, seg=5, sub=2).paint(BARK, WOOD, 'foot.L'))
    B.add(tube([(0, 0, .93), (0, 0, 1.08), (0, .02, 1.28), (0, .06, 1.48), (0, .05, 1.60)], [(.16, .13), (.17, .14), (.18, .15), (.25, .19), (.10, .10)], seg=11).rough(.03, 6, 2).paint(rag, CLOTH, chain_weight(['hips', 'spine', 'chest'], [.95, 1.15, 1.35, 1.65])))
    # the stump he is bent under, with its own roots over his shoulders
    st = bark(ridged(tube([(0, .14, 1.22), (0, .30, 1.50), (0, .40, 1.92)], [.17, .25, .23], seg=14, sub=3), .02, 6, (0, .3)).rough(.02, 4), BARK, .9, 2); B.add(st).w = 'chest'
    B.add(lathe([(.21, 0), (.10, .03), (.01, .02)], seg=12).rot(-14, 0, 0).move(0, .405, 1.915).paint('#8f7d5a', WOOD, 'chest'))
    for i, x in enumerate((-.12, .02, .13)): B.add(horn([(x, .40, 1.88), (x * 1.5, .48, 2.12 + .08 * i), (x * 2.6, .40, 2.36 - .05 * i)], .05, seg=5).paint(BARK2, WOOD, 'chest'))
    B.add(*wt(shelf(1.2, .22, 1.62, .15, 1), 'chest'))
    B.both(bark(tube([(.12, .30, 1.62), (.24, .06, 1.66), (.20, -.17, 1.45), (.08, -.17, 1.18), (.16, -.02, 1.02)], [.06, .055, .045, .035, .012], seg=6, sub=3), BARK, .5, 3)).w = 'chest'; B[-1].w = 'chest'
    B.add(tube([(0, .02, 1.56), (0, -.05, 1.66), (0, -.10, 1.72)], [.06, .055, .055], seg=7, sub=1).paint(skin, FLESH, 'neck')); z = 1.74
    B.add(tube([(0, -.18, z - .09), (0, -.15, z), (0, -.11, z + .11), (0, -.08, z + .20), (0, -.07, z + .25)], [(.05, .05), (.08, .09), (.10, .115), (.085, .10), (.02, .03)], seg=10).rough(.014, 9, 5).paint(skin, FLESH, 'head'))
    B.both(rock(.020, 3, 1, 1).move(.038, -.225, z + .06).paint(EYE, GLOW, 'head')); B.add(tube([(0, -.20, z - .10), (0, -.215, z - .02)], [(.035, .02), (.055, .03)], seg=6, sub=1).paint('#1a120d', FLESH, 'head', wear=0))
    B.add(cloth(lambda u, v: (.09 * math.cos(R(200 + 140 * u)), -.155 + .09 * math.sin(R(200 + 140 * u)) * .8, z - .05 - .42 * v), 8, 4, tatter=.7, seed=5).paint(MOSS, CLOTH, 'head'))
    B.add(cloth(lambda u, v: ((.19 + .09 * v) * math.cos(6.283 * u), (.16 + .09 * v) * math.sin(6.283 * u), 1.04 - .50 * v), 16, 4, tatter=.6, seed=8).paint(rag, CLOTH, lambda v: {'hips': .5, 'legU.L' if v[0] > 0 else 'legU.R': .5} if v[2] < .85 else {'hips': 1}))
    limb(B, 'armU.L', 'armL.L', J['sh'], J['el'], J['wr'], [.075, .062, .05, .055, .04], seg=7, col=skin, mat=FLESH); h = J['ha']
    for i in range(4): B.add(horn([J['wr'], (h[0] - .05 + .04 * i, h[1] - .03, h[2]), (h[0] - .07 + .055 * i, h[1] - .10, h[2] - .20)], .028, seg=5).paint(BARK, WOOD, 'hand.L'))
    q = (-h[0], h[1], h[2]); B.add(bark(tube([(-J['el'][0], J['el'][1], J['el'][2]), (-J['wr'][0], J['wr'][1], J['wr'][2]), q], [.075, .085, .06], seg=7, sub=2).rough(.015, 8), BARK, .3)).w = joint_weight('armL.R', 'hand.R', (-J['wr'][0], J['wr'][1], J['wr'][2]), (0, 0, -1), .05)
    for p in (tube([(0, 0, -.35), (.02, 0, .2), (0, 0, .95)], [.030, .034, .040], seg=6).paint('#5a452e', WOOD), blade([(.66, .05, .03, .06), (.72, .17, .035, .16), (.86, .20, .035, .22), (1.02, .19, .03, .20), (1.10, .05, .02, .06)]).rough(.008, 12).paint('#6e6c66', METAL, wear=.8), blade([(.80, .05, .03, -.08), (.88, .03, .02, -.17)]).paint('#6e6c66', METAL)): B.add(p.rot(90, 0, 0).move(*q)).w = 'weapon'
    for i in range(3): B.add(tube([(q[0] + .05 * math.cos(a), q[1] - .10 - .1 * i, q[2] + .05 * math.sin(a)) for a in [k * .9 for k in range(8)]], [.016] * 8, seg=4, sub=1).paint(BARK2, WOOD, 'weapon'))
    bones = human_bones(J); g = {'spine': (16, 0, 0), 'chest': (22, 0, 4), 'head': (-30, 4, 0), 'armU.L': L(-26, 14), 'armL.L': (-36, 0, 0), 'armU.R': Rr(-4, 16), 'armL.R': (-14, 0, 0), 'hips': (6, 0, 0, 0, 0, -.05), 'legU.L': L(-10, 4), 'legU.R': Rr(-6, 6), 'legL.L': (16, 0, 0), 'legL.R': (18, 0, 0)}
    C = {'move': gait(32, 26, 36, 12, .03, 18, 26, stoop=32, sway=11, armR=(Rr(-2, 18), (-14, 0, 0), (24, 0, 0)), armL=(L(-30, 16), (-46, 0, 0))),
         'attack': [(1, g), (12, hold(g, chest=(-18, 0, -34), spine=(-8, 0, -10), armU_R=Rr(-168, 26), armL_R=(-52, 0, 0), armU_L=L(-70, 20), weapon=(90, 0, 0), head=(-6, 0, 10))), (17, hold(g, chest=(46, 0, 26), spine=(32, 0, 10), armU_R=Rr(-50, -16), armL_R=(-6, 0, 0), armU_L=L(24, 34), weapon=(34, 0, 0), hips=(12, 0, 0, 0, -.12, -.14), legU_L=L(-38, 5), legL_L=(48, 0, 0))), (32, g)], 'death': dead_fall(g, 28, -1, .82)}
    return B, bones, C, 'enemies/woodsman.glb', {}


def sporecap():
    """Sporecap: all hat, very little sense."""
    B = Body(); fl = '#857a5e'
    B.add(tube([(0, 0, .22), (0, .01, .40), (0, .0, .66), (0, 0, .95)], [(.17, .16), (.235, .22), (.19, .18), (.15, .15)], seg=12, sub=3).rough(.018, 6, 3).paint(fl, FLESH, 'body'))
    c = lathe([(.56, .84), (.64, .90), (.60, 1.06), (.44, 1.24), (.22, 1.34), (.02, 1.37)], seg=18).rough(.03, 2.4, 6); c.paint('#ffffff', FLESH, 'cap'); a, b = hexc('#7f5a86'), hexc('#43304f'); c.color = lambda v, n: b + (a - b) * max(0, min(1, (v[2] - .85) * 2.2)); B.add(c)
    g = lathe([(.14, .90), (.58, .87), (.14, .80)], seg=18); g.F = [tuple(reversed(f)) for f in g.F]; B.add(g.paint('#d2562f', GLOW, 'cap'))
    rnd = random.Random(2)
    for i in range(11): q = rnd.uniform(0, 6.28); d = rnd.uniform(.12, .52); B.add(rock(rnd.uniform(.035, .075), i, .6, 1).move(d * math.cos(q), d * math.sin(q), 1.37 - 1.35 * d * d).paint('#e0d2a6', FLESH, 'cap'))
    B.both(rock(.020, 3, 1.0, 1).move(.095, -.195, .70).paint(EYE, GLOW, 'body')); B.add(tube([(0, -.20, .66), (0, -.232, .55), (0, -.238, .42), (0, -.20, .31)], [(.02, .02), (.105, .03), (.125, .03), (.03, .02)], seg=10).paint('#160b09', FLESH, 'body', wear=0))
    for i in range(7): q = R(-150 + 20 * i); x = .115 * math.cos(q) * 1.02; B.add(horn([(x, -.245, .50 + .15 * math.sin(q) * -1), (x * .75, -.262, .50 + .07 * math.sin(q) * -1)], .017, seg=4, sub=1).paint('#d9cfae', BONE, 'body')); B.add(horn([(x, -.238, .46 + .15 * math.sin(q)), (x * .75, -.262, .46 + .06 * math.sin(q))], .017, seg=4, sub=1).paint('#d9cfae', BONE, 'body'))
    for i in range(16): q = i * .3927; l = .16 + .15 * ((i * 7) % 5) / 4; B.add(horn([(.60 * math.cos(q), .60 * math.sin(q), .90), (.62 * math.cos(q), .62 * math.sin(q), .90 - l * .6), (.60 * math.cos(q + .1), .60 * math.sin(q + .1), .88 - l)], .035, seg=4).paint('#4a3354', FLESH, 'cap'))
    B.add(cloth(lambda u, v: ((.17 + .10 * v) * math.cos(6.283 * u), (.17 + .10 * v) * math.sin(6.283 * u), .80 - .16 * v), 18, 3, tatter=.5, seed=4).paint('#9c8f6c', FLESH, 'body'))
    bones = {'root': ((0, 0, 0), (0, 0, .2), None), 'body': ((0, 0, .30), (0, 0, .8), 'root'), 'cap': ((0, 0, .85), (0, 0, 1.3), 'body')}
    B.both(tube([(.10, 0, .30), (.13, -.02, .16), (.13, 0, .06)], [.075, .06, .07], seg=7).paint(fl, FLESH, 'leg.L')); B.both(tube([(.13, .05, .05), (.13, -.06, .05), (.13, -.15, .03)], [.06, .07, .03], seg=6, sub=1).paint('#8c7b5c', FLESH, 'leg.L')); B.both(tube([(.20, 0, .62), (.31, -.03, .54), (.33, -.10, .44)], [.045, .035, .03], seg=6).paint(fl, FLESH, 'arm.L'))
    for s, m in (('.L', 1), ('.R', -1)): bones['leg' + s] = ((.10 * m, 0, .30), (.13 * m, 0, .05), 'root'); bones['arm' + s] = ((.20 * m, 0, .62), (.33 * m, -.08, .44), 'body')
    def wd(ph): s = math.sin(ph * 6.283); return {'body': (8, 13 * s, 6 * s, 0, 0, .05 * abs(s)), 'cap': (4 * math.cos(ph * 12.57), -9 * s, 0), 'leg.L': (-38 * s, 0, 0, 0, 0, .06 * max(0, s)), 'leg.R': (38 * s, 0, 0, 0, 0, .06 * max(0, -s)), 'arm.L': (30 * s, -30, 0), 'arm.R': (-30 * s, 30, 0)}
    C = {'move': [(1 + round(14 * i / 8), wd(i / 8)) for i in range(9)], 'attack': [(1, wd(0)), (8, {'body': (0, 0, 0, 0, 0, -.12), 'cap': (0, 0, 0, 0, 0, -.12), 'arm.L': (0, -60, 0), 'arm.R': (0, 60, 0)}), (12, {'body': (0, 9, 0, 0, 0, .05), 'cap': (0, -9, 0, 0, 0, .06), 'arm.L': (0, -110, 0), 'arm.R': (0, 110, 0)}), (16, {'body': (0, -9, 0, 0, 0, .05), 'cap': (0, 9, 0, 0, 0, .08), 'arm.L': (0, -110, 0), 'arm.R': (0, 110, 0)}), (24, {'body': (0, 0, 0, 0, 0, .10), 'cap': (0, 0, 0, 0, 0, .22), 'arm.L': (0, -130, 0), 'arm.R': (0, 130, 0)})],
         'death': [(1, wd(0)), (5, {'body': (-20, 0, 0), 'cap': (-30, 0, 0, 0, .1, .12)}), (14, {'body': (-84, 0, 20, 0, .1, -.16), 'cap': (-40, 20, 0, 0, .25, -.1), 'leg.L': (-70, 0, 0), 'leg.R': (-50, 0, 0)})]}
    return B, bones, C, 'enemies/sporecap.glb', {'ao': .35, 'grime': .15}


def stag():
    """Bramble Stag: ribs you can see through, antlers it cannot see past."""
    B = Body(); fl, dk, bn = '#5b4c3a', '#2e261f', '#c9bb98'
    B.add(tube([(0, .72, 1.08), (0, .52, 1.14), (0, .20, 1.08), (0, -.15, 1.16), (0, -.45, 1.26), (0, -.60, 1.34)], [(.08, .09), (.155, .19), (.105, .12), (.20, .26), (.17, .22), (.11, .14)], seg=11).rough(.022, 6, 3).paint(fl, FLESH, chain_weight(['hips', 'spine', 'chest'], [.8, .35, -.02, -.7], axis=1)))
    for i in range(5): B.both(tube([(.02, -.26 + .11 * i, 1.38 - .03 * i), (.19, -.26 + .11 * i, 1.18 - .02 * i), (.10, -.27 + .11 * i, .90)], [.016, .021, .011], seg=5).paint(bn, BONE, 'chest' if i < 3 else 'spine'))
    B.add(tube([(0, -.52, 1.32), (0, -.72, 1.56), (0, -.84, 1.80), (0, -.88, 1.92)], [(.13, .17), (.10, .13), (.085, .10), (.07, .08)], seg=9).rough(.015, 7).paint(fl, FLESH, chain_weight(['chest', 'neck'], [1.2, 1.45, 2.0])))
    B.add(cloth(lambda u, v: ((.10 + .03 * v) * math.cos(R(-30 + 240 * u + 0)), -.66 + .16 * math.sin(R(-30 + 240 * u)) + .10 * v, 1.72 - .62 * v), 12, 4, tatter=.7, seed=3).paint(MOSS, CLOTH, 'neck'))
    B.add(tube([(0, -.80, 1.95), (0, -.92, 1.98), (0, -1.10, 1.86), (0, -1.30, 1.72)], [(.06, .06), (.092, .085), (.060, .055), (.032, .026)], seg=9).paint(bn, BONE, 'head')); B.add(tube([(0, -.90, 1.87), (0, -1.10, 1.76), (0, -1.24, 1.66)], [(.06, .03), (.04, .022), (.018, .012)], seg=8).paint('#a3916a', BONE, 'jaw'))
    B.both(rock(.024, 1, 1, 1).move(.070, -.985, 1.965).paint(EYE, GLOW, 'head'))
    for k, (P, r0) in enumerate((([(.06, -.84, 2.02), (.26, -.74, 2.22), (.56, -.70, 2.34), (.84, -.84, 2.56), (.98, -1.00, 2.84)], .042),)):
        B.both(tube(P, [r0, r0 * .92, r0 * .78, r0 * .55, .008], seg=7, sub=3).paint(bn, BONE, 'head'))
        for j, (t, d, l) in enumerate(((1, (.02, -.35, .9), .34), (2, (.0, -.4, 1), .44), (2.5, (.5, .5, .5), .32), (3, (.1, -.9, .4), .36), (3.4, (.9, .2, .3), .30))):
            i = int(t); p = np.array(P[i]) + (np.array(P[min(i + 1, 4)]) - np.array(P[i])) * (t - i); d = np.array(d, float); d /= np.linalg.norm(d); B.both(horn([p, p + d * l * .5 + np.array([0, 0, .03]), p + d * l + np.array([0, -.04, .10])], .026, seg=5).paint(bn, BONE, 'head'))
        for v in vine([(.10, -.82, 2.06), (.34, -.80, 2.20), (.52, -.62, 2.40), (.78, -.86, 2.46), (.94, -.88, 2.74)], .022, .012, 10, 4, THORN, .13, 5, 3): B.both(v).w = 'head'; B[-1].w = 'head'
        B.both(curtain((.30, -.73, 2.24), (.72, -.77, 2.44), .46, 4)).w = 'head'; B[-1].w = 'head'
    for i in range(6): y = -.42 + .20 * i; B.add(horn([(.04 * (-1) ** i, y, 1.38 - .035 * i), (.08 * (-1) ** i, y + .08, 1.58 - .04 * i), (.05 * (-1) ** i, y + .20, 1.70 - .06 * i)], .026, seg=5, sub=1).paint('#5a2a22', WOOD, 'chest' if i < 2 else 'spine' if i < 4 else 'hips'))
    B.add(horn([(0, .74, 1.12), (0, .90, 1.02), (0, .94, .80)], .05, seg=6).paint(dk, FLESH, 'hips'))
    bones = {'root': ((0, 0, 0), (0, 0, .2), None), 'hips': ((0, .6, 1.12), (0, .25, 1.12), 'root'), 'spine': ((0, .25, 1.12), (0, -.05, 1.14), 'hips'), 'chest': ((0, -.05, 1.14), (0, -.5, 1.28), 'spine'), 'neck': ((0, -.55, 1.34), (0, -.85, 1.90), 'chest'), 'head': ((0, -.85, 1.92), (0, -1.25, 1.75), 'neck'), 'jaw': ((0, -.88, 1.90), (0, -1.2, 1.7), 'head')}
    for nm, y, z, par in (('F', -.40, 1.16, 'chest'), ('B', .56, 1.10, 'hips')):
        k = -1 if nm == 'F' else 1; a, b, c, d = (.13, y, z), (.16, y + .04 * k, z * .56), (.155, y + (.02 if nm == 'F' else .10), .16), (.155, y - .08 + (.0 if nm == 'F' else .08), .02); up, lo = f'leg{nm}U.L', f'leg{nm}L.L'
        B.both(tube([a, tuple((np.array(a) + b) / 2), b, tuple((np.array(b) + c) / 2), c, d], [(.09, .14), (.07, .10), .046, .030, .032, (.042, .03)], seg=7).paint(fl, FLESH, joint_weight(up, lo, b, (0, 0, -1), .06))); B.both(rock(.05, 3, .8, 1).move(d[0], d[1], .04).paint(dk, BONE, lo))
        for s, m in (('.L', 1), ('.R', -1)): bones[f'leg{nm}U{s}'] = ((a[0] * m, a[1], a[2]), (b[0] * m, b[1], b[2]), par); bones[f'leg{nm}L{s}'] = ((b[0] * m, b[1], b[2]), (c[0] * m, c[1], c[2]), f'leg{nm}U{s}')
    def gal(ph, k=1.0):
        s = lambda o: math.sin((ph + o) * 6.283)
        return {'hips': (8 * s(0) * k, 0, 0, 0, 0, .06 * s(.1) * k), 'spine': (-10 * s(0) * k, 0, 0), 'chest': (-6 * s(.05) * k, 0, 0), 'neck': (14 + 8 * s(.1), 0, 0), 'head': (-4 * s(.1), 0, 0), 'jaw': (8, 0, 0), 'legFU.L': (-42 * s(0) * k, 0, 0), 'legFU.R': (-42 * s(.14) * k, 0, 0), 'legFL.L': (20 + 26 * s(.3) * k, 0, 0), 'legFL.R': (20 + 26 * s(.44) * k, 0, 0), 'legBU.L': (42 * s(.06) * k, 0, 0), 'legBU.R': (42 * s(-.08) * k, 0, 0), 'legBL.L': (-14 - 26 * s(.3) * k, 0, 0), 'legBL.R': (-14 - 26 * s(.18) * k, 0, 0)}
    lo = {'hips': (8, 0, 0, 0, .12, -.04), 'chest': (10, 0, 0), 'neck': (52, 0, 0), 'head': (24, 0, 0), 'legFU.L': (-34, 0, 0), 'legFL.L': (50, 0, 0), 'legFU.R': (6, 0, 0), 'legBU.L': (-14, 0, 0), 'legBU.R': (-6, 0, 0)}
    ram = {'hips': (4, 0, 0, 0, -.1, .06), 'neck': (58, 0, 0), 'head': (16, 0, 0), 'jaw': (20, 0, 0), 'legFU.L': (-56, 0, 0), 'legFU.R': (-40, 0, 0), 'legBU.L': (50, 0, 0), 'legBU.R': (42, 0, 0), 'legBL.L': (-20, 0, 0)}
    C = {'move': [(1 + round(16 * i / 8), gal(i / 8)) for i in range(9)], 'attack': [(1, gal(0, .3)), (7, lo), (12, hold(lo, legFU_L=(20, 0, 0), legFL_L=(10, 0, 0))), (16, lo), (20, ram), (27, ram), (34, gal(0, .3))],
         'death': [(1, gal(0)), (6, {'hips': (0, 26, 0, 0, 0, .10), 'neck': (-34, 0, 0), 'jaw': (40, 0, 0)}), (18, {'hips': (0, 88, 16, 0, 0, -.88), 'neck': (30, 0, 0), 'head': (10, 0, 0), 'jaw': (30, 0, 0), 'legFU.L': (-30, 0, 0), 'legFU.R': (24, 0, 0), 'legBU.L': (24, 0, 0), 'legBU.R': (-20, 0, 0)})]}
    return B, bones, C, 'enemies/stag.glb', {'ao': .5, 'grime': .3}


def moth():
    """Mourning Moth: wings the colour of old lace, with eyes that are not its own."""
    B = Body(); w0, w1 = hexc('#b9b295'), hexc('#5b4a52')
    B.add(tube([(0, .52, 1.50), (0, .36, 1.56), (0, .10, 1.68), (0, -.12, 1.76), (0, -.28, 1.76), (0, -.36, 1.74)], [(.03, .03), (.085, .085), (.10, .10), (.125, .12), (.09, .09), (.04, .04)], seg=10).rough(.022, 9, 2).paint('#9b9076', CLOTH, 'body'))
    for i in range(12): a = i * .5236; B.add(horn([(.09 * math.cos(a), -.17, 1.76 + .09 * math.sin(a)), (.17 * math.cos(a), -.12, 1.76 + .17 * math.sin(a)), (.19 * math.cos(a), .0, 1.75 + .18 * math.sin(a))], .035, seg=4, sub=1).paint('#d5cbae', CLOTH, 'body'))
    B.both(rock(.050, 3, 1, 1).move(.062, -.33, 1.79).paint(EYE, GLOW, 'body')); B.both(horn([(.04, -.34, 1.84), (.18, -.50, 2.02), (.36, -.52, 2.06)], .014, seg=4).paint('#5b4a3a', CLOTH, 'body'))
    for i in range(6): t = i / 6; B.both(horn([(.06 + .28 * t, -.37 - .14 * math.sin(t * 2.4), 1.87 + .18 * t), (.05 + .30 * t, -.47 - .12 * math.sin(t * 2.4), 1.80 + .20 * t)], .007, seg=3, sub=1).paint('#5b4a3a', CLOTH, 'body'))
    for i in range(3): B.both(tube([(.05, -.12 + .10 * i, 1.66), (.17, -.16 + .11 * i, 1.52), (.13, -.12 + .12 * i, 1.36)], [.013, .011, .004], seg=4).paint('#5b4a3a', CLOTH, 'body'))
    def paint(eye, r):
        def f(v, n):
            d = math.hypot(abs(v[0]) - eye[0], v[1] - eye[1]); e = np.clip(abs(v[0]) / 1.4, 0, 1); c = w0 * (1.0 - .35 * e) + w1 * .35 * e; c = c * (.8 + .3 * math.sin(abs(v[0]) * 16 + v[1] * 9) ** 2)
            return hexc('#120a10') if d < r * .45 else hexc('#c9552f') if d < r * .72 else hexc('#1c1418') if d < r else c
        return f
    for (P, Q, bn_, eye, r) in ((((.08, -.10, 1.80), (.55, -.42, 1.98), (1.10, -.50, 2.02), (1.48, -.20, 1.90)), ((.08, .10, 1.72), (.55, .26, 1.78), (1.00, .30, 1.82), (1.46, -.06, 1.88)), 'wu.L', (.86, -.10), .20), (((.08, .08, 1.70), (.40, .20, 1.72), (.72, .30, 1.72), (.90, .46, 1.68)), ((.05, .28, 1.62), (.26, .76, 1.56), (.52, .98, 1.52), (.86, .74, 1.60)), 'wl.L', (.50, .56), .15)):
        g = lambda T, u: np.array(T[min(int(u * 3), 2)]) * (1 - (u * 3 - min(int(u * 3), 2))) + np.array(T[min(int(u * 3), 2) + 1]) * (u * 3 - min(int(u * 3), 2))
        p = cloth(lambda u, v, P=P, Q=Q: g(P, u) * (1 - v) + g(Q, u) * v + np.array([0, 0, .06 * math.sin(v * 3.14)]), 18, 9, tatter=.12, seed=11, thick=.012); p.paint('#fff', CLOTH, wear=0) if False else p.paint('#ffffff', CLOTH, wear=0); p.color = paint(eye, r); p.w = bn_; B.both(p)
    bones = {'root': ((0, 0, 0), (0, 0, .2), None), 'body': ((0, .2, 1.65), (0, -.2, 1.76), 'root')}
    for s, m in (('.L', 1), ('.R', -1)): bones['wu' + s] = ((.08 * m, -.05, 1.78), (1.2 * m, -.3, 1.95), 'body'); bones['wl' + s] = ((.07 * m, .12, 1.70), (.7 * m, .6, 1.6), 'body')
    def fp(ph, k=1):
        s = lambda o: math.sin((ph + o) * 6.283); return {'body': (8 * s(.2), 0, 0, 0, 0, -.12 * s(0)), 'wu.L': (0, -8 - 52 * s(0) * k, 0), 'wu.R': (0, 8 + 52 * s(0) * k, 0), 'wl.L': (0, -4 - 40 * s(-.1) * k, 0), 'wl.R': (0, 4 + 40 * s(-.1) * k, 0)}
    C = {'move': [(1 + round(14 * i / 8), fp(i / 8)) for i in range(9)], 'attack': [(1, fp(0)), (8, {'body': (-34, 0, 0, 0, .1, .24), 'wu.L': (0, -74, 0), 'wu.R': (0, 74, 0), 'wl.L': (0, -60, 0), 'wl.R': (0, 60, 0)}), (13, {'body': (30, 0, 0, 0, -.1, -.45), 'wu.L': (0, 14, -34), 'wu.R': (0, -14, 34), 'wl.L': (0, 10, -10), 'wl.R': (0, -10, 10)}), (22, fp(0))],
         'death': [(1, fp(0)), (6, {'body': (-30, 40, 0, 0, 0, -.2), 'wu.L': (0, -80, 0), 'wu.R': (0, 70, 0)}), (18, {'body': (10, 170, 40, 0, 0, -1.55), 'wu.L': (0, 20, 0), 'wu.R': (0, -10, 0), 'wl.L': (0, 20, 0), 'wl.R': (0, -10, 0)})]}
    return B, bones, C, 'enemies/moth.glb', {'ao': .3, 'grime': 0}


def hexen():
    """Thorn Hexen: a hood on a cage of twigs, carrying the last lantern anyone hung for her."""
    B = Body(); robe, twig = '#39402f', '#5a4632'; rnd = random.Random(7); W = chain_weight(['chest', 'robe1', 'robe2'], [1.5, 1.1, .6, .1])
    for i in range(18):
        a = i * 6.283 / 18; j = rnd.uniform(-.1, .1); B.add(tube([(.12 * math.cos(a), .02 + .10 * math.sin(a), 1.52), (.20 * math.cos(a + j), .02 + .18 * math.sin(a + j), 1.10), (.30 * math.cos(a), .05 + .28 * math.sin(a), .62), ((.42 + .06 * (i % 3)) * math.cos(a - j), .08 + (.40 + .05 * (i % 2)) * math.sin(a - j), .16 + .10 * (i % 3))], [.020, .024, .020, .006], seg=5, sub=2).paint(twig, WOOD, W))
    for z, r in ((1.14, .195), (.78, .265), (.46, .35)): B.add(tube([(r * math.cos(a), .04 + r * .93 * math.sin(a), z + .02 * math.sin(a * 3)) for a in [k * 6.283 / 16 for k in range(17)]], [.018] * 17, seg=4, sub=1).paint(THORN, WOOD, W))
    B.add(tube([(0, .02, .95), (0, .02, 1.12), (0, .02, 1.28)], [.03, .085, .03], seg=8).paint('#ff4230', GLOW, 'chest'))
    B.add(cloth(lambda u, v: ((.15 + .27 * v + .03 * math.sin(u * 40) * v) * math.cos(R(40 + 280 * u - 230)), .04 + (.13 + .25 * v) * math.sin(R(40 + 280 * u - 230)) + .06 * v, 1.56 - (.62 + .3 * abs(math.sin(u * 5))) * v), 26, 7, tatter=.5, seed=9).paint(robe, CLOTH, W))
    B.add(shell([(0, .10, 2.30), (0, .06, 2.10), (0, -.02, 1.86), (0, .0, 1.62), (0, .04, 1.46)], [(.015, .02), (.085, .10), (.155, .19), (.17, .17), (.27, .22)], -56, 236, seg=14, thick=.03).rough(.012, 6).paint(robe, CLOTH, chain_weight(['head', 'chest'], [2.3, 1.75, 1.4])))
    B.add(tube([(0, .02, 1.62), (0, .0, 1.80), (0, .04, 1.98)], [(.10, .10), (.12, .11), (.05, .05)], seg=8).paint('#0b0a08', CLOTH, 'head', wear=0))
    B.add(tube([(0, -.08, 1.92), (0, -.16, 1.86), (0, -.26, 1.76), (0, -.42, 1.62)], [(.05, .05), (.075, .065), (.045, .045), .006], seg=9).paint('#c9bb98', BONE, 'head')); B.both(rock(.020, 2, 1, 1).move(.052, -.185, 1.87).paint(EYE, GLOW, 'head'))
    for i in range(5): a = R(30 + 30 * i); B.add(horn([(.12 * math.cos(a), .05, 1.98 + .06 * math.sin(a)), (.24 * math.cos(a), .10, 2.10 + .18 * math.sin(a)), (.30 * math.cos(a), .08, 2.22 + .26 * math.sin(a))], .018, seg=4).paint(twig, WOOD, 'head'))
    a, b, c = (.20, .02, 1.50), (.42, .04, 1.22), (.46, -.26, 1.34)
    B.both(tube([a, b, c], [.036, .026, .020], seg=6, sub=3).paint(twig, WOOD, joint_weight('armU.L', 'armL.L', b, np.array(c) - np.array(a), .06)))
    for f in range(4): B.both(horn([c, (c[0] + .02 * (f - 1.5), c[1] - .10, c[2] + .04), (c[0] + .05 * (f - 1.5), c[1] - .22, c[2] + .02)], .013, seg=4, sub=2).paint(twig, WOOD, 'armL.L'))
    B.add(*wt([tube([(-.46, -.30, .55), (-.45, -.30, 1.35), (-.48, -.32, 2.0), (-.40, -.46, 2.20), (-.38, -.60, 2.10)], [.022, .024, .022, .018, .010], seg=6, sub=3).paint(twig, WOOD)] + lantern(-.38, -.60, 1.66, .95, '#ff6a3a'), 'armL.R'))
    bones = {'root': ((0, 0, 0), (0, 0, .2), None), 'hips': ((0, 0, 1.0), (0, 0, 1.2), 'root'), 'chest': ((0, 0, 1.2), (0, 0, 1.55), 'hips'), 'head': ((0, 0, 1.6), (0, 0, 2.0), 'chest'), 'robe1': ((0, 0, 1.15), (0, 0, .75), 'chest'), 'robe2': ((0, 0, .75), (0, 0, .2), 'robe1')}
    for s, m in (('.L', 1), ('.R', -1)): bones['armU' + s] = ((a[0] * m, a[1], a[2]), (b[0] * m, b[1], b[2]), 'chest'); bones['armL' + s] = ((b[0] * m, b[1], b[2]), (c[0] * m, c[1], c[2]), 'armU' + s)
    def fl(ph): s, c_ = math.sin(ph * 6.283), math.cos(ph * 6.283); return {'hips': (6, 3 * s, 6 * s, 0, 0, .06 + .06 * s), 'chest': (10, 0, 0), 'head': (4 + 4 * c_, 5 * s, 0), 'robe1': (3 * c_, 5 * s, 0), 'robe2': (6 * s, 6 * c_, 0), 'armU.L': (-10 + 8 * s, 0, 0), 'armL.L': (-10, 0, 0), 'armU.R': (6 * c_, 0, 0), 'armL.R': (4 * s, 0, 0)}
    up = {'hips': (-6, 0, 0, 0, 0, .22), 'chest': (-14, 0, 0), 'head': (-18, 0, 0), 'armU.L': (-110, -20, 0), 'armL.L': (-30, 0, 0), 'armU.R': (-46, 16, 0), 'robe1': (12, 0, 0), 'robe2': (16, 0, 0)}
    C = {'move': [(1 + round(32 * i / 8), fl(i / 8)) for i in range(9)], 'attack': [(1, fl(0)), (12, up), (17, up), (21, {'hips': (14, 0, 0, 0, -.1, -.02), 'chest': (30, 0, 0), 'head': (10, 0, 0), 'armU.L': (-20, 0, 0), 'armL.L': (30, 0, 0), 'armU.R': (-10, 0, 0), 'robe2': (-20, 0, 0)}), (32, fl(0))],
         'death': [(1, fl(0)), (8, dict(up, hips=(-10, 0, 0, 0, 0, .3))), (20, {'hips': (20, 0, 30, 0, 0, -.72), 'chest': (54, 0, 0), 'head': (40, 0, 0), 'robe1': (-60, 0, 0), 'robe2': (-50, 20, 0), 'armU.L': (-60, -30, 0), 'armU.R': (-70, 30, 0)})]}
    return B, bones, C, 'enemies/hexen.glb', {}


def oldgrowth():
    """Old Growth: a tree that got tired of waiting."""
    B = Body(); J = joints(3.3, sh=.70, hip=.34, arm=1.55, head=.2); rnd = random.Random(5)
    B.both(bark(tube([J['hp'], (J['kn'][0], J['kn'][1] - .06, J['kn'][2]), J['an'], (J['an'][0], .02, .0)], [.30, .24, .26, .34], seg=9, sub=3).rough(.05, 2.4), BARK, .5, 1));
    for p in B[-2:]: p.w = joint_weight('legU.L' if p is B[-2] else 'legU.R', 'legL.L' if p is B[-2] else 'legL.R', (J['kn'][0] * (1 if p is B[-2] else -1), J['kn'][1], J['kn'][2]), (0, 0, -1), .14)
    for i in range(6): a = R(-160 + 52 * i); x, y = J['an'][0], .02; B.both(bark(tube([(x, y, .28), (x + .30 * math.cos(a), y + .32 * math.sin(a), .16), (x + .62 * math.cos(a), y + .66 * math.sin(a), -.02)], [.13, .10, .02], seg=6, sub=2), BARK, .5, i)).w = 'foot.L'; B[-1].w = 'foot.R'
    t = ridged(tube([(0, 0, 1.50), (0, .02, 1.85), (0, .04, 2.25), (0, .08, 2.70), (0, .06, 3.05), (0, .02, 3.42)], [(.42, .36), (.44, .38), (.52, .44), (.62, .50), (.46, .40), (.30, .28)], seg=20, sub=3), .035, 8, seed=2).rough(.05, 2, 6); B.add(bark(t, BARK, .95, 3, .1)).w = chain_weight(['hips', 'spine', 'chest'], [1.4, 1.75, 2.2, 3.4])
    for i in range(12): a = i * .5236; c, sn = math.cos(a), math.sin(a); B.add(bark(tube([(c * .36, sn * .32, 1.95), (c * .52, sn * .46, 1.55), (c * .50, sn * .44, 1.12 - .12 * (i % 3))], [.12, .10, .02], seg=5, sub=2), BARK2, .8, i)).w = 'hips'
    # a face the axe left
    B.both(tube([(.10, -.44, 2.92), (.19, -.47, 2.96), (.26, -.40, 3.02)], [(.05, .03), (.065, .05), (.02, .02)], seg=7, sub=2).paint('#0d0907', WOOD, 'chest', wear=0)); B.both(rock(.050, 2, .8, 1).move(.175, -.505, 2.95).paint(EYE, GLOW, 'chest'))
    B.add(tube([(-.24, -.46, 2.60), (-.08, -.53, 2.52), (.08, -.53, 2.56), (.24, -.46, 2.62)], [.03, .085, .07, .03], seg=7).paint('#0d0907', WOOD, 'chest', wear=0)); B.add(tube([(0, -.42, 2.90), (.02, -.60, 2.74), (0, -.52, 2.66)], [.05, .075, .04], seg=6).paint(BARK2, WOOD, 'chest'))
    for i in range(5): B.add(horn([(-.18 + .09 * i, -.52, 2.63), (-.18 + .09 * i, -.55, 2.54)], .028, seg=4, sub=1).paint('#8f7d5a', WOOD, 'chest'))
    B.add(curtain((-.40, -.44, 2.50), (.40, -.44, 2.50), .85, 3)).w = 'chest'
    for i in range(7):
        a = i * .898; e = (.75 * math.cos(a), .06 + .70 * math.sin(a), 4.05 + .25 * (i % 2)); B.add(bark(horn([(.18 * math.cos(a), .04 + .16 * math.sin(a), 3.25), (.48 * math.cos(a), .05 + .44 * math.sin(a), 3.70), e], .11, seg=6), BARK2, .2, i)).w = 'chest'
        if i % 2 == 0: B.add(leaves(e, .55, 9, i, '#53602a', .5, .34)).w = 'chest'
    B.add(leaves((0, .06, 4.10), .8, 20, 40, '#6a6a2c', .5, .36)).w = 'chest'; B.add(*wt(shelf(.6, .62, 2.55, .28, 1) + shelf(2.4, .62, 2.25, .24, 3) + shelf(1.6, .62, 2.85, .20, 4), 'chest'))
    # arms: boughs that end in root clubs
    B.both(bark(tube([J['sh'], J['el'], J['wr'], J['ha']], [.23, .19, .22, .30], seg=9, sub=3).rough(.05, 2.5), BARK, .5, 5)); el = J['el']
    for p, s, m in ((B[-2], '.L', 1), (B[-1], '.R', -1)): p.w = joint_weight('armU' + s, 'armL' + s, (el[0] * m, el[1], el[2]), (.2 * m, 0, -1), .14)
    B.both(bark(tube([(.30, .05, 2.75), (J['sh'][0] * .8, .04, J['sh'][2] + .16), J['sh']], [.20, .30, .22], seg=8), BARK, .9, 6)).w = 'armU.L'; B[-1].w = 'armU.R'; h = J['ha']
    for i in range(7): a = i * .9; B.both(bark(horn([(h[0], h[1], h[2] + .08), (h[0] + .28 * math.cos(a), h[1] + .26 * math.sin(a), h[2] - .06), (h[0] + .42 * math.cos(a), h[1] + .40 * math.sin(a), h[2] - .34 - .06 * (i % 3))], .10, seg=5), BARK2, .2, i)).w = 'armL.L'; B[-1].w = 'armL.R'
    bones = human_bones(J); bones['head'] = ((0, 0, 3.0), (0, 0, 3.6), 'chest'); del bones['neck']; bones['chest'] = (J['chest'], (0, .05, 2.9), 'spine')
    g = {'hips': (4, 0, 0, 0, 0, -.06), 'spine': (8, 0, 0), 'chest': (10, 0, 0), 'armU.L': L(-10, 14), 'armL.L': (-26, 0, 0), 'armU.R': Rr(-6, 14), 'armL.R': (-20, 0, 0), 'legU.L': L(-10, 5), 'legL.L': (16, 0, 0), 'legU.R': Rr(-4, 5), 'legL.R': (12, 0, 0)}
    mv = gait(48, 22, 28, 10, .05, 18, 20, stoop=10, sway=10, twist=12)
    for _, p in mv: p.pop('neck', None)
    C = {'move': mv, 'attack': [(1, g), (22, hold(g, chest=(-24, 0, 0), spine=(-16, 0, 0), armU_R=Rr(-170, 8), armL_R=(-24, 0, 0), armU_L=L(-170, 8), armL_L=(-24, 0, 0), hips=(-4, 0, 0, 0, .1, .05))), (27, hold(g, chest=(38, 0, 0), spine=(34, 0, 0), armU_R=Rr(-58, -4), armL_R=(-4, 0, 0), armU_L=L(-58, -4), armL_L=(-4, 0, 0), hips=(12, 0, 0, 0, -.15, -.34), legU_L=L(-46, 6), legL_L=(58, 0, 0), legU_R=Rr(-26, 6), legL_R=(54, 0, 0))), (40, hold(g, chest=(34, 0, 0), spine=(30, 0, 0), armU_R=Rr(-52, -4), armU_L=L(-52, -4), hips=(10, 0, 0, 0, -.1, -.3), legU_L=L(-42, 6), legL_L=(54, 0, 0), legU_R=Rr(-24, 6), legL_R=(50, 0, 0))), (56, g)],
         'death': [(1, g), (12, hold(g, chest=(-22, 8, 0), armU_L=L(-50, 60), armU_R=Rr(-40, 60))), (26, hold(g, hips=(-30, 0, 0, 0, .3, -.3), chest=(-14, 0, 0))), (42, hold(g, hips=(-88, 0, 0, 0, .9, -1.35), legU_L=L(10, 10), legU_R=Rr(4, 10), chest=(-4, 0, 0), armU_L=L(-20, 70), armU_R=Rr(-30, 74)))]}
    return B, bones, C, 'enemies/oldgrowth.glb', {'ao': .8, 'grime': .5}


# ------------------------------------------------------------------ BOSS: the Mother of Thorns
def mother():
    """Nine metres of grief. Rooted from the hips down; everything above it is reaching."""
    B = Body(); rnd = random.Random(21); pale, heart = '#a8997c', '#ff3a2c'
    def bk(p, w, c=BARK, moss=.5, s=0, up=.25): q = bark(p, c, moss, s, up); q.w = w; B.add(q); return q
    # skirt of roots, and the graves it swallowed
    for i in range(17):
        a = i * 2 * math.pi / 17 + rnd.uniform(-.12, .12); R_ = rnd.uniform(3.4, 5.6); f = lambda d, z, k=0: (math.cos(a + k) * d, math.sin(a + k) * d, z); k = rnd.uniform(-.4, .4); r = rnd.uniform(.26, .46)
        bk(tube([f(.45, 4.1), f(.95, 3.0), f(1.55, 1.7, k * .3), f(2.3, .75, k * .6), f(R_ * .75, .30, k * .9), f(R_, -.35, k * 1.2)], [r * .6, r * .95, r, r * .8, r * .5, .05], seg=8, sub=3).rough(r * .16, 1.3, i), 'base', BARK if i % 3 else BARK2, .7, i)
        if i % 2 == 0: s = skull(3.0).rot(rnd.uniform(-30, 10), rnd.uniform(-20, 20), math.degrees(a) + 90).move(*f(1.42, 2.15 + .7 * (i % 4 == 0), k * .3 + .18)); s.w = 'base'; B.add(s)
    for i in range(8):
        a = i * .785 + .2; P = [(math.cos(a + t * .5) * (1.0 + 2.6 * t), math.sin(a + t * .5) * (1.0 + 2.6 * t), 3.0 * (1 - t) ** 1.3 + 1.1 * math.sin(t * 3.1) - .2 * t) for t in (0, .2, .45, .7, 1)]; B.add(*wt(vine(P, .13, .04, 9, i, THORN, .42, 6, 3), 'base'))
    bk(ridged(tube([(0, 0, .2), (0, 0, 1.8), (0, 0, 3.2), (0, 0, 4.1)], [1.5, 1.15, .86, .62], seg=20, sub=3), .08, 9).rough(.08, 1, 3), chain_weight(['base', 'hips'], [0, 3.6, 5]), BARK2, .5, 9)
    # torso: hips, a waist too narrow, an open chest
    bk(ridged(tube([(0, 0, 3.5), (0, .02, 4.1), (0, .04, 4.7), (0, .10, 5.2)], [(.80, .66), (.56, .46), (.40, .34), (.44, .30)], seg=18, sub=3), .035, 7).rough(.03, 2, 5), chain_weight(['hips', 'spine', 'chest'], [3.4, 4.3, 5.0, 5.6]), BARK, .35, 4)
    for i in range(9): z = 4.75 + .22 * i; q = tube([(0, .30 - .02 * i * (i < 5), z), (0, .33 - .02 * i * (i < 5), z + .15)], [(.13, .15), (.09, .11)], seg=7, sub=1).paint(pale, BONE); q.w = 'spine' if i < 2 else 'chest'; B.add(q)
    for i in range(7):
        z = 6.35 - .22 * i; w = .50 + .26 * math.sin((i + 1) / 7.5 * math.pi); B.both(tube([(.06, .34, z + .06), (w * .85, .24, z + .05), (w, -.12, z - .10), (w * .72, -.48, z - .22), (.16 + .03 * i, -.56, z - .16)], [.05, .07, .072, .062, .02], seg=7, sub=3).rough(.012, 6, i).paint(pale if i % 2 else BARK, BONE, 'chest'))
    B.add(rock(.30, 8, 1.35, 2).move(0, -.08, 5.60).rough(.03, 5).paint(heart, GLOW, 'chest'))
    for i in range(9): a = i * .7; B.add(tube([(.20 * math.cos(a), -.08 + .20 * math.sin(a), 5.60 + .25 * math.sin(i * 2)), (.40 * math.cos(a + .4), .02 + .30 * math.sin(a + .4), 5.75 + .3 * math.sin(i * 2)), (.52 * math.cos(a + .7), .10 + .28 * math.sin(a + .7), 6.0 + .35 * math.sin(i * 2))], [.055, .04, .02], seg=5, sub=2).paint('#6a1420' if i % 3 else heart, GLOW if i % 3 == 0 else FLESH, 'chest'))
    # shoulders and collar
    B.both(bark(tube([(.10, .10, 6.58), (.62, .06, 6.72), (1.10, .04, 6.62), (1.32, .02, 6.36)], [(.18, .18), (.27, .28), (.30, .30), (.18, .20)], seg=10, sub=3).rough(.04, 2, 1), BARK, .8, 2)).w = 'chest'; B[-1].w = 'chest'
    for i in range(6): B.both(horn([(.45 + .16 * i, .14, 6.88 - .04 * i), (.58 + .22 * i, .30, 7.25 + .05 * (i % 2) - .06 * i), (.72 + .30 * i, .22, 7.62 + .10 * (i % 2) - .14 * i)], .085, seg=5).paint(BARK2, WOOD, 'chest'))
    for i in range(5): a = R(-10 + 50 * i); q = leaves((.85 * math.cos(a), .10 + .35 * math.sin(a), 6.85), .42, 9, i, '#4f5a28', .5, .34); q.w = 'chest'; B.add(q)
    for (x, y, z, s) in ((1.05, -.12, 6.86, .34), (.62, -.24, 6.90, .26), (-1.12, -.08, 6.84, .32), (-.55, -.26, 6.92, .22)): B.add(rock(s * .62, 3, 1.2, 2).move(x, y, z).paint('#5a1019', FLESH, 'chest'))
    # arms: long enough to reach a grave from where she sits
    sh, el, wr = (1.28, .02, 6.42), (2.35, .22, 4.85), (2.85, -.55, 3.10)
    q = bark(tube([sh, (1.80, .16, 5.70), el, (2.68, -.10, 4.05), wr], [.24, .19, .17, .18, .13], seg=10, sub=3).rough(.03, 2.4, 2), BARK, .4, 7); q.w = joint_weight('armU.L', 'armL.L', el, np.array(wr) - np.array(sh), .16); B.both(q)
    for P, sd in (([(1.2, .1, 6.7), (1.7, -.12, 5.9), (2.2, .42, 5.2), (2.5, .05, 4.5), (2.70, -.62, 3.7)], 3),):
        for v in vine(P, .06, .03, 13, sd, THORN, .30, 5, 3): v.w = joint_weight('armU.L', 'armL.L', el, np.array(wr) - np.array(sh), .16); B.both(v)
    q = curtain((1.45, .10, 6.1), (2.25, .22, 5.0), 1.5, 5); q.w = 'armU.L'; B.both(q)
    B.both(bark(rock(.24, 5, .9, 2).move(wr[0], wr[1], wr[2] - .06), BARK, .2)).w = 'hand.L'; B[-1].w = 'hand.R'
    for f in range(5):
        t = (f - 2) * .30; b0 = np.array([wr[0] + .14 * math.sin(t * 2), wr[1] - .08, wr[2] - .14]); d = np.array([math.sin(t) * .8, -.30 - .1 * math.cos(t), -1.0]); d /= np.linalg.norm(d); l = 1.55 - .16 * abs(f - 2) - (.45 if f == 0 else 0); m = b0 + d * l * .45; e = m + (d + np.array([0, .55, -.05])) * l * .5
        q = bark(horn([b0, b0 + d * l * .22, m, (m + e) / 2 + np.array([0, -.05, 0]), e], .085, seg=6, sub=2), BARK2 if f % 2 else BARK, .1, f); q.w = joint_weight('hand.L', 'fing.L', m, d, .15); B.both(q); q = rock(.095, f, .9, 1).move(*m).paint(BARK2, WOOD); q.w = 'fing.L'; B.both(q)
    # neck, mask, crown
    bk(tube([(0, .06, 6.50), (0, -.06, 6.95), (0, -.12, 7.25)], [(.17, .17), (.13, .13), (.14, .14)], seg=9, sub=2).rough(.02, 4), chain_weight(['chest', 'neck', 'head'], [6.4, 6.7, 7.1, 7.6]), BARK, .2, 3)
    B.add(tube([(0, -.40, 7.02), (0, -.40, 7.22), (0, -.36, 7.48), (0, -.24, 7.78), (0, -.10, 7.96)], [(.12, .09), (.24, .19), (.31, .27), (.29, .27), (.10, .10)], seg=14, sub=3).rough(.012, 5, 2).paint('#cfc3a4', BONE, 'head')); B.add(tube([(0, -.10, 7.2), (0, -.02, 7.55), (0, .0, 7.9)], [(.20, .20), (.30, .30), (.18, .18)], seg=10).paint(BARK, WOOD, 'head'))
    B.both(tube([(.055, -.585, 7.45), (.13, -.60, 7.44), (.215, -.52, 7.52)], [(.02, .03), (.036, .06), (.012, .03)], seg=7, sub=2).paint('#120807', BONE, 'head', wear=0)); B.both(tube([(.09, -.618, 7.445), (.14, -.612, 7.445), (.18, -.575, 7.475)], [.010, .024, .008], seg=5, sub=2).paint(heart, GLOW, 'head'))
    for i in range(3): B.both(tube([(.12 + .03 * i, -.60 + .02 * i, 7.38), (.125 + .035 * i, -.585 + .02 * i, 7.20 - .03 * i), (.12 + .03 * i, -.53 + .02 * i, 7.03 - .05 * i)], [.012, .010, .003], seg=4, sub=2).paint('#7a1420', FLESH, 'head', wear=0))
    B.add(tube([(0, -.42, 7.05), (0, -.41, 6.93), (0, -.34, 6.82)], [(.13, .08), (.115, .075), (.04, .03)], seg=9).paint('#b8ab8a', BONE, 'jaw')); B.add(tube([(-.09, -.50, 7.06), (0, -.525, 7.03), (.09, -.50, 7.06)], [.012, .024, .012], seg=5).paint('#120807', BONE, 'jaw', wear=0))
    for i in range(13):
        a = R(-28 + 236 * i / 12); up = math.sin(a); l = 1.15 + .85 * max(0, up) + .22 * (i % 2); o = np.array([.26 * math.cos(a), -.10, 7.72 + .20 * up]); d = np.array([math.cos(a), .10, up * 1.05 + .15]); s = np.array([-math.sin(a), 0, math.cos(a)]) * (.16 if i % 2 else -.16)
        B.add(*wt(vine([o, o + d * l * .35 + s, o + d * l * .72 - s * .4 + np.array([0, .08, 0]), o + d * l + np.array([0, -.10, .12])], .075, .010, 7, 60 + i, '#3a2320', .24, 6, 2), 'head'))
        if i % 3 == 1: e = o + d * l * .72; q = horn([e, e + d * .25 + s * 1.5, e + d * .55 + s * 2.2], .035, seg=4); B.add(q.paint('#3a2320', WOOD, 'head'))
    # hair: moss and cane falling to the ground behind her
    HW = chain_weight(['head', 'hair1', 'hair2', 'hair3'], [8.2, 7.2, 5.2, 3.0, .6])
    def hr(u, v): a = R(-14 + 208 * u); w = .33 + .75 * v ** 1.1; return (w * 1.15 * math.cos(a), .02 + (.32 + .85 * v) * max(.05, math.sin(a)) + .30 * v, 7.85 - 6.7 * v)
    q = cloth(hr, 40, 18, thick=.03, tatter=.55, seed=6, folds=.05); q.paint('#ffffff', CLOTH, wear=0); c0, c1 = hexc('#39421f'), hexc('#6d7434'); q.color = lambda v, n: (c0 + (c1 - c0) * max(0, min(1, .4 + fbm((v[0] * 3, v[1] * 3, v[2] * .4), 1.2, 4)))) * (1 if n[1] > -.2 else .45); q.w = HW; B.add(q)
    for i in range(8): a = R(6 + 24 * i); x, y = .50 * math.cos(a), .10 + .42 * math.sin(a); q = vine([(x * .5, y * .5, 7.8), (x, y + .15, 6.6), (x * 1.7, y + .55, 4.6), (x * 2.1, y + .75 + .2 * (i % 2), 2.6), (x * 2.6, y + .9, 1.0 + .3 * (i % 3))], .06, .02, 9, 80 + i, THORN, .26, 5, 3); B.add(*wt(q, HW))
    # four great canes that rise behind her like a throne back
    bones = {'root': ((0, 0, 0), (0, 0, .4), None), 'base': ((0, 0, .4), (0, 0, 3.2), 'root'), 'hips': ((0, 0, 3.6), (0, 0, 4.3), 'base'), 'spine': ((0, .03, 4.3), (0, .08, 5.0), 'hips'), 'chest': ((0, .08, 5.0), (0, .06, 6.5), 'spine'), 'neck': ((0, .06, 6.5), (0, -.08, 7.1), 'chest'), 'head': ((0, -.08, 7.1), (0, -.1, 8.0), 'neck'), 'jaw': ((0, -.36, 7.10), (0, -.42, 6.85), 'head'),
             'hair1': ((0, .3, 7.2), (0, .7, 5.2), 'chest'), 'hair2': ((0, .7, 5.2), (0, 1.0, 3.0), 'hair1'), 'hair3': ((0, 1.0, 3.0), (0, 1.3, .8), 'hair2')}
    for s, m in (('.L', 1), ('.R', -1)):
        f = lambda p: (p[0] * m, p[1], p[2]); h2 = (wr[0], wr[1] - .30, wr[2] - .75); bones['armU' + s] = (f(sh), f(el), 'chest'); bones['armL' + s] = (f(el), f(wr), 'armU' + s); bones['hand' + s] = (f(wr), f(h2), 'armL' + s); bones['fing' + s] = (f(h2), f((wr[0], wr[1] - .2, wr[2] - 1.5)), 'hand' + s)
    for n, x, y, H in (('A', 1.1, 1.0, 7.8), ('B', 2.1, .5, 5.6)):
        P = [(x * .6, y, .3), (x * 1.5, y + 1.0, H * .36), (x * 2.0, y + 1.1, H * .68), (x * 1.75, y + .2, H * .92), (x * 1.30, y - 1.1, H)]; W = chain_weight([f'{n}1.L', f'{n}2.L', f'{n}3.L'], [0, H * .36, H * .72, H * 1.05])
        for v in vine(P, .30, .05, 20, ord(n), BARK2, .62, 8, 4, .3): v.w = W; B.both(v)
        for s, m in (('.L', 1), ('.R', -1)): f = lambda p: (p[0] * m, p[1], p[2]); bones[f'{n}1{s}'] = (f(P[0]), f(P[1]), 'base'); bones[f'{n}2{s}'] = (f(P[1]), f(P[2]), f'{n}1{s}'); bones[f'{n}3{s}'] = (f(P[2]), f(P[4]), f'{n}2{s}')

    # ---- animation
    def vn(a=0, b=0, tw=0, k=1.0):     # canes: a = sway side, b = curl forward
        d = {}
        for i, n in enumerate('AB'):
            for s, m in (('.L', 1), ('.R', -1)): w = math.sin(i * 1.7 + (m > 0) * 2.1 + tw); d[f'{n}1{s}'] = (b * .4 + 3 * w * k, a * .5 * m, 3 * w * k); d[f'{n}2{s}'] = (b * .7 + 4 * w * k, a * m, 0); d[f'{n}3{s}'] = (b + 6 * w * k, a * m, 4 * w * k)
        return d
    g = {'hips': (4, 0, 0), 'spine': (6, 0, 0), 'chest': (6, 0, 0), 'neck': (4, 0, 0), 'head': (-2, 6, 0), 'armU.L': L(-14, 6), 'armL.L': (-26, 0, 0), 'hand.L': (-10, 0, 0), 'fing.L': (-14, 0, 0), 'armU.R': Rr(-6, 8), 'armL.R': (-18, 0, 0), 'hand.R': (-8, 0, 0), 'fing.R': (-10, 0, 0), **vn()}
    G = lambda **q: {**hold(g, **q)}; C = {}
    C['idle'] = [(1, g), (26, {**G(chest=(9, 3, 4), spine=(7, 2, 2), head=(2, -7, -6), armU_L=L(-20, 9), armU_R=Rr(-12, 5), hair1=(-3, 2, 0), hair2=(-4, 3, 0)), **vn(3, 4, 1.4, 1.6)}), (52, {**G(chest=(4, -3, -4), head=(-4, 8, 6), armU_L=L(-10, 4), armU_R=Rr(-4, 11), hair1=(2, -2, 0), hair2=(3, -3, 0)), **vn(-2, -3, 2.9, 1.6)}), (78, g)]
    sl = {'hips': (30, 0, 0, 0, 0, -1.5), 'spine': (38, 0, 0), 'chest': (34, 0, 0), 'neck': (34, 0, 0), 'head': (24, 0, 0), 'armU.L': L(-40, -20, 0), 'armL.L': (-96, 0, 30), 'hand.L': (-30, 0, 0), 'fing.L': (-40, 0, 0), 'armU.R': Rr(-34, -20, 0), 'armL.R': (-104, 0, 30), 'hand.R': (-30, 0, 0), 'fing.R': (-40, 0, 0), 'hair1': (-40, 0, 0), 'hair2': (-24, 0, 0), 'hair3': (-10, 0, 0), **vn(-14, 46)}
    C['sleep'] = [(1, sl), (60, {**sl, 'chest': (36.5, 0, 0), 'hips': (30, 0, 0, 0, 0, -1.55), **vn(-13, 48, .4)}), (120, sl)]
    sc = {**G(hips=(-6, 0, 0), spine=(-14, 0, 0), chest=(-20, 0, 0), neck=(-14, 0, 0), head=(-26, 0, 0), jaw=(38, 0, 0), armU_L=L(-60, 62), armL_L=(-30, 0, 0), hand_L=(20, 0, 0), fing_L=(20, 0, 0), armU_R=Rr(-60, 62), armL_R=(-30, 0, 0), hand_R=(20, 0, 0), fing_R=(20, 0, 0), hair1=(10, 0, 0), hair2=(14, 0, 0)), **vn(20, -22)}
    C['wake'] = [(1, sl), (24, {**sl, 'chest': (24, 0, 0), 'neck': (10, 0, 0), 'head': (-6, 20, 0), **vn(-8, 34, 1)}), (52, {**G(hips=(10, 0, 0, 0, 0, -.4), spine=(16, 0, 0), chest=(12, 0, 0), head=(6, -14, 0), armU_L=L(-60, 20), armL_L=(-70, 0, 0), armU_R=Rr(-10, 30)), **vn(4, 10, 2)}), (72, {**G(hips=(6, 0, 0), chest=(14, 0, 0), head=(14, 0, 0), armU_L=L(-30, 30), armU_R=Rr(-30, 30)), **vn(8, 14, 3)}), (86, sc), (100, {**sc, 'head': (-28, 5, 0)}), (112, {**sc, 'head': (-26, -5, 0)}), (134, g)]
    C['roar'] = [(1, g), (12, G(chest=(24, 0, 0), head=(20, 0, 0), armU_L=L(-30, -6), armU_R=Rr(-30, -6))), (22, sc), (34, {**sc, 'head': (-29, 6, 0)}), (46, {**sc, 'head': (-26, -6, 0)}), (64, g)]
    # casts: one hand, then the other
    f1 = {**G(chest=(2, 0, -26), spine=(4, 0, -12), head=(0, 0, 24), armU_L=L(-118, 20), armL_L=(-60, 0, 0), hand_L=(40, 0, 0), fing_L=(30, 0, 0), armU_R=Rr(20, 20)), **vn(6, -8)}; f2 = {**G(chest=(18, 0, 26), spine=(10, 0, 10), head=(-6, 0, -26), jaw=(22, 0, 0), armU_L=L(-86, 2), armL_L=(-6, 0, 0), hand_L=(-20, 0, 0), fing_L=(-10, 0, 0), armU_R=Rr(24, 30)), **vn(-4, 16)}
    f3 = {**G(chest=(2, 0, 26), spine=(4, 0, 12), head=(0, 0, -24), armU_R=Rr(-118, 20), armL_R=(-60, 0, 0), hand_R=(40, 0, 0), fing_R=(30, 0, 0), armU_L=L(20, 20)), **vn(6, -8, 2)}; f4 = {**G(chest=(18, 0, -26), spine=(10, 0, -10), head=(-6, 0, 26), jaw=(22, 0, 0), armU_R=Rr(-86, 2), armL_R=(-6, 0, 0), hand_R=(-20, 0, 0), fing_R=(-10, 0, 0), armU_L=L(24, 30)), **vn(-4, 16, 2)}
    C['throw'] = [(1, g), (18, f1), (24, f2), (38, f3), (44, f4), (58, f1), (64, f2), (84, g)]
    # the long arm: half the clearing in one stroke
    C['sweep'] = [(1, g), (26, {**G(chest=(16, 0, -50), spine=(18, 0, -26), hips=(10, 0, -12), head=(-10, 0, 40), armU_R=Rr(-50, 78, 10), armL_R=(-8, 0, 0), hand_R=(-10, 0, 0), fing_R=(10, 0, 0), armU_L=L(-30, 20)), **vn(10, -6)}), (32, {**G(chest=(18, 0, -54), spine=(20, 0, -28), hips=(10, 0, -14), head=(-10, 0, 40), armU_R=Rr(-46, 82, 10), armL_R=(-8, 0, 0)), **vn(12, -8)}), (39, {**G(chest=(30, 0, 14), spine=(30, 0, 10), hips=(14, 0, 4), head=(-20, 0, 0), jaw=(26, 0, 0), armU_R=Rr(-66, 6, 0), armL_R=(-4, 0, 0), armU_L=L(20, 40)), **vn(-14, 12)}), (47, {**G(chest=(22, 0, 58), spine=(22, 0, 32), hips=(10, 0, 14), head=(-10, 0, -30), armU_R=Rr(-60, -40, 0), armL_R=(-20, 0, 0), armU_L=L(30, 40)), **vn(-18, 4)}), (58, {**G(chest=(16, 0, 46), spine=(16, 0, 24), armU_R=Rr(-50, -34, 0)), **vn(-8, 2)}), (78, g)]
    ov = {**G(chest=(-24, 0, 0), spine=(-16, 0, 0), hips=(-6, 0, 0), head=(6, 0, 0), jaw=(18, 0, 0), armU_L=L(-168, 10), armL_L=(-30, 0, 0), armU_R=Rr(-168, 10), armL_R=(-30, 0, 0), hand_L=(20, 0, 0), hand_R=(20, 0, 0), hair1=(14, 0, 0)), **vn(14, -18)}; dn = {**G(chest=(38, 0, 0), spine=(36, 0, 0), hips=(18, 0, 0, 0, 0, -.3), head=(-34, 0, 0), jaw=(30, 0, 0), armU_L=L(-70, -2), armL_L=(-4, 0, 0), armU_R=Rr(-70, -2), armL_R=(-4, 0, 0), hand_L=(-30, 0, 0), hand_R=(-30, 0, 0), hair1=(-26, 0, 0)), **vn(-4, 26)}
    C['slam'] = [(1, g), (24, ov), (32, ov), (38, dn), (60, {**dn, 'chest': (36, 0, 0)}), (84, g)]
    gr = {**G(chest=(10, 0, -8), head=(4, 0, 0), armU_L=L(-96, 30), armL_L=(-40, 0, 0), hand_L=(30, 0, 0), fing_L=(50, 0, 0), armU_R=Rr(-20, 16)), **vn(4, 6)}; g2 = {**gr, 'hand.L': (10, 0, 0), 'fing.L': (-96, 0, 0), 'chest': (18, 0, 10), 'armU.L': L(-80, 20), 'armL.L': (-62, 0, 0), 'jaw': (16, 0, 0)}
    C['grasp'] = [(1, g), (18, gr), (24, gr), (30, g2), (42, gr), (48, g2), (60, gr), (66, g2), (84, g)]
    op = {**G(chest=(-14, 0, 0), spine=(-8, 0, 0), head=(-24, 0, 0), jaw=(26, 0, 0), armU_L=L(-96, 56), armL_L=(-20, 0, 0), hand_L=(30, 0, 0), fing_L=(26, 0, 0), armU_R=Rr(-96, 56), armL_R=(-20, 0, 0), hand_R=(30, 0, 0), fing_R=(26, 0, 0)), **vn(16, -14)}
    C['call'] = [(1, g), (24, op), (50, {**op, 'head': (-26, 6, 0), **vn(18, -12, 1)}), (76, {**op, 'head': (-24, -6, 0), **vn(16, -14, 2)}), (100, g)]
    C['hold'] = [(1, op), (30, {**op, 'head': (-26, 6, 0), 'chest': (-16, 3, 0), **vn(20, -10, 1.5, 2)}), (60, op)]
    C['down'] = [(1, g), (14, op), (40, {**sl, 'base': (0, 0, 0, 0, 0, -5.0)}), (54, {**sl, 'base': (0, 0, 0, 0, 0, -9.6)})]
    C['up'] = [(1, {**sl, 'base': (0, 0, 0, 0, 0, -9.6)}), (10, {**ov, 'base': (0, 0, 0, 0, 0, .9)}), (17, {**ov, 'base': (0, 0, 0, 0, 0, 0)}), (26, dn), (40, dn), (60, g)]
    C['stagger'] = [(1, g), (10, {**G(chest=(-26, 12, 0), head=(-30, 0, 20), jaw=(40, 0, 0), armU_L=L(-40, 50), armU_R=Rr(-20, 40)), **vn(22, -20)}), (30, {**G(chest=(36, 0, 0), spine=(30, 0, 0), hips=(16, 0, 0, 0, 0, -.5), head=(28, 0, 0), armU_L=L(-60, -20), armL_L=(-90, 0, 0), armU_R=Rr(-60, -20), armL_R=(-90, 0, 0)), **vn(-10, 34)}), (62, {**G(chest=(40, 0, 0), spine=(32, 0, 0), hips=(16, 0, 0, 0, 0, -.55), head=(30, 0, 0), armU_L=L(-62, -20), armL_L=(-94, 0, 0), armU_R=Rr(-62, -20), armL_R=(-94, 0, 0)), **vn(-10, 36)}), (76, sc), (96, {**sc, 'head': (-28, 6, 0)}), (116, g)]
    C['death'] = [(1, g), (14, {**sc, 'chest': (-30, 10, 0), **vn(26, -26)}), (46, {**G(chest=(10, -8, 14), spine=(8, 0, 0), head=(10, 14, 0), jaw=(20, 0, 0), armU_L=L(-130, 30), armL_L=(-30, 0, 0), hand_L=(20, 0, 0), fing_L=(20, 0, 0), armU_R=Rr(-20, 10)), **vn(4, 8, 1)}), (84, {**G(chest=(2, 0, 0), head=(-40, 0, 0), jaw=(34, 0, 0), armU_L=L(-150, 16), armL_L=(-16, 0, 0), hand_L=(10, 0, 0), fing_L=(30, 0, 0), armU_R=Rr(-140, 16), armL_R=(-16, 0, 0), hand_R=(10, 0, 0), fing_R=(30, 0, 0)), **vn(0, 14, 2)}), (130, {**G(chest=(16, 0, 0), spine=(14, 0, 0), neck=(20, 0, 0), head=(26, 8, 0), armU_L=L(-60, -4), armL_L=(-60, 0, 0), fing_L=(-50, 0, 0), armU_R=Rr(-54, -6), armL_R=(-66, 0, 0), fing_R=(-50, 0, 0)), **vn(-16, 40, 3)}), (170, {**sl, 'hips': (24, 0, 0, 0, 0, -.9), **vn(-22, 60, 3)})]
    return B, bones, C, 'bosses/mother_of_thorns.glb', {'ao': 1.5, 'grime': 1.2, 'uv': .4}


ALL = dict(briarling=briarling, woodsman=woodsman, sporecap=sporecap, stag=stag, moth=moth, hexen=hexen, oldgrowth=oldgrowth, mother=mother)
SHOTS = dict(mother=[('idle', 1), ('sleep', 1), ('sweep', 39), ('slam', 38), ('wake', 90), ('call', 40)])

if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:]; out, prev, names = args[0], args[1], args[2:] or list(ALL)
    for n in names:
        reset(); B, bones, clips, path, opt = ALL[n]()
        ob, V, own = build_mesh(n, list(B), ao_dist=opt.get('ao', .45), grime_h=opt.get('grime', .4), grime='#191b10', uvscale=opt.get('uv', 1.0))
        arm = rig(ob, V, own, B, bones); animate(arm, clips); full = os.path.join(out, path); os.makedirs(os.path.dirname(full), exist_ok=True); export(full)
        print('MODEL', n, 'tris', ob['tris'], 'bones', len(bones), 'clips', list(clips), flush=True)
        if prev != '-':
            for i, (act, fr) in enumerate(SHOTS.get(n, [('move', 1), ('move', 7), ('attack', 13), ('death', 24)])): preview(os.path.join(prev, f'{n}_{i}.png'), [ob], (420, 480), fr, act, arm, azim=-34 if n == 'mother' else (-34, 30, -34, -34)[i])
