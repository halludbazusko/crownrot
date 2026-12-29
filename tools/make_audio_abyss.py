"""Sound and score of the Ancient Abyss, synthesised from scratch. usage: make_audio_abyss.py sfx|pad|pulse|drums|choir|boss|bossc|dawn <out>
Map four has no downbeat you can trust: seven quavers to the bar, 2+2+3, over chords a major third apart, so that no key ever
gets to be home. Glass, a clock, a pipe organ and a choir. The last piece is the first bell's tune, in the major, by daylight."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_audio import *
import make_audio as A
A.rng = rng = np.random.default_rng(97); A.nz = nz = lambda d: rng.standard_normal(int(d * SR))
n_ = lambda d: int(d * SR); EE = [(480, 120, 1), (1700, 220, .4), (2500, 300, .2)]
def glass(f, d, soft=.004): return sum(a * np.sin(2 * np.pi * f * r * T(d) + r) * np.exp(-T(d) / (d * k)) for r, a, k in ((1, 1, .30), (2.003, .35, .22), (2.98, .28, .15), (5.42, .16, .07), (8.9, .07, .04))) * np.minimum(1, T(d) / soft)
def gbell(f, d): return sum(a * np.sin(2 * np.pi * f * r * (1 + det) * T(d)) * np.exp(-T(d) / (d * k)) for r, a, k in ((.5, .8, .45), (1, 1, .36), (1.19, .7, .30), (1.5, .4, .24), (2, .8, .20), (2.74, .5, .13), (3.76, .4, .09), (5.1, .3, .05)) for det in (0, .0016))
def rumble(d, lo=22, hi=130): return sat(filt(nz(d), lo, hi) * 2.4 * (1 + .6 * filt(nz(d), 3, 11) * 12), 1.6)
def slump(d, f0, f1, k=.3): return sat(sweep(f0, f1, d) * env(n_(d), .002, d * k) * 2.2, 1)
def curve(fs, d): return np.interp(np.linspace(0, 1, n_(d)), np.linspace(0, 1, len(fs)), fs)
def many(f, d, form, spread=14, n=5, vib=.012): return sum(voice(f * 2 ** ((rng.normal(0, spread)) / 1200), d, form, vib) for _ in range(n)) / n ** .5
def rev(x): return x[::-1].copy()
def shards(d, n, lo, hi, p=1.6): return mix(*[(glass(rng.uniform(lo, hi), .35, .0005), rng.uniform(.2, .8), rng.random() ** p * d) for _ in range(n)])
def bed(d, a, r): return env(n_(d), a, r)


def sfx(out):
    S = {}
    S['unmake_warn'] = verb(mix((sweep(520, 130, 1.3) * bed(1.3, .5, .5), .5, 0), (rev(glass(311, 1.2)), .8, 0), (rev(glass(440, 1.2)), .5, .05), (filt(nz(1.3), 200, 900) * np.linspace(0, 1, n_(1.3)) ** 2, .4, 0)), 1.6, .4, 5000)
    S['unmake'] = verb(mix((slump(1.1, 120, 26), 1.3, 0), (filt(nz(.4), 200, 3800) * bed(.4, .0006, .05), .8, 0), (shards(.9, 16, 900, 3800), .35, .02), (rev(rumble(.9)) * np.linspace(1, 0, n_(.9)), .8, .1), *[(filt(nz(.08), 300, 2600) * bed(.08, .0005, .014), rng.uniform(.3, .8), .05 + rng.random() * .6) for _ in range(12)]), 1.8, .3, 4600)
    S['fall'] = verb(mix((sweep(660, 60, 1.3, .6) * bed(1.3, .02, .7), .7, 0), (movebp(nz(1.3), 1800, 160, .7) * bed(1.3, .05, .6), 1, 0), (gbell(98, 1.8), .5, .7)), 2.2, .6, 4000)
    S['well_open'] = verb(mix((sweep(300, 42, 1.4) * bed(1.4, .25, .6), .9, 0), (rev(filt(nz(1.0), 150, 2400) * bed(1.0, .001, .35)), .9, 0), (many(curve([98, 73, 69], 1.6), 1.6, OO) * bed(1.6, .4, .6), .5, .1)), 1.6, .4, 3200)
    S['well_shut'] = verb(mix((rev(filt(nz(.25), 200, 5000) * bed(.25, .001, .09)), .7, 0), (slump(1.3, 190, 24, .3), 1.5, .24), (filt(nz(.4), 90, 1800) * bed(.4, .0006, .07), 1.0, .24), (gbell(55, 2.0), .5, .25)), 1.8, .35, 3600)
    S['eye_open'] = verb(mix((many(curve([110, 113, 104, 104], 3.2), 3.2, AH, 30, 6) * bed(3.2, 1.0, 1.4), 1, 0), (many(curve([155.6, 164, 147, 147], 3.2), 3.2, AH, 30, 4) * bed(3.2, 1.2, 1.3), .8, 0), (rumble(3.2) * bed(3.2, .8, 1.3), .6, 0), (rev(gbell(207, 2.0)), .35, 0)), 3.0, .6, 3600)
    S['gaze_charge'] = verb(mix((sweep(260, 1040, .9) * np.linspace(0, 1, n_(.9)) ** 2, .5, 0), (rev(glass(1046, .9)), .5, 0)), .8, .25, 7000)
    S['gaze'] = verb(mix((sum(np.sin(2 * np.pi * f * T(.6) + 2.5 * np.sin(2 * np.pi * 47 * T(.6))) for f in (392, 554, 830)) / 3 * bed(.6, .004, .22), 1, 0), (filt(nz(.6), 1500, 8000) * bed(.6, .002, .12), .5, 0), (slump(.4, 240, 60), .7, 0)), .9, .25, 7000)
    S['fold'] = verb(mix((movebp(nz(.32), 5200, 700, .6) * bed(.32, .02, .09), 1, 0), *[(filt(nz(.03), 1200, 7000) * bed(.03, .0004, .006), .8, .03 + .055 * i) for i in range(5)], (glass(740, .5), .25, .1)), .7, .25, 8000)
    S['vigil_light'] = verb(mix((gbell(523, 2.6), .8, 0), (glass(1568, 1.6), .5, .05), (glass(2093, 1.6), .35, .13), (movebp(nz(.9), 900, 5200, .6) * bed(.9, .06, .3), .4, 0)), 2.2, .45, 9000)
    S['vigil_out'] = verb(mix((movebp(nz(.8), 3000, 260, .7) * bed(.8, .01, .22), 1, 0), (sweep(520, 196, .8) * bed(.8, .01, .25), .5, 0)), 1.6, .4, 4000)
    S['palm'] = verb(mix((slump(.7, 160, 38), 1.2, 0), (filt(nz(.5), 240, 3000) * bed(.5, .001, .07), .9, 0), (shards(.4, 6, 700, 2400), .25, .02), (many(curve([140, 98], .7), .7, OO) * bed(.7, .02, .2), .4, 0)), 1.0, .25, 4600)
    d = 5.0; S['god_below'] = verb(mix((many(curve([36, 41, 52, 49, 38, 34], d), d, OO, 18, 5) * bed(d, 1.4, 2.0), 1.4, 0), (many(curve([73, 82, 104, 98, 76, 69], d), d, OO, 24, 4) * bed(d, 1.6, 1.8), .8, 0), (rumble(d, 20, 70) * bed(d, 1.0, 2.0), .7, 0)), 4.0, .8, 1500)
    f = 466.2; S['choir_note'] = verb(many(np.full(n_(1.1), f), 1.1, AH, 9, 4, .008) * bed(1.1, .05, .45) + .25 * many(np.full(n_(1.1), f / 2), 1.1, AH, 9, 2) * bed(1.1, .05, .45), 2.0, .5, 6000)
    S['die_null'] = mix((rev(filt(nz(.14), 300, 4200) * bed(.14, .001, .05)), .7, 0), (sweep(420, 90, .2) * bed(.2, .001, .06), .8, .12), (glass(rng.uniform(1200, 1500), .3, .0006), .3, .13))
    S['die_porcelain'] = mix((filt(nz(.12), 900, 7000) * bed(.12, .0004, .018), .8, 0), (shards(.26, 11, 1400, 5200, 1.4), .55, 0), (sweep(210, 90, .15) * bed(.15, .001, .04), .6, 0))
    S['die_cantor'] = verb(mix((many(curve([466, 440, 220], .8), .8, AH) * bed(.8, .01, .3), .8, 0), (shards(.4, 10, 900, 3600), .45, .02), (gbell(233, .9), .3, 0)), 1.2, .35, 6000)
    # ---- the god
    d = 4.6; S['god_rise'] = verb(mix((rumble(d, 20, 100) * bed(d, 1.2, 1.7), 1, 0), (many(curve([41, 41, 55, 62, 82], d), d, AH, 20, 6) * bed(d, 2.2, 1.3), 1.4, 0), (many(curve([98, 98, 131, 147, 196], d), d, AH, 26, 5) * bed(d, 2.6, 1.1), .9, 0), (rev(gbell(65.4, 3.4)), .7, .3), (gbell(65.4, 3), .9, 3.0)), 4.0, .6, 4000)
    d = 3.2; S['god_voice'] = verb(sat(mix((many(curve([58, 87, 92, 82, 55], d), d, AH, 16, 6, .02) * bed(d, .14, 1.3), 1.5, 0), (many(curve([174, 246, 261, 233, 155], d), d, AH, 40, 7) * bed(d, .2, 1.1), 1, 0), (many(curve([349, 523, 554, 466, 311], d), d, EE, 50, 5) * bed(d, .25, .9), .5, 0), (rumble(d) * bed(d, .08, 1.0), .6, 0)), 1.7), 3.6, .55, 5200)
    S['god_rake'] = verb(mix((movebp(nz(1.2), 260, 2800, .7) * bed(1.2, .22, .22), 1.1, 0), *[(movebp(nz(.8), 2600 - 260 * i, 500, .3) * bed(.8, .05, .16), .5, .24 + .035 * i) for i in range(5)], (slump(.9, 110, 28), 1.1, .26), (rumble(1.1) * bed(1.1, .2, .3), .7, .05)), 1.6, .3, 5000)
    d = 3.4; S['god_spin'] = verb(mix((sum(np.sin(2 * np.pi * np.cumsum(f * curve([.5, 1, 1.02, 1, .6], d)) / SR) for f in (196, 294, 415)) / 3 * (.6 + .4 * np.sin(2 * np.pi * 7 * T(d))) * bed(d, .5, 1.6), .8, 0), (movebp(nz(d), 500, 2400, .4) * bed(d, .6, 1.2), .5, 0), (gbell(98, d), .4, 0)), 2.4, .4, 6000)
    S['god_clap'] = verb(mix((slump(1.6, 150, 20, .35), 1.7, 0), (filt(nz(.6), 70, 4000) * bed(.6, .0005, .08), 1.4, 0), (gbell(43.6, 3.4), .9, 0), (gbell(130.8, 2.4), .4, .01), (shards(1.2, 20, 700, 3600), .3, .03), (rumble(1.8) * bed(1.8, .002, .5), .8, 0)), 3.0, .45, 4200)
    S['god_crack'] = verb(mix(*[(filt(nz(.16), 500, 6500) * bed(.16, .0004, .02), v, t) for t, v in ((0, 1), (.12, .5), (.33, .7), (.40, .4), (.75, 1.2))], (shards(1.6, 34, 600, 4200, 1.1), .6, .02), (slump(1.2, 90, 26), 1.2, .75), (many(curve([311, 294], 2.0), 2.0, AH) * bed(2.0, .8, .6), .5, .6)), 3.0, .5, 7000)
    d = 1.5; S['star_fall'] = verb(mix((sweep(1500, 220, d) * bed(d, .1, .9) * .6, .7, 0), (movebp(nz(d), 4200, 600, .5) * bed(d, .3, .7), .8, 0), (glass(1244, 1.2), .3, 0)), 1.4, .35, 8000)
    d = 2.6; S['blade'] = verb(mix((sum(((T(d) * f) % 1) * 2 - 1 for f in (65.4, 65.9, 98.2)) / 3 * bed(d, .15, 1.2), .6, 0), (movebp(nz(d), 700, 2800, .3) * (.6 + .4 * np.sin(2 * np.pi * 11 * T(d))) * bed(d, .12, 1.2), .6, 0), (np.sin(2 * np.pi * 784 * T(d)) * bed(d, .1, .9), .25, 0)), 1.4, .3, 6000)
    d = 7.0; S['god_death'] = verb(mix((many(curve([82, 98, 92, 65, 49, 41], d), d, AH, 18, 6) * bed(d, .3, 3.0), 1.3, 0), (many(curve([330, 392, 370, 262, 196, 165], d), d, AH, 30, 6) * bed(d, .3, 2.4), .8, 0), (many(curve([494, 587, 554, 392, 294, 247], d), d, OO, 30, 4) * bed(d, .5, 2.0), .5, 0), (shards(5.0, 46, 500, 4000, 1.0), .4, .4), (rumble(d) * bed(d, .5, 2.4), .6, 0), (gbell(65.4, 5.0), 1.0, 2.0)), 5.0, .6, 5000)
    S['dawn'] = verb(mix(*[(gbell(f, 4.5), .5, t) for f, t in ((146.8, 0), (220, .5), (293.7, 1.0), (370, 1.5), (440, 2.0))], *[(glass(f, 2.6), .22, t) for f, t in ((1174.7, 2.2), (1480, 2.6), (1760, 3.0))], (many(np.full(n_(5.0), 293.7), 5.0, AH) * bed(5.0, 1.8, 1.8), .5, .6), (many(np.full(n_(5.0), 440.), 5.0, AH) * bed(5.0, 2.2, 1.6), .4, .6)), 4.0, .6, 8000)
    # the bed: a hum with no source, water that does not move, a clock, and now and then somebody a very long way down
    d = 17; g = .5 + .9 * np.interp(np.arange(n_(d)), np.linspace(0, n_(d), 12), rng.random(12)); ev = [(filt(nz(d), 28, 95, 1) * g, .8, 0), (filt(nz(d), 500, 1500, 1) * g * .10, 1, 0), (sum(np.sin(2 * np.pi * f * T(d) + 1.2 * np.sin(2 * np.pi * T(d) * k / d)) for f, k in ((65.4, 3), (98.1, 5), (138.6, 2))) * .05, 1, 0)]
    for i in range(17): ev.append((filt(nz(.03), 1800, 5200) * bed(.03, .0004, .005), .05 if i % 2 else .035, .3 + i))
    for t, f in ((2.2, 1244), (6.7, 932), (9.4, 1480), (13.1, 1109)): ev.append((glass(f, 2.4, .01), .035, t))
    ev.append((many(curve([104, 98, 87], 3.6), 3.6, OO) * bed(3.6, 1.2, 1.2), .15, 9.8)); x = verb(mix(*ev)[:n_(d)], 3.2, .7, 3600, False); n = n_(1.5); q = np.linspace(0, 1, n); y = x[n:].copy(); y[-n:] = y[-n:] * np.sqrt(1 - q) + x[:n] * np.sqrt(q); S['amb_abyss'] = y
    for k, x in S.items(): save(f'{out}/{k}.wav', x, .85)
    print('SFX', len(S))


def music(out, part):
    boss = part.startswith('boss'); day = part == 'dawn'; Q = .357 if day else 60 / 344 if boss else 60 / 292; BARS = 16 if day else 24; BL = 8 if day else 7; bar = BL * Q; N = int(round(BARS * bar * SR)); hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    def put(b, x, t, g=1.0, pan=0.0): i = (np.arange(len(x)) + int(t * SR)) % N; np.add.at(b[0], i, x * g * np.sqrt((1 - pan) / 2) * 1.41); np.add.at(b[1], i, x * g * np.sqrt((1 + pan) / 2) * 1.41)
    def cverb(b, d, wet, hi):
        o = np.zeros_like(b)
        for c in (0, 1): ir = nz(d) * np.exp(-T(d) * 5 / d); ir = filt(ir, 110, hi); ir /= np.sqrt((ir ** 2).sum()); e = np.zeros(N); np.add.at(e, np.arange(len(ir)) % N, ir); o[c] = b[c] + wet * np.fft.irfft(np.fft.rfft(b[c]) * np.fft.rfft(e), N)
        return o
    ad = lambda n, a, r: np.minimum(1, np.arange(n) / (a * SR)) * np.minimum(1, (n - np.arange(n)) / (r * SR))
    def organ(m, d, stops=(1, 2, 3, 4, 6, 8), a=.02, r=.06, reed=.0):
        t = T(d); f = hz(m); s = sum(np.sin(2 * np.pi * f * k * t * (1 + .0007 * (k % 3 - 1)) + k) / k ** .75 for k in stops if f * k < 9000); s = s + .3 * filt(nz(d), f, f * 4) * np.exp(-t / .03)
        if reed: s = s + reed * filt(((t * f) % 1) * 2 - 1, 40, 3200)
        return s * ad(n_(d), a, r) * .35
    def choir(m, d, form, a=.3): return sum(voice(np.full(n_(d), hz(m) * 2 ** (c / 1200)), d, form, .012) for c in (-9, 8)) * ad(n_(d), a, .4)
    def drum(f=50, d=.8): return sat(sweep(f * 2.2, f, d, .25) * env(n_(d), .001, d * .26), 2.4) + .35 * filt(nz(d), 100, 1300) * env(n_(d), .0008, .03)
    def tick(v=1.0): return filt(nz(.05), 2200, 8000) * env(n_(.05), .0003, .006) * v + .4 * np.sin(2 * np.pi * 1900 * T(.05)) * env(n_(.05), .0003, .008)
    # Cm Em Abm Cm | Fm Am Dbm Fm | F#m Bbm Dm G : every step a third, no way home
    CH = [(36, 48, 55, 60, 63), (40, 47, 55, 59, 64), (32, 44, 51, 59, 63), (36, 43, 55, 60, 67), (29, 41, 53, 60, 68), (33, 45, 52, 60, 64), (37, 44, 52, 61, 64), (29, 41, 56, 60, 65), (30, 42, 54, 61, 69), (34, 46, 53, 61, 65), (38, 45, 53, 62, 65), (31, 43, 53, 59, 68)]
    ACC = (0, 2, 4); b = np.zeros((2, N)); S = {}
    if part == 'pad':
        for i, c in enumerate(CH):
            d = 2 * bar + .9
            for j, m in enumerate(c): put(b, organ(m, d, (1, 2, 3) if j else (1, 2), 1.0, .9), i * 2 * bar, .55 if j else .9, (0, -.4, .4, -.6, .6)[j])
            for m, p in ((c[2], -.4), (c[3], .4), (c[4], 0)): put(b, choir(m, d, OO, 1.0), i * 2 * bar, .26, p)
            put(b, glass(hz(c[4] + 24), 3.0, .3), (i * 2 + 1) * bar, .10, .5 if i % 2 else -.5)
        S['map4_pad'] = cverb(b, 4.0, .7, 2800)
    if part == 'pulse':
        for B_ in range(BARS):
            c = CH[B_ // 2]; ar = (c[1], c[2], c[3], c[4], c[3] + 12, c[4], c[2] + 12) if B_ % 2 == 0 else (c[3], c[4], c[2], c[3] + 12, c[4], c[4] + 12, c[3])
            for s in range(7):
                v = 1 if s in ACC else .55; put(b, glass(hz(ar[s] + 12), .9, .002), B_ * bar + s * Q, .30 * v, (-.6, .4, -.2, .6, -.4, .2, .5)[s]); put(b, tick(), B_ * bar + s * Q, .10 * v, .3 if s % 2 else -.3)
                put(b, sat(filt(organ(c[0] + (12 if s in (3, 6) else 0), .17, (1, 2, 3, 4), .004, .05, .5), 35, 1400), 2.4), B_ * bar + s * Q, .55 * v)
            if B_ % 4 == 3:
                for s, m in ((4, 1), (5, 0), (6, -1)): put(b, gbell(hz(c[3] + 12 + m), 1.0), B_ * bar + s * Q, .16, .2)
        S['map4_pulse'] = cverb(b, 1.8, .34, 6000)
    if part == 'drums':
        for B_ in range(BARS):
            for s, f, v in ((0, 46, 1), (2, 58, .7), (4, 46, .9), (5, 66, .45), (6, 74, .5)): put(b, drum(f), B_ * bar + s * Q, v, .12 if s % 2 else -.12)
            for s in range(14): put(b, filt(nz(.07), 3600, 10000) * env(n_(.07), .0005, .012), B_ * bar + s * Q / 2, .22 if s in (0, 4, 8) else .10, .35 if s % 2 else -.2)
            for s in (2, 6): put(b, filt(nz(.4), 300, 5200) * env(n_(.4), .001, .07), B_ * bar + s * Q, .42, .05)
            if B_ % 2 == 0: put(b, gbell(hz(CH[B_ // 2][1]), 2.4), B_ * bar, .30, -.3)
            if B_ % 4 == 3:
                for s in range(6): put(b, drum(60 + 8 * s, .4), B_ * bar + (4 + s * .5) * Q, .45 + .08 * s, s / 6 - .5)
        S['map4_drums'] = cverb(b, 1.5, .28, 5000)
    # four quavers, three, four, three: one phrase to a chord
    MEL = [(75, 74, 72, 79), (79, 78, 76, 71), (80, 78, 75, 83), (84, 82, 79, 75), (80, 79, 77, 72), (76, 77, 81, 84), (85, 83, 80, 76), (84, 80, 79, 77), (81, 80, 78, 85), (82, 80, 77, 85), (86, 84, 81, 77), (83, 86, 80, 79)]
    if part == 'choir':
        for i, ms in enumerate(MEL):
            for m, t, d in zip(ms, (0, 4, 7, 11), (4, 3, 4, 3)): d2 = d * Q + .25; put(b, choir(m - 12, d2, AH, .06), (i * 14 + t) * Q, .46, -.3); put(b, choir(m - 24, d2, AH, .06), (i * 14 + t) * Q, .40, .25); put(b, organ(m, d2, (1, 2, 4), .05, .15), (i * 14 + t) * Q, .22, .1); put(b, glass(hz(m + 12), 1.4), (i * 14 + t) * Q, .10, .5)
        S['map4_choir'] = cverb(b, 3.2, .6, 5200)
    if part == 'boss':
        for B_ in range(BARS):
            c = CH[B_ // 2]
            for s in range(14):
                v = 1 if s in (0, 4, 8) else .5; m = (c[0] + 12, c[2], c[0] + 12, c[3], c[0] + 24, c[2], c[1], c[4], c[0] + 12, c[3], c[2], c[4], c[3], c[2])[s]
                put(b, organ(m, .13, (1, 2, 3, 4, 6), .003, .03, .4), B_ * bar + s * Q / 2, .44 * v, .3 * np.sin(s * 1.7)); put(b, filt(nz(.05), 4000, 10000) * env(n_(.05), .0004, .010), B_ * bar + s * Q / 2, .20, .4)
            for s, d in ((0, 2), (2, 2), (4, 3)): put(b, organ(c[0], d * Q, (1, 2, 3, 4, 5, 6, 8), .008, .06, 1.1), B_ * bar + s * Q, .85); put(b, organ(c[0] + 7 if s == 2 else c[0] + 12, d * Q, (1, 2, 3, 4), .008, .06, .9), B_ * bar + s * Q, .45)
            for s, f, v in ((0, 42, 1.1), (1, 60, .5), (2, 50, .9), (3, 60, .5), (4, 42, 1.1), (5, 56, .7), (6, 70, .8)): put(b, drum(f, .6), B_ * bar + s * Q, v)
            for s in (2, 6): put(b, filt(nz(.4), 260, 5600) * env(n_(.4), .001, .07), B_ * bar + s * Q, .75)
            if B_ % 2 == 0: put(b, gbell(hz(c[1]), 2.6), B_ * bar, .45, -.3)
            if B_ % 4 == 3: put(b, rumble(bar) * np.linspace(0, 1, n_(bar)) ** 2, B_ * bar, .5)
        S['boss4_drive'] = cverb(b, 1.7, .3, 5200)
    if part == 'bossc':
        for i, (c, ms) in enumerate(zip(CH, MEL)):
            for m, t, d in zip(ms, (0, 4, 7, 11), (4, 3, 4, 3)):
                d2 = d * Q + .12
                for mm, g, p in ((m - 12, .5, -.3), (m, .34, .3), (m - 24, .4, 0)): put(b, choir(mm, d2, AH, .03), (i * 14 + t) * Q, g, p)
                put(b, organ(m - 12, d2, (1, 2, 3, 4, 6, 8), .01, .08, .5), (i * 14 + t) * Q, .42, .15)
            for t, d in ((0, 2), (2, 2), (4, 3), (7, 2), (9, 2), (11, 3)):
                for j, m in enumerate((c[1], c[2], c[3], c[4])): put(b, choir(m, d * Q * .8, EE, .02), (i * 14 + t) * Q, .24, (-.6, .6, -.2, .2)[j])
        S['boss4_choir'] = cverb(b, 3.0, .5, 6000)
    if day:      # D  Bm  G  A | D  Em  G  D : the tune the first map was humming
        DC = [(38, 50, 57, 62, 66), (35, 47, 54, 62, 66), (31, 43, 55, 59, 62), (33, 45, 52, 61, 64), (38, 50, 57, 62, 69), (40, 52, 55, 59, 67), (31, 50, 55, 59, 67), (38, 50, 57, 62, 66)]
        for i, c in enumerate(DC):
            d = 2 * bar + 1.0
            for j, m in enumerate(c): put(b, organ(m, d, (1, 2), 1.2, 1.0), i * 2 * bar, .30 if j else .5, (0, -.4, .4, -.6, .6)[j])
            for m, p in ((c[2], -.4), (c[4], .4)): put(b, choir(m, d, OO, 1.2), i * 2 * bar, .26, p)
            for s in range(16): put(b, glass(hz((c[1], c[2], c[3], c[4], c[3] + 12, c[4], c[3], c[2])[s % 8] + 12), 1.8, .004), (i * 16 + s) * Q, .15 if s % 4 else .22, .5 * np.sin(s))
            put(b, gbell(hz(c[1]), 4.0), i * 2 * bar, .16, -.2)
        mel = [(0, 74, 6), (6, 78, 2), (8, 78, 4), (12, 74, 4), (16, 74, 6), (22, 71, 2), (24, 74, 8), (32, 74, 4), (36, 81, 4), (40, 79, 6), (46, 76, 2), (48, 73, 4), (52, 76, 4), (56, 76, 5), (61, 73, 3), (64, 74, 4), (68, 81, 6), (74, 86, 6), (80, 83, 6), (86, 79, 2), (88, 83, 8), (96, 81, 4), (100, 79, 4), (104, 78, 4), (108, 76, 4), (112, 74, 14)]
        for t, m, d in mel: d2 = d * Q + .4; put(b, choir(m, d2, OO, .15), t * Q, .36, -.15); put(b, choir(m - 12, d2, AH, .15), t * Q, .30, .2); put(b, glass(hz(m), 2.6, .006), t * Q, .34, .1)
        S['dawn'] = cverb(b, 3.6, .6, 6500)
    for k, x in S.items(): x = x - x.mean(1, keepdims=True); save(f'{out}/{k}.wav', sat(x / np.abs(x).max() * {'map4_pulse': 2.4, 'map4_drums': 2.2, 'boss4_drive': 2.0}.get(k, 1.4), 1).T, .8); print('MUSIC', k, round(N / SR, 2))


if __name__ == '__main__': os.makedirs(sys.argv[2], exist_ok=True); sfx(sys.argv[2]) if sys.argv[1] == 'sfx' else music(sys.argv[2], sys.argv[1])
