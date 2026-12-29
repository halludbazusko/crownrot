"""The other playable heroes. Run: blender -b --factory-startup -P heroes.py -- <out_root> <preview_dir|-> [names...]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from characters import *
from charlib import *
lerp3 = lambda a, b, t: tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def feather(B, a, b, w, col, bone, mat=CLOTH):
    """One flat quill from a to b."""
    m = lerp3(a, b, .55); B.append(tube([a, m, b], [(w * .55, .006), (w, .007), (.004, .003)], seg=6, sub=2, ref=(1, 0, .2)).paint(col, mat, bone)); return B[-1]


# ------------------------------------------------------------------ the Lamplighter
def lamplighter():
    """A tall widow's hat, a waxed coat to the ground, and a street lamp carried like a crozier. The brightest thing in any room."""
    B = Body(); J = joints(1.90, sh=.215, hip=.105, arm=1.0); h = J['ha']
    coat, coat2, wax, brass, skin, linen, soot = '#2f4a4f', '#1d2e33', '#d8c79a', '#c9953f', '#c7a184', '#8f8468', '#17181c'
    limb(B, 'legU.L', 'legL.L', J['hp'], J['kn'], J['an'], [(.085, .095), (.08, .09), .062, (.066, .076), .046], col=soot)
    f = J['an']; B.both(tube([(f[0], f[1] + .055, .07), (f[0], f[1] - .04, .075), (f[0] + .008, f[1] - .14, .045), (f[0] + .012, f[1] - .25, .03)], [(.05, .055), (.058, .062), (.050, .04), (.012, .012)], seg=8).paint('#3a2a1e', WOOD, 'foot.L'))
    B.both(tube([lerp3(J['kn'], J['an'], .35), lerp3(J['kn'], J['an'], .92)], [(.082, .09), (.060, .068)], seg=9, sub=1).paint('#3a2a1e', WOOD, 'legL.L'))
    # body, corseted, with a double row of brass buttons
    B.add(tube([(0, .0, .92), (0, 0, 1.03), (0, 0, 1.15), (0, .003, 1.33), (0, .01, 1.48), (0, .01, 1.58)], [(.155, .125), (.150, .120), (.112, .095), (.158, .128), (.165, .115), (.06, .06)], seg=14, sq=2.2).paint(coat, CLOTH, chain_weight(['hips', 'spine', 'chest'], [.95, 1.12, 1.33, 1.6])))
    for i in range(4):
        z = 1.40 - i * .075; y = -.128 + .012 * abs(i - 1.2)
        B.both(rock(.013, i, 1, 1).move(.045 - .006 * i, y, z).paint(brass, METAL, 'chest' if i < 2 else 'spine', wear=.9))
    B.add(tube([(0, 0, 1.11), (0, 0, 1.17)], [(.124, .106), (.120, .102)], seg=14, sub=1).paint('#3a2a1e', WOOD, 'spine')); B.add(box(.05, .02, .055, .2).move(0, -.108, 1.14).paint(brass, METAL, 'spine', wear=.9))
    # the skirts of the coat: open in front, heavy behind
    def sk(u, v): a = R(-52 + 284 * u); w = .150 + .24 * v ** 1.15; return (w * math.cos(a), .012 + (w * .92 + .05 * v) * math.sin(a), 1.10 - .93 * v)
    def skw(p):
        k = max(0., min(1., (1.02 - p[2]) / .5)); s = 'legU.L' if p[0] > 0 else 'legU.R'; back = max(0., min(1., p[1] * 5)); return {'hips': 1 - k * .75, s: k * .75 * (1 - back), 'cape2': k * .75 * back} if k > 0 else {'hips': 1}
    B.add(cloth(sk, 30, 11, tatter=.16, seed=31, folds=.030).paint(lambda p, n: hexc(coat) * (1 - .45 * max(0, .7 - p[2])), CLOTH, skw))
    B.add(cloth(lambda u, v: (.94 * sk(u, v)[0], .94 * sk(u, v)[1], sk(u, v)[2] + .03), 22, 8, tatter=.3, seed=5, folds=.02).paint('#7a2f22', CLOTH, skw))
    # arms: puffed at the shoulder, tight to the wrist, long gloves
    limb(B, 'armU.L', 'armL.L', J['sh'], J['el'], J['wr'], [.072, .066, .048, .050, .038], col=coat)
    s_ = J['sh']; B.both(tube([lerp3(s_, J['el'], -.12), lerp3(s_, J['el'], .16), lerp3(s_, J['el'], .46)], [(.055, .06), (.105, .105), (.064, .066)], seg=10, sub=3).rough(.006, 14, 3).paint(coat, CLOTH, 'armU.L'))
    B.both(tube([lerp3(J['el'], J['wr'], .38), lerp3(J['el'], J['wr'], .6), J['wr']], [(.060, .062), (.054, .056), (.045, .046)], seg=9, sub=1).paint('#3a2a1e', WOOD, 'armL.L'))
    B.both(tube([J['wr'], (h[0], h[1] + .01, h[2] + .04), h, (h[0], h[1] - .045, h[2] - .03)], [(.040, .038), (.046, .050), (.042, .046), .020], seg=8).paint('#3a2a1e', WOOD, 'hand.L'))
    # shoulder cape, collar, scarf
    B.add(shell([(0, .008, 1.60), (0, .01, 1.52), (0, .02, 1.36)], [(.085, .085), (.205, .155), (.275, .215)], -68, 248, seg=20, thick=.018).rough(.010, 9, 2).paint(coat2, CLOTH, 'chest'))
    B.add(shell([(0, .012, 1.55), (0, .02, 1.63), (0, .035, 1.70)], [(.082, .085), (.112, .118), (.140, .145)], -28, 208, seg=14, thick=.014).paint(coat2, CLOTH, 'chest'))
    B.add(tube([(.085 * math.cos(q), .008 + .088 * math.sin(q), 1.585 + .008 * math.sin(q * 3)) for q in [i * 6.2832 / 14 for i in range(15)]], [(.030, .028)] * 15, seg=7, sub=1, ref=(0, 0, 1)).paint('#a8402c', CLOTH, 'neck'))
    B.add(cloth(lambda u, v: (.03 + .05 * u + .04 * v, -.115 - .035 * v, 1.57 - .30 * v), 3, 6, tatter=.3, seed=8).paint('#a8402c', CLOTH, 'chest'))
    # head: a pale, severe face half in shadow; white hair pinned back
    z = J['head'][2]
    B.add(tube([(0, .01, 1.56), (0, .0, z + .02)], [(.044, .046), (.042, .046)], seg=8, sub=1).paint(skin, FLESH, 'neck'))
    B.add(tube([(0, -.060, z - .035), (0, -.040, z + .02), (0, -.012, z + .09), (0, .0, z + .16), (0, .006, z + .22)], [(.024, .022), (.056, .062), (.078, .092), (.080, .094), (.03, .03)], seg=12).paint(skin, FLESH, 'head'))
    B.add(horn([(0, -.096, z + .085), (0, -.122, z + .052), (0, -.108, z + .040)], .013, seg=5).paint(skin, FLESH, 'head'))
    B.both(rock(.015, 2, 1, 1).move(.030, -.092, z + .085).paint('#120c0a', BONE, 'head', wear=0)); B.both(rock(.0085, 3, 1, 1).move(.030, -.103, z + .085).paint('#ffb24a', GLOW, 'head'))
    B.add(tube([(0, .01, z + .23), (0, .035, z + .14), (0, .055, z + .03)], [(.05, .05), (.092, .080), (.05, .045)], seg=11).paint('#d9d2c2', CLOTH, 'head')); B.add(rock(.055, 5, .9, 2).move(0, .115, z + .075).paint('#d9d2c2', CLOTH, 'head'))
    B.both(tube([(.066, -.045, z + .13), (.082, -.030, z + .06), (.076, -.030, z - .03), (.066, -.040, z - .09)], [.010, .014, .012, .003], seg=5).paint('#d9d2c2', CLOTH, 'head'))
    # the hat: very wide, very tall, tired at the tip, a stub of candle on the brim
    H = Body()
    H.add(tube([(0, 0, 0), (0, 0, .012), (0, 0, .022)], [(.245, .235), (.250, .240), (.12, .13)], seg=22, sub=1).rough(.014, 5, 1).paint(coat2, CLOTH, 'head'))
    H.add(tube([(0, 0, .01), (0, .004, .10), (0, .015, .22), (.012, .045, .34), (.03, .10, .42), (.045, .155, .43)], [(.106, .118), (.092, .102), (.068, .074), (.044, .046), (.022, .022), (.004, .004)], seg=13, sub=2).rough(.008, 8, 4).paint(coat2, CLOTH, 'head'))
    H.add(tube([(0, 0, .022), (0, .002, .062)], [(.109, .121), (.101, .112)], seg=14, sub=1).paint('#a8402c', CLOTH, 'head')); H.add(box(.05, .012, .045, .2).move(0, -.118, .04).paint(brass, METAL, 'head', wear=.9))
    H.add(lathe([(.020, .0), (.021, .055), (.014, .060)], seg=8).move(.165, -.06, .018).paint(wax, BONE, 'head')); H.add(tube([(.165, -.06, .076), (.166, -.06, .098), (.163, -.062, .124)], [.007, .013, .002], seg=6).paint('#ffc25a', GLOW, 'head'))
    H.add(tube([(.165, -.075, .05), (.172, -.082, .02), (.178, -.088, .004)], [.008, .010, .012], seg=5, sub=1).paint(wax, BONE, 'head'))
    for p in H: B.append(p.rot(-7).move(0, .0, z + .165))
    # satchel of wicks
    B.add(box(.085, .15, .17, .2, 1).move(-.185, .02, .93).paint('#4a3426', WOOD, 'hips')); B.add(box(.095, .16, .06, .2, 1).move(-.185, .02, 1.0).paint('#3a2a1e', WOOD, 'hips'))
    B.add(tube([(-.17, .02, 1.02), (-.10, -.118, 1.22), (.05, -.140, 1.42), (.15, -.03, 1.55)], [(.018, .006)] * 4, seg=5, ref=(0, 0, 1)).paint('#4a3426', WOOD, 'chest'))
    for i in range(3): B.add(lathe([(.014, 0), (.014, .10)], seg=6).move(-.20 + .022 * i, -.02 + .03 * i, 1.03).paint(wax, BONE, 'hips'))
    # back panel that moves with the cape bones
    def cp(u, v): a = R(30 + 120 * u); w = .20 + .14 * v; return (w * math.cos(a), .05 + (.13 + .16 * v) * math.sin(a), 1.50 - .95 * v)
    B.add(cloth(cp, 14, 9, tatter=.22, seed=19, folds=.026).paint(lambda p, n: hexc(coat2) * (.8 + .3 * p[2]), CLOTH, chain_weight(['cape1', 'cape2', 'cape3', 'cape4'], [1.5, 1.2, .85, .5, .2])))
    # the lamp: a hooked iron pole, a six-sided lantern, a flame that is a little too large for it
    W = [lathe([(.004, -.72), (.018, -.66), (.015, -.6), (.013, .0), (.013, .95), (.020, .97), (.013, 1.0)], seg=8).paint('#2a2c33', METAL, 'weapon'),
         tube([(0, 0, .98), (0, .02, 1.16), (0, -.03, 1.30), (0, -.14, 1.33), (0, -.21, 1.24)], [.013, .013, .012, .011, .009], seg=7, sub=3).paint('#2a2c33', METAL, 'weapon'),
         tube([(0, .02, 1.10), (0, .09, 1.15), (0, .12, 1.23), (0, .07, 1.25)], [.010, .010, .008, .004], seg=6, sub=2).paint('#2a2c33', METAL, 'weapon'),
         lathe([(.012, -.10), (.014, .10)], seg=8).paint('#6e1722', CLOTH, 'weapon')]
    c = (0, -.21, 1.05); L_ = [lathe([(.010, .19), (.028, .165), (.090, .115), (.098, .100), (.080, .095)], seg=6).paint(brass, METAL, 'weapon', wear=.8), lathe([(.080, -.105), (.092, -.110), (.084, -.135), (.03, -.150), (.012, -.185), (.002, -.20)], seg=6).paint(brass, METAL, 'weapon', wear=.8)]
    for i in range(6): a = i * math.pi / 3; L_.append(tube([(.083 * math.cos(a), .083 * math.sin(a), -.11), (.088 * math.cos(a), .088 * math.sin(a), .10)], [.007, .007], seg=5, sub=1).paint(brass, METAL, 'weapon'))
    L_.append(tube([(0, 0, -.10), (.004, 0, -.045), (-.004, 0, .025), (.002, 0, .085)], [.028, .060, .042, .004], seg=8, sub=2).paint('#ffae42', GLOW, 'weapon'))
    for p in L_: W.append(p.move(*c))
    for w in W: B.add(w.rot(90).move(-h[0], h[1], h[2]))
    bones = human_bones(J, cape=4, cape_y=.14, cape_len=1.35)
    # she carries it upright like a crozier, lantern ahead of her; the free hand does the talking
    stance = {'hips': (1, 0, -8, 0, 0, -.02), 'spine': (2, 0, 3), 'chest': (0, 0, 6), 'head': (-2, 0, 2), 'armU.R': Rr(-30, 38, 0), 'armL.R': (-56, 0, 0), 'weapon': (-10, 14, 0), 'armU.L': L(2, 15), 'armL.L': (-26, 0, 0), 'legU.L': L(-10, 3), 'legL.L': (12, 0, 0), 'legU.R': Rr(7, 5), 'legL.R': (9, 0, 0), 'foot.R': (-10, 0, 0)}
    return B, bones, hero_clips(stance, run_arm=(Rr(-26, 24, 0), (-62, 0, 0), (6, 0, 0))), 'characters/lamplighter.glb', {}


# ------------------------------------------------------------------ the Magpie
def magpie():
    """A thief under a plague-doctor's beak: black and white quills, a long tail, two sickles that never quite match."""
    B = Body(); J = joints(1.80, sh=.215, hip=.11, arm=1.04); h = J['ha']; k = 1.80 / 1.9
    ink, ink2, white, blue, lea, steel, gold = '#171a26', '#252a3a', '#d9dce2', '#2c5a8c', '#3b2a26', '#a9b4c4', '#c79a4a'
    limb(B, 'legU.L', 'legL.L', J['hp'], J['kn'], J['an'], [(.088, .098), (.080, .092), .058, (.062, .072), .042], col=ink2)
    f = J['an']; B.both(tube([(f[0], f[1] + .05, .065), (f[0], f[1] - .04, .068), (f[0] + .008, f[1] - .14, .042), (f[0] + .012, f[1] - .24, .035)], [(.044, .05), (.052, .058), (.044, .036), (.010, .010)], seg=8).paint(lea, WOOD, 'foot.L'))
    B.both(tube([lerp3(J['kn'], J['an'], -.08), lerp3(J['kn'], J['an'], .3), lerp3(J['kn'], J['an'], .95)], [(.086, .090), (.074, .082), (.054, .062)], seg=9, sub=2).paint(lea, WOOD, 'legL.L'))
    for i in range(3): B.both(tube([(lerp3(J['kn'], J['an'], .2 + .24 * i)[0] + .070 * math.cos(q), lerp3(J['kn'], J['an'], .2 + .24 * i)[1] + .078 * math.sin(q), lerp3(J['kn'], J['an'], .2 + .24 * i)[2]) for q in [j * 6.2832 / 10 for j in range(11)]], [(.008, .010)] * 11, seg=5, sub=1, ref=(0, 0, 1)).paint(gold, METAL, 'legL.L'))
    # lean torso, white breast like the bird, crossed belts
    z = lambda v: v * k
    B.add(tube([(0, 0, z(.93)), (0, 0, z(1.04)), (0, 0, z(1.17)), (0, .004, z(1.34)), (0, .01, z(1.50)), (0, .01, z(1.60))], [(.142, .115), (.138, .110), (.114, .096), (.158, .120), (.165, .112), (.058, .058)], seg=14, sq=2.2).paint(lambda p, n: hexc(white) * .8 if (p[1] < -.045 and p[2] > z(1.12) and abs(p[0]) < .035 + .30 * (p[2] - z(1.12))) else hexc(ink2), CLOTH, chain_weight(['hips', 'spine', 'chest'], [z(.95), z(1.12), z(1.33), z(1.6)])))
    for s in (1, -1): B.add(tube([(s * .135, -.06, z(1.05)), (s * .03, -.122, z(1.22)), (-s * .09, -.120, z(1.40)), (-s * .150, -.02, z(1.55))], [(.018, .007)] * 4, seg=5, ref=(0, 0, 1)).paint(lea, WOOD, 'chest'))
    B.add(tube([(0, 0, z(1.0)), (0, 0, z(1.055))], [(.152, .128), (.150, .126)], seg=14, sub=1).paint(lea, WOOD, 'hips')); B.add(lathe([(.015, -.012), (.038, 0), (.03, .014)], seg=8).rot(90).move(0, -.135, z(1.03)).paint(gold, METAL, 'hips', wear=.9))
    B.both(box(.05, .06, .075, .2, 1).move(.145, -.045, z(.985)).paint(lea, WOOD, 'hips'))
    for i in range(5): B.add(rock(.014, i, .5, 1).move(-.07 + .035 * i, -.142 + .02 * abs(i - 2) * .5, z(.965) - .012 * (i % 2)).paint(gold if i % 2 else steel, METAL, 'hips', wear=.9))     # what is left of the last job
    # arms: wrapped, with a fringe of quills from the elbow
    limb(B, 'armU.L', 'armL.L', J['sh'], J['el'], J['wr'], [.066, .062, .046, .048, .036], col=ink2)
    B.both(tube([lerp3(J['el'], J['wr'], .1), lerp3(J['el'], J['wr'], .55), J['wr']], [(.054, .056), (.052, .054), (.042, .043)], seg=9, sub=1).paint(lea, WOOD, 'armL.L'))
    B.both(tube([J['wr'], (h[0], h[1] + .01, h[2] + .04), h, (h[0], h[1] - .045, h[2] - .03)], [(.038, .036), (.044, .048), (.040, .044), .018], seg=8).paint(lea, WOOD, 'hand.L'))
    for i in range(5):
        a = lerp3(J['sh'], J['el'], .35 + .17 * i); q = Body(); feather(q, (a[0] + .03, a[1] + .04, a[2]), (a[0] + .10 + .02 * i, a[1] + .17 + .02 * i, a[2] - .20 - .02 * i), .034, white if i in (1, 2) else ink, 'armU.L'); B.both(q[0])
    # mantle of quills in three rows: ink, white, ink with a blue sheen
    for row, (r, zz, n, ln, col) in enumerate(((.265, 1.44, 17, .26, ink), (.235, 1.50, 15, .20, white), (.190, 1.56, 13, .17, ink2))):
        for i in range(n):
            q = R(-52 + 284 * i / (n - 1)); c, s = math.cos(q), math.sin(q); a = (r * .62 * c, .012 + r * .52 * s, z(zz) + .03); b = ((r + .05) * c, .02 + (r * .82 + .045) * s, z(zz) - ln * (1 + .25 * max(0, s)))
            feather(B, a, b, .040, col, 'chest')
    # the long tail: four coats of quills down the back
    cw = chain_weight(['cape1', 'cape2', 'cape3', 'cape4'], [z(1.5), z(1.2), z(.85), z(.5), z(.2)])
    def cp(u, v): a = R(24 + 132 * u); w = .185 + .12 * v; return (w * math.cos(a), .06 + (.12 + .16 * v) * math.sin(a), z(1.50) - 1.02 * v)
    B.add(cloth(cp, 16, 10, tatter=.42, seed=23, folds=.018).paint(lambda p, n: hexc(ink) * (.8 + .5 * p[2]), CLOTH, cw))
    for i in range(22):
        u = (i * .618) % 1; v = .12 + .82 * (i / 21); p = cp(.08 + .84 * u, v); q = cp(.08 + .84 * u, min(1.12, v + .20)); feather(B, (p[0], p[1] + .018, p[2]), (q[0] * 1.03, q[1] + .045, q[2]), .042, (blue, ink, white, ink)[i % 4], cw)
    for s in (-1, 1): feather(B, (s * .03, .19, z(.86)), (s * .075, .42, z(.16)), .050, blue, cw)
    # head: deep hood, long pale beak, round glass eyes
    zz = J['head'][2]
    B.add(tube([(0, .01, z(1.57)), (0, 0, zz + .02)], [(.044, .046), (.044, .048)], seg=8, sub=1).paint(ink, CLOTH, 'neck'))
    B.add(tube([(0, -.02, zz - .03), (0, -.012, zz + .05), (0, -.004, zz + .14), (0, .004, zz + .21)], [(.050, .055), (.080, .088), (.080, .094), (.03, .03)], seg=12).paint(ink, CLOTH, 'head'))
    B.add(tube([(0, -.075, zz + .070), (0, -.140, zz + .058), (0, -.225, zz + .018), (0, -.300, zz - .055), (0, -.325, zz - .105)], [(.050, .050), (.040, .040), (.026, .027), (.012, .014), (.002, .002)], seg=10, sub=3).paint('#cfc3a4', BONE, 'head', wear=.5))
    B.add(tube([(0, -.10, zz + .034), (0, -.20, zz + .002), (0, -.29, zz - .062)], [(.036, .006), (.024, .005), (.008, .004)], seg=6, sub=2).paint('#2a2018', BONE, 'head', wear=0))
    for i in range(4): B.both(rock(.006, i, 1, 1).move(.040 - .006 * i, -.120 - .030 * i, zz + .070 - .010 * i).paint(gold, METAL, 'head', wear=1))
    B.both(lathe([(.030, 0), (.031, .012), (.022, .018), (.020, .012)], seg=11).rot(90, 0, 24).move(.040, -.084, zz + .108).paint(gold, METAL, 'head', wear=.9)); B.both(lathe([(.021, 0), (.012, .012), (.001, .016)], seg=9).rot(90, 0, 24).move(.041, -.090, zz + .108).paint('#8fb4ff', GLOW, 'head'))
    B.add(shell([(0, .012, zz - .06), (0, .012, zz + .06), (0, .012, zz + .17), (0, .035, zz + .255)], [(.105, .115), (.118, .128), (.106, .118), (.030, .035)], -42, 222, seg=16, thick=.018, sub=2).rough(.006, 10, 6).paint(ink, CLOTH, 'head'))
    for i in range(7): t = (i - 3) / 3; feather(B, (.030 * t, .02, zz + .235), (.13 * t, .20 + .03 * (1 - abs(t)), zz + .33 - .13 * abs(t)), .026, white if i % 3 == 0 else ink, 'head')
    # sickles: a black moon in the right hand, its smaller brother hooked in the left
    def sickle(s, bone):
        pts = []; n = 9
        for i in range(n): a = R(200 - 215 * i / (n - 1)); pts.append((0, -.17 * s + .235 * s * math.cos(a) * -1 - .06 * s, .36 * s + .235 * s * math.sin(a)))
        P = [lathe([(.016, -.16), (.020, -.14), (.014, -.10), (.013, .20 * s), (.018, .22 * s)], seg=8).paint(lea, WOOD, bone), tube(pts, [(.010, .020 * s), (.010, .034 * s), (.010, .042 * s), (.010, .044 * s), (.009, .042 * s), (.008, .036 * s), (.007, .027 * s), (.005, .016 * s), (.001, .002)], seg=6, sub=2, ref=(1, 0, 0)).paint(steel, METAL, bone, wear=.9),
             tube([(0, 0, .16 * s), (0, .02 * s, .24 * s), pts[1]], [.017, .016, .012], seg=7).paint(gold, METAL, bone, wear=.8), tube([(x * .98, y, w) for x, y, w in pts[1:-1]], [(.012, .006 * s)] * (n - 2), seg=5, sub=2, ref=(1, 0, 0)).paint('#8a5cff', GLOW, bone)]
        return P
    for w in sickle(1.35, 'weapon'): B.add(w.rot(90).move(-h[0], h[1], h[2]))
    for w in sickle(1.0, 'hand.L'): B.add(w.rot(118).move(h[0], h[1], h[2]))
    bones = human_bones(J, cape=4, cape_y=.13, cape_len=1.25)
    stance = {'hips': (8, 0, -16, 0, 0, -.09), 'spine': (10, 0, 6), 'chest': (8, 0, 8), 'head': (-16, 0, 6), 'armU.R': Rr(6, 30, 0), 'armL.R': (-46, 0, 0), 'weapon': (16, 0, 0), 'armU.L': L(-16, 28), 'armL.L': (-58, 0, 0), 'legU.L': L(-32, 8), 'legL.L': (40, 0, 0), 'legU.R': Rr(12, 11), 'legL.R': (32, 0, 0), 'foot.R': (-30, 0, 0), 'cape1': (6, 0, 0), 'cape2': (4, 0, 0)}
    return B, bones, hero_clips(stance, run_arm=(Rr(48, 26, 6), (-22, 0, 0), (0, 0, 0)), run_off=(L(46, 26), (-24, 0, 0))), 'characters/magpie.glb', {}


HEROES = dict(lamplighter=lamplighter, magpie=magpie, oathless=hero)
if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:]; out, prev, names = args[0], args[1], args[2:] or list(HEROES)
    for n in names:
        reset(); B, bones, clips, path, opt = HEROES[n]()
        ob, V, own = build_mesh(n, list(B), ao_dist=opt.get('ao', .45), grime_h=opt.get('grime', .4), uvscale=opt.get('uv', 1.0))
        arm = rig(ob, V, own, B, bones); animate(arm, clips); full = os.path.join(out, path); os.makedirs(os.path.dirname(full), exist_ok=True); export(full)
        print('MODEL', n, 'tris', ob['tris'], 'bones', len(bones), 'clips', list(clips), flush=True)
        if prev != '-':
            for i, (act, fr, az) in enumerate((('idle', 1, -34), ('idle', 1, 146), ('run', 6, -60), ('jump', 11, -40), ('slash1', 7, -34))): preview(os.path.join(prev, f'{n}_{i}.png'), [ob], (420, 480), fr, act, arm, azim=az)
