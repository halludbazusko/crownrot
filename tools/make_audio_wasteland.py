"""Sound and score of the Ashen Wasteland, synthesised from scratch. usage: make_audio_wasteland.py sfx|pad|pulse|drums|choir|boss|bossc <out>
Map three limps: ten quavers to the bar, 3+3+2+2, in C phrygian, on anvils, bellows and low brass."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_audio import *
import make_audio as A
A.rng = rng = np.random.default_rng(53); A.nz = nz = lambda d: rng.standard_normal(int(d * SR))
n_ = lambda d: int(d * SR)
def anvil(f, d=.9, bright=1.0): return sum(a * np.sin(2 * np.pi * f * r * T(d) + r) * np.exp(-T(d) / (d * k)) for r, a, k in ((1, .7, .34), (2.76, 1, .22), (5.40, .7 * bright, .13), (8.93, .45 * bright, .07), (11.6, .3 * bright, .04))) + .5 * filt(nz(d), 2500, 9000) * env(n_(d), .0003, .006)
def bell(f, d): return sum(a * np.sin(2 * np.pi * f * r * (1 + det) * T(d)) * np.exp(-T(d) / (d * k)) for r, a, k in ((.5, .6, .45), (1, 1, .36), (1.19, .7, .30), (1.5, .4, .24), (2, .8, .20), (2.74, .5, .13), (3.76, .4, .09), (5.1, .3, .05)) for det in (0, .0016))
def slump(d, f0, f1, k=.3): return sat(sweep(f0, f1, d) * env(n_(d), .002, d * k) * 2.2, 1)
def sizzle(d, a, r): return filt(nz(d), 3200, 9500) * env(n_(d), a, r) * (.6 + .8 * np.abs(filt(nz(d), 6, 30) * 6))
def rumble(d, lo=26, hi=150): return sat(filt(nz(d), lo, hi) * 2.4 * (1 + .6 * filt(nz(d), 3, 11) * 12), 1.6)
def groan(fs, d, g=.02): f = np.interp(np.linspace(0, 1, n_(d)), np.linspace(0, 1, len(fs)), fs); return voice(f, d, [(280, 160, 1), (620, 220, .7), (1500, 500, .25)], g, .8) + .8 * voice(f * .5, d, [(180, 120, 1), (420, 200, .6)], .03, 1.0) + .35 * voice(f * 1.49, d, AH, .03, .4)


def sfx(out):
    S = {}
    S['tide_warn'] = verb(mix((rumble(2.0) * np.linspace(.2, 1, n_(2.0)) ** 1.5, 1, 0), (sweep(38, 92, 2.0) * np.linspace(0, 1, n_(2.0)) ** 2, .7, 0), *[(filt(nz(.09), 700, 4200) * env(n_(.09), .0004, .012), rng.uniform(.3, .8), 1.95 * rng.random() ** .6) for _ in range(26)]), 1.0, .25, 2600)
    S['tide'] = verb(mix((slump(1.2, 130, 32), 1.2, 0), (movebp(nz(3.0), 300, 1500, .9) * env(n_(3.0), .03, 1.1), 1, 0), (rumble(3.0) * env(n_(3.0), .02, 1.2), .9, 0), (crackle(2.8, 90, .003) * env(n_(2.8), .05, 1.0), .5, .1), (sizzle(2.8, .1, .9), .22, .1)), 1.4, .3, 4200)
    S['magma'] = verb(mix((slump(.6, 170, 40), 1, 0), (movebp(nz(.9), 240, 1900, .8) * env(n_(.9), .006, .22), 1, 0), (sizzle(.9, .02, .25), .3, .04), (crackle(.7, 120, .002) * env(n_(.7), .01, .2), .4, .05)), .9, .22, 5200)
    S['magma_hit'] = verb(mix((slump(.5, 210, 46, .22), 1, 0), (filt(nz(.4), 160, 1300) * env(n_(.4), .001, .06), .9, 0), (sizzle(1.0, .01, .3), .38, .03), *[(filt(nz(.05), 600, 3500) * env(n_(.05), .0004, .008), .5, .03 + rng.random() * .25) for _ in range(6)]), .8, .2, 5200)
    S['hill_groan'] = verb(mix((groan([44, 58, 52, 38], 2.4) * env(n_(2.4), .5, .9), 1, 0), (rumble(2.4, 24, 90) * env(n_(2.4), .4, .9), .8, 0)), 2.6, .7, 1500)
    S['cold_bell'] = verb(mix((bell(392, 3.2), 1, 0), (bell(392 * 1.498, 2.4), .35, .01), (anvil(1568, .5), .3, 0), (sizzle(1.4, .02, .5), .35, .02), (movebp(nz(1.6), 6500, 1800, .5) * env(n_(1.6), .01, .5), .3, 0)), 2.8, .5, 9000)
    S['die_cinder'] = mix((filt(nz(.22), 300, 2600) * env(n_(.22), .001, .04), .9, 0), *[(filt(nz(.05), rng.uniform(500, 1800), rng.uniform(2600, 6000)) * env(n_(.05), .0004, .009), rng.uniform(.4, .9), rng.random() ** 1.6 * .26) for _ in range(11)], (sizzle(.4, .005, .1), .25, .02), (sweep(170, 80, .16) * env(n_(.16), .001, .05), .7, 0))
    S['flame_breath'] = mix((movebp(nz(1.7), 500, 1500, .9) * env(n_(1.7), .12, .8), 1, 0), (rumble(1.7, 50, 260) * env(n_(1.7), .1, .8), .7, 0), (crackle(1.6, 110, .002) * env(n_(1.6), .1, .7), .35, 0))
    S['burrow'] = verb(mix((rumble(.7, 40, 300) * env(n_(.7), .01, .22), 1, 0), (filt(nz(.7), 500, 3800) * env(n_(.7), .004, .16), .8, 0), (groan([210, 330, 160], .6) * env(n_(.6), .02, .2), .7, .04)), .8, .2, 4500)
    d = 3.4; S['colossus_roar'] = verb(sat(mix((groan([46, 74, 82, 78, 60, 40], d) * env(n_(d), .18, 1.5), 1.3, 0), (rumble(d) * env(n_(d), .1, 1.3), .7, 0), (movebp(nz(d), 200, 900, .8) * env(n_(d), .25, 1.2), .5, 0), (crackle(d, 60, .003) * env(n_(d), .1, 1.2), .3, 0)), 2.2), 3.0, .5, 3400)
    S['colossus_fist'] = verb(mix((slump(1.3, 110, 24, .35), 1.5, 0), (filt(nz(.5), 60, 900) * env(n_(.5), .0008, .09), 1.2, 0), (rumble(1.5) * env(n_(1.5), .002, .4), .8, 0), *[(filt(nz(.08), 300, 2600) * env(n_(.08), .0005, .014), rng.uniform(.3, .8), .04 + rng.random() ** 1.5 * .8) for _ in range(20)]), 1.8, .35, 3000)
    d = 3.2; S['colossus_breath'] = verb(mix((movebp(nz(d), 260, 1300, .9) * env(n_(d), .2, 1.8), 1, 0), (rumble(d, 30, 220) * env(n_(d), .15, 1.8), 1, 0), (groan([60, 88, 84, 70], d) * env(n_(d), .2, 1.6), .6, 0), (crackle(d, 130, .002) * env(n_(d), .2, 1.6), .35, 0)), 1.4, .25, 4200)
    d = 3.6; S['pour'] = verb(mix((movebp(nz(d), 120, 1100, .8) * env(n_(d), .5, 1.6), 1, 0), (rumble(d) * env(n_(d), .3, 1.7), 1.2, 0), (sizzle(d, .7, 1.5), .4, 0), (slump(1.6, 90, 26), 1.2, .35)), 2.2, .4, 5000)
    d = 5.2; S['colossus_death'] = verb(mix((groan([80, 72, 56, 44, 34, 28], d) * env(n_(d), .1, 2.8), 1.3, 0), (rumble(d, 24, 120) * env(n_(d), .2, 2.4), .8, 0), *[(filt(nz(.12), 250, 2400) * env(n_(.12), .0005, .02), rng.uniform(.4, 1), rng.random() * 4.6) for _ in range(40)], (sizzle(4.5, .5, 1.8), .4, .5), (bell(65.4, 5.0), .9, 1.6)), 3.6, .55, 3600)
    # wasteland bed: wind over glass, furnaces breathing a long way off, someone still working
    d = 17; g = .5 + .9 * np.interp(np.arange(n_(d)), np.linspace(0, n_(d), 14), rng.random(14)); br = (.5 + .5 * np.sin(2 * np.pi * T(d) / 4.25)) ** 2; ev = [(filt(nz(d), 260, 1100, 1) * g * .34, 1, 0), (filt(nz(d), 34, 130, 1) * (.5 + br), .8, 0), (filt(nz(d), 900, 2600, 1) * br * .10, 1, 0)]
    for t, f in ((3.1, 310), (3.9, 310), (4.7, 296), (10.2, 330), (11.0, 330), (14.4, 262)): ev.append((anvil(f, 1.1, .4), .055, t))
    ev.append((groan([40, 47, 36], 2.6) * env(n_(2.6), .8, .8), .22, 7.0)); x = verb(mix(*ev)[:n_(d)], 2.8, .6, 3200, False); n = n_(1.5); q = np.linspace(0, 1, n); y = x[n:].copy(); y[-n:] = y[-n:] * np.sqrt(1 - q) + x[:n] * np.sqrt(q); S['amb_ash'] = y
    for k, x in S.items(): save(f'{out}/{k}.wav', x, .85)
    print('SFX', len(S))


def music(out, part):
    Q = 60 / 276; BARS = 16; bar = 10 * Q; N = int(round(BARS * bar * SR)); hz = lambda m: 440 * 2 ** ((m - 69) / 12)      # Q: one quaver
    def put(b, x, t, g=1.0, pan=0.0): i = (np.arange(len(x)) + int(t * SR)) % N; np.add.at(b[0], i, x * g * np.sqrt((1 - pan) / 2) * 1.41); np.add.at(b[1], i, x * g * np.sqrt((1 + pan) / 2) * 1.41)
    def cverb(b, d, wet, hi):
        o = np.zeros_like(b)
        for c in (0, 1): ir = nz(d) * np.exp(-T(d) * 5 / d); ir = filt(ir, 110, hi); ir /= np.sqrt((ir ** 2).sum()); e = np.zeros(N); np.add.at(e, np.arange(len(ir)) % N, ir); o[c] = b[c] + wet * np.fft.irfft(np.fft.rfft(b[c]) * np.fft.rfft(e), N)
        return o
    ad = lambda n, a, r: np.minimum(1, np.arange(n) / (a * SR)) * np.minimum(1, (n - np.arange(n)) / (r * SR))
    def brass(f, d, bright=900, a=.05, r=.12):
        t = T(d); s = sum(((t * f * 2 ** (c / 1200) + rng.random()) % 1) * 2 - 1 for c in (-7, 0, 6)) / 3; return sat(.5 * filt(s, 40, bright) + .5 * filt(s, 40, bright * 2.2) * ad(n_(d), a * 2.5, r) ** 2, 1.8) * ad(n_(d), a, r)
    def choir(m, d, form, a=.3): return sum(voice(np.full(n_(d), hz(m) * 2 ** (c / 1200)), d, form, .012) for c in (-9, 8)) * ad(n_(d), a, .4)
    def hammer(f=58, d=.7): return sat(sweep(f * 2.1, f, d, .25) * env(n_(d), .001, d * .24), 2.2) + .35 * filt(nz(d), 120, 1500) * env(n_(d), .0008, .03)
    def bellows(d): return movebp(nz(d), 300, 900, .8) * np.sin(np.pi * np.linspace(0, 1, n_(d))) ** 1.5
    # C phrygian, with a G that pulls:  Cm Db Cm Bbm  Ab Fm Db G
    CH = [(36, 48, 55, 60, 63), (37, 49, 56, 61, 65), (36, 48, 55, 60, 67), (34, 46, 53, 58, 65), (32, 44, 51, 60, 63), (29, 41, 53, 60, 65), (37, 49, 56, 61, 68), (31, 43, 55, 59, 62)]
    ACC = (0, 3, 6, 8); b = np.zeros((2, N)); S = {}
    if part == 'pad':
        for i, c in enumerate(CH):
            d = 2 * bar + .7
            for j, m in enumerate(c): put(b, brass(hz(m), d, 260 if j < 2 else 480, 1.1, .9), i * 2 * bar, .5 if j else .8, (0, -.4, .4, -.6, .6)[j])
            put(b, choir(c[3], d, OO, 1.0), i * 2 * bar, .22, .3); put(b, choir(c[2], d, OO, 1.0), i * 2 * bar, .22, -.3)
            for k in (0, 1): put(b, bellows(bar * .95), (i * 2 + k) * bar, .20, .5 if k else -.5)
        S['map3_pad'] = cverb(b, 3.4, .6, 2200)
    if part == 'pulse':
        for B_ in range(BARS):
            c = CH[B_ // 2]
            for s in range(10): v = 1 if s in ACC else .42; put(b, sat(filt(brass(hz(c[0] + 12 + (0 if s in (0, 3) else 12 if s == 8 else 0)), .19, 700, .004, .07), 40, 1500), 2), B_ * bar + s * Q, .62 * v, -.1)
            for s, k in ((0, 4), (2, 3), (3, 4), (5, 2), (6, 3), (8, 4), (9, 3)): put(b, anvil(hz(c[k] + 12), .5, .35), B_ * bar + s * Q, .20 if s in ACC else .12, .6 if s % 2 else -.5)
            if B_ % 4 == 3:
                for s, m in ((6, 1), (7, 0), (8, 3), (9, 1)): put(b, brass(hz(c[1] + 12 + m), .24, 1400, .01, .08), B_ * bar + s * Q, .5, .2)
        S['map3_pulse'] = cverb(b, 1.3, .26, 4000)
    if part == 'drums':
        for B_ in range(BARS):
            for s, v in ((0, 1), (3, .85), (6, .8), (8, .75), (5, .4), (9, .45)): put(b, hammer(52 if s in (0, 6) else 68), B_ * bar + s * Q, v, .1 if s % 2 else -.1)
            for s, f, v in ((3, 410, .55), (8, 410, .5), (6, 345, .4), (9, 520, .22), (1, 520, .16), (4, 520, .18)): put(b, anvil(f, .8), B_ * bar + s * Q, v * .8, -.45 if s % 2 else .45)
            for s in range(10): put(b, filt(nz(.07), 3000, 9000) * env(n_(.07), .0005, .014), B_ * bar + s * Q, .22 if s in ACC else .12, .3)
            put(b, bellows(Q * 2.8), B_ * bar + 5 * Q, .5, -.2)
            if B_ % 4 == 3:
                for s in range(8): put(b, hammer(62 + 7 * s, .4), B_ * bar + (6 + s * .5) * Q, .4 + .07 * s, s / 8 - .5)
        S['map3_drums'] = cverb(b, 1.2, .26, 4400)
    if part == 'choir':
        mel = [(0, 72, 6), (6, 73, 4), (10, 72, 3), (13, 70, 3), (16, 68, 4), (20, 73, 6), (26, 77, 4), (30, 75, 3), (33, 73, 7), (40, 72, 6), (46, 75, 4), (50, 79, 6), (56, 77, 4), (60, 73, 3), (63, 77, 3), (66, 82, 4), (70, 80, 6), (76, 77, 4), (80, 75, 6), (86, 72, 4), (90, 80, 6), (96, 79, 4), (100, 77, 6), (106, 80, 4), (110, 84, 6), (116, 80, 4), (120, 80, 3), (123, 77, 3), (126, 73, 4), (130, 77, 10), (140, 74, 6), (146, 71, 4), (150, 74, 3), (153, 77, 3), (156, 79, 4)]
        for t, m, d in mel: d2 = d * Q + .2; put(b, brass(hz(m - 12), d2, 1500, .06, .15), t * Q, .40, .25); put(b, choir(m - 12, d2 + .2, AH, .08), t * Q, .42, -.35); put(b, choir(m - 24, d2 + .2, AH, .08), t * Q, .40, .1)
        S['map3_choir'] = cverb(b, 2.8, .55, 4200)
    if part == 'boss':
        for B_ in range(BARS):
            c = CH[B_ // 2]
            for s in range(10):
                v = 1 if s in ACC else .5
                put(b, hammer(44 if s in ACC else 66, .6), B_ * bar + s * Q, v * .95)
                for m in (c[0], c[0] + 12, c[2]): put(b, brass(hz(m), .20, 1300, .004, .06), B_ * bar + s * Q, .34 * v)
                put(b, anvil((330, 440, 392)[s % 3], .4), B_ * bar + s * Q, .30 if s in (3, 8) else .10, np.sin(s * 2.1))
                for h in (0, .5): put(b, filt(nz(.06), 3500, 9500) * env(n_(.06), .0005, .011), B_ * bar + (s + h) * Q, .20, .4)
            for s in (3, 8): put(b, filt(nz(.3), 260, 4800) * env(n_(.3), .001, .06), B_ * bar + s * Q, .8)
            if B_ % 2: put(b, rumble(bar) * np.linspace(0, 1, n_(bar)) ** 2, B_ * bar, .4)
        S['boss3_drive'] = cverb(b, 1.4, .28, 4400)
    if part == 'bossc':
        for i, c in enumerate(CH):
            for t, d in ((0, 3), (3, 3), (6, 4), (10, 6), (16, 2), (18, 2)):
                up = {16: 1, 18: 2}.get(t, 0)
                for j, m in enumerate((c[2], c[3], c[4], c[3] + 12)): put(b, choir(m + up, d * Q + .1, AH, .03), i * 2 * bar + t * Q, .30, (-.5, .5, 0, .2)[j])
                put(b, brass(hz(c[0] + 12), d * Q, 1500, .02, .08), i * 2 * bar + t * Q, .5); put(b, brass(hz(c[4] + up), d * Q, 2000, .03, .08), i * 2 * bar + t * Q, .36, .3)
            put(b, bell(hz(c[1] + 12), 2.6), i * 2 * bar, .16, -.3)
        S['boss3_choir'] = cverb(b, 2.6, .5, 4600)
    for k, x in S.items(): x = x - x.mean(1, keepdims=True); save(f'{out}/{k}.wav', sat(x / np.abs(x).max() * {'map3_pulse': 2.6, 'map3_drums': 2.2, 'boss3_drive': 2.0}.get(k, 1.4), 1).T, .8); print('MUSIC', k, round(N / SR, 2))


if __name__ == '__main__': os.makedirs(sys.argv[2], exist_ok=True); sfx(sys.argv[2]) if sys.argv[1] == 'sfx' else music(sys.argv[2], sys.argv[1])
