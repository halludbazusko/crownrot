"""Every sound in CROWNROT, synthesised from scratch. usage: make_audio.py sfx|music <out>"""
import numpy as np, wave, sys, os
SR = 32000; rng = np.random.default_rng(3)
T = lambda d: np.arange(int(d * SR)) / SR
nz = lambda d: rng.standard_normal(int(d * SR))


def save(path, x, peak=.89):
    x = np.asarray(x, float); x = x / (np.abs(x).max() + 1e-9) * peak; ch = 1 if x.ndim == 1 else 2
    w = wave.open(path, 'wb'); w.setnchannels(ch); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes()); w.close()


def filt(x, lo=0, hi=1e9, sl=2, gains=None):
    """zero-phase spectral filter; gains: [(freq, bw, amp)] formants"""
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); g = 1 / (1 + (f / hi) ** (2 * sl))
    if lo: g = g * (f / lo) ** (2 * sl) / (1 + (f / lo) ** (2 * sl))
    if gains: g = g * (sum(a * np.exp(-((f - c) / b) ** 2) for c, b, a in gains) + .02)
    return np.fft.irfft(X * g, len(x))


def env(n, a, d, p=1.0): t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / d) ** p
def sweep(f0, f1, d, k=1.0): t = T(d); f = f0 * (f1 / f0) ** ((t / d) ** k); return np.sin(2 * np.pi * np.cumsum(f) / SR)
def fm(fc, r, i, d, dec): t = T(d); return np.sin(2 * np.pi * fc * t + i * np.exp(-t / dec) * np.sin(2 * np.pi * fc * r * t))
def sat(x, g): return np.tanh(x * g)
def mix(*p):
    n = max(int(o * SR) + len(x) for x, g, o in p); y = np.zeros(n)
    for x, g, o in p: i = int(o * SR); y[i:i + len(x)] += np.asarray(x) * g
    return y
def verb(x, d=1.2, wet=.3, hi=4500, tail=True):
    ir = nz(d) * np.exp(-T(d) * 5.5 / d); ir = filt(ir, 180, hi); ir /= np.sqrt((ir ** 2).sum()); n = len(x) + len(ir) if tail else len(x)
    m = len(x) + len(ir); y = np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(ir, m), m)[:n]; o = np.zeros(n); o[:len(x)] = x; return o + y * wet
def movebp(x, f0, f1, q=.5):
    """time-varying band-pass by overlapping grains"""
    n = len(x); g = 1024; y = np.zeros(n + g); w = np.hanning(g)
    f = np.fft.rfftfreq(g, 1 / SR)
    for i in range(0, n, g // 2): c = f0 * (f1 / f0) ** (i / n); s = np.zeros(g); k = x[i:i + g]; s[:len(k)] = k; y[i:i + g] += np.fft.irfft(np.fft.rfft(s * w) * np.exp(-((np.log2(np.maximum(f, 1) / c)) / q) ** 2), g)
    return y[:n]
def bell(f, d, parts=((.5, .5, 1.6), (1, 1, 1), (1.19, .7, .8), (1.5, .5, .6), (2, .6, .5), (2.74, .35, .3), (3.76, .22, .2), (5.1, .12, .12))): t = T(d); return sum(a * np.sin(2 * np.pi * f * r * t + r) * np.exp(-t / (d * .32 * k)) for r, a, k in parts)
def crackle(d, rate, dec=.004): x = np.zeros(int(d * SR)); i = rng.integers(0, len(x), int(rate * d)); x[i] = rng.standard_normal(len(i)) * rng.random(len(i)) ** 2 * 4; return np.convolve(x, np.exp(-T(dec * 6) / dec) * rng.standard_normal(int(dec * 6 * SR)))[:len(x)]
def voice(f, d, form, vib=.012, growl=0):
    t = T(d); ph = 2 * np.pi * np.cumsum(f * (1 + vib * np.sin(2 * np.pi * 5.2 * t)) * (1 + growl * filt(nz(d), 20, 70) * 3)) / SR; s = sum(np.sin(k * ph) / k for k in range(1, 26)); return filt(s, 40, 5000, gains=form)
AH = [(700, 180, 1), (1150, 200, .6), (2600, 400, .18)]; OO = [(320, 120, 1), (780, 160, .35), (2300, 300, .06)]


def sfx(out):
    S = {}
    for i, (a, b, d) in enumerate(((900, 3800, .20), (1100, 3000, .22), (700, 4400, .24))): x = movebp(nz(d), a, b, .55); S[f'sword_swing_{i}'] = x * np.sin(np.pi * np.linspace(0, 1, len(x))) ** 1.6 + .15 * fm(2400 + 300 * i, 1.41, 1, d, .05) * env(int(d * SR), .06, .05)
    S['sword_wave'] = verb(mix((movebp(nz(.4), 500, 5200, .5) * env(int(.4 * SR), .05, .13), 1, 0), (fm(1250, 2.76, 2.5, .5, .1) * env(int(.5 * SR), .004, .12), .16, .03)), .6, .3)
    S['great_slam'] = verb(mix((sat(sweep(120, 34, .7, .5) * env(int(.7 * SR), .002, .2), 3), 1, 0), (filt(nz(.6), 60, 900) * env(int(.6 * SR), .002, .13), .7, 0), (crackle(.8, 220) * env(int(.8 * SR), .01, .25), .5, .04)), .9, .35)
    S['hit_flesh'] = mix((filt(nz(.12), 150, 1400) * env(int(.12 * SR), .001, .025), 1, 0), (sweep(190, 70, .11) * env(int(.11 * SR), .001, .035), .8, 0))
    S['hit_metal'] = mix((filt(nz(.08), 1500, 7000) * env(int(.08 * SR), .001, .012), .8, 0), (fm(1730, 1.483, 4, .3, .05) * env(int(.3 * SR), .001, .06), .5, 0), (fm(2510, 1.7, 3, .3, .04) * env(int(.3 * SR), .001, .045), .3, 0))
    S['crit'] = mix((S['hit_metal'], .8, 0), (sat(sweep(260, 60, .22) * env(int(.22 * SR), .001, .07), 3), .8, 0), (bell(1560, .5) * .3, .5, .01))
    S['fire_cast'] = mix((movebp(nz(.42), 300, 1500, .8) * env(int(.42 * SR), .04, .12), 1, 0), (crackle(.4, 160), .3, .02), (sweep(90, 220, .25) * env(int(.25 * SR), .02, .08), .5, 0))
    S['fire_boom'] = verb(mix((sat(sweep(150, 32, .8, .45) * env(int(.8 * SR), .002, .2), 3.5), 1, 0), (movebp(nz(.9), 2400, 160, 1) * env(int(.9 * SR), .003, .22), 1.2, 0), (crackle(1.0, 130) * env(int(SR), .03, .35), .5, .05)), .9, .3)
    S['meteor_fall'] = movebp(nz(.9), 3200, 300, .35) * np.linspace(0, 1, int(.9 * SR)) ** 2 + .4 * sweep(1400, 160, .9) * np.linspace(0, 1, int(.9 * SR)) ** 2
    z = sat(crackle(.35, 900, .0015) * env(int(.35 * SR), .001, .09), 2); S['zap'] = mix((z, 1, 0), (np.sign(sweep(1900, 220, .2)) * env(int(.2 * SR), .001, .045) * (rng.random(int(.2 * SR)) > .3), .35, 0))
    S['thunder'] = verb(mix((sat(nz(.12) * env(int(.12 * SR), .0005, .03), 4), 1.1, 0), (filt(nz(1.6), 30, 260) * env(int(1.6 * SR), .01, .4) * (1 + .6 * filt(nz(1.6), 2, 9) * 20), 1.6, .02), (z, .6, 0)), 1.6, .4, 2500)
    gl = sum(bell(f, .5, ((1, 1, 1), (2.32, .5, .5), (4.25, .25, .3))) * a for f, a in ((1870, .5), (2490, .4), (3320, .3)))
    S['ice_cast'] = mix((gl * env(len(gl), .01, .12), .7, 0), (movebp(nz(.35), 2600, 6500, .5) * env(int(.35 * SR), .03, .1), .7, 0))
    S['ice_shatter'] = verb(mix(*[(bell(rng.uniform(1700, 5200), .25, ((1, 1, 1), (2.76, .4, .4))) * env(int(.25 * SR), .001, .04), rng.uniform(.2, .6), rng.random() ** 2 * .28) for _ in range(20)], (filt(nz(.3), 2500, 9000) * env(int(.3 * SR), .001, .06), .9, 0)), .7, .25, 8000)
    S['dark_cast'] = verb(mix((sweep(70, 180, .5) * env(int(.5 * SR), .12, .12), 1, 0), (voice(np.full(int(.5 * SR), 92.), .5, OO, .04, .3) * env(int(.5 * SR), .1, .15), .9, 0)), .8, .4, 2000)
    im = movebp(nz(.55), 200, 2200, .6) * np.linspace(0, 1, int(.55 * SR)) ** 3; S['dark_implode'] = verb(mix((im, 1.1, 0), (sat(sweep(95, 26, .9, .5) * env(int(.9 * SR), .003, .28), 3), 1.1, .52), (filt(nz(.4), 80, 700) * env(int(.4 * SR), .002, .1), .6, .52)), 1.1, .35, 2400)
    S['holy_cast'] = verb(mix(*[(bell(f, 1.1, ((1, 1, 1), (2, .5, .7), (3, .25, .4))) * env(int(1.1 * SR), .03, .3), .4, i * .03) for i, f in enumerate((587, 880, 1174, 1760))], (movebp(nz(.6), 900, 5000, .6) * env(int(.6 * SR), .15, .1), .3, 0)), 1.4, .5, 7000)
    S['holy_beam'] = verb(mix((S['holy_cast'][:int(.8 * SR)], .6, 0), (sat(sweep(220, 50, .6, .5) * env(int(.6 * SR), .003, .16), 2), .9, .02), (filt(nz(.5), 500, 6000) * env(int(.5 * SR), .003, .1), .5, .02)), 1.2, .4, 6000)
    S['arcane_cast'] = mix((fm(620, 1.5, 6, .3, .08) * env(int(.3 * SR), .004, .07), .7, 0), (sweep(500, 1900, .22) * env(int(.22 * SR), .01, .06), .5, 0))
    S['spectral'] = verb(mix((voice(np.linspace(300, 420, int(.4 * SR)), .4, OO, .02) * env(int(.4 * SR), .08, .1), .7, 0), (movebp(nz(.4), 800, 2600, .4) * env(int(.4 * SR), .06, .1), .7, 0)), .8, .5)
    S['die_husk'] = mix((voice(np.linspace(170, 85, int(.45 * SR)), .45, AH, .05, .5) * env(int(.45 * SR), .01, .15), 1, 0), (S['hit_flesh'], .7, 0))
    S['die_bone'] = mix(*[(filt(nz(.05), 700, 3800) * env(int(.05 * SR), .0005, .008) + fm(rng.uniform(700, 1700), 1.37, 2, .05, .01) * env(int(.05 * SR), .0005, .012), rng.uniform(.4, 1), rng.random() * .32) for _ in range(12)])
    S['die_armor'] = verb(mix((S['hit_metal'], 1, 0), (S['hit_metal'], .7, .09), (sat(sweep(160, 45, .35) * env(int(.35 * SR), .001, .1), 2), 1, 0), (fm(410, 1.41, 5, .5, .1) * env(int(.5 * SR), .001, .14), .5, .12)), .6, .25)
    S['die_ghost'] = verb(voice(np.concatenate([np.linspace(420, 640, int(.2 * SR)), np.linspace(640, 180, int(.5 * SR))]), .7, AH, .04, .2) * env(int(.7 * SR), .04, .25), 1.2, .7)
    S['die_beast'] = mix((voice(np.linspace(210, 70, int(.5 * SR)), .5, [(500, 200, 1), (1300, 300, .7)], .02, 1.2) * env(int(.5 * SR), .01, .17), 1, 0), (S['hit_flesh'], .6, 0))
    S['enemy_shot'] = mix((fm(210, .5, 7, .35, .15) * env(int(.35 * SR), .02, .1), .8, 0), (movebp(nz(.3), 1400, 400, .6) * env(int(.3 * SR), .02, .09), .7, 0))
    S['hurt'] = mix((sat(sweep(210, 48, .3) * env(int(.3 * SR), .001, .09), 4), 1, 0), (S['hit_metal'], .6, 0), (voice(np.linspace(150, 110, int(.25 * SR)), .25, AH, 0, .4) * env(int(.25 * SR), .01, .08), .7, .02))
    S['dodge'] = movebp(nz(.34), 350, 1700, .7) * np.sin(np.pi * np.linspace(0, 1, int(.34 * SR))) ** 1.3 + .2 * crackle(.34, 60)
    S['xp'] = bell(1320, .22, ((1, 1, 1), (2, .4, .6), (3.01, .15, .4))) * env(int(.22 * SR), .002, .06)
    S['heal'] = mix(*[(bell(f, .6, ((1, 1, 1), (2, .3, .5))), .5, i * .07) for i, f in enumerate((523, 659, 784))])
    ch = [(bell(f, 1.6, ((.5, .4, 1.2), (1, 1, 1), (2, .5, .7), (3, .3, .5))), .45, i * .07) for i, f in enumerate((293.7, 440, 587.3, 698.5, 880))]; S['levelup'] = verb(mix(*ch, (movebp(nz(.8), 300, 6000, .6) * np.linspace(0, 1, int(.8 * SR)) ** 2, .35, 0), (sat(sweep(110, 40, .8, .5) * env(int(.8 * SR), .002, .25), 2), .8, 0)), 1.8, .45, 7000)
    S['card_show'] = movebp(nz(.18), 700, 2600, .6) * env(int(.18 * SR), .02, .05) + .3 * sweep(160, 90, .18) * env(int(.18 * SR), .002, .05)
    S['card_hover'] = bell(880, .12, ((1, 1, 1), (2.76, .3, .4))) * env(int(.12 * SR), .002, .025) + .3 * filt(nz(.12), 1200, 5000) * env(int(.12 * SR), .001, .01)
    S['card_pick'] = verb(mix((sat(sweep(180, 50, .4) * env(int(.4 * SR), .001, .12), 3), 1, 0), (bell(587, 1.0), .5, 0), (bell(880, 1.0), .4, .05), (S['hit_metal'], .4, 0)), 1.0, .35)
    S['ui_click'] = filt(nz(.06), 500, 3500) * env(int(.06 * SR), .001, .01) + .6 * sweep(420, 180, .06) * env(int(.06 * SR), .001, .015)
    S['synergy'] = verb(mix(*[(bell(f, 1.4), .4, i * .10) for i, f in enumerate((440, 523.3, 659.3, 880))], (S['dark_cast'], .3, 0)), 1.8, .5)
    S['evolve'] = verb(mix((im, .8, 0), *[(voice(np.full(int(2 * SR), f), 2.0, AH, .012) * env(int(2 * SR), .1, .7), .32, .5) for f in (146.8, 220, 293.7, 349.2, 440)], (sat(sweep(140, 30, 1.4, .4) * env(int(1.4 * SR), .002, .4), 3), 1.1, .52), (S['levelup'], .5, .5)), 2.2, .45, 6000)
    S['bell_toll'] = verb(mix((bell(98, 5.0), 1, 0), (filt(nz(.05), 800, 4000) * env(int(.05 * SR), .001, .01), .4, 0)), 2.5, .35, 3000)
    S['elite'] = verb(mix((voice(np.linspace(75, 58, int(1.1 * SR)), 1.1, [(420, 200, 1), (1000, 300, .5)], .02, 1.2) * env(int(1.1 * SR), .15, .4), 1, 0), (bell(147, 1.6), .4, 0)), 1.4, .5, 2600)
    r = voice(np.concatenate([np.linspace(62, 96, int(.5 * SR)), np.linspace(96, 44, int(1.9 * SR))]), 2.4, [(380, 180, 1), (900, 260, .8), (2100, 500, .3)], .03, 1.6); S['boss_roar'] = verb(sat(mix((r * env(len(r), .2, .9), 1.3, 0), (filt(nz(2.4), 60, 1600) * env(int(2.4 * SR), .3, .6), .4, 0)), 2.2), 2.4, .5, 3200)
    S['boss_swing'] = movebp(nz(.6), 180, 1500, .7) * np.sin(np.pi * np.linspace(0, 1, int(.6 * SR))) ** 2 + .3 * fm(320, 1.41, 2, .6, .3) * env(int(.6 * SR), .2, .1)
    S['boss_slam'] = verb(mix((sat(sweep(110, 22, 1.4, .4) * env(int(1.4 * SR), .002, .4), 5), 1.2, 0), (filt(nz(1.2), 40, 1300) * env(int(1.2 * SR), .002, .25), 1, 0), (S['die_armor'][:int(.6 * SR)], .5, 0), (crackle(1.4, 180) * env(int(1.4 * SR), .02, .5), .5, .06)), 1.8, .4, 2600)
    S['boss_charge'] = sat(sweep(50, 210, 1.0) * np.linspace(0, 1, SR) ** 2, 2) + movebp(nz(1.0), 300, 3000, .4) * np.linspace(0, 1, SR) ** 3
    S['boss_death'] = verb(mix((S['boss_roar'][:int(2.8 * SR)], 1, 0), (S['boss_slam'], 1, 1.6), *[(bell(f, 4), .3, 1.6 + i * .2) for i, f in enumerate((98, 147, 196, 294))]), 3, .5, 4000)
    S['telegraph'] = fm(160, 2.01, 3, .5, .3) * env(int(.5 * SR), .2, .12); S['step'] = filt(nz(.09), 120, 900) * env(int(.09 * SR), .002, .018)
    S['gameover'] = verb(mix(*[(voice(np.full(int(3 * SR), f), 3.0, OO, .015) * env(int(3 * SR), .3, 1.0), .5, i * .4) for i, f in enumerate((220, 207.7, 174.6, 146.8))], (bell(73, 4), .8, 0)), 3, .5)
    # loops, crossfaded onto themselves
    def loop(x, f=.8): n = int(f * SR); w = np.linspace(0, 1, n); y = x[n:].copy(); y[-n:] = y[-n:] * np.sqrt(1 - w) + x[:n] * np.sqrt(w); return y
    d = 13; g = 1 + .7 * np.interp(np.arange(int(d * SR)), np.linspace(0, d * SR, 14), rng.random(14)); w = filt(nz(d), 90, 520, 1) * g + .35 * movebp(nz(d), 500, 800, .15) * g ** 3 * .5; S['amb_wind'] = loop(w, 1.5); S['amb_fire'] = loop(crackle(6.5, 26, .003) + .25 * filt(nz(6.5), 60, 420), .5)
    for k, x in S.items(): save(f'{out}/{k}.wav', x, .85)
    print('SFX', len(S))


# ------------------------------------------------------------------------------------------------ music
def music(out, part):
    BPM = 124; BEAT = 60 / BPM; BARS = 16; N = int(round(BARS * 4 * BEAT * SR)); L = N / SR; mid = lambda m: 440 * 2 ** ((m - 69) / 12)
    def put(buf, x, t, g=1.0, pan=0.0): i = (np.arange(len(x)) + int(t * SR)) % N; np.add.at(buf[0], i, x * g * np.sqrt((1 - pan) / 2) * 1.41); np.add.at(buf[1], i, x * g * np.sqrt((1 + pan) / 2) * 1.41)
    def cverb(b, d, wet, hi):
        o = np.zeros_like(b)
        for c in (0, 1): ir = nz(d) * np.exp(-T(d) * 5 / d); ir = filt(ir, 120, hi); ir /= np.sqrt((ir ** 2).sum()); e = np.zeros(N); np.add.at(e, np.arange(len(ir)) % N, ir); o[c] = b[c] + wet * np.fft.irfft(np.fft.rfft(b[c]) * np.fft.rfft(e), N)
        return o
    def strings(f, d, bright=1800, n=5): t = T(d); return filt(sum(((t * f * 2 ** (rng.normal(0, 5) / 1200) + rng.random()) % 1) * 2 - 1 for _ in range(n)), 60, bright, 1) / n
    ad = lambda n, a, r: np.minimum(1, np.arange(n) / (a * SR)) * np.minimum(1, (n - np.arange(n)) / (r * SR))
    # D phrygian-minor turning: Dm | Bb | Gm | A  then Dm | Eb | Gm | A(sus b9)
    CH = [(38, 50, 57, 62, 65), (34, 50, 58, 62, 65), (31, 50, 55, 58, 62), (33, 49, 57, 61, 64), (38, 50, 57, 62, 65), (39, 51, 55, 58, 63), (31, 50, 55, 58, 67), (33, 49, 57, 58, 64)]
    B = lambda: np.zeros((2, N)); S = {}
    def taiko(f=62, d=.7): return sat(sweep(f * 2.1, f, d, .25) * env(int(d * SR), .001, d * .28), 2.5) + .35 * filt(nz(d), 80, 900) * env(int(d * SR), .001, .04)
    def anvil(): return fm(930, 1.483, 5, .5, .06) * env(int(.5 * SR), .001, .07) + .4 * filt(nz(.5), 3000, 9000) * env(int(.5 * SR), .001, .02)
    def choir(m, d, form): return sum(voice(np.full(int(d * SR), mid(m) * 2 ** (c / 1200)), d, form, .010) for c in (-7, 6)) * ad(int(d * SR), .5, .6)
    if part == 'pad':
        b = B()
        for i, c in enumerate(CH):
            for j, m in enumerate(c): d = 8 * BEAT + .6; put(b, strings(mid(m), d, 900 if j else 400) * ad(int(d * SR), .7, .7), i * 8 * BEAT, .5 if j else .9, (-.5, 0, .5, -.3, .3)[j])
            put(b, choir(c[2], 8 * BEAT + .6, OO), i * 8 * BEAT, .10, -.3)
        S['map1_pad'] = cverb(b, 2.6, .55, 2600)
    if part == 'pulse':
        b = B(); pat = [1, 0, .6, .8, 0, .7, 1, .5, 0, .8, .6, 0, 1, 0, .7, .8]
        for bar in range(BARS):
            c = CH[bar // 2]
            for s in range(16):
                if pat[s]: m = c[0] + 12 + (12 if s % 8 == 6 else 0) + (c[2] - c[1] if s == 13 else 0); d = .20; put(b, sat(strings(mid(m), d, 900 + 500 * pat[s], 3) * env(int(d * SR), .004, .07), 3), (bar * 4 + s / 4) * BEAT, .5 * pat[s])
            for s in range(8): m = c[1 + (0, 2, 3, 2, 1, 3, 2, 3)[s]] + 12; put(b, strings(mid(m), .16, 2600, 3) * env(int(.16 * SR), .003, .05), (bar * 4 + s / 2) * BEAT, .30, .5 if s % 2 else -.5)
        S['map1_pulse'] = cverb(b, 1.0, .22, 3500)
    if part == 'drums':
        b = B(); P = {0: 1, 3: .5, 6: .8, 8: .35, 10: .9, 12: .6, 14: .5}
        for bar in range(BARS):
            for s, v in P.items(): put(b, taiko(58 if s in (0, 6, 10) else 88, .6), (bar * 4 + s / 4) * BEAT, v, (-.25, .25)[s % 4 // 2])
            for s in range(16): put(b, filt(nz(.05), 3500, 9000) * env(int(.05 * SR), .001, .010), (bar * 4 + s / 4) * BEAT, .22 if s % 4 == 2 else .10, .4)
            for s in (4, 12): put(b, filt(nz(.25), 300, 3500) * env(int(.25 * SR), .001, .05), (bar * 4 + s / 4) * BEAT, .75)
            if bar % 4 == 3:
                for s in range(8): put(b, taiko(80 + 8 * (s % 3), .4), (bar * 4 + 2 + s / 4) * BEAT, .3 + .08 * s, .5 - s / 8)
            if bar % 2 == 0: put(b, anvil(), (bar * 4 + 2.5) * BEAT, .22, .5)
        S['map1_drums'] = cverb(b, 1.3, .25, 3500)
    if part == 'choir':
        b = B(); mel = [(0, 74, 6), (6, 77, 2), (8, 77, 4), (12, 74, 4), (16, 74, 6), (22, 70, 2), (24, 73, 8), (32, 74, 4), (36, 81, 4), (40, 79, 6), (46, 75, 2), (48, 74, 4), (52, 79, 4), (56, 76, 5), (61, 73, 3)]
        for t, m, d in mel: put(b, choir(m - 12, d * BEAT + .5, AH), t * BEAT, .55, -.2); put(b, choir(m - 24, d * BEAT + .5, AH), t * BEAT, .45, .3); put(b, strings(mid(m), d * BEAT + .3, 3000) * ad(int((d * BEAT + .3) * SR), .25, .3), t * BEAT, .30, .1)
        S['map1_choir'] = cverb(b, 2.8, .6, 4000)
    if part == 'boss':
        b = B()
        for bar in range(BARS):
            c = CH[bar // 2]
            for s, v in {0: 1, 2: .5, 3: .8, 6: 1, 8: .6, 9: .5, 11: .9, 14: 1}.items():
                put(b, taiko(48 if v == 1 else 70, .7), (bar * 4 + s / 4) * BEAT, v * .9)
                for m in (c[0] + 12, c[0] + 19 if bar // 2 % 4 != 3 else c[0] + 18, c[0] + 24): put(b, sat(strings(mid(m), .26, 1500) * env(int(.26 * SR), .008, .10), 5), (bar * 4 + s / 4) * BEAT, .22 * v)
            for s in (4, 12): put(b, filt(nz(.3), 250, 4200) * env(int(.3 * SR), .001, .06), (bar * 4 + s / 4) * BEAT, .8); put(b, anvil(), (bar * 4 + s / 4) * BEAT, .25, .4)
            for s in range(16): put(b, strings(mid(c[1 + (s * 3) % 4] + 24), .10, 4000, 2) * env(int(.1 * SR), .002, .035), (bar * 4 + s / 4) * BEAT, .22, np.sin(s))
        S['boss_drive'] = cverb(b, 1.4, .3, 4000)
    if part == 'bossc':
        b = B()
        for i, c in enumerate(CH):
            for t, d in ((0, 3), (3, 1), (4, 2.5), (6.5, 1.5)):
                for j, m in enumerate(c[2:] + (c[2] + 12,)): put(b, choir(m, d * BEAT + .15, AH), (i * 8 + t) * BEAT, .30, (-.5, .5, 0, .2)[j])
                put(b, sat(strings(mid(c[0]), d * BEAT, 700) * ad(int(d * BEAT * SR), .04, .1), 4), (i * 8 + t) * BEAT, .30)
            if i % 2 == 0: put(b, bell(mid(50), 4), i * 8 * BEAT, .35)
        S['boss_choir'] = cverb(b, 2.4, .5, 4500)
    if part == 'menu':
        b = B()
        for i, c in enumerate(CH):
            for j, m in enumerate(c): d = 8 * BEAT + 1.2; put(b, strings(mid(m), d, 600) * ad(int(d * SR), 1.4, 1.2), i * 8 * BEAT, .4, (-.5, 0, .5, -.3, .3)[j])
            for t, k in ((0, 4), (3, 3), (5, 2)): put(b, bell(mid(c[k] + 12), 3, ((1, 1, 1), (2, .3, .5), (3, .15, .3))) * env(3 * SR, .01, .8), (i * 8 + t) * BEAT, .16, .3)
            put(b, choir(c[3], 8 * BEAT + .6, OO), i * 8 * BEAT, .16, .3)
        S['menu'] = cverb(b, 3.4, .8, 3000)
    for k, x in S.items(): x = x - x.mean(1, keepdims=True); save(f'{out}/{k}.wav', sat(x / np.abs(x).max() * 1.4, 1).T, .8); print('MUSIC', k, round(L, 2))


if __name__ == '__main__':
    os.makedirs(sys.argv[2], exist_ok=True); sfx(sys.argv[2]) if sys.argv[1] == 'sfx' else music(sys.argv[2], sys.argv[1])
