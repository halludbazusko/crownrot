"""Every CROWNROT character. Run: blender -b --factory-startup -P characters.py -- <out_root> <preview_dir|-> [names...]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from charlib import *
import charlib


class Body(list):
    def add(s, *p): s.extend(p); return p[0]
    def both(s, *p):
        for q in p: s.append(q); s.append(mirror(q))
        return p[0]


# ------------------------------------------------------------------ humanoid skeleton
def joints(h=1.9, sh=.25, hip=.12, arm=1.0, lean=0.0, head=.30):
    k = h / 1.9
    j = dict(root=(0, 0, 0), hips=(0, 0, 1.0), spine=(0, 0, 1.13), chest=(0, .01, 1.33), neck=(0, .01, 1.58), head=(0, -.01, 1.66), top=(0, -.01, 1.66 + head),
             sh=(sh, .01, 1.52), el=(sh + .11 * arm, .03, 1.52 - .30 * arm), wr=(sh + .17 * arm, -.03, 1.52 - .57 * arm), ha=(sh + .19 * arm, -.05, 1.52 - .70 * arm),
             hp=(hip, 0, .97), kn=(hip + .03, -.02, .53), an=(hip + .05, .02, .10), to=(hip + .06, -.17, .04))
    return {a: tuple(x * k for x in b) for a, b in j.items()}


def human_bones(J, cape=0, cape_y=.17, cape_len=1.2, extra=None):
    B = {}
    up = lambda p, d=.05: (p[0], p[1], p[2] + d)
    B['root'] = ((0, 0, 0), (0, 0, .2), None)
    B['hips'] = (J['hips'], J['spine'], 'root'); B['spine'] = (J['spine'], J['chest'], 'hips'); B['chest'] = (J['chest'], J['neck'], 'spine')
    B['neck'] = (J['neck'], J['head'], 'chest'); B['head'] = (J['head'], J['top'], 'neck')
    for s, m in (('.L', 1), ('.R', -1)):
        f = lambda n: (J[n][0] * m, J[n][1], J[n][2])
        B['armU' + s] = (f('sh'), f('el'), 'chest'); B['armL' + s] = (f('el'), f('wr'), 'armU' + s); B['hand' + s] = (f('wr'), f('ha'), 'armL' + s)
        B['legU' + s] = (f('hp'), f('kn'), 'hips'); B['legL' + s] = (f('kn'), f('an'), 'legU' + s); B['foot' + s] = (f('an'), f('to'), 'legL' + s)
    h = J['ha']; B['weapon'] = ((-h[0], h[1], h[2]), (-h[0], h[1] - .3, h[2]), 'hand.R')
    if cape:
        z0 = J['sh'][2]; step = cape_len / cape; par = 'chest'
        for i in range(cape):
            B[f'cape{i+1}'] = ((0, cape_y + .05 * i, z0 - step * i), (0, cape_y + .05 * (i + 1), z0 - step * (i + 1)), par); par = f'cape{i+1}'
    for n, v in (extra or {}).items(): B[n] = v
    return B


def limb(B, a, b, pa, pb, pc, r, seg=9, col='#444', mat=CLOTH, sub=2, bend=.05):
    """Two-bone limb with a soft joint. r = radii at start, mid-upper, joint, mid-lower, end."""
    m = lambda p, q, t: tuple(p[i] + (q[i] - p[i]) * t for i in range(3))
    d = np.array(pc) - np.array(pa)
    p = tube([pa, m(pa, pb, .5), pb, m(pb, pc, .45), pc], r, seg=seg, sub=sub).paint(col, mat, joint_weight(a, b, pb, d, bend)); B.both(p); return p


# ------------------------------------------------------------------ animation builders
def L(rx=0, out=0, tw=0, *loc): return (rx, -out, tw, *loc)     # left limb: out = away from body
def Rr(rx=0, out=0, tw=0, *loc): return (rx, out, -tw, *loc)


def gait(n, S, knee, lean, bob, arm, elbow, stoop=0, sway=4, cape=0, capew=6, armR=None, armL=None, twist=8, extra=None, hang=0):
    """Four-key locomotion cycle, optionally pinning an arm to a carry pose."""
    keys = []
    for i in range(5):
        ph = i / 4; f = round(n * ph) + 1; c = math.cos(ph * 2 * math.pi); s = math.sin(ph * 2 * math.pi)
        legL = -S * c if c < 0 or abs(c) < .5 else -S * c; p = {}
        L_u = -S * c - (S * .35 if s < -.5 else 0); R_u = S * c - (S * .35 if s > .5 else 0)
        L_k = 10 + (knee if s < -.5 else 0) + (knee * .35 if c < -.5 else 0); R_k = 10 + (knee if s > .5 else 0) + (knee * .35 if c > .5 else 0)
        p['legU.L'] = L(L_u, 2); p['legU.R'] = Rr(R_u, 2); p['legL.L'] = (L_k, 0, 0); p['legL.R'] = (R_k, 0, 0)
        p['foot.L'] = (-12 if c > .5 else 22 if c < -.5 else 0, 0, 0); p['foot.R'] = (-12 if c < -.5 else 22 if c > .5 else 0, 0, 0)
        p['hips'] = (lean * .4, sway * s, twist * .5 * c, 0, 0, (-bob if abs(c) > .5 else bob) - hang); p['spine'] = (lean * .4 + stoop * .5, 0, -twist * .6 * c); p['chest'] = (lean * .2 + stoop * .5, -sway * .5 * s, -twist * c)
        p['head'] = (-lean * .7 - stoop * .7, 0, twist * .8 * c)
        p['armU.L'] = armL[0] if armL else L(arm * c, 9); p['armL.L'] = armL[1] if armL else (-elbow, 0, 0)
        p['armU.R'] = armR[0] if armR else Rr(-arm * c, 9); p['armL.R'] = armR[1] if armR else (-elbow, 0, 0)
        if armR and len(armR) > 2: p['weapon'] = armR[2]
        for k in range(cape):
            p[f'cape{k+1}'] = (-(lean * .25) + (-capew * (.4 + .3 * k)) + capew * math.cos(ph * 4 * math.pi - k * 1.1) * .5, capew * .5 * math.sin(ph * 2 * math.pi - k * .9), 0)
        if extra: p.update(extra(ph))
        keys.append((f, p))
    return keys


def hold(base, **kw):
    d = dict(base); d.update({k.replace('_', '.') if k[-2:] in ('_L', '_R') else k: v for k, v in kw.items()}); return d


# ------------------------------------------------------------------ clips shared by the playable heroes
def hero_clips(stance=None, run_arm=None, run_off=None):
    """The clip set every playable hero shares. stance overrides joints of the standing pose, run_arm / run_off the arms while running."""
    guard = {'hips': (3, 0, -12, 0, 0, -.04), 'spine': (4, 0, 4), 'chest': (3, 0, 8), 'head': (-5, 0, 6), 'legU.L': L(-20, 5), 'legL.L': (24, 0, 0), 'foot.L': (-4, 0, 0), 'legU.R': Rr(14, 7), 'legL.R': (18, 0, 0), 'foot.R': (-24, 0, 0),
             'armU.L': L(-12, 16), 'armL.L': (-42, 0, 0), 'armU.R': Rr(4, 20, 0), 'armL.R': (-34, 0, 0), 'weapon': (32, 0, 0), 'cape1': (-4, 0, 0), 'cape2': (-3, 0, 0), 'cape3': (-2, 2, 0)}
    guard = hold(guard, **(stance or {}))
    g2 = hold(guard, hips=(3, 0, -12, 0, 0, -.058), chest=(6, 0, 9), armU_R=Rr(2, 23, 0), armU_L=L(-10, 19), cape1=(-7, 1, 0), cape2=(-6, -2, 0), cape3=(-8, -3, 0), cape4=(-6, 2, 0))
    C = {'idle': [(1, guard), (28, g2), (56, guard)]}
    C['run'] = gait(20, 46, 88, 20, .045, 42, 72, cape=4, capew=16, twist=16, armR=run_arm or (Rr(34, 18, 6), (-30, 0, 0), (16, 0, 0)), armL=run_off)
    up = lambda **k: hold({n: v for n, v in guard.items() if not n.startswith(('leg', 'foot'))}, **k)
    C['slash1'] = [(1, up()), (4, up(chest=(-2, 0, -38), spine=(2, 0, -20), armU_R=Rr(-70, 62, 30), armL_R=(-62, 0, 0), weapon=(-10, 0, -30), armU_L=L(-34, 20))),
                   (7, up(chest=(12, 0, 22), spine=(8, 0, 16), armU_R=Rr(-82, 6, -10), armL_R=(-8, 0, 0), weapon=(30, 0, 40), armU_L=L(26, 34))),
                   (10, up(chest=(14, 0, 46), spine=(8, 0, 26), armU_R=Rr(-58, -44, -30), armL_R=(-22, 0, 0), weapon=(38, 0, 70), armU_L=L(34, 40))), (17, up(chest=(6, 0, 26), armU_R=Rr(-30, -20, -10), weapon=(34, 0, 30))), (23, up())]
    C['slash2'] = [(1, up(chest=(8, 0, 36), spine=(6, 0, 20), armU_R=Rr(-62, -46, -30), armL_R=(-40, 0, 0), weapon=(20, 0, 70))),
                   (5, up(chest=(10, 0, -4), spine=(8, 0, -4), armU_R=Rr(-86, 8, 0), armL_R=(-6, 0, 0), weapon=(30, 0, 0), armU_L=L(20, 34))),
                   (8, up(chest=(6, 0, -40), spine=(6, 0, -22), armU_R=Rr(-62, 74, 20), armL_R=(-14, 0, 0), weapon=(24, 0, -40), armU_L=L(-40, 14))), (15, up(chest=(4, 0, -20), armU_R=Rr(-30, 44, 0))), (21, up())]
    C['slam'] = [(1, up()), (7, up(chest=(-22, 0, 0), spine=(-12, 0, 0), armU_R=Rr(-172, 10, 0), armL_R=(-48, 0, 0), weapon=(105, 0, 0), armU_L=L(-160, -14), armL_L=(-60, 0, 0), head=(12, 0, 0))),
                 (11, up(chest=(26, 0, 0), spine=(20, 0, 0), armU_R=Rr(-58, -4, 0), armL_R=(-6, 0, 0), weapon=(46, 0, 0), armU_L=L(-56, -20), armL_L=(-24, 0, 0), head=(-24, 0, 0))), (20, up(chest=(18, 0, 0), spine=(12, 0, 0), armU_R=Rr(-44, 0, 0), weapon=(40, 0, 0))), (28, up())]
    C['cast'] = [(1, up()), (4, up(chest=(-4, 0, -14), armU_L=L(-50, 40), armL_L=(-90, 0, 0))), (8, up(chest=(6, 0, -26), armU_L=L(-104, 8), armL_L=(-8, 0, 0), head=(-4, 0, 20))), (14, up(chest=(4, 0, -18), armU_L=L(-96, 10), armL_L=(-14, 0, 0))), (22, up())]
    tuck = {'spine': (38, 0, 0), 'chest': (34, 0, 0), 'head': (30, 0, 0), 'legU.L': L(-108, 6), 'legU.R': Rr(-98, 6), 'legL.L': (120, 0, 0), 'legL.R': (112, 0, 0), 'armU.L': L(-60, 12), 'armU.R': Rr(-50, 20), 'armL.L': (-100, 0, 0), 'armL.R': (-80, 0, 0), 'cape1': (-20, 0, 0), 'cape2': (-30, 0, 0), 'cape3': (-30, 0, 0)}
    C['dodge'] = [(1, hold(guard, hips=(10, 0, 0, 0, 0, -.12)))] + [(4 + i * 3, hold(tuck, hips=(60 + i * 75, 0, 0, 0, 0, -.45 - (.05 if i in (1, 2) else 0)))) for i in range(4)] + [(16, hold(guard, hips=(362, 0, 0, 0, 0, -.22)))]
    # a leap: gather, thrown open at the top, knees up for the ground
    air = dict(chest=(-8, 0, 0), spine=(-4, 0, 0), head=(6, 0, 0), legU_L=L(-62, 6), legL_L=(86, 0, 0), legU_R=Rr(18, 8), legL_R=(54, 0, 0), foot_L=(20, 0, 0), foot_R=(34, 0, 0), armU_L=L(-20, 62), armL_L=(-34, 0, 0), armU_R=Rr(-10, 58), armL_R=(-26, 0, 0), hips=(6, 0, -8, 0, 0, 0))
    C['jump'] = [(1, hold(guard, hips=(14, 0, -8, 0, 0, -.14), legU_L=L(-46, 6), legL_L=(70, 0, 0), legU_R=Rr(-20, 8), legL_R=(60, 0, 0), chest=(18, 0, 0))), (4, hold(guard, **hold(air, chest=(-14, 0, 0), legU_L=L(-30, 5), legL_L=(30, 0, 0), legU_R=Rr(26, 6), legL_R=(16, 0, 0), cape1=(24, 0, 0), cape2=(18, 0, 0), cape3=(12, 0, 0)))),
                 (11, hold(guard, **hold(air, cape1=(-6, 0, 0), cape2=(-10, 0, 0), cape3=(-14, 0, 0)))), (18, hold(guard, **hold(air, legU_L=L(-54, 6), legL_L=(60, 0, 0), legU_R=Rr(-22, 8), legL_R=(46, 0, 0), chest=(8, 0, 0), cape1=(-44, 0, 0), cape2=(-36, 0, 0), cape3=(-26, 0, 0)))), (22, hold(guard, hips=(12, 0, -10, 0, 0, -.20), legU_L=L(-50, 6), legL_L=(78, 0, 0), legU_R=Rr(-20, 8), legL_R=(70, 0, 0), chest=(16, 0, 0), cape1=(-20, 0, 0)))]
    C['hit'] = [(1, guard), (3, hold(guard, chest=(-20, 6, -16), spine=(-12, 0, 0), head=(-18, 0, -14), hips=(-6, 0, -12, 0, .05, -.07))), (12, guard)]
    C['death'] = [(1, guard), (8, hold(guard, chest=(-20, 0, 0), head=(-20, 0, 0), hips=(-8, 0, 0, 0, 0, -.1))), (22, hold(guard, hips=(6, 0, 0, 0, 0, -.50), legU_L=L(-22, 8), legU_R=Rr(-18, 8), legL_L=(112, 0, 0), legL_R=(108, 0, 0), foot_L=(30, 0, 0), foot_R=(30, 0, 0), chest=(22, 0, 0), head=(26, 0, 0), armU_R=Rr(-20, 14), armU_L=L(6, 14))),
                  (34, hold(guard, hips=(8, 0, 0, 0, 0, -.50), legU_L=L(-22, 8), legU_R=Rr(-18, 8), legL_L=(112, 0, 0), legL_R=(108, 0, 0), foot_L=(30, 0, 0), foot_R=(30, 0, 0), chest=(30, 0, 0), head=(34, 0, 0), armU_R=Rr(-16, 12), armU_L=L(10, 10))),
                  (50, hold(guard, hips=(84, 0, 6, 0, -.55, -.86), legU_L=L(2, 6), legU_R=Rr(8, 8), legL_L=(8, 0, 0), legL_R=(20, 0, 0), chest=(4, 0, 0), head=(-8, 0, 30), armU_R=Rr(-120, 30), armU_L=L(-60, 40), weapon=(60, 0, 0))), (62, hold(guard, hips=(84, 0, 6, 0, -.55, -.88), legU_L=L(2, 6), legU_R=Rr(8, 8), legL_L=(8, 0, 0), legL_R=(16, 0, 0), chest=(4, 0, 0), head=(-8, 0, 30), armU_R=Rr(-120, 30), armU_L=L(-60, 40), weapon=(60, 0, 0)))]
    return C


# ------------------------------------------------------------------ HERO: the Oathless
def hero():
    B = Body(); J = joints(1.95, sh=.27, hip=.13)
    steel, dark, cloth_c, trim, leather = '#98a4b3', '#3a414e', '#9c1f2c', '#c79a4a', '#4a3426'
    # legs: cloth, greaves, knee cops, sabatons
    limb(B, 'legU.L', 'legL.L', J['hp'], J['kn'], J['an'], [(.105, .115), (.10, .11), .075, (.075, .085), .05], col='#2b2a33')
    m = lambda a, b, t: tuple(J[a][i] + (J[b][i] - J[a][i]) * t for i in range(3))
    B.both(shell([m('kn', 'an', .04), m('kn', 'an', .4), m('kn', 'an', .95)], [(.092, .105), (.092, .105), (.072, .085)], -170, -10, seg=8, thick=.022, ridge=.14).paint(steel, METAL, 'legL.L'))
    B.both(tube([(J['kn'][0], J['kn'][1] - .10, J['kn'][2] - .07), (J['kn'][0], J['kn'][1] - .125, J['kn'][2] + .01), (J['kn'][0], J['kn'][1] - .10, J['kn'][2] + .11)], [(.03, .02), (.085, .055), (.012, .012)], seg=8).paint(steel, METAL, 'legL.L'))
    B.both(shell([m('hp', 'kn', .12), m('hp', 'kn', .5), m('hp', 'kn', .82)], [(.135, .14), (.125, .135), (.10, .115)], -175, 25, seg=8, thick=.02, ridge=.08).paint(dark, METAL, 'legU.L'))
    f = J['an']; B.both(tube([(f[0], f[1] + .06, .06), (f[0], f[1] - .04, .075), (f[0] + .01, f[1] - .14, .05), (f[0] + .015, f[1] - .27, .02)], [(.055, .06), (.066, .072), (.058, .045), (.012, .012)], seg=8).paint(steel, METAL, 'foot.L'))
    # torso
    B.add(tube([(0, .0, .93), (0, 0, 1.04), (0, 0, 1.18), (0, .005, 1.36), (0, .01, 1.52), (0, .01, 1.62)], [(.16, .125), (.165, .13), (.145, .115), (.20, .145), (.20, .135), (.08, .08)], seg=14, sq=2.4).paint('#2d2c36', CLOTH, chain_weight(['hips', 'spine', 'chest'], [.95, 1.12, 1.33, 1.6])))
    B.add(shell([(0, 0, 1.20), (0, -.005, 1.34), (0, 0, 1.47), (0, .01, 1.57)], [(.175, .15), (.225, .185), (.225, .175), (.15, .12)], -178, -2, seg=12, thick=.026, sq=2.3, ridge=.10).paint(steel, METAL, 'chest'))
    B.add(shell([(0, 0, 1.22), (0, .01, 1.4), (0, .01, 1.56)], [(.175, .14), (.222, .165), (.16, .13)], 2, 178, seg=10, thick=.024, sq=2.3).paint(dark, METAL, 'chest'))
    for i in range(3):   # articulated faulds
        z = 1.20 - i * .075; B.add(shell([(0, 0, z), (0, 0, z - .095)], [(.172 + .012 * i, .142 + .012 * i), (.198 + .018 * i, .165 + .016 * i)], -200, 20, seg=14, thick=.018, sub=1, sq=2.3).paint(steel if i % 2 == 0 else dark, METAL, 'spine' if i == 0 else 'hips'))
    B.add(tube([(0, 0, 1.0), (0, 0, 1.05)], [(.205, .17), (.20, .165)], seg=16, sub=1, sq=2.3).paint(leather, WOOD, 'hips'))
    B.add(lathe([(.02, -.02), (.05, 0), (.045, .02), (.01, .03)], seg=8).rot(90).move(0, -.18, 1.03).paint(trim, METAL, 'hips', wear=.8))
    # tabard, hip cloth
    B.add(cloth(lambda u, v: (-.085 + .17 * u - .02 * (u - .5) * v, -.185 - .05 * v, 1.0 - .52 * v), 6, 7, tatter=.3, seed=4, folds=.012).paint(cloth_c, CLOTH, chain_weight(['hips', 'legU.L'], [1.1, .95, -3])))
    B.parts_tab = B[-1]; B[-1].w = 'hips'
    B.both(cloth(lambda u, v: ((.20 + .06 * v) * math.cos(R(-62 + 118 * u)), (.17 + .06 * v) * math.sin(R(-62 + 118 * u)), 1.0 - .40 * v), 8, 5, tatter=.45, seed=9).paint('#4e1820', CLOTH, lambda v: {'hips': .55, 'legU.L': .45} if v[2] < .85 else {'hips': 1}))
    # arms and layered pauldrons
    limb(B, 'armU.L', 'armL.L', J['sh'], J['el'], J['wr'], [.082, .075, .058, .062, .045], col='#2d2c36')
    a = lambda t: tuple(J['sh'][i] + (J['el'][i] - J['sh'][i]) * t for i in range(3))
    for i, (t, r) in enumerate(((-.22, .150), (.10, .142), (.38, .122))):
        p0, p1 = a(t), a(t + .38); B.both(shell([p0, a(t + .19), p1], [(r * .55 if i == 0 else r * .92, r * .6 if i == 0 else r * .95), (r, r), (r * 1.10, r * 1.12)], -118, 118, seg=9, thick=.022, ref=(1, 0, 0)).paint(steel if i != 1 else dark, METAL, 'armU.L'))
    B.both(horn([a(-.15), (a(-.15)[0] + .10, .01, a(-.15)[2] + .07), (a(-.15)[0] + .15, .02, a(-.15)[2] + .19)], .035).paint(trim, METAL, 'armU.L'))
    e = lambda t: tuple(J['el'][i] + (J['wr'][i] - J['el'][i]) * t for i in range(3))
    B.both(shell([e(.08), e(.5), e(1.0)], [(.082, .085), (.080, .082), (.062, .064)], -190, 160, seg=9, thick=.02).paint(steel, METAL, 'armL.L'))
    B.both(horn([e(-.02), (J['el'][0] + .05, J['el'][1] + .10, J['el'][2] + .02), (J['el'][0] + .06, J['el'][1] + .17, J['el'][2] + .07)], .045).paint(steel, METAL, 'armL.L'))
    B.both(tube([J['wr'], (J['ha'][0] - .005, J['ha'][1] + .01, J['ha'][2] + .05), J['ha'], (J['ha'][0], J['ha'][1] - .05, J['ha'][2] - .03)], [(.052, .05), (.058, .062), (.052, .058), .028], seg=8).paint(dark, METAL, 'hand.L'))
    # gorget, helm with split visor and swept crest
    B.add(lathe([(.13, 1.52), (.115, 1.58), (.095, 1.64), (.10, 1.68)], seg=12).paint(dark, METAL, 'neck'))
    hz = J['head'][2] + .02
    B.add(tube([(0, .0, hz - .02), (0, .0, hz + .07), (0, .005, hz + .17), (0, .02, hz + .25), (0, .03, hz + .295)], [(.095, .11), (.115, .135), (.112, .135), (.075, .095), (.015, .02)], seg=14, sub=2).paint(steel, METAL, 'head'))
    B.add(shell([(0, -.02, hz - .055), (0, -.03, hz + .02), (0, -.025, hz + .085)], [(.075, .10), (.112, .135), (.117, .137)], -172, -8, seg=10, thick=.022, ridge=.32).paint(steel, METAL, 'head'))
    B.add(shell([(0, -.012, hz + .125), (0, -.005, hz + .18), (0, .012, hz + .25)], [(.121, .150), (.116, .142), (.080, .10)], -168, -12, seg=10, thick=.02, ridge=.22).paint(dark, METAL, 'head'))
    B.add(tube([(-.075, -.128, hz + .108), (0, -.168, hz + .100), (.075, -.128, hz + .108)], [.011, .015, .011], seg=6, sub=3).paint('#ffb44a', GLOW, 'head'))
    B.add(tube([(0, -.13, hz + .20), (0, -.03, hz + .325), (0, .11, hz + .33), (0, .23, hz + .20)], [(.010, .02), (.013, .045), (.012, .06), (.006, .01)], seg=6, sub=3, ref=(1, 0, 0)).paint(trim, METAL, 'head', wear=.8))
    for i in range(7):   # horsehair plume
        t = i / 6; B.add(horn([(0, .06 + .05 * t, hz + .33 - .05 * t), (.02 * (i - 3), .22 + .05 * t, hz + .33 - .10 * t), (.03 * (i - 3), .33 + .04 * t, hz + .12 - .14 * t), (.035 * (i - 3), .34 + .03 * t, hz - .10 - .16 * t)], .030, seg=5, sub=2).paint('#c22a38', CLOTH, 'head'))
    # mantle and torn cape
    B.add(shell([(0, .01, 1.64), (0, .015, 1.57), (0, .02, 1.49)], [(.12, .12), (.23, .19), (.31, .235)], -25, 205, seg=14, thick=.03).paint('#6e1722', CLOTH, 'chest'))
    def cp(u, v):
        a = R(-8 + 196 * u); w = .30 + .30 * v; return (w * math.cos(a), .06 + (.17 + .24 * v) * max(.18, math.sin(a)) + .10 * v, 1.55 - 1.36 * v)
    B.add(cloth(cp, 20, 12, tatter=.34, seed=11, folds=.035).paint(lambda p, n: hexc('#b0232f') * (1 if n[1] > -.2 else .45) * (1 - .45 * max(0, (.75 - p[2]))), CLOTH, chain_weight(['cape1', 'cape2', 'cape3', 'cape4'], [1.55, 1.2, .85, .5, .15])))
    B.both(lathe([(.012, -.02), (.045, 0), (.03, .025)], seg=8).rot(70, 0, 20).move(.17, -.135, 1.54).paint(trim, METAL, 'chest', wear=.9))
    # Oathblade: long sword with a broken fuller that still burns
    hx, hy, hz2 = -J['ha'][0], J['ha'][1], J['ha'][2]
    W = [lathe([(.012, -.30), (.030, -.28), (.018, -.24), (.017, -.05), (.022, 0), (.017, .06), (.02, .10)], seg=8).paint(leather, WOOD, 'weapon'),
         tube([(-.17, 0, .16), (-.08, 0, .115), (0, 0, .105), (.08, 0, .115), (.17, 0, .16)], [(.016, .016), (.022, .02), (.034, .028), (.022, .02), (.016, .016)], seg=6).paint(trim, METAL, 'weapon', wear=.9),
         blade([(.10, .050, .014), (.30, .046, .014), (.70, .042, .013), (1.10, .036, .011), (1.28, .022, .008), (1.38, .002, .002)]).paint('#c9d4e2', METAL, 'weapon', wear=.7),
         blade([(.14, .008, .0165), (.60, .009, .0155), (1.0, .004, .013)]).paint('#ffae42', GLOW, 'weapon')]
    for w in W: B.add(w.rot(90).move(hx, hy, hz2))
    bones = human_bones(J, cape=4, cape_len=1.4)
    return B, bones, hero_clips(), 'characters/oathless.glb', {}


# ------------------------------------------------------------------ ENEMIES
def dead_fall(base, n=26, side=1, low=.82):
    """Knees go, then the body pitches over."""
    return [(1, base), (6, hold(base, chest=(-26, 8 * side, 0), head=(-30, 0, 20 * side), hips=(-8, 0, 0, 0, .06, -.06))),
            (15, hold(base, hips=(-24, 0, 14 * side, 0, .15, -.46), legU_L=L(-50, 10), legU_R=Rr(-30, 14), legL_L=(110, 0, 0), legL_R=(96, 0, 0), chest=(-8, 0, 0), head=(-16, 0, 0), armU_L=L(-30, 60), armU_R=Rr(-20, 60))),
            (n, hold(base, hips=(-86, 0, 24 * side, 0, .42, -low), legU_L=L(-20, 14), legU_R=Rr(6, 20), legL_L=(30, 0, 0), legL_R=(12, 0, 0), chest=(4, 0, 0), head=(6, 0, 30), armU_L=L(10, 76), armU_R=Rr(-10, 80)))]


def levy():
    """Husk Levy: a hooked, hunched peasant conscript, cleaver dragging, rope and rags."""
    B = Body(); J = joints(1.72, sh=.21, hip=.11, arm=1.12); s = 1.72 / 1.9
    skin, rag, rag2 = '#7d8069', '#4f4637', '#3b3f3a'
    limb(B, 'legU.L', 'legL.L', J['hp'], J['kn'], J['an'], [.085, .075, .052, .055, .036], seg=7, col='#463c32')
    B.both(tube([(J['an'][0], .06, .04), (J['an'][0], -.05, .05), (J['an'][0] + .02, -.19, .02)], [(.04, .04), (.05, .045), (.03, .015)], seg=6, sub=1).paint(skin, FLESH, 'foot.L'))
    B.add(tube([(0, 0, .82), (0, 0, .95), (0, .02, 1.10), (0, .06, 1.28), (0, .05, 1.42)], [(.13, .10), (.135, .11), (.12, .10), (.18, .14), (.09, .08)], seg=10).rough(.02, 7, 2).paint(rag, CLOTH, chain_weight(['hips', 'spine', 'chest'], [.85, 1.02, 1.2, 1.5])))
    B.add(tube([(0, .05, 1.38), (0, .02, 1.46), (0, -.03, 1.52)], [.055, .05, .05], seg=7, sub=1).paint(skin, FLESH, 'neck'))
    hd = J['head']; z = hd[2]
    B.add(tube([(0, -.07, z - .06), (0, -.045, z + .02), (0, -.01, z + .11), (0, .01, z + .19), (0, .02, z + .235)], [(.045, .05), (.075, .085), (.095, .11), (.082, .095), (.02, .03)], seg=10).rough(.012, 9, 5).paint(skin, FLESH, 'head'))
    B.add(tube([(0, -.10, z - .115), (0, -.075, z - .06)], [(.028, .02), (.05, .035)], seg=7, sub=1).paint('#5d5d4b', FLESH, 'head'))
    B.both(rock(.017, 3, 1, 1).move(.036, -.112, z + .065).paint('#ff5a3c', GLOW, 'head'))
    B.add(shell([(0, .02, z + .26), (0, .01, z + .15), (0, .03, z + .0), (0, .05, z - .14)], [(.03, .03), (.115, .13), (.135, .145), (.19, .16)], -52, 232, seg=12, thick=.02).rough(.018, 8, 1).paint(rag2, CLOTH, chain_weight(['head', 'neck'], [2, 1.5, 1.2])))
    B.add(cloth(lambda u, v: ((.16 + .07 * v) * math.cos(6.283 * u), (.13 + .07 * v) * math.sin(6.283 * u), .92 - .42 * v), 14, 4, tatter=.7, seed=3).paint(rag, CLOTH, lambda v: {'hips': .5, 'legU.L' if v[0] > 0 else 'legU.R': .5} if v[2] < .75 else {'hips': 1}))
    B.add(tube([(.15 * math.cos(a), .13 * math.sin(a), .93 + .02 * math.sin(3 * a)) for a in [i * .6283 for i in range(11)]], [.018] * 11, seg=5, sub=1).paint('#8a7550', CLOTH, 'hips'))
    limb(B, 'armU.L', 'armL.L', J['sh'], J['el'], J['wr'], [.058, .045, .036, .04, .026], seg=7, col=skin, mat=FLESH)
    B.both(cloth(lambda u, v: tuple(np.array(J['sh']) * (1 - v * .5) + np.array(J['el']) * v * .5 + np.array([(.07 + .02 * v) * math.cos(6.283 * u), (.075 + .02 * v) * math.sin(6.283 * u), 0])), 8, 3, tatter=.6, seed=6).paint(rag, CLOTH, 'armU.L'))
    B.both(tube([J['wr'], J['ha'], (J['ha'][0], J['ha'][1] - .05, J['ha'][2] - .05)], [.032, (.04, .045), .015], seg=6, sub=1).paint(skin, FLESH, 'hand.L'))
    h = (-J['ha'][0], J['ha'][1], J['ha'][2])
    for w in (lathe([(.018, -.18), (.02, .0), (.018, .40)], seg=6).paint('#4d3a28', WOOD, 'weapon'),
              blade([(.30, .035, .012, .02), (.38, .075, .015, .055), (.50, .070, .014, .05), (.54, .085, .014, .07), (.70, .080, .010, .085), (.76, .012, .004, .15)]).rough(.008, 14).paint('#5c5049', METAL, 'weapon')): B.add(w.rot(90, 0, 0).move(*h))
    bones = human_bones(J)
    st = {'spine': (18, 0, 0), 'chest': (24, 0, 6), 'head': (-34, 6, 0), 'armU.L': L(-34, 12), 'armL.L': (-44, 0, 0), 'armU.R': Rr(-6, 14), 'armL.R': (-18, 0, 0), 'hips': (6, 0, 0, 0, 0, -.04), 'legU.L': L(-10, 4), 'legU.R': Rr(-6, 6), 'legL.L': (16, 0, 0), 'legL.R': (18, 0, 0)}
    C = {'move': gait(26, 30, 44, 14, .025, 26, 40, stoop=36, sway=9, armR=(Rr(-8, 16), (-20, 0, 0), (20, 0, 0)), armL=(L(-46, 14), (-52, 0, 0))),
         'attack': [(1, st), (9, hold(st, chest=(-14, 0, -26), spine=(-6, 0, 0), armU_R=Rr(-160, 30), armL_R=(-60, 0, 0), armU_L=L(-60, 20), weapon=(95, 0, 0))), (13, hold(st, chest=(44, 0, 24), spine=(30, 0, 8), armU_R=Rr(-50, -14), armL_R=(-8, 0, 0), armU_L=L(20, 30), weapon=(30, 0, 0))), (24, st)],
         'death': dead_fall(st, low=.74)}
    return B, bones, C, 'enemies/levy.glb', {}


def skeleton():
    """Pike Skeleton: thin verticals, kettle helm, a pike twice its height."""
    B = Body(); J = joints(1.85, sh=.23, hip=.10); bn, bn2 = '#c9bb95', '#a8976f'
    limb(B, 'legU.L', 'legL.L', J['hp'], J['kn'], J['an'], [(.045, .045), .026, .044, .028, .034], seg=6, col=bn, mat=BONE, bend=.02)
    B.both(tube([(J['an'][0], .06, .04), (J['an'][0], -.04, .05), (J['an'][0] + .02, -.19, .02)], [.026, .034, (.04, .012)], seg=6, sub=1).paint(bn2, BONE, 'foot.L'))
    B.add(tube([(-.13, .0, .99), (-.07, .02, .93), (0, .03, .92), (.07, .02, .93), (.13, .0, .99)], [(.035, .05), (.05, .04), (.045, .04), (.05, .04), (.035, .05)], seg=7).paint(bn, BONE, 'hips'))
    for i in range(7): B.add(tube([(0, .035, .95 + i * .085), (0, .04, 1.0 + i * .085)], [(.034, .036), (.024, .026)], seg=6, sub=1).paint(bn2, BONE, 'spine' if i < 4 else 'chest'))
    for i in range(6):
        z = 1.50 - i * .062; w = .125 + .045 * math.sin((i + 1) / 6.5 * math.pi)
        B.both(tube([(.015, .06, z + .02), (w * .8, .05, z + .012), (w, -.03, z - .02), (w * .62, -.105, z - .045), (.02, -.118, z - .035)], [.014, .017, .017, .015, .012], seg=5, sub=2).paint(bn, BONE, 'chest'))
    B.add(tube([(0, -.115, 1.50), (0, -.125, 1.36), (0, -.115, 1.25)], [(.026, .012), (.022, .012), (.012, .01)], seg=6, sub=1).paint(bn, BONE, 'chest'))
    B.both(tube([(.02, -.10, 1.50), (.12, -.05, 1.535), (.23, .01, 1.515)], [.016, .017, .024], seg=5).paint(bn, BONE, 'chest'))
    limb(B, 'armU.L', 'armL.L', J['sh'], J['el'], J['wr'], [.036, .022, .032, .022, .026], seg=6, col=bn, mat=BONE, bend=.02)
    B.both(tube([J['wr'], J['ha'], (J['ha'][0], J['ha'][1] - .05, J['ha'][2] - .04)], [.024, (.036, .042), .014], seg=6, sub=1).paint(bn2, BONE, 'hand.L'))
    B.add(tube([(0, .02, 1.52), (0, .0, 1.62)], [.026, .024], seg=6, sub=1).paint(bn2, BONE, 'neck'))
    z = J['head'][2]
    B.add(tube([(0, -.06, z - .0), (0, -.035, z + .05), (0, 0, z + .12), (0, .012, z + .19), (0, .01, z + .23)], [(.05, .05), (.074, .085), (.092, .112), (.078, .095), (.02, .03)], seg=10).paint(bn, BONE, 'head'))
    B.add(tube([(0, -.085, z - .055), (0, -.07, z - .01)], [(.034, .026), (.056, .046)], seg=7, sub=1).paint(bn2, BONE, 'head'))
    B.both(rock(.028, 3, 1, 1).move(.035, -.095, z + .068).paint('#0d0b0a', BONE, 'head', wear=0)); B.both(rock(.013, 4, 1, 1).move(.035, -.122, z + .068).paint('#ff6a3c', GLOW, 'head'))
    B.add(lathe([(.195, z + .115), (.20, z + .13), (.125, z + .155), (.115, z + .21), (.07, z + .265), (.01, z + .28)], seg=14).rot(-6, 5, 0, at=(0, 0, z + .15)).paint('#6b6258', METAL, 'head'))
    B.add(cloth(lambda u, v: (-.17 + .34 * u, -.13 - .02 * v - .03 * math.sin(u * 3.14), 1.42 - .72 * v), 8, 7, tatter=.6, seed=8, folds=.02).paint('#5a2a2a', CLOTH, chain_weight(['chest', 'spine', 'hips'], [1.5, 1.33, 1.1, .8])))
    B.add(cloth(lambda u, v: (.18 - .36 * u, .11 + .05 * v, 1.50 - .55 * v), 8, 5, tatter=.7, seed=5, folds=.02).paint('#4a2424', CLOTH, 'chest'))
    B.add(shell([(-.24, .01, 1.60), (-.29, .01, 1.52), (-.34, .01, 1.42)], [(.05, .06), (.095, .10), (.105, .115)], 60, 300, seg=8, thick=.018).paint('#6b6258', METAL, 'armU.R'))
    h = (-J['ha'][0], J['ha'][1], J['ha'][2])
    for w in (tube([(0, 0, -1.1), (.008, 0, 0), (0, 0, 1.35)], [.017, .019, .016], seg=6).paint('#4d3a28', WOOD, 'weapon'),
              blade([(1.28, .03, .014), (1.36, .055, .016), (1.66, .032, .010), (1.86, .002, .002)]).paint('#8d8478', METAL, 'weapon'),
              horn([(0, 0, 1.33), (.12, 0, 1.40), (.15, 0, 1.55)], .022, seg=5).paint('#8d8478', METAL, 'weapon'),
              cloth(lambda u, v: (.02 + .10 * v, .03 * u, 1.26 - .34 * v - .1 * u), 3, 4, tatter=.7, seed=2).paint('#7a2028', CLOTH, 'weapon')): B.add(w.rot(90, 0, 0).move(*h))
    bones = human_bones(J)
    g = {'hips': (2, 0, -26, 0, 0, -.05), 'spine': (4, 0, 6), 'chest': (6, 0, 8), 'head': (-6, 0, 12), 'armU.R': Rr(18, 18), 'armL.R': (-78, 0, 0), 'weapon': (44, 0, 10), 'armU.L': L(-52, -14), 'armL.L': (-46, 0, 0), 'legU.L': L(-24, 6), 'legL.L': (26, 0, 0), 'legU.R': Rr(16, 8), 'legL.R': (18, 0, 0)}
    C = {'move': gait(24, 32, 46, 6, .022, 0, 0, sway=5, armR=(Rr(18, 18), (-78, 0, 0), (44, 0, 6)), armL=(L(-50, -14), (-48, 0, 0)), twist=8),
         'attack': [(1, g), (12, hold(g, chest=(-4, 0, -26), spine=(0, 0, -12), armU_R=Rr(46, 24), armL_R=(-96, 0, 0), weapon=(38, 0, 26), armU_L=L(-66, -6))), (16, hold(g, chest=(18, 0, 34), spine=(12, 0, 16), armU_R=Rr(-52, 4), armL_R=(-22, 0, 0), weapon=(60, 0, -26), armU_L=L(-40, 10), hips=(8, 0, -10, 0, -.22, -.12), legU_L=L(-48, 6), legL_L=(48, 0, 0), legU_R=Rr(34, 8))), (28, g)],
         'death': [(1, g), (6, hold(g, chest=(-34, 10, 0), head=(-50, 0, 30), hips=(-6, 0, 0, 0, .05, -.15))), (14, hold(g, hips=(20, 0, 20, 0, 0, -.62), legU_L=L(-88, 24), legU_R=Rr(-76, 30), legL_L=(130, 0, 0), legL_R=(126, 0, 0), chest=(30, 0, 0), head=(50, 20, 0), armU_L=L(-10, 60), armU_R=Rr(10, 60))), (24, hold(g, hips=(70, 0, 34, 0, -.2, -.90), legU_L=L(-70, 40), legU_R=Rr(-40, 46), legL_L=(120, 0, 0), legL_R=(110, 0, 0), chest=(26, 0, 0), head=(30, 40, 0), armU_L=L(-60, 80), armU_R=Rr(-20, 80)))]}
    return B, bones, C, 'enemies/skeleton.glb', {}


def knight():
    """Cursed Knight: a wide block behind a tower shield; roots grow through the plate."""
    B = Body(); J = joints(2.15, sh=.33, hip=.16); s = 2.15 / 1.9; st, dk, moss = '#5f6670', '#33363d', '#4c5535'
    m = lambda a, b, t: tuple(J[a][i] + (J[b][i] - J[a][i]) * t for i in range(3))
    limb(B, 'legU.L', 'legL.L', J['hp'], J['kn'], J['an'], [.15, .14, .11, .115, .085], seg=8, col=dk, mat=METAL)
    B.both(shell([m('kn', 'an', .0), m('kn', 'an', .5), m('kn', 'an', 1)], [(.13, .15), (.135, .15), (.12, .14)], -175, -5, seg=7, thick=.03, ridge=.12).paint(st, METAL, 'legL.L'))
    B.both(shell([m('hp', 'kn', .1), m('hp', 'kn', .8)], [(.19, .19), (.16, .17)], -180, 40, seg=7, thick=.028).paint(st, METAL, 'legU.L'))
    f = J['an']; B.both(tube([(f[0], .09, .07), (f[0], -.06, .09), (f[0], -.24, .03)], [(.08, .08), (.10, .10), (.05, .03)], seg=8).paint(dk, METAL, 'foot.L'))
    B.add(tube([(0, 0, 1.0), (0, 0, 1.18), (0, 0, 1.36), (0, .01, 1.62), (0, .02, 1.80)], [(.21, .17), (.23, .19), (.21, .175), (.31, .235), (.18, .15)], seg=14, sq=2.6).paint(dk, METAL, chain_weight(['hips', 'spine', 'chest'], [1.0, 1.25, 1.45, 1.9])))
    B.add(shell([(0, 0, 1.36), (0, -.01, 1.55), (0, 0, 1.76)], [(.25, .22), (.335, .275), (.25, .20)], -182, 2, seg=12, thick=.035, sq=2.5, ridge=.08).rough(.012, 6).paint(st, METAL, 'chest'))
    for i in range(3): B.add(shell([(0, 0, 1.36 - i * .10), (0, 0, 1.22 - i * .10)], [(.245 + .02 * i, .21 + .02 * i), (.285 + .03 * i, .245 + .025 * i)], -205, 25, seg=14, thick=.026, sub=1, sq=2.5).paint(st if i % 2 else dk, METAL, 'spine' if i == 0 else 'hips'))
    B.add(cloth(lambda u, v: ((.27 + .08 * v) * math.cos(6.283 * u), (.23 + .08 * v) * math.sin(6.283 * u), 1.12 - .52 * v), 18, 5, tatter=.6, seed=13).paint('#39402f', CLOTH, lambda v: {'hips': .55, 'legU.L' if v[0] > 0 else 'legU.R': .45} if v[2] < .95 else {'hips': 1}))
    limb(B, 'armU.L', 'armL.L', J['sh'], J['el'], J['wr'], [.11, .105, .085, .095, .07], seg=8, col=dk, mat=METAL)
    B.both(tube([(J['sh'][0] - .10, .01, J['sh'][2] + .10), (J['sh'][0] + .02, .01, J['sh'][2] + .10), (J['sh'][0] + .13, .01, J['sh'][2] + .0), (J['sh'][0] + .16, .01, J['sh'][2] - .13)], [(.06, .12), (.13, .19), (.13, .20), (.05, .16)], seg=10, ref=(0, 0, 1)).rough(.014, 7, 4).paint(st, METAL, 'armU.L'))
    for i in range(3): B.both(horn([(J['sh'][0] + .02 + .05 * i, .06 - .08 * i, J['sh'][2] + .17 - .03 * i), (J['sh'][0] + .06 + .07 * i, .08 - .10 * i, J['sh'][2] + .30 - .03 * i)], .028, seg=5, sub=1).paint('#8b8368', BONE, 'armU.L'))
    e = lambda t: tuple(J['el'][i] + (J['wr'][i] - J['el'][i]) * t for i in range(3))
    B.both(shell([e(0), e(1)], [(.12, .12), (.10, .10)], -190, 165, seg=8, thick=.028, sub=1).paint(st, METAL, 'armL.L'))
    B.both(tube([J['wr'], J['ha'], (J['ha'][0], J['ha'][1] - .06, J['ha'][2] - .05)], [.07, (.075, .08), .04], seg=7, sub=1).paint(dk, METAL, 'hand.L'))
    z = J['head'][2]
    B.add(tube([(0, -.01, z - .10), (0, -.01, z + .04), (0, 0, z + .20), (0, 0, z + .27), (0, 0, z + .30)], [(.14, .15), (.145, .17), (.135, .155), (.09, .11), (.02, .02)], seg=10, sq=2.8, sub=1).paint(st, METAL, 'head'))
    B.add(tube([(-.085, -.155, z + .115), (0, -.178, z + .115), (.085, -.155, z + .115)], [(.012, .012)] * 3, seg=5, sub=2).paint('#ff4a34', GLOW, 'head'))
    B.add(tube([(0, -.185, z + .27), (0, -.195, z + .12), (0, -.18, z - .08)], [(.016, .02), (.020, .022), (.014, .014)], seg=5, sub=1).paint(dk, METAL, 'head'))
    for i, (x, dx) in enumerate(((-.07, -.16), (.0, .02), (.08, .20))): B.add(horn([(x, .02, z + .25), (x + dx * .5, .05, z + .40), (x + dx, .02, z + .50 + .05 * i)], .030, seg=5, sub=2).rough(.01, 12, i).paint('#5b4c38', WOOD, 'head'))
    B.add(horn([(.1, -.2, 1.3), (.2, -.27, 1.5), (.12, -.29, 1.68), (-.05, -.24, 1.78), (-.18, -.16, 1.90)], .035, seg=5, sub=3).paint(moss, WOOD, 'chest'))
    # tower shield, left forearm
    def sh(u, v): x = (u - .5) * .78 * (1 - .55 * max(0, v - .55) ** 1.4); return (x, -.16 + .55 * (u - .5) ** 2, .62 - 1.32 * v)
    c = (J['wr'][0] + .02, J['wr'][1] - .14, J['wr'][2])
    B.add(thicken([[sh(i / 9, j / 9) for i in range(10)] for j in range(10)], .045).rough(.012, 5, 7).move(*c).paint('#4a5058', METAL, 'hand.L'))
    B.add(tube([(0, -.20, .62), (0, -.215, 0), (0, -.20, -.68)], [(.035, .03), (.045, .035), (.012, .012)], seg=6, sub=2).move(*c).paint('#8a7a52', METAL, 'hand.L')); B.add(lathe([(.11, 0), (.09, .04), (.03, .07), (.005, .12)], seg=9).rot(90).move(c[0], c[1] - .17, c[2] + .10).paint('#8a7a52', METAL, 'hand.L'))
    h = (-J['ha'][0], J['ha'][1], J['ha'][2])
    for w in (lathe([(.03, -.20), (.022, -.16), (.024, .75), (.03, .80)], seg=7).paint('#3d3026', WOOD, 'weapon'), lathe([(.03, .72), (.085, .78), (.10, .90), (.085, 1.02), (.02, 1.08), (.004, 1.2)], seg=8).paint(st, METAL, 'weapon')): B.add(w.rot(90).move(*h))
    for i in range(7): a = i * 6.283 / 7; B.add(horn([(.08 * math.cos(a), .08 * math.sin(a), .9), (.19 * math.cos(a), .19 * math.sin(a), .92)], .035, seg=5, sub=1).rot(90).move(*h).paint('#8a8f98', METAL, 'weapon'))
    bones = human_bones(J)
    aL = (L(-38, 2, 14), (-52, 0, 0)); g = {'hips': (3, 0, -14, 0, 0, -.06), 'spine': (4, 0, 4), 'chest': (4, 0, 6), 'armU.L': aL[0], 'armL.L': aL[1], 'hand.L': (88, 0, 0), 'armU.R': Rr(10, 20), 'armL.R': (-40, 0, 0), 'weapon': (30, 0, 0), 'legU.L': L(-16, 6), 'legL.L': (20, 0, 0), 'legU.R': Rr(12, 8), 'legL.R': (18, 0, 0)}
    mv = gait(34, 24, 34, 6, .03, 0, 0, sway=6, armR=(Rr(10, 20), (-40, 0, 0), (30, 0, 0)), armL=aL, twist=6, extra=lambda ph: {'hand.L': (88, 0, 0)})
    C = {'move': mv, 'attack': [(1, g), (17, hold(g, chest=(-18, 0, -34), spine=(-8, 0, -14), armU_R=Rr(-168, 26), armL_R=(-56, 0, 0), weapon=(100, 0, 0), armU_L=L(-10, 30, 0))), (22, hold(g, chest=(34, 0, 30), spine=(24, 0, 12), armU_R=Rr(-58, -8), armL_R=(-6, 0, 0), weapon=(34, 0, 0), armU_L=L(10, 40), hips=(10, 0, 0, 0, -.12, -.16), legU_L=L(-40, 6), legL_L=(46, 0, 0))), (31, hold(g, chest=(26, 0, 22), spine=(18, 0, 8), armU_R=Rr(-50, 0), weapon=(34, 0, 0))), (42, g)],
         'death': dead_fall(g, 32, -1, .92)}
    return B, bones, C, 'enemies/knight.glb', {}


def chanter():
    """Hollow Chanter: a floating bell of robes with too many hands and an open ribcage lantern."""
    B = Body(); robe, gold = '#2e2a44', '#a8853e'
    def rb(u, v):
        r = .13 + .40 * v ** 1.25 + .035 * math.sin(u * 6.283 * 7) * v; return (r * math.cos(6.283 * u), .02 + r * .9 * math.sin(6.283 * u) + .10 * v * v, 1.52 - 1.28 * v)
    B.add(cloth(rb, 28, 10, tatter=.42, seed=21).paint(lambda p, n: hexc(robe) * (.55 + .7 * max(0, p[2] - .2)), CLOTH, chain_weight(['chest', 'robe1', 'robe2', 'robe3'], [1.55, 1.25, .95, .6, .2])))
    B.add(tube([(0, 0, 1.0), (0, 0, 1.3), (0, .02, 1.55)], [(.18, .15), (.17, .14), (.08, .08)], seg=10).paint('#191626', CLOTH, 'chest'))
    B.add(shell([(0, .01, 1.66), (0, .01, 1.58), (0, .02, 1.42)], [(.10, .10), (.20, .17), (.34, .27)], -240, 60, seg=16, thick=.03).paint('#3d3560', CLOTH, 'chest'))
    B.add(tube([(.34 * math.cos(a), .02 + .27 * math.sin(a), 1.42) for a in [i * 6.283 / 16 for i in range(17)]], [.017] * 17, seg=5, sub=1).paint(gold, METAL, 'chest'))
    # hood: a deep empty cowl with a halo of nails
    B.add(shell([(0, .05, 1.98), (0, .02, 1.90), (0, -.02, 1.76), (0, .0, 1.60)], [(.02, .03), (.12, .15), (.155, .19), (.15, .15)], -58, 238, seg=14, thick=.035).paint(robe, CLOTH, 'head'))
    B.add(tube([(0, .01, 1.62), (0, -.01, 1.75), (0, .03, 1.90)], [(.10, .10), (.115, .11), (.05, .05)], seg=8).paint('#07060c', CLOTH, 'head', wear=0))
    for x, z in ((-.045, 1.77), (.045, 1.77), (0, 1.82)): B.add(rock(.018, 2, 1.3, 1).move(x, -.13, z).paint('#c56bff', GLOW, 'head'))
    for i in range(11):
        a = R(-20 + 22 * i); B.add(horn([(.24 * math.cos(a), .13, 1.80 + .24 * math.sin(a)), ((.36 + .06 * (i % 2)) * math.cos(a), .15, 1.80 + (.36 + .06 * (i % 2)) * math.sin(a))], .014, seg=4, sub=1).paint(gold, METAL, 'halo'))
    B.add(tube([(.25 * math.cos(a), .13, 1.80 + .25 * math.sin(a)) for a in [i * 6.283 / 20 for i in range(21)]], [.016] * 21, seg=5, sub=1).paint(gold, METAL, 'halo', wear=.8))
    # two pairs of thin arms
    for k, (sx, z0, ex, ez, wx, wy, wz, up, lo) in enumerate(((.22, 1.50, .42, 1.30, .50, -.25, 1.50, 'armU.L', 'armL.L'), (.17, 1.34, .30, 1.10, .22, -.34, 1.08, 'arm2.L', 'arm2.L'))):
        a, b, c = (sx, .02, z0), (ex, -.03, ez), (wx, wy, wz)
        B.both(tube([a, b, c], [.04, .032, .02], seg=6, sub=3).paint('#8f8aa0', FLESH, joint_weight(up, lo, b, np.array(c) - np.array(a), .06) if up != lo else up))
        if k == 0: B.both(cloth(lambda u, v, a=a, b=b: tuple(np.array(a) * (1 - v) + np.array(b) * v + np.array([0, (.05 + .05 * v) * math.cos(6.283 * u), (.05 + .09 * v) * math.sin(6.283 * u) - .10 * v * (math.sin(6.283 * u) < 0)])), 10, 4, tatter=.4, seed=4).paint(robe, CLOTH, 'armU.L'))
        for f in range(4): B.both(horn([c, (c[0] + .02 * (f - 1.5), c[1] - .06, c[2] + .05), (c[0] + .045 * (f - 1.5), c[1] - .10, c[2] + .14)], .012, seg=4, sub=1).paint('#a39db5', FLESH, lo))
    # lantern in the chest
    B.add(rock(.075, 5, 1.2, 1).move(0, -.20, 1.22).paint('#a24dff', GLOW, 'chest'))
    for i in range(6): a = R(-150 + 24 * i); B.add(tube([(.03 * math.cos(a), -.18 + .03 * math.sin(a), 1.36), (.115 * math.cos(a), -.17 + .115 * math.sin(a), 1.22), (.03 * math.cos(a), -.18 + .03 * math.sin(a), 1.07)], [.010, .012, .010], seg=4, sub=2).paint(gold, METAL, 'chest'))
    bones = {'root': ((0, 0, 0), (0, 0, .2), None), 'hips': ((0, 0, 1.0), (0, 0, 1.2), 'root'), 'chest': ((0, 0, 1.2), (0, 0, 1.55), 'hips'), 'head': ((0, 0, 1.6), (0, 0, 1.95), 'chest'), 'halo': ((0, .13, 1.80), (0, .13, 2.1), 'head'),
             'robe1': ((0, 0, 1.25), (0, 0, .95), 'chest'), 'robe2': ((0, 0, .95), (0, 0, .6), 'robe1'), 'robe3': ((0, 0, .6), (0, 0, .2), 'robe2')}
    for s, m in (('.L', 1), ('.R', -1)):
        bones['armU' + s] = ((.22 * m, .02, 1.50), (.42 * m, -.03, 1.30), 'chest'); bones['armL' + s] = ((.42 * m, -.03, 1.30), (.50 * m, -.25, 1.50), 'armU' + s); bones['arm2' + s] = ((.17 * m, .02, 1.34), (.22 * m, -.34, 1.08), 'chest')
    def fl(ph, lean=10):
        s, c = math.sin(ph * 6.283), math.cos(ph * 6.283)
        return {'hips': (lean, 0, 3 * s, 0, 0, .12 + .06 * s), 'robe1': (6 + 4 * c, 3 * s, 0), 'robe2': (8 + 6 * s, 4 * c, 0), 'robe3': (10 + 8 * s, -5 * s, 0), 'armU.L': L(0, 6 * s), 'armU.R': Rr(0, 6 * s), 'arm2.L': (8 * c, 0, 0), 'arm2.R': (-8 * c, 0, 0), 'head': (-lean * .6 + 4 * s, 4 * c, 0), 'halo': (0, 90 * ph, 0)}
    C = {'move': [(1 + round(40 * i / 4), fl(i / 4)) for i in range(5)],
         'attack': [(1, fl(0, 4)), (14, hold(fl(.25, -14), armU_L=L(-60, 50), armU_R=Rr(-60, 50), arm2_L=L(-50, 30), arm2_R=Rr(-50, 30), head=(-16, 0, 0), halo=(0, 130, 0))), (19, hold(fl(.3, 20), armU_L=L(20, -20), armU_R=Rr(20, -20), arm2_L=L(10, -20), arm2_R=Rr(10, -20), head=(10, 0, 0), halo=(0, 170, 0))), (32, fl(0, 4))],
         'death': [(1, fl(0, 0)), (8, hold(fl(.25, -26), armU_L=L(-90, 70), armU_R=Rr(-90, 70), head=(-40, 0, 0))), (26, {'hips': (30, 0, 40, 0, 0, -.95), 'chest': (30, 0, 0), 'head': (50, 0, 0), 'robe1': (-50, 0, 0), 'robe2': (-60, 0, 0), 'robe3': (-40, 0, 0), 'armU.L': L(0, 40), 'armU.R': Rr(0, 40), 'halo': (0, 200, 0)})]}
    return B, bones, C, 'enemies/chanter.glb', {}


def hound():
    """Gravehound: a low wedge of muscle with a split skull and a mane of grave-stakes."""
    B = Body(); fl, dk, bn = '#4b3f42', '#2c2528', '#c4b48e'
    B.add(tube([(0, .62, .72), (0, .45, .78), (0, .15, .74), (0, -.18, .82), (0, -.42, .90), (0, -.58, .98)], [(.07, .08), (.135, .16), (.115, .13), (.19, .24), (.17, .21), (.10, .12)], seg=11).rough(.022, 6, 3).paint(fl, FLESH, chain_weight(['hips', 'spine', 'chest'], [.7, .3, -.05, -.6], axis=1)))
    for i in range(5): B.both(tube([(.02, -.30 + .10 * i, 1.02 - .03 * i), (.17, -.30 + .10 * i, .86 - .02 * i), (.09, -.31 + .10 * i, .62)], [.014, .019, .010], seg=5).paint(bn, BONE, 'chest' if i < 3 else 'spine'))
    B.add(tube([(0, -.52, .96), (0, -.70, 1.06), (0, -.82, 1.06)], [(.10, .13), (.085, .11), (.08, .09)], seg=9).paint(dk, FLESH, chain_weight(['chest', 'neck'], [-.4, -.62, -.9], axis=1)))
    B.add(tube([(0, -.74, 1.10), (0, -.86, 1.12), (0, -1.02, 1.05), (0, -1.20, .99)], [(.07, .07), (.10, .085), (.065, .05), (.030, .02)], seg=9).paint(bn, BONE, 'head'))
    B.add(tube([(0, -.80, 1.01), (0, -.98, .93), (0, -1.14, .90)], [(.075, .035), (.05, .025), (.02, .014)], seg=8).paint('#a3916a', BONE, 'jaw'))
    for i in range(5): B.both(horn([(.055 - .007 * i, -.93 - .055 * i, 1.03 - .008 * i), (.056 - .007 * i, -.94 - .055 * i, .955)], .011, seg=4, sub=1).paint('#e8dcb8', BONE, 'head'))
    B.both(rock(.020, 1, 1, 1).move(.068, -.935, 1.115).paint('#ff5230', GLOW, 'head'))
    B.both(horn([(.06, -.78, 1.15), (.13, -.66, 1.25), (.12, -.50, 1.30)], .035, seg=6).paint(bn, BONE, 'head'))
    for i in range(8): y = -.52 + .13 * i; B.add(horn([(.03 * (-1) ** i, y, .98 - .03 * i), (.07 * (-1) ** i, y + .09, 1.22 - .05 * i), (.06 * (-1) ** i, y + .19, 1.33 - .07 * i)], .026, seg=5, sub=1).paint('#5a4a3a', WOOD, 'chest' if i < 4 else 'spine' if i < 6 else 'hips'))
    B.add(tube([(0, .60, .74), (0, .80, .80), (0, 1.02, .70), (0, 1.18, .74)], [.05, .032, .022, .006], seg=6).paint(dk, FLESH, chain_weight(['hips', 'tail'], [.5, .7, 1.2], axis=1)))
    bones = {'root': ((0, 0, 0), (0, 0, .2), None), 'hips': ((0, .5, .76), (0, .2, .76), 'root'), 'spine': ((0, .2, .76), (0, -.1, .8), 'hips'), 'chest': ((0, -.1, .8), (0, -.5, .92), 'spine'), 'neck': ((0, -.55, .97), (0, -.78, 1.08), 'chest'), 'head': ((0, -.78, 1.08), (0, -1.1, 1.05), 'neck'), 'jaw': ((0, -.80, 1.03), (0, -1.1, .92), 'head'), 'tail': ((0, .62, .75), (0, 1.1, .72), 'hips')}
    for nm, y, z, par, off in (('F', -.38, .80, 'chest', -.02), ('B', .46, .74, 'hips', .10)):
        a, b, c, d = (.14, y, z), (.17, y + off * 1.0 + (.06 if nm == 'F' else -.12), z * .55), (.17, y + off + (.0 if nm == 'F' else .08), .13), (.17, y - .13 + off, .03)
        up, lo = f'leg{nm}U.L', f'leg{nm}L.L'
        B.both(tube([a, tuple((np.array(a) + b) / 2), b, tuple((np.array(b) + c) / 2), c, d], [(.085, .12), (.075, .10), .048, .034, .036, (.045, .02)], seg=7).paint(fl, FLESH, joint_weight(up, lo, b, (0, 0, -1), .05)))
        for t in (-1, 0, 1): B.both(horn([(d[0] + .025 * t, d[1] + .01, .04), (d[0] + .035 * t, d[1] - .07, .01)], .013, seg=4, sub=1).paint(bn, BONE, lo))
        for s, m in (('.L', 1), ('.R', -1)): bones[f'leg{nm}U{s}'] = ((a[0] * m, a[1], a[2]), (b[0] * m, b[1], b[2]), par); bones[f'leg{nm}L{s}'] = ((b[0] * m, b[1], b[2]), (c[0] * m, c[1], c[2]), f'leg{nm}U{s}')
    def gal(ph):
        s = lambda o: math.sin((ph + o) * 6.283)
        return {'hips': (10 * s(0), 0, 0, 0, 0, .05 * s(.1)), 'spine': (-14 * s(0), 0, 0), 'chest': (-8 * s(.05), 0, 0), 'neck': (8 * s(.1), 0, 0), 'head': (-4 * s(.1), 0, 0), 'jaw': (14 + 8 * s(.2), 0, 0), 'tail': (24 * s(.3), 0, 12 * s(.1)),
                'legFU.L': (-46 * s(.0), 0, 0), 'legFU.R': (-46 * s(.12), 0, 0), 'legFL.L': (-24 - 24 * s(.3), 0, 0), 'legFL.R': (-24 - 24 * s(.42), 0, 0), 'legBU.L': (46 * s(.06), 0, 0), 'legBU.R': (46 * s(-.06), 0, 0), 'legBL.L': (16 + 26 * s(.3), 0, 0), 'legBL.R': (16 + 26 * s(.2), 0, 0)}
    cr = {'hips': (-6, 0, 0, 0, .08, -.10), 'chest': (12, 0, 0), 'neck': (-10, 0, 0), 'legFU.L': (-24, 0, 0), 'legFU.R': (-24, 0, 0), 'legFL.L': (40, 0, 0), 'legFL.R': (40, 0, 0), 'legBU.L': (-34, 0, 0), 'legBU.R': (-34, 0, 0), 'legBL.L': (44, 0, 0), 'legBL.R': (44, 0, 0), 'jaw': (10, 0, 0), 'tail': (-20, 0, 0)}
    C = {'move': [(1 + round(14 * i / 8), gal(i / 8)) for i in range(9)],
         'attack': [(1, gal(0)), (9, cr), (14, {'hips': (12, 0, 0, 0, -.2, .26), 'spine': (-10, 0, 0), 'neck': (-14, 0, 0), 'jaw': (44, 0, 0), 'legFU.L': (-78, 0, 0), 'legFU.R': (-70, 0, 0), 'legBU.L': (56, 0, 0), 'legBU.R': (50, 0, 0), 'tail': (30, 0, 0)}), (20, {'chest': (14, 0, 0), 'neck': (22, 0, 0), 'jaw': (0, 0, 0), 'hips': (0, 0, 0, 0, 0, -.05), 'legFU.L': (-20, 0, 0), 'legFU.R': (-10, 0, 0)}), (26, gal(0))],
         'death': [(1, gal(0)), (6, {'hips': (0, 30, 0, 0, 0, .12), 'neck': (-40, 0, 0), 'jaw': (50, 0, 0)}), (18, {'hips': (0, 92, 20, 0, 0, -.58), 'neck': (-20, 0, 0), 'jaw': (34, 0, 0), 'legFU.L': (-30, 0, 0), 'legFU.R': (20, 0, 0), 'legBU.L': (20, 0, 0), 'legBU.R': (-20, 0, 0), 'tail': (0, 0, 20)})]}
    return B, bones, C, 'enemies/hound.glb', {}


def gloamwing():
    """Gloamwing: a crescent of torn wing around a lamprey head."""
    B = Body(); sk, mb = '#5a4a55', '#6e3340'
    B.add(tube([(0, .55, 1.62), (0, .35, 1.66), (0, .05, 1.74), (0, -.22, 1.78), (0, -.42, 1.76), (0, -.52, 1.75)], [.012, .05, (.115, .12), (.14, .14), (.115, .115), (.09, .09)], seg=10).rough(.02, 8, 2).paint(sk, FLESH, chain_weight(['body', 'head'], [.6, -.2, -.6], axis=1)))
    for i in range(10): a = i * 6.283 / 10; B.add(horn([(.075 * math.cos(a), -.51, 1.75 + .075 * math.sin(a)), (.10 * math.cos(a), -.60, 1.75 + .10 * math.sin(a)), (.045 * math.cos(a), -.66, 1.75 + .045 * math.sin(a))], .018, seg=4).paint('#e0d3b0', BONE, 'head'))
    B.add(rock(.06, 2, 1, 1).move(0, -.50, 1.75).paint('#ff5a30', GLOW, 'head'))
    for x in (.075, .11): B.both(rock(.018, 1, 1, 1).move(x, -.36, 1.85 - (x - .075)).paint('#ffb060', GLOW, 'head'))
    tip = [(.12, -.08, 1.80), (.55, -.30, 2.02), (1.15, -.22, 1.92), (1.55, .10, 1.72)]
    B.both(tube(tip, [.045, .032, .024, .008], seg=6, sub=3).paint(sk, FLESH, chain_weight(['wing1.L', 'wing2.L'], [.1, .6, 1.6], axis=0)))
    ends = [(.10, .30, 1.66), (.42, .55, 1.62), (.80, .62, 1.60), (1.18, .52, 1.60), (1.55, .10, 1.72)]
    for i, (s, e) in enumerate(zip([(.55, -.30, 2.02)] * 2 + [(1.0, -.25, 1.95)] * 2, ends[1:])): B.both(horn([s, tuple((np.array(s) + e) / 2 + np.array([0, 0, .05])), e], .016, seg=4).paint(sk, FLESH, chain_weight(['wing1.L', 'wing2.L'], [.1, .6, 1.6], axis=0)))
    def lead(u):
        t = u * 3; i = min(int(t), 2); f = t - i; return np.array(tip[i]) * (1 - f) + np.array(tip[i + 1]) * f
    def trail(u):
        t = u * 4; i = min(int(t), 3); f = t - i; sag = 1 - .22 * math.sin(f * math.pi); return np.array(ends[i]) * (1 - f) + np.array(ends[i + 1]) * f - np.array([0, .14 * math.sin(f * math.pi), 0])
    B.both(cloth(lambda u, v: lead(u) * (1 - v) + trail(u) * v - np.array([0, 0, .05 * math.sin(v * 3.14)]), 18, 6, tatter=.22, seed=17, thick=.01).paint(lambda p, n: hexc(mb) * (1.0 - .35 * min(1, abs(p[0]) / 1.5)), FLESH, chain_weight(['wing1.L', 'wing2.L'], [.1, .6, 1.6], axis=0)))
    for i in range(3): B.add(horn([(.03 * (i - 1), .40, 1.64), (.06 * (i - 1), .75, 1.55), (.10 * (i - 1), 1.05 - .1 * abs(i - 1), 1.60)], .02, seg=4).paint(mb, FLESH, 'body'))
    B.both(horn([(.06, -.02, 1.64), (.10, .08, 1.50), (.08, .02, 1.40)], .025, seg=5).paint(sk, FLESH, 'body'))
    bones = {'root': ((0, 0, 0), (0, 0, .2), None), 'body': ((0, .2, 1.68), (0, -.1, 1.76), 'root'), 'head': ((0, -.2, 1.78), (0, -.5, 1.75), 'body')}
    for s, m in (('.L', 1), ('.R', -1)): bones['wing1' + s] = ((.12 * m, -.08, 1.80), (.6 * m, -.28, 2.0), 'body'); bones['wing2' + s] = ((.6 * m, -.28, 2.0), (1.5 * m, .1, 1.72), 'wing1' + s)
    def fp(ph, k=1):
        s = lambda o: math.sin((ph + o) * 6.283)
        return {'body': (6 * s(.2), 0, 0, 0, 0, -.10 * s(0)), 'head': (-8 * s(.2), 0, 0), 'wing1.L': (0, -42 * s(0) * k, 0), 'wing1.R': (0, 42 * s(0) * k, 0), 'wing2.L': (0, -46 * s(-.16) * k, 0), 'wing2.R': (0, 46 * s(-.16) * k, 0)}
    C = {'move': [(1 + round(16 * i / 8), fp(i / 8)) for i in range(9)],
         'attack': [(1, fp(0)), (8, {'body': (-30, 0, 0, 0, .1, .2), 'wing1.L': (0, -60, 0), 'wing1.R': (0, 60, 0), 'wing2.L': (0, -30, 0), 'wing2.R': (0, 30, 0), 'head': (20, 0, 0)}), (12, {'body': (34, 0, 0, 0, -.1, -.4), 'wing1.L': (0, 20, -40), 'wing1.R': (0, -20, 40), 'wing2.L': (0, 0, -40), 'wing2.R': (0, 0, 40)}), (22, fp(0))],
         'death': [(1, fp(0)), (6, {'body': (-30, 40, 0, 0, 0, -.2), 'wing1.L': (0, -70, 0), 'wing1.R': (0, 70, 0)}), (16, {'body': (20, 160, 40, 0, 0, -1.55), 'wing1.L': (0, 30, 0), 'wing1.R': (0, -10, 0), 'wing2.L': (0, 40, 0), 'wing2.R': (0, -60, 0), 'head': (30, 0, 0)})]}
    return B, bones, C, 'enemies/gloamwing.glb', {}


def brute():
    """Ossuary Brute: a boulder of grave-soil and fused bone, one arm a mausoleum pillar."""
    B = Body(); J = joints(2.9, sh=.62, hip=.30, arm=1.45, head=.2); so, bn, st = '#4a4237', '#bcab84', '#6d747b'
    k = 2.9 / 1.9
    limb(B, 'legU.L', 'legL.L', J['hp'], J['kn'], J['an'], [.26, .25, .19, .21, .17], seg=9, col=so, mat=FLESH, bend=.12)
    B.both(tube([(J['an'][0], .16, .12), (J['an'][0], -.10, .14), (J['an'][0] + .03, -.40, .05)], [(.16, .14), (.20, .17), (.13, .06)], seg=8).rough(.03, 4).paint(so, FLESH, 'foot.L'))
    B.add(tube([(0, .0, 1.38), (0, .02, 1.65), (0, .06, 1.95), (0, .12, 2.30), (0, .10, 2.60), (0, .05, 2.75)], [(.38, .32), (.46, .42), (.50, .46), (.66, .52), (.48, .40), (.15, .15)], seg=16).rough(.07, 3, 9).paint(so, FLESH, chain_weight(['hips', 'spine', 'chest'], [1.3, 1.6, 1.95, 2.7])))
    for i in range(6): z = 2.42 - .13 * i; B.both(tube([(.03, -.40 + .02 * i, z + .05), (.30, -.44 + .02 * i, z + .02), (.56, -.24, z - .03), (.62, .08, z + .04)], [.03, .042, .040, .02], seg=6).paint(bn, BONE, 'chest' if i < 3 else 'spine'))
    import random as _r; rr = _r.Random(5)
    for i in range(9):   # skulls pressed into the back and shoulders
        a = rr.uniform(.2, 2.9); z = rr.uniform(1.9, 2.55); x, y = .62 * math.cos(a), .10 + .50 * math.sin(a)
        p = tube([(0, -.05, -.05), (0, -.02, .02), (0, .01, .10), (0, .01, .16)], [(.045, .045), (.075, .085), (.085, .10), (.02, .03)], seg=8, sub=1).scale(1.25).rot(rr.uniform(-40, 40), rr.uniform(-40, 40), math.degrees(a) + 90).move(x, y, z); B.add(p.paint(bn, BONE, 'chest'))
    for i in range(5): B.add(box(.22, .09, .48, .15).rough(.02, 6, i).rot(-28 - 8 * (i % 2), (i - 2) * 16, 0).move((i - 2) * .26, .42, 2.28 + .10 * (2 - abs(i - 2))).paint(st, BONE, 'chest'))
    limb(B, 'armU.L', 'armL.L', J['sh'], J['el'], J['wr'], [.25, .23, .17, .21, .16], seg=9, col=so, mat=FLESH, bend=.12)
    B.both(tube([(J['sh'][0] - .12, .05, J['sh'][2] + .16), (J['sh'][0] + .06, .03, J['sh'][2] + .16), (J['sh'][0] + .24, .02, J['sh'][2] - .06)], [(.12, .16), (.26, .30), (.12, .16)], seg=9, ref=(0, 0, 1)).rough(.05, 4, 3).paint('#5c5445', FLESH, 'armU.L'))
    h = J['ha']; B.add(tube([J['wr'], h, (h[0], h[1] - .12, h[2] - .12)], [.17, (.20, .22), .09], seg=8, sub=1).rough(.03, 6).paint(so, FLESH, 'hand.L'))
    for i in range(4): B.add(horn([(h[0] - .12 + .08 * i, h[1] - .12, h[2] - .10), (h[0] - .13 + .09 * i, h[1] - .24, h[2] - .20), (h[0] - .12 + .08 * i, h[1] - .20, h[2] - .36)], .055, seg=6).paint(bn, BONE, 'hand.L'))
    w = (-J['wr'][0], J['wr'][1], J['wr'][2])
    pl = lathe([(.24, .15), (.24, .02), (.17, -.02), (.165, -.55), (.18, -.62), (.27, -.66), (.27, -.86), (.20, -.90)], seg=10); pl.F = [tuple(reversed(f)) for f in pl.F]
    B.add(pl.rough(.022, 5, 2).move(*w).paint(st, BONE, 'hand.R')); B.add(tube([(w[0] + .24 * math.cos(a), w[1] + .24 * math.sin(a), w[2] + .06 + a * .02 - .3 * (a > 6.2)) for a in [i * .7 for i in range(19)]], [.028] * 19, seg=5, sub=1).paint('#3b3a3a', METAL, 'hand.R'))
    B.add(tube([(0, -.30, 2.42), (0, -.42, 2.52), (0, -.42, 2.66), (0, -.34, 2.78)], [(.10, .08), (.15, .14), (.16, .16), (.05, .06)], seg=9).rough(.02, 6).paint('#8d7f60', BONE, 'head'))
    B.both(rock(.030, 2, .8, 1).move(.06, -.555, 2.60).paint('#ff5a2a', GLOW, 'head')); B.add(tube([(-.09, -.52, 2.50), (0, -.56, 2.48), (.09, -.52, 2.50)], [.012, .02, .012], seg=5).paint('#1a0f0a', FLESH, 'head', wear=0))
    B.add(cloth(lambda u, v: ((.42 + .08 * v) * math.cos(6.283 * u), (.38 + .06 * v) * math.sin(6.283 * u), 1.55 - .62 * v), 18, 5, tatter=.65, seed=31).paint('#3a2f28', CLOTH, lambda v: {'hips': .5, 'legU.L' if v[0] > 0 else 'legU.R': .5} if v[2] < 1.3 else {'hips': 1}))
    bones = human_bones(J); bones['head'] = ((0, -.25, 2.45), (0, -.40, 2.75), 'chest'); del bones['neck']; bones['chest'] = (J['chest'], (0, .05, 2.6), 'spine')
    g = {'hips': (6, 0, 0, 0, 0, -.10), 'spine': (12, 0, 0), 'chest': (12, 0, 0), 'head': (-16, 0, 0), 'armU.L': L(-14, 14), 'armL.L': (-34, 0, 0), 'armU.R': Rr(-8, 14), 'armL.R': (-16, 0, 0), 'legU.L': L(-16, 8), 'legL.L': (24, 0, 0), 'legU.R': Rr(-6, 8), 'legL.R': (18, 0, 0)}
    mv = gait(38, 26, 36, 14, .05, 24, 26, stoop=14, sway=9, twist=14)
    for _, p in mv: p.pop('neck', None)
    C = {'move': mv, 'attack': [(1, g), (20, hold(g, chest=(-26, 0, 0), spine=(-16, 0, 0), armU_R=Rr(-176, 10), armL_R=(-24, 0, 0), armU_L=L(-160, 14), armL_L=(-34, 0, 0), head=(10, 0, 0), hips=(-4, 0, 0, 0, .1, .04))), (25, hold(g, chest=(38, 0, 0), spine=(34, 0, 0), armU_R=Rr(-62, 0), armL_R=(-6, 0, 0), armU_L=L(-60, 0), armL_L=(-8, 0, 0), hips=(14, 0, 0, 0, -.15, -.36), legU_L=L(-52, 8), legL_L=(64, 0, 0), legU_R=Rr(-30, 8), legL_R=(60, 0, 0))), (36, hold(g, chest=(34, 0, 0), spine=(28, 0, 0), armU_R=Rr(-54, 0), armU_L=L(-52, 0), hips=(12, 0, 0, 0, -.1, -.3), legU_L=L(-46, 8), legL_L=(58, 0, 0), legU_R=Rr(-26, 8), legL_R=(54, 0, 0))), (50, g)],
         'death': [(1, g), (10, hold(g, chest=(-24, 8, 0), head=(-30, 0, 0), armU_L=L(-60, 50), armU_R=Rr(-40, 50))), (24, hold(g, hips=(10, 0, 0, 0, 0, -.72), legU_L=L(-40, 14), legU_R=Rr(-36, 14), legL_L=(118, 0, 0), legL_R=(112, 0, 0), chest=(20, 0, 0))), (40, hold(g, hips=(80, 0, 0, 0, -.7, -1.05), legU_L=L(4, 10), legU_R=Rr(6, 12), legL_L=(20, 0, 0), legL_R=(14, 0, 0), chest=(4, 0, 0), head=(-20, 0, 0), armU_L=L(-90, 50), armU_R=Rr(-70, 60)))]}
    return B, bones, C, 'enemies/brute.glb', {}


# ------------------------------------------------------------------ BOSS: the Hollow King
def hollow_king():
    B = Body(); H = 5.6; J = joints(H, sh=.30, hip=.135, arm=1.08); k = H / 1.9
    pl, dk, gd, rot, fire = '#77808c', '#2f333c', '#b08a3f', '#5b1a26', '#7fd8ff'
    S = lambda *p: tuple(x * k for x in p)
    def sc(p): return p.scale(k)
    m = lambda a, b, t: tuple(J[a][i] + (J[b][i] - J[a][i]) * t for i in range(3))
    # legs, plated and slender: a starved giant inside ceremonial armour
    limb(B, 'legU.L', 'legL.L', J['hp'], J['kn'], J['an'], [x * k for x in (.085, .075, .055, .06, .045)], seg=10, col='#201f27', bend=.15)
    for t0, t1, r0, r1, c in ((.05, .45, .125, .118, pl), (.38, .85, .112, .095, dk)): B.both(shell([m('hp', 'kn', t0), m('hp', 'kn', (t0 + t1) / 2), m('hp', 'kn', t1)], [(r0 * k, r0 * k), (r0 * 1.04 * k, r0 * 1.06 * k), (r1 * k, r1 * k)], -185, 45, seg=10, thick=.07, ridge=.10).paint(c, METAL, 'legU.L'))
    B.both(shell([m('kn', 'an', .02), m('kn', 'an', .3), m('kn', 'an', .98)], [(.090 * k, .10 * k), (.092 * k, .105 * k), (.066 * k, .08 * k)], -178, -2, seg=10, thick=.07, ridge=.18).paint(pl, METAL, 'legL.L'))
    kn = J['kn']; B.both(tube([(kn[0], kn[1] - .28, kn[2] - .25), (kn[0], kn[1] - .38, kn[2] + .05), (kn[0], kn[1] - .30, kn[2] + .42), (kn[0], kn[1] - .22, kn[2] + .70)], [(.06, .04), (.20, .10), (.10, .06), .01], seg=9).paint(gd, METAL, 'legL.L'))
    f = J['an']; B.both(tube([(f[0], .20, .16), (f[0], -.10, .24), (f[0] + .02, -.42, .14), (f[0] + .04, -.92, .05)], [(.16, .16), (.20, .22), (.17, .13), (.02, .02)], seg=9).paint(pl, METAL, 'foot.L'))
    # hollow torso: spine, open ribs and cold fire
    B.add(sc(tube([(0, 0, .93), (0, 0, 1.02), (0, .01, 1.10)], [(.15, .12), (.165, .13), (.12, .10)], seg=14)).paint(dk, METAL, 'hips'))
    for i in range(8): B.add(sc(tube([(0, .055, 1.05 + i * .062), (0, .06, 1.09 + i * .062)], [(.036, .04), (.024, .028)], seg=7, sub=1)).paint('#8d8168', BONE, 'spine' if i < 4 else 'chest'))
    for i in range(6):
        z = 1.50 - i * .062; w = .155 + .055 * math.sin((i + 1) / 6.5 * math.pi)
        B.both(sc(tube([(.02, .085, z + .02), (w * .85, .07, z + .01), (w, -.03, z - .02), (w * .74, -.125, z - .05), (.055 + .01 * i, -.15, z - .035)], [.013, .017, .018, .016, .006], seg=6, sub=2)).paint('#6f6656', BONE, 'chest'))
    B.add(sc(rock(.085, 8, 1.7, 2).move(0, -.01, 1.27).rough(.03, 9)).paint(fire, GLOW, 'chest'))
    for i in range(5): a = i * 1.257; B.add(sc(horn([(.03 * math.cos(a), .03 * math.sin(a), 1.30), (.06 * math.cos(a + .5), .05 * math.sin(a + .5), 1.42), (.03 * math.cos(a + 1), .03 * math.sin(a + 1), 1.55)], .024, seg=5)).paint(fire, GLOW, 'chest'))
    B.both(sc(shell([(0, 0, 1.24), (0, -.005, 1.38), (0, 0, 1.50), (0, .01, 1.60)], [(.18, .15), (.235, .19), (.235, .18), (.15, .12)], -66, 60, seg=9, thick=.022, sq=2.3)).paint(pl, METAL, 'chest'))
    B.both(sc(tube([(.095, -.165, 1.25), (.10, -.185, 1.40), (.085, -.165, 1.56)], [.010, .013, .010], seg=5)).paint(gd, METAL, 'chest', wear=.8))
    B.add(sc(shell([(0, 0, 1.22), (0, .02, 1.40), (0, .02, 1.58)], [(.17, .14), (.225, .17), (.16, .13)], 30, 150, seg=8, thick=.022)).paint(dk, METAL, 'chest'))
    for i in range(4): z = 1.10 - i * .055; B.add(sc(shell([(0, 0, z), (0, 0, z - .075)], [(.155 + .016 * i, .13 + .015 * i), (.185 + .02 * i, .155 + .018 * i)], -215, 35, seg=16, thick=.013, sub=1)).paint(pl if i % 2 == 0 else gd, METAL, 'hips'))
    # royal skirts
    B.add(sc(cloth(lambda u, v: ((.20 + .13 * v) * math.cos(R(-52 + 284 * u)), (.17 + .12 * v) * math.sin(R(-52 + 284 * u)) + .03 * v, .98 - .72 * v), 30, 9, thick=.009, tatter=.45, seed=41, folds=.01)).paint(lambda p, n: hexc(rot) * (.5 + .22 * p[2]), CLOTH, lambda v: {'hips': .6, 'legU.L' if v[0] > 0 else 'legU.R': .4} if v[2] < .8 * k else {'hips': 1}))
    # arms
    limb(B, 'armU.L', 'armL.L', J['sh'], J['el'], J['wr'], [x * k for x in (.058, .052, .042, .046, .034)], seg=9, col='#201f27', bend=.15)
    a = lambda t: tuple(J['sh'][i] + (J['el'][i] - J['sh'][i]) * t for i in range(3)); e = lambda t: tuple(J['el'][i] + (J['wr'][i] - J['el'][i]) * t for i in range(3))
    for i, (t, r, c) in enumerate(((-.30, .165, pl), (-.02, .150, gd), (.20, .138, pl), (.42, .118, dk))): B.both(shell([a(t), a(t + .16), a(t + .34)], [((r * .5 if i == 0 else r * .9) * k, (r * .55 if i == 0 else r * .95) * k), (r * k, r * 1.05 * k), (r * 1.12 * k, r * 1.16 * k)], -120, 120, seg=11, thick=.065).paint(c, METAL, 'armU.L'))
    for i in range(4): t = -.28 + .10 * i; p = a(t); B.both(horn([(p[0] + .10 * i, .15 - .16 * i, p[2] + .24 - .06 * i), (p[0] + .22 + .14 * i, .18 - .2 * i, p[2] + .62 - .08 * i), (p[0] + .26 + .20 * i, .10 - .2 * i, p[2] + 1.02 - .16 * i)], .085, seg=6).paint(gd, METAL, 'armU.L'))
    B.both(shell([e(.02), e(.5), e(1)], [(.068 * k, .07 * k), (.070 * k, .074 * k), (.052 * k, .055 * k)], -195, 165, seg=10, thick=.055).paint(pl, METAL, 'armL.L'))
    B.both(horn([e(0), (J['el'][0] + .14, J['el'][1] + .32, J['el'][2] + .05), (J['el'][0] + .16, J['el'][1] + .56, J['el'][2] + .24)], .13).paint(gd, METAL, 'armL.L'))
    h = J['ha']; B.both(tube([J['wr'], (h[0], h[1] + .02, h[2] + .12), h], [.13, (.16, .15), (.13, .13)], seg=8, sub=1).paint(dk, METAL, 'hand.L'))
    for i in range(4): B.both(horn([(h[0] - .10 + .07 * i, h[1] - .06, h[2] - .02), (h[0] - .11 + .08 * i, h[1] - .22, h[2] - .12), (h[0] - .10 + .07 * i, h[1] - .20, h[2] - .32)], .042, seg=5).paint(pl, METAL, 'hand.L'))
    # head: veiled skull with a crown that has grown into the bone
    B.add(sc(tube([(0, .03, 1.56), (0, .0, 1.66)], [.035, .032], seg=7, sub=1)).paint('#8d8168', BONE, 'neck')); z = 1.66
    B.add(sc(tube([(0, -.075, z - .01), (0, -.05, z + .05), (0, -.01, z + .12), (0, .005, z + .19), (0, .0, z + .23)], [(.040, .04), (.066, .078), (.086, .108), (.074, .092), (.02, .02)], seg=12)).paint('#a59779', BONE, 'head'))
    B.add(sc(tube([(0, -.115, z - .085), (0, -.095, z - .03), (0, -.07, z + .01)], [(.018, .018), (.045, .036), (.052, .046)], seg=8, sub=1)).paint('#8d8168', BONE, 'jaw'))
    B.both(sc(rock(.024, 3, 1, 1).move(.033, -.112, z + .066)).paint('#060608', BONE, 'head', wear=0)); B.both(sc(rock(.013, 4, 1, 1).move(.033, -.134, z + .066)).paint(fire, GLOW, 'head'))
    B.add(sc(tube([(.094 * math.cos(q), .0 + .116 * math.sin(q), z + .145 + .006 * math.sin(3 * q)) for q in [i * 6.2832 / 20 for i in range(21)]], [(.014, .022)] * 21, seg=6, sub=1, ref=(0, 0, 1))).paint(gd, METAL, 'head', wear=.9))
    for i in range(11):
        q = R(-90 + i * 360 / 11); hgt = (.20, .10, .155, .09, .13)[min(i, 11 - i) % 5]; c, s = math.cos(q), math.sin(q); bend = .02 * (-1) ** i
        if i == 3: hgt = .04
        B.add(sc(horn([(.094 * c, .116 * s, z + .15), (.118 * c + bend, .142 * s, z + .15 + hgt * .55), (.108 * c + bend * 2, .130 * s, z + .15 + hgt)], .019, seg=5, sub=2)).paint(gd, METAL, 'head', wear=.9))
    for i in range(9): u = i / 8; q = R(10 + 160 * u); B.add(sc(horn([(.085 * math.cos(q), .02 + .095 * math.sin(q), z + .10), (.12 * math.cos(q), .05 + .11 * math.sin(q), z - .06), (.14 * math.cos(q), .06 + .12 * math.sin(q), z - .22 - .05 * (i % 3))], .017, seg=4)).paint('#b9b3a4', CLOTH, 'head'))
    # mantle + cape
    B.add(sc(shell([(0, .01, 1.65), (0, .015, 1.58), (0, .03, 1.48)], [(.13, .12), (.25, .19), (.36, .25)], -18, 198, seg=18, thick=.03)).rough(.05, 2.5, 4).paint('#b7ab97', CLOTH, 'chest'))
    def cp(u, v): q = R(-6 + 192 * u); w = .33 + .30 * v; return (w * math.cos(q), .07 + (.18 + .30 * v) * max(.12, math.sin(q)) + .16 * v * v, 1.54 - 1.50 * v)
    B.add(sc(cloth(cp, 34, 16, thick=.010, tatter=.38, seed=77, folds=.03)).paint(lambda p, n: hexc('#6a1a28') * (1 if n[1] > -.2 else .4) * (.35 + .2 * p[2]), CLOTH, chain_weight(['cape1', 'cape2', 'cape3', 'cape4'], [4.55, 3.5, 2.4, 1.3, .1])))
    # greatsword "Regicide's Due": taller than a house door
    hp = (-h[0], h[1], h[2])
    for w in (lathe([(.05, -.85), (.11, -.78), (.06, -.68), (.055, -.1), (.065, .0), (.055, .45), (.07, .55)], seg=9).paint('#3a2b22', WOOD, 'weapon'),
              tube([(-.62, 0, .92), (-.32, 0, .66), (0, 0, .58), (.32, 0, .66), (.62, 0, .92)], [(.03, .03), (.075, .065), (.13, .10), (.075, .065), (.03, .03)], seg=7).paint(gd, METAL, 'weapon'),
              blade([(.58, .20, .05), (.9, .17, .05), (1.8, .185, .048), (2.9, .20, .042), (3.6, .17, .034), (3.95, .09, .02), (4.2, .005, .004)]).paint('#8a93a0', METAL, 'weapon', wear=.7),
              blade([(.75, .035, .058), (2.2, .040, .054), (3.3, .018, .043)]).paint(fire, GLOW, 'weapon')): B.add(w.rot(90).move(*hp))
    for i in range(6): zz = 1.0 + i * .42; sd = (-1) ** i; B.add(horn([(sd * .17, 0, zz), (sd * .30, 0, zz + .10), (sd * .36, 0, zz + .26)], .05, seg=5).rot(90).move(*hp).paint('#8a93a0', METAL, 'weapon'))
    bones = human_bones(J, cape=4, cape_y=.17 * k, cape_len=1.45 * k); bones['jaw'] = ((0, -.05 * k, 1.66 * k), (0, -.12 * k, 1.58 * k), 'head')
    g = {'hips': (4, 0, -14, 0, 0, -.12), 'spine': (8, 0, 4), 'chest': (8, 0, 6), 'head': (-6, 0, 6), 'jaw': (4, 0, 0), 'armU.L': L(-8, 14), 'armL.L': (-30, 0, 0), 'armU.R': Rr(6, 18), 'armL.R': (-24, 0, 0), 'weapon': (36, 0, 0), 'legU.L': L(-18, 5), 'legL.L': (24, 0, 0), 'legU.R': Rr(12, 7), 'legL.R': (18, 0, 0), 'cape1': (-2, 0, 0), 'cape2': (-3, 0, 0)}
    G = lambda **q: hold(g, **q); LC = {}
    LC['idle'] = [(1, g), (36, G(chest=(12, 0, 8), hips=(4, 0, -14, 0, 0, -.18), armU_R=Rr(4, 21), armU_L=L(-6, 17), jaw=(10, 0, 0), cape1=(-5, 2, 0), cape2=(-6, -2, 0), cape3=(-6, 2, 0))), (72, g)]
    LC['walk'] = gait(44, 26, 36, 8, .06, 18, 26, stoop=6, sway=4, cape=4, capew=8, armR=(Rr(16, 20), (-16, 0, 0), (26, 0, 0)))
    LC['sweepA'] = [(1, g), (22, G(chest=(0, 0, -52), spine=(4, 0, -26), armU_R=Rr(-66, 74, 20), armL_R=(-40, 0, 0), weapon=(0, 0, -50), armU_L=L(-40, 10), hips=(4, 0, -34, 0, 0, -.25))), (29, G(chest=(20, 0, 30), spine=(16, 0, 24), armU_R=Rr(-76, -6, 0), armL_R=(-6, 0, 0), weapon=(16, 0, 40), armU_L=L(30, 40), hips=(10, 0, 10, 0, -.4, -.45), legU_L=L(-40, 5), legL_L=(46, 0, 0), cape1=(-10, 14, 0), cape2=(-10, 18, 0))), (36, G(chest=(18, 0, 56), spine=(14, 0, 34), armU_R=Rr(-54, -46, 0), armL_R=(-16, 0, 0), weapon=(16, 0, 60), armU_L=L(34, 44), hips=(10, 0, 16, 0, -.4, -.42), legU_L=L(-38, 5), legL_L=(44, 0, 0))), (52, g)]
    LC['sweepB'] = [(1, G(chest=(18, 0, 50), spine=(14, 0, 30), armU_R=Rr(-58, -46, 0), armL_R=(-34, 0, 0), weapon=(16, 0, 60))), (14, G(chest=(10, 0, 60), spine=(8, 0, 34), armU_R=Rr(-66, -56, 0), armL_R=(-54, 0, 0), weapon=(6, 0, 70))), (20, G(chest=(18, 0, -4), spine=(14, 0, -4), armU_R=Rr(-80, 8, 0), armL_R=(-4, 0, 0), weapon=(14, 0, 0), hips=(8, 0, -10, 0, -.5, -.4), legU_R=Rr(-30, 6), legL_R=(40, 0, 0))), (27, G(chest=(14, 0, -56), spine=(10, 0, -30), armU_R=Rr(-58, 78, 0), armL_R=(-10, 0, 0), weapon=(12, 0, -50), armU_L=L(-40, 12), hips=(8, 0, -34, 0, -.5, -.36))), (46, g)]
    ov = dict(chest=(-28, 0, 0), spine=(-14, 0, 0), armU_R=Rr(-176, 6), armL_R=(-40, 0, 0), weapon=(112, 0, 0), armU_L=L(-170, -8), armL_L=(-52, 0, 0), head=(16, 0, 0), jaw=(22, 0, 0))
    dn = dict(chest=(36, 0, 0), spine=(28, 0, 0), armU_R=Rr(-64, -8), armL_R=(-4, 0, 0), weapon=(40, 0, 0), armU_L=L(-62, -22), armL_L=(-20, 0, 0), head=(-28, 0, 0), hips=(14, 0, 0, 0, -.5, -.75), legU_L=L(-58, 6), legL_L=(70, 0, 0), legU_R=Rr(16, 8), legL_R=(40, 0, 0))
    LC['overhead'] = [(1, g), (24, G(**ov)), (30, G(**ov)), (35, G(**dn)), (54, G(**dn)), (72, g)]
    LC['leap'] = [(1, g), (14, G(hips=(18, 0, 0, 0, 0, -1.0), legU_L=L(-70, 8), legU_R=Rr(-64, 8), legL_L=(110, 0, 0), legL_R=(104, 0, 0), chest=(24, 0, 0), armU_R=Rr(30, 20), armU_L=L(30, 20))), (22, G(hips=(-10, 0, 0, 0, 0, .3), legU_L=L(-40, 6), legU_R=Rr(20, 6), legL_L=(70, 0, 0), legL_R=(60, 0, 0), **{q: ov[q] for q in ('chest', 'spine', 'armU_R', 'armL_R', 'weapon', 'armU_L', 'armL_L')}, cape1=(20, 0, 0), cape2=(20, 0, 0))), (40, G(hips=(4, 0, 0, 0, 0, .3), legU_L=L(-56, 6), legU_R=Rr(-20, 6), legL_L=(80, 0, 0), legL_R=(76, 0, 0), **{q: ov[q] for q in ('chest', 'spine', 'armU_R', 'armL_R', 'weapon', 'armU_L', 'armL_L')}, cape1=(-40, 0, 0), cape2=(-40, 0, 0))), (46, G(**dn)), (64, G(**dn)), (82, g)]
    pg = dict(chest=(22, 0, 0), spine=(14, 0, 0), armU_R=Rr(-52, -20), armL_R=(-40, 0, 0), weapon=(96, 0, 0), armU_L=L(-50, -26), armL_L=(-46, 0, 0), hips=(4, 0, 0, 0, 0, -1.25), legU_L=L(-84, 8), legL_L=(96, 0, 0), legU_R=Rr(-2, 8), legL_R=(104, 0, 0), foot_R=(40, 0, 0), head=(8, 0, 0))
    LC['plunge'] = [(1, g), (18, G(chest=(-18, 0, 0), armU_R=Rr(-130, -10), armL_R=(-70, 0, 0), weapon=(96, 0, 0), armU_L=L(-130, -20), armL_L=(-76, 0, 0))), (25, G(**pg)), (70, G(**hold(pg, chest=(26, 0, 0)))), (88, g)]
    LC['kneel'] = [(1, G(**pg)), (40, G(**hold(pg, chest=(27, 0, 0), head=(16, 0, 0)))), (80, G(**pg))]
    LC['rise'] = [(1, G(**pg)), (30, G(**hold(pg, head=(-20, 0, 0), jaw=(26, 0, 0)))), (62, G(hips=(0, 0, 0, 0, 0, -.1), chest=(-6, 0, 0), armU_R=Rr(-20, 10), weapon=(80, 0, 0))), (84, G(chest=(-30, 0, 0), spine=(-12, 0, 0), head=(-30, 0, 0), jaw=(40, 0, 0), armU_R=Rr(-20, 70), armL_R=(-10, 0, 0), weapon=(20, 0, 0), armU_L=L(-20, 74), armL_L=(-20, 0, 0), cape1=(-20, 0, 0), cape2=(-14, 0, 0))), (112, G(chest=(-32, 2, 0), spine=(-12, 0, 0), head=(-34, 4, 0), jaw=(44, 0, 0), armU_R=Rr(-20, 74), armL_R=(-10, 0, 0), weapon=(20, 0, 0), armU_L=L(-20, 78), armL_L=(-20, 0, 0), cape1=(-24, 4, 0), cape2=(-18, 0, 0))), (130, g)]
    LC['cast'] = [(1, g), (16, G(chest=(-10, 0, -20), armU_L=L(-60, 50), armL_L=(-80, 0, 0))), (28, G(chest=(-14, 0, -10), spine=(-6, 0, 0), armU_L=L(-160, 24), armL_L=(-14, 0, 0), head=(-18, 0, 0), jaw=(30, 0, 0))), (70, G(chest=(-16, 0, -8), spine=(-6, 0, 0), armU_L=L(-164, 28), armL_L=(-10, 0, 0), head=(-20, 0, 0), jaw=(34, 0, 0))), (90, g)]
    kn_ = dict(hips=(10, 0, 0, 0, 0, -1.42), legU_L=L(-20, 8), legU_R=Rr(-16, 8), legL_L=(112, 0, 0), legL_R=(106, 0, 0), foot_L=(30, 0, 0), foot_R=(30, 0, 0))
    LC['stagger'] = [(1, g), (10, G(chest=(-24, 10, 0), head=(-24, 0, 0), jaw=(40, 0, 0), hips=(-6, 0, 0, 0, .2, -.2))), (26, G(**kn_, chest=(24, 0, 0), head=(20, 0, 0))), (60, G(**kn_, chest=(28, 0, 0), head=(24, 0, 0))), (84, g)]
    LC['death'] = [(1, g), (14, G(chest=(-34, 10, 0), head=(-34, 0, 0), jaw=(46, 0, 0), armU_L=L(-60, 60), armU_R=Rr(-30, 50), hips=(-6, 0, 0, 0, .3, -.2))), (50, G(**kn_, chest=(14, 0, 0), head=(24, 0, 0))), (86, G(**kn_, chest=(-26, 0, 0), spine=(-14, 0, 0), head=(-40, 0, 0), jaw=(50, 0, 0), armU_L=L(-30, 60), armU_R=Rr(-20, 60))), (130, G(**hold(kn_, hips=(78, 0, 8, 0, -1.6, -2.45), legU_L=L(4, 8), legU_R=Rr(8, 8), legL_L=(16, 0, 0), legL_R=(24, 0, 0)), chest=(6, 0, 0), head=(-6, 0, 30), armU_L=L(-110, 40), armU_R=Rr(-130, 40), weapon=(60, 0, 0)))]
    return B, bones, LC, 'bosses/hollow_king.glb', {'ao': 1.4, 'grime': 1.0, 'uv': .5}


ALL = dict(hero=hero, levy=levy, skeleton=skeleton, knight=knight, chanter=chanter, hound=hound, gloamwing=gloamwing, brute=brute, king=hollow_king)
SHOTS = dict(hero=[('idle', 1), ('run', 6), ('slash1', 7), ('slash1', 4)], king=[('idle', 1), ('overhead', 28), ('sweepA', 29), ('kneel', 1)])

if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:]; out, prev, names = args[0], args[1], args[2:] or list(ALL)
    for n in names:
        reset(); B, bones, clips, path, opt = ALL[n]()
        ob, V, own = build_mesh(n, list(B), ao_dist=opt.get('ao', .45), grime_h=opt.get('grime', .4), uvscale=opt.get('uv', 1.0))
        arm = rig(ob, V, own, B, bones); animate(arm, clips); full = os.path.join(out, path); os.makedirs(os.path.dirname(full), exist_ok=True); export(full)
        print('MODEL', n, 'tris', ob['tris'], 'bones', len(bones), 'clips', list(clips), flush=True)
        if prev != '-':
            for i, (act, fr) in enumerate(SHOTS.get(n, [('move', 1), ('move', 7), ('attack', 13), ('death', 24)])): preview(os.path.join(prev, f'{n}_{i}.png'), [ob], (420, 480), fr, act, arm, azim=(-34, -34, -34, 146)[i] if n in ('hero', 'king') else (-34, 30, -34, -34)[i])
