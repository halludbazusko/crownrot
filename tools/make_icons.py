"""Draws every weapon, relic, boon and synergy icon as 32x32 pixel art, then packs one atlas. usage: make_icons.py <out dir> [preview.png]"""
import sys, math, json
from PIL import Image, ImageDraw
OUT = sys.argv[1]; S = 32
PAL = dict(steel='141a26 3a4a66 7690b4 b8cde6 f4faff', fire='2a080a 8a1c10 e2501a ff9f34 ffe69a', lightning='101440 2b4fc0 58aaff a8e4ff ffffff', ice='0d2636 25708f 5cc0d4 aaeef0 ffffff', dark='0e0519 40157a 7c30c8 b566f2 f0d2ff',
           holy='33200a 8a5a18 d99a2c ffd566 fff8d8', arcane='2a0730 7c1a80 d43ca4 ff8ccc ffe6f4', hostile='260409 7a0c1c d0202e ff6450 ffd0bc', royal='06202f 0f5f82 25a4cc 86dcff e8faff', poison='0e1f08 2c5e14 5aa326 9adc40 eeffb0',
           gold='2a1a0c 6e4a1e b8822e e8bc58 fff0b4', bone='241c18 5e5042 9c8a70 d2c2a0 fbf2d8', wood='1a100c 48301e 7a5230 a87c4a dcb880', cloth='1c0a10 541624 8e2636 c24a4c f09a80', green='0c1c14 1e4a30 3c8050 74b878 ccf0b8', grey='101216 32363e 5c626c 8e949c d2d6da')
def P(n): return [tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,) for h in PAL[n].split()]
class I:
    """Shapes are filled at 4x, shaded by light direction, reduced with nearest sampling and outlined."""
    def __init__(s): s.im = Image.new('RGBA', (S, S)); s.px = s.im.load()
    def fill(s, f, pal, shade=None):
        p = P(pal)
        for y in range(S):
            for x in range(S):
                if f(x + .5, y + .5):
                    v = shade(x + .5, y + .5) if shade else .5 + (16 - x) * .012 + (16 - y) * .02
                    q = max(0, min(3.99, v * 4)); q += ((x + y) % 2) * .35 - .17; s.px[x, y] = p[1 + max(0, min(3, int(q)))]
        return s
    def poly(s, pts, pal, sh=None):
        m = Image.new('L', (S * 4, S * 4)); ImageDraw.Draw(m).polygon([(a * 4, b * 4) for a, b in pts], fill=255); g = m.load(); return s.fill(lambda x, y: g[int(x * 4), int(y * 4)] > 0, pal, sh)
    def circ(s, cx, cy, r, pal, r0=0, sh=None): return s.fill(lambda x, y: r0 <= math.hypot(x - cx, y - cy) <= r, pal, sh or (lambda x, y: .55 - ((x - cx) + (y - cy)) / (r * 3.2)))
    def line(s, pts, w, pal, sh=None):
        def d(x, y):
            for (a, b), (c, e) in zip(pts, pts[1:]):
                l = (c - a) ** 2 + (e - b) ** 2; t = max(0, min(1, ((x - a) * (c - a) + (y - b) * (e - b)) / l)) if l else 0
                if math.hypot(x - a - t * (c - a), y - b - t * (e - b)) <= w / 2: return True
            return False
        return s.fill(d, pal, sh)
    def sword(s, x0, y0, x1, y1, w, pal='steel', hilt='gold'):
        a = math.atan2(y1 - y0, x1 - x0); c, n = math.cos(a), math.sin(a); L = math.hypot(x1 - x0, y1 - y0); q = lambda t, o: (x0 + c * t - n * o, y0 + n * t + c * o)
        s.poly([q(L * .28, w), q(L * .9, w * .8), q(L, 0), q(L * .28, 0)], pal, lambda x, y: .35); s.poly([q(L * .28, 0), q(L, 0), q(L * .9, -w * .8), q(L * .28, -w)], pal, lambda x, y: .85)
        s.line([q(L * .26, -w * 2.6), q(L * .26, w * 2.6)], 2.4, hilt); s.line([q(0, 0), q(L * .24, 0)], 2.2, 'wood'); s.circ(*q(0, 0), 1.8, hilt); return s
    def flame(s, cx, by, h, w, pal='fire'):
        for k, v in ((1, .3), (.68, .62), (.36, .95)):
            s.fill(lambda x, y: (lambda t: 0 <= t <= 1 and abs(x - cx - math.sin(t * 5 + cx) * w * .16 * t) < w * .5 * k * (math.sin(math.pi * min(1, t * .85 + .16)) ** .8) * (1 - t * .55))((by - y) / (h * (.55 + .45 * k))), pal, lambda x, y: v)
        return s
    def bolt(s, pts, w, pal='lightning'): s.line(pts, w + 2, pal, lambda x, y: .3); return s.line(pts, w, pal, lambda x, y: .98)
    def star(s, cx, cy, r, pal, n=4, k=.28):
        return s.poly([(cx + math.cos(i * math.pi / n - math.pi / 2) * (r if i % 2 == 0 else r * k), cy + math.sin(i * math.pi / n - math.pi / 2) * (r if i % 2 == 0 else r * k)) for i in range(2 * n)], pal, lambda x, y: 1.05 - math.hypot(x - cx, y - cy) / r * .8)
    def crystal(s, cx, cy, a, L, w, pal='ice'):
        c, n = math.cos(a), math.sin(a); q = lambda t, o: (cx + c * t - n * o, cy + n * t + c * o)
        s.poly([q(-L * .5, 0), q(-L * .25, w), q(L * .2, w), q(L * .55, 0)], pal, lambda x, y: .35); return s.poly([q(-L * .5, 0), q(-L * .25, -w), q(L * .2, -w), q(L * .55, 0)], pal, lambda x, y: .82)
    def skull(s, cx, cy, r, pal='bone'):
        s.circ(cx, cy, r, pal); s.fill(lambda x, y: abs(x - cx) < r * .58 and cy < y < cy + r * 1.45, pal)
        for q in (-1, 1): s.fill(lambda x, y: math.hypot(x - cx - q * r * .42, y - cy - r * .12) < r * .28, 'dark', lambda x, y: -.2)
        s.fill(lambda x, y: abs(x - cx) < r * .5 and cy + r * 1.42 > y > cy + r * .95 and int(x - cx + 50) % 3 == 0, 'dark', lambda x, y: -.1); return s
    def done(s):
        o = Image.new('RGBA', (S, S)); q = o.load()
        for y in range(S):
            for x in range(S):
                if s.px[x, y][3]: q[x, y] = s.px[x, y]
                elif any(0 <= x + a < S and 0 <= y + b < S and s.px[x + a, y + b][3] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): q[x, y] = (9, 7, 12, 255)
        return o
def arc(i, cx, cy, r, r0, a0, a1, pal, dx=0, dy=0):
    return i.fill(lambda x, y: math.hypot(x - cx, y - cy) <= r and math.hypot(x - cx - dx, y - cy - dy) >= r0 and a0 <= math.degrees(math.atan2(y - cy, x - cx)) % 360 <= a1, pal, lambda x, y: math.hypot(x - cx, y - cy) / r * 1.5 - .6)
A = {}
def icon(f): A[f.__name__] = f(I()).done(); return f
@icon
def oathblade(i): arc(i, 14, 18, 15, 11, 200, 359, 'steel'); return i.sword(5, 28, 26, 6, 2.2)
@icon
def kingsbane(i): arc(i, 13, 19, 16.5, 12, 190, 359, 'holy'); arc(i, 15, 17, 11, 8.6, 10, 130, 'royal'); return i.sword(4, 28, 28, 4, 2.7, 'holy', 'hostile')
@icon
def revenant(i): i.sword(8, 27, 8, 5, 1.7, 'royal'); i.sword(24, 5, 24, 27, 1.7, 'royal'); return i.sword(16, 29, 16, 3, 2.1, 'royal')
@icon
def blade_choir(i):
    for k in range(6): a = k * math.pi / 3 + .3; i.sword(16 + math.cos(a) * 4, 16 + math.sin(a) * 4, 16 + math.cos(a) * 14.5, 16 + math.sin(a) * 14.5, 1.7, 'royal')
    return i.circ(16, 16, 3, 'gold')
@icon
def gravecleaver(i): i.flame(8, 30, 12, 9); i.flame(24, 30, 13, 9); return i.sword(16, 2, 16, 29, 3.6, 'grey', 'hostile')
@icon
def cinder(i): i.line([(3, 6), (14, 15)], 5, 'fire', lambda x, y: .1 + (x + y) / 60); i.line([(10, 3), (18, 13)], 3, 'fire', lambda x, y: .1 + (x + y) / 60); return i.circ(20, 19, 8.5, 'fire', sh=lambda x, y: 1.15 - math.hypot(x - 19, y - 18) / 8)
@icon
def sunfall(i): i.star(16, 16, 15.5, 'fire', 8, .62); return i.circ(16, 16, 8.6, 'fire', sh=lambda x, y: 1.3 - math.hypot(x - 15, y - 15) / 9)
@icon
def serpents(i): i.line([(5, 27), (12, 24), (10, 17), (18, 14), (17, 8), (24, 7)], 5, 'fire', lambda x, y: .15 + (32 - y) / 34); i.circ(25, 7, 3.6, 'fire', sh=lambda x, y: .95); return i.fill(lambda x, y: math.hypot(x - 26, y - 6.5) < 1, 'dark', lambda x, y: -.2)
@icon
def fallen_star(i):
    for k, w in ((0, 6), (-5, 3), (5, 3)): i.line([(27 + k * .5, 2 + abs(k) * .3), (14 + k, 17)], w, 'fire', lambda x, y: .12 + y / 26)
    i.circ(11, 21, 8, 'grey'); return i.fill(lambda x, y: math.hypot(x - 11, y - 21) < 7.6 and (abs(x - y + 9) < 1.2 or abs(x + y - 33) < 1.1), 'fire', lambda x, y: .85)
@icon
def stormcall(i): i.bolt([(19, 2), (10, 15), (18, 15), (9, 30)], 2.6); i.bolt([(18, 15), (27, 21), (24, 27)], 1.4); return i
@icon
def tempest(i): i.poly([(3, 24), (3, 9), (9, 16), (16, 5), (23, 16), (29, 9), (29, 24)], 'lightning'); i.bolt([(18, 8), (12, 18), (19, 18), (13, 30)], 2.2); return i
@icon
def thunderlance(i): i.line([(4, 28), (21, 11)], 3, 'lightning'); i.poly([(29, 3), (25, 15), (17, 7)], 'lightning', lambda x, y: .8); return i.bolt([(6, 14), (11, 17), (10, 22), (18, 25)], 1.2)
@icon
def skywrath(i): i.circ(10, 9, 6, 'grey'); i.circ(19, 8, 7, 'grey'); i.circ(24, 11, 5, 'grey'); i.fill(lambda x, y: 5 < x < 28 and 9 < y < 15, 'grey', lambda x, y: .2); return i.bolt([(17, 14), (12, 22), (19, 21), (14, 31)], 2.2)
@icon
def rimeshard(i): i.crystal(9, 20, -.55, 19, 2.8); i.crystal(16, 13, -.8, 22, 3.2); return i.crystal(22, 23, -1.0, 17, 2.6)
@icon
def winters_end(i):
    for k in range(8): a = k * math.pi / 4 + .39; i.crystal(16 + math.cos(a) * 9, 16 + math.sin(a) * 9, a, 13, 2.4)
    return i.circ(16, 16, 3.6, 'ice', sh=lambda x, y: .95)
@icon
def frostbloom(i):
    for k in range(6): a = k * math.pi / 3 - math.pi / 2; i.line([(16, 16), (16 + math.cos(a) * 14, 16 + math.sin(a) * 14)], 2.2, 'ice', lambda x, y: .9); [i.line([(16 + math.cos(a) * 8, 16 + math.sin(a) * 8), (16 + math.cos(a + d) * 12.5, 16 + math.sin(a + d) * 12.5)], 1.8, 'ice') for d in (-.38, .38)]
    return i
@icon
def glacier(i): i.crystal(7, 23, -1.7, 14, 3); i.crystal(25, 22, -1.35, 17, 3.2); i.crystal(16, 17, -1.55, 27, 4.4); return i.fill(lambda x, y: y > 26 + math.sin(x) and 2 < x < 30 and y < 30, 'ice', lambda x, y: .3)
@icon
def voidorb(i): i.circ(16, 16, 13, 'dark', sh=lambda x, y: (math.hypot(x - 16, y - 16) - 7) / 5.5); return i.circ(12, 11, 2, 'dark', sh=lambda x, y: .95)
@icon
def event_horizon(i): i.fill(lambda x, y: ((x - 16) / 15.5) ** 2 + ((y - 16) / 5) ** 2 < 1, 'dark', lambda x, y: .95 - abs(x - 16) / 24); i.circ(16, 16, 9, 'dark', sh=lambda x, y: (math.hypot(x - 16, y - 16) - 6.4) / 2.2); return i.fill(lambda x, y: ((x - 16) / 15.5) ** 2 + ((y - 16) / 5) ** 2 < 1 and y > 17.2, 'dark', lambda x, y: .98 - abs(x - 16) / 24)
@icon
def soulskulls(i): i.flame(16, 30, 28, 26, 'dark'); return i.skull(16, 16, 7.6)
@icon
def black_moon(i): i.circ(16, 16, 14.5, 'dark', 12.6); i.fill(lambda x, y: math.hypot(x - 16, y - 16) < 12.2 and math.hypot(x - 20.5, y - 13) > 9.6, 'dark', lambda x, y: 1.15 - (x + y) / 60); i.fill(lambda x, y: math.hypot(x - 20.5, y - 13) < 5.4 and math.hypot(x - 23, y - 11) > 4.6, 'hostile', lambda x, y: .8); return i.star(9, 23, 4, 'arcane')
@icon
def gloomsickle(i): i.fill(lambda x, y: math.hypot(x - 16, y - 16) < 14 and math.hypot(x - 21.5, y - 20) > 11.5, 'dark', lambda x, y: 1.1 - (x + y) / 44); return i.circ(24, 24, 1.8, 'dark')
@icon
def judgement(i): i.fill(lambda x, y: abs(x - 16) < 3 + y * .12, 'holy', lambda x, y: 1.1 - abs(x - 16) / 8); return i.fill(lambda x, y: .8 < ((x - 16) / 13) ** 2 + ((y - 26) / 4) ** 2 < 1.5 and y < 31.5, 'holy')
@icon
def sigils(i): i.star(22, 9, 8, 'arcane'); i.star(9, 16, 6.5, 'arcane'); i.star(20, 24, 6, 'arcane'); return i
# relics
@icon
def whetstone(i): i.poly([(3, 22), (12, 13), (29, 17), (20, 27)], 'grey', lambda x, y: .75); i.poly([(3, 22), (20, 27), (20, 31), (3, 26)], 'grey', lambda x, y: .2); return i.sword(7, 24, 27, 4, 1.7)
@icon
def headsman(i): i.poly([(16, 2), (25, 9), (27, 28), (16, 31), (5, 28), (7, 9)], 'cloth'); [i.fill(lambda x, y, q=q: abs(x - 16 - q * 4.5) < 2.3 and abs(y - 15) < 1.6, 'dark', lambda x, y: -.2) for q in (-1, 1)]; return i
@icon
def war_drum(i): i.fill(lambda x, y: abs(x - 16) < 11 and 10 < y < 26, 'cloth', lambda x, y: .75 - abs(x - 14) / 20); i.fill(lambda x, y: ((x - 16) / 11.5) ** 2 + ((y - 10) / 4) ** 2 < 1, 'bone', lambda x, y: .8); [i.line([(6 + k * 5, 12), (8.5 + k * 5, 25)], 1.2, 'gold') for k in range(4)]; return i.line([(20, 8), (29, 2)], 2, 'wood')
@icon
def quickening(i): i.circ(16, 20, 9.5, 'grey', 8); i.circ(16, 20, 8, 'hostile'); i.fill(lambda x, y: abs(x - 16) < 3 and 5 < y < 12, 'grey'); return i.fill(lambda x, y: abs(x - 16) < 4 and 2 < y < 6, 'wood')
@icon
def deep_well(i): i.fill(lambda x, y: ((x - 16) / 13) ** 2 + ((y - 23) / 7) ** 2 < 1, 'grey'); i.fill(lambda x, y: ((x - 16) / 9.5) ** 2 + ((y - 22) / 4.4) ** 2 < 1, 'royal', lambda x, y: .3 + (y - 18) / 12); return i.poly([(16, 2), (20.5, 11), (16, 15.5), (11.5, 11)], 'royal', lambda x, y: .9 - (x - 12) / 16)
@icon
def many_hands(i): i.fill(lambda x, y: abs(x - 16) < 9 and 18 < y < 30, 'gold'); [i.line([(16, 19), (16 + d * 1.0, 8 + abs(d) * .35), (16 + d * 1.3, 3.5 + abs(d) * .4)], 2.6, 'bone') for d in (-9, -4.5, 0, 4.5, 9)]; return i.fill(lambda x, y: abs(x - 16) < 2 and abs(y - 24) < 3, 'hostile')
@icon
def falcon(i): i.poly([(3, 8), (15, 13), (27, 3), (29, 9), (19, 18), (22, 27), (15, 22), (8, 28), (11, 18)], 'wood', lambda x, y: .9 - y / 34); i.circ(17, 12.5, 2.6, 'bone'); return i
@icon
def ember_heart(i): i.fill(lambda x, y: (lambda a, b: (a * a + b * b - 1) ** 3 - a * a * b ** 3 < 0)((x - 16) / 11, (17 - y) / 11), 'hostile'); return i.flame(16, 24, 15, 11)
@icon
def grave_soil(i): i.fill(lambda x, y: math.hypot(x - 16, (y - 20) * 1.05) < 11, 'wood'); i.poly([(10, 4), (22, 4), (19, 11), (13, 11)], 'wood', lambda x, y: .8); i.line([(11, 11), (21, 11)], 2, 'gold'); return i.skull(16, 19, 4)
@icon
def heartwood(i): i.circ(16, 17, 12, 'wood'); i.circ(16, 17, 8, 'wood', 6.6, lambda x, y: .9); i.circ(16, 17, 3.6, 'green'); return i.line([(16, 1), (16, 6)], 2, 'gold')
@icon
def plate(i): i.poly([(4, 6), (12, 4), (16, 8), (20, 4), (28, 6), (26, 18), (23, 29), (9, 29), (6, 18)], 'steel', lambda x, y: .9 - x / 40 - y / 80); i.line([(16, 8), (16, 29)], 1.2, 'steel', lambda x, y: .1); return i.line([(8, 20), (24, 20)], 1.4, 'gold')
@icon
def pilgrim(i): i.poly([(10, 3), (20, 3), (20, 18), (29, 22), (29, 28), (8, 28), (9, 16)], 'wood'); i.fill(lambda x, y: 7 < x < 30 and 27 < y < 30, 'grey', lambda x, y: .2); [i.line([(12, y), (19, y + 1)], 1.3, 'bone') for y in (8, 12, 16)]; return i
@icon
def censer(i): i.circ(16, 22, 7.5, 'gold'); i.fill(lambda x, y: abs(x - 16) < 5 and abs(y - 22) < .9, 'fire'); [i.line([(16 + d * 6, 20), (16, 6)], 1.2, 'gold') for d in (-1, 1)]; i.line([(16, 14), (13, 10), (18, 6), (14, 1)], 2, 'grey', lambda x, y: .9); return i
@icon
def lodestone(i): i.fill(lambda x, y: (6.5 < math.hypot(x - 16, y - 14) < 12.5 and y < 14) or (6.5 < abs(x - 16) < 12.5 and 14 <= y < 27), 'hostile'); i.fill(lambda x, y: 6.5 < abs(x - 16) < 12.5 and 22 < y < 28, 'steel', lambda x, y: .85); return i.star(16, 24, 5, 'xp' if 'xp' in PAL else 'green')
@icon
def shadowstep(i): i.circ(16, 16, 13, 'gold', 10); i.fill(lambda x, y: math.hypot(x - 16, y - 16) < 10 and math.hypot(x - 20, y - 14) > 8.5, 'dark', lambda x, y: .7); return i.line([(4, 27), (28, 5)], 2.2, 'steel')
@icon
def coin(i): i.circ(16, 16, 13, 'gold'); i.circ(16, 16, 10.8, 'gold', 9.6, lambda x, y: .1); return i.skull(16, 14.5, 5, 'gold')
# boons
@icon
def corpse_bloom(i): i.star(16, 17, 15, 'fire', 7, .55); return i.skull(16, 15, 6.4)
@icon
def venom(i): i.poly([(16, 2), (25, 18), (22, 27), (16, 30), (10, 27), (7, 18)], 'poison'); return i.circ(12.6, 19, 2.2, 'poison', sh=lambda x, y: .98)
@icon
def ember_ring(i):
    i.circ(16, 16, 11, 'gold', 9.4)
    for k in range(3): a = k * 2.094 - 1.57; i.circ(16 + math.cos(a) * 10.5, 16 + math.sin(a) * 10.5, 4.6, 'fire', sh=lambda x, y, a=a: 1.2 - math.hypot(x - 16 - math.cos(a) * 10.5, y - 16 - math.sin(a) * 10.5) / 4.4)
    return i
@icon
def storm_eye(i): i.fill(lambda x, y: abs(y - 16) < 9 * math.cos((x - 16) / 15 * 1.57), 'lightning', lambda x, y: .8); i.circ(16, 16, 6, 'dark'); return i.bolt([(17, 10), (14, 16), (18, 16), (15, 22)], 1.3)
@icon
def bloodpact(i): i.poly([(16, 1), (24, 15), (16, 22), (8, 15)], 'hostile'); i.circ(16, 15, 7, 'hostile'); return i.fill(lambda x, y: 25 < y < 28 + math.sin(x * .9) and 5 < x < 27, 'hostile', lambda x, y: .3)
@icon
def twin_oath(i): i.sword(4, 28, 27, 5, 2); return i.sword(28, 28, 5, 5, 2)
@icon
def glass_crown(i): i.poly([(3, 26), (3, 8), (10, 16), (16, 4), (22, 16), (29, 8), (29, 26)], 'ice'); i.line([(4, 24), (28, 24)], 2.4, 'ice', lambda x, y: .95); return i.line([(17, 8), (14, 15), (18, 20), (15, 26)], 1, 'ice', lambda x, y: -.1)
@icon
def second_vow(i): i.star(16, 14, 13.5, 'holy', 8, .7); i.circ(16, 14, 6.5, 'dark'); i.sword(16, 1, 16, 30, 1.9, 'holy'); return i
@icon
def chain_reaction(i): i.star(9, 10, 8.5, 'fire', 6, .5); i.star(23, 13, 7.5, 'fire', 6, .5); return i.star(14, 24, 7.5, 'fire', 6, .5)
@icon
def kings_wrath(i): i.poly([(3, 27), (2, 9), (10, 16), (16, 3), (22, 16), (30, 9), (29, 27)], 'gold'); i.line([(4, 25), (28, 25)], 2.6, 'gold', lambda x, y: .95); [i.circ(x, 20, 2, 'hostile') for x in (9, 16, 23)]; return i
@icon
def worldbreaker(i): i.circ(16, 18, 12, 'grey'); i.line([(15, 5), (18, 13), (13, 18), (18, 24), (16, 31)], 2.6, 'fire', lambda x, y: .95); i.line([(13, 18), (5, 21)], 1.6, 'fire'); return i.line([(18, 13), (26, 14)], 1.6, 'fire')
@icon
def rest(i): i.line([(5, 27), (27, 23)], 3.4, 'wood'); i.line([(5, 23), (27, 27)], 3.4, 'wood'); return i.flame(16, 24, 21, 17)
@icon
def hollow_king(i): i.skull(16, 17, 8, 'bone'); return i.poly([(6, 13), (5, 2), (11, 7), (16, 1), (21, 7), (27, 2), (26, 13)], 'gold')
@icon
def oathless(i): i.poly([(16, 2), (26, 10), (26, 21), (16, 31), (6, 21), (6, 10)], 'steel'); i.fill(lambda x, y: abs(y - 15) < 1.5 and abs(x - 16) < 7, 'fire', lambda x, y: .9); i.line([(16, 17), (16, 27)], 1.4, 'steel', lambda x, y: 0); return i.poly([(14, 1), (18, 1), (22, 10), (16, 8), (12, 9)], 'cloth')
def duo(a, b):
    i = I(); i.circ(16, 16, 14.5, 'gold', 12.8); m = lambda e, x, y, k: (i.flame(x, y + 7, 14, 11) if e == 'fire' else i.crystal(x, y, -1.2, 14, 3) if e == 'ice' else i.bolt([(x + 2, y - 7), (x - 2, y), (x + 2, y), (x - 2, y + 7)], 1.8) if e == 'lightning' else i.sword(x - 5, y + 6, x + 5, y - 7, 1.6) if e == 'sword' else i.star(x, y, 7, 'holy') if e == 'holy' else i.star(x, y, 7, 'arcane') if e == 'arcane' else i.circ(x, y, 5.5, 'dark', sh=lambda u, v: (math.hypot(u - x, v - y) - 2.6) / 2.8))
    m(a, 10.5, 15, 0); m(b, 21, 17, 1); return i.done()
for s in json.load(open('data/synergies.json', encoding='utf-8')): k = list(s['needs']); A['syn_' + s['id']] = duo(k[0], k[-1])
names = sorted(A); C = 12; at = Image.new('RGBA', (C * S, ((len(names) + C - 1) // C) * S)); idx = {}
for n, k in enumerate(names): at.paste(A[k], (n % C * S, n // C * S)); idx[k] = [n % C * S, n // C * S]
at.save(OUT + '/icons.png'); json.dump(idx, open(OUT + '/icons.json', 'w')); print(len(names), 'icons')
if len(sys.argv) > 2: b = Image.new('RGBA', at.size, (38, 34, 42, 255)); b.alpha_composite(at); b.resize((at.width * 4, at.height * 4), 0).convert('RGB').save(sys.argv[2])
