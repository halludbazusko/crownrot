"""Sound and score of the Cursed Forest, synthesised from scratch. usage: make_audio_forest.py sfx|pad|pulse|drums|choir|boss|bossc <out>
Map one marches in four, in D, on iron. This map lilts in twelve, in E, on wood, gut and breath."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_audio import *
import make_audio as A
A.rng = rng = np.random.default_rng(41); A.nz = nz = lambda d: rng.standard_normal(int(d * SR))
n_ = lambda d: int(d * SR)
def knock(f, d=.18): return sum(a * np.sin(2 * np.pi * f * r * T(d)) * np.exp(-T(d) / (d * k)) for r, a, k in ((1, 1, .16), (2.42, .5, .09), (4.6, .25, .05))) + .4 * filt(nz(d), f, f * 5) * env(n_(d), .0005, .006)
def creak(f0, f1, d, g=.7): t = T(d); f = f0 * (f1 / f0) ** (t / d) * (1 + .12 * filt(nz(d), 1, 9) * 12); ph = np.cumsum(f) / SR; return filt(np.exp(-((ph % 1) * 9)) - .11, 180, 2600, gains=[(420, 200, 1), (1050, 260, .8), (2100, 500, .4)]) * np.sin(np.pi * np.linspace(0, 1, len(t))) ** g
def pluck(f, d, dark=.5):
    n = int(SR / f); b = rng.standard_normal(n); b = np.convolve(np.r_[b, b], np.ones(3) / 3, 'same')[:n]; o = np.zeros(n_(d)); i = 0
    while i < len(o): k = o[i:i + n]; k[:] = b[:len(k)]; b = (1 - dark * .5) * b + dark * .5 * np.roll(b, 1); b *= .994; i += n
    return o * env(len(o), .001, d * .4)


def sfx(out):
    S = {}
    S['die_wood'] = mix((knock(210), 1, 0), (knock(340, .12), .7, .03), *[(knock(rng.uniform(380, 1200), .06), rng.uniform(.2, .6), rng.random() ** 1.5 * .26) for _ in range(9)], (crackle(.35, 260, .002) * env(n_(.35), .002, .1), .8, 0))
    S['thorn_burst'] = mix((movebp(nz(.4), 500, 4200, .7) * env(n_(.4), .01, .08), .9, 0), *[(knock(rng.uniform(600, 1900), .05), rng.uniform(.3, .7), .02 + i * .018) for i in range(10)], (sweep(140, 60, .3) * env(n_(.3), .002, .08), .8, 0))
    S['spore_pop'] = verb(mix((sweep(150, 620, .09) * env(n_(.09), .002, .04), 1, 0), (filt(nz(.6), 300, 2600) * env(n_(.6), .006, .13), 1, .05), (sweep(120, 45, .4) * env(n_(.4), .002, .1), 1, .05), (movebp(nz(.9), 5200, 2200, .5) * env(n_(.9), .08, .25), .25, .08)), .8, .25, 5000)
    r = filt(nz(1.7), 28, 170) * env(n_(1.7), .12, .5) * (1 + .7 * filt(nz(1.7), 4, 14) * 14); S['root_rumble'] = verb(mix((sat(r * 2, 2), 1, 0), (creak(38, 74, 1.3), .55, .05), (creak(61, 40, 1.0), .4, .4), (crackle(1.5, 70, .003) * env(n_(1.5), .1, .5), .5, .05)), 1.2, .3, 2200)
    S['bloom'] = verb(mix(*[(voice(np.linspace(mid * .94, mid, n_(1.6)), 1.6, AH, .014) * env(n_(1.6), .5, .5), .35, .0) for mid in (329.6, 392, 493.9)], (movebp(nz(1.0), 400, 5200, .5) * np.linspace(0, 1, n_(1.0)) ** 2 * env(n_(1.0), .9, .05), .5, 0), *[(pluck(f, .9), .5, .7 + i * .06) for i, f in enumerate((659, 784, 988, 1175))], (sweep(160, 48, .5) * env(n_(.5), .003, .15), .9, .75)), 1.8, .5, 6000)
    f = np.concatenate([np.linspace(240, 520, n_(.5)), np.linspace(520, 610, n_(.9)), np.linspace(610, 170, n_(1.6))]); d = len(f) / SR
    w = voice(f, d, [(760, 240, 1), (1250, 260, .9), (2900, 600, .5)], .022, .55) + .7 * voice(f * 1.498, d, AH, .03, .3) + .8 * voice(f * .5, d, [(400, 200, 1), (950, 260, .6)], .02, 1.0)
    S['mother_wail'] = verb(sat(mix((w * env(len(w), .15, 1.3), 1.2, 0), (filt(nz(d), 90, 1300) * env(n_(d), .3, .7), .35, 0), (creak(50, 95, 2.0), .5, .1)), 1.8), 2.8, .6, 4200)
    f = np.concatenate([np.linspace(560, 600, n_(.6)), np.linspace(600, 330, n_(1.6)), np.linspace(330, 146, n_(2.4))]); d = len(f) / SR; w = voice(f, d, AH, .03, .2) + .6 * voice(f * 1.2, d, OO, .03, .1) + .5 * voice(f * .5, d, OO, .02, .5)
    S['mother_death'] = verb(mix((w * env(len(w), .1, 2.2), 1, 0), *[(creak(rng.uniform(40, 80), rng.uniform(25, 40), 1.6), .5, 1.2 + i * .9) for i in range(4)], *[(knock(rng.uniform(120, 260), .3), .8, 2.2 + i * .33 + rng.random() * .1) for i in range(9)], *[(pluck(g, 2.0, .7), .5, 3.4 + i * .35) for i, g in enumerate((494, 392, 330, 247, 165))]), 3.4, .6, 4000)
    # forest bed: leaves, a slow creak, two birds that are not quite birds
    d = 17; g = .6 + .8 * np.interp(np.arange(n_(d)), np.linspace(0, n_(d), 16), rng.random(16)); bed = filt(nz(d), 1400, 6500, 1) * g * .30 + filt(nz(d), 60, 260, 1) * .5; ev = [(bed, 1, 0)]
    for t, a, b in ((2.0, 32, 44), (8.4, 40, 27), (13.1, 30, 36)): ev.append((creak(a, b, 1.7) * 1.0, .5, t))
    for t, f0 in ((4.2, 1480), (4.7, 1320), (10.6, 1175), (11.0, 1245), (11.4, 988), (15.0, 1480)): ev.append((sweep(f0, f0 * .82, .34) * np.sin(np.pi * np.linspace(0, 1, n_(.34))) ** 2, .16, t))
    x = verb(mix(*ev)[:n_(d)], 2.0, .5, 5000, False); n = n_(1.5); q = np.linspace(0, 1, n); y = x[n:].copy(); y[-n:] = y[-n:] * np.sqrt(1 - q) + x[:n] * np.sqrt(q); S['amb_forest'] = y
    for k, x in S.items(): save(f'{out}/{k}.wav', x, .85)
    print('SFX', len(S))


def music(out, part):
    BEAT = 60 / 92; TR = BEAT / 3; BARS = 16; N = int(round(BARS * 4 * BEAT * SR)); hz = lambda m: 440 * 2 ** ((m - 69) / 12)      # beat = dotted quarter, three triplets each
    def put(b, x, t, g=1.0, pan=0.0): i = (np.arange(len(x)) + int(t * SR)) % N; np.add.at(b[0], i, x * g * np.sqrt((1 - pan) / 2) * 1.41); np.add.at(b[1], i, x * g * np.sqrt((1 + pan) / 2) * 1.41)
    def cverb(b, d, wet, hi):
        o = np.zeros_like(b)
        for c in (0, 1): ir = nz(d) * np.exp(-T(d) * 5 / d); ir = filt(ir, 120, hi); ir /= np.sqrt((ir ** 2).sum()); e = np.zeros(N); np.add.at(e, np.arange(len(ir)) % N, ir); o[c] = b[c] + wet * np.fft.irfft(np.fft.rfft(b[c]) * np.fft.rfft(e), N)
        return o
    def bow(f, d, bright=1500, n=4): t = T(d); return filt(sum(((t * f * 2 ** (rng.normal(0, 6) / 1200) + rng.random()) % 1) * 2 - 1 for _ in range(n)), 60, bright, 1) / n
    ad = lambda n, a, r: np.minimum(1, np.arange(n) / (a * SR)) * np.minimum(1, (n - np.arange(n)) / (r * SR))
    def breath(f, d): t = T(d); v = 1 + .006 * np.sin(2 * np.pi * 4.7 * t) * np.minimum(1, t / .5); p = 2 * np.pi * np.cumsum(f * v) / SR; return (np.sin(p) + .22 * np.sin(2 * p) + .06 * np.sin(3 * p) + .5 * filt(nz(d), f * .9, f * 1.5) * .8 + .05 * filt(nz(d), 2500, 7000)) * ad(n_(d), .09, .14)
    def choir(m, d, form): return sum(voice(np.full(n_(d), hz(m) * 2 ** (c / 1200)), d, form, .012) for c in (-8, 7)) * ad(n_(d), .45, .6)
    def frame(f=74, d=.6): return sat(sweep(f * 1.7, f, d, .3) * env(n_(d), .001, d * .25), 1.6) + .25 * filt(nz(d), 200, 1800) * env(n_(d), .001, .02)
    # E aeolian that keeps slipping a semitone: Em C Am Bm  Em F Am B
    CH = [(40, 52, 59, 64, 67), (36, 52, 60, 64, 67), (33, 52, 57, 60, 64), (35, 50, 59, 62, 66), (40, 52, 59, 64, 67), (41, 53, 60, 65, 69), (33, 52, 57, 60, 64), (35, 51, 59, 63, 66)]
    b = np.zeros((2, N)); S = {}; bar = 4 * BEAT
    if part == 'pad':
        for i, c in enumerate(CH):
            d = 2 * bar + .8
            for j, m in enumerate(c): put(b, bow(hz(m), d, 700 if j else 330) * ad(n_(d), .9, .9), i * 2 * bar, .42 if j else .8, (-.5, 0, .5, -.3, .3)[j])
            put(b, choir(c[3], d, OO), i * 2 * bar, .13, .35)
        t = np.arange(N) / SR; rub = 1 + .35 * np.sin(2 * np.pi * t * round(N / SR / TR / 3) / (N / SR)); dr = sum(((t * round(hz(52) * r * N / SR) / (N / SR)) % 1) * 2 - 1 for r in (1, 1.4983, 2)); b += filt(dr, 90, 900, gains=[(330, 120, 1), (640, 140, .5)]) * rub * .20      # hurdy-gurdy drone, whole cycles per loop
        S['map2_pad'] = cverb(b, 3.0, .6, 2600)
    if part == 'pulse':
        pat = [(0, 1, 1), (2, 2, .6), (3, 3, .8), (4, 4, .5), (5, 2, .6), (6, 1, .9), (8, 3, .7), (9, 4, .8), (10, 3, .5), (11, 2, .6)]
        for B_ in range(BARS):
            c = CH[B_ // 2]
            for s, k, v in pat: put(b, pluck(hz(c[k] + 12), .9, .45), B_ * bar + s * TR + rng.uniform(0, .006), .6 * v, .6 if s % 2 else -.4)
            for s, v in ((0, 1), (3, .5), (5, .6), (6, .9), (9, .6), (11, .5)): d = .24; put(b, sat(bow(hz(c[0] + 12), d, 700, 3) * env(n_(d), .005, .09), 3), B_ * bar + s * TR, .55 * v)
            if B_ % 4 == 3:
                for s in range(6): put(b, pluck(hz((c[4] + 12, c[3] + 12, c[2] + 12)[s % 3] + (0 if s < 3 else 12)), .7), B_ * bar + (6 + s) * TR, .35, .1 * s - .3)
        S['map2_pulse'] = cverb(b, 1.4, .30, 4200)
    if part == 'drums':
        for B_ in range(BARS):
            for s, v in ((0, 1), (3, .45), (5, .55), (6, .85), (8, .35), (9, .7), (11, .5)): put(b, frame(66 if s in (0, 6) else 92, .6), B_ * bar + s * TR, v, -.15 if s % 2 else .15)
            for s in range(12): put(b, knock((620, 840, 700)[s % 3] * (1.0 if B_ % 2 else 1.12), .09), B_ * bar + s * TR, (.34, .12, .20)[s % 3], .5 if s % 2 else -.5)
            for s in (3, 9): put(b, filt(nz(.2), 900, 5200) * env(n_(.2), .002, .04), B_ * bar + s * TR, .5, .1)
            if B_ % 2: put(b, knock(300, .25), B_ * bar + 10 * TR, .7, -.3); put(b, knock(238, .25), B_ * bar + 11 * TR, .8, .3)
            if B_ % 4 == 3:
                for s in range(6): put(b, frame(80 + 14 * (s % 3), .4), B_ * bar + (6 + s) * TR, .35 + .1 * s, .5 - s / 6)
        S['map2_drums'] = cverb(b, 1.1, .24, 4200)
    if part == 'choir':
        mel = [(0, 76, 5), (5, 79, 1), (6, 83, 5), (11, 81, 1), (12, 79, 4), (16, 76, 2), (18, 74, 6), (24, 72, 4), (28, 76, 2), (30, 74, 6), (36, 78, 6), (48, 76, 5), (53, 79, 1), (54, 83, 6), (60, 81, 4), (64, 77, 2), (66, 81, 5), (71, 84, 1), (72, 83, 6), (78, 79, 4), (82, 76, 2), (84, 75, 8)]
        for t, m, d in mel: d2 = d * TR * 2 + .25; put(b, breath(hz(m), d2), t * TR * 2, .55, .15); put(b, choir(m - 12, d2 + .3, AH), t * TR * 2, .38, -.35); put(b, choir(m - 24, d2 + .3, OO), t * TR * 2, .30, .35)
        S['map2_choir'] = cverb(b, 3.2, .7, 4500)
    if part == 'boss':
        for B_ in range(BARS):
            c = CH[B_ // 2]
            for s, v in ((0, 1), (2, .5), (3, .8), (5, .6), (6, 1), (7, .4), (8, .7), (9, .9), (11, .7)):
                put(b, frame(50 if v >= .9 else 74, .7), B_ * bar + s * TR, v)
                for m in (c[0] + 12, c[2], c[0] + 24): d = .24; put(b, sat(bow(hz(m), d, 1600) * env(n_(d), .006, .09), 5), B_ * bar + s * TR, .22 * v)
            for s in range(12): put(b, knock((520, 760, 980)[s % 3], .08), B_ * bar + s * TR, .30 if s % 3 == 0 else .16, np.sin(s)); put(b, pluck(hz(c[1 + (s * 2) % 4] + 24), .4, .3), B_ * bar + s * TR, .30, np.cos(s * 2))
            for s in (3, 9): put(b, filt(nz(.26), 280, 4600) * env(n_(.26), .001, .055), B_ * bar + s * TR, .75)
            if B_ % 2: put(b, creak(55, 80, .9), B_ * bar + 8 * TR, .5, .3)
        S['boss2_drive'] = cverb(b, 1.4, .3, 4200)
    if part == 'bossc':
        for i, c in enumerate(CH):
            for t, d in ((0, 5), (5, 1), (6, 5), (11, 1), (12, 6), (18, 3), (21, 3)):
                up = {5: 1, 11: 1, 21: 2}.get(t, 0)
                for j, m in enumerate(c[2:] + (c[3] + 12,)): put(b, choir(m + 12 * (j == 0) + up, d * TR + .12, AH), i * 2 * bar + t * TR, .28, (-.5, .5, 0, .2)[j])
                put(b, sat(bow(hz(c[0]), d * TR, 800) * ad(n_(d * TR), .03, .08), 4), i * 2 * bar + t * TR, .30)
            for t, m in ((0, c[4] + 12), (9, c[3] + 12), (12, c[4] + 13), (18, c[4] + 12)): put(b, breath(hz(m), .9), i * 2 * bar + t * TR, .22, .3)
        S['boss2_choir'] = cverb(b, 2.6, .55, 4600)
    for k, x in S.items(): x = x - x.mean(1, keepdims=True); save(f'{out}/{k}.wav', sat(x / np.abs(x).max() * {'map2_pulse': 3.2, 'map2_drums': 2.2, 'boss2_drive': 2.0}.get(k, 1.4), 1).T, .8); print('MUSIC', k, round(N / SR, 2))


if __name__ == '__main__': os.makedirs(sys.argv[2], exist_ok=True); sfx(sys.argv[2]) if sys.argv[1] == 'sfx' else music(sys.argv[2], sys.argv[1])
