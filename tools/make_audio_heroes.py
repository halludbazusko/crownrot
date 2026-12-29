"""The sounds of leaving the ground and of coming back to it. usage: make_audio_heroes.py <out>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_audio import *
import make_audio as A
A.rng = rng = np.random.default_rng(41); A.nz = nz = lambda d: rng.standard_normal(int(d * SR)); n_ = lambda d: int(d * SR)
S = {}
S['jump'] = mix((movebp(nz(.30), 420, 2100, .75) * np.sin(np.pi * np.linspace(0, 1, n_(.30))) ** 1.5, 1, 0), (sweep(120, 250, .12) * env(n_(.12), .004, .04), .45, 0), (filt(nz(.10), 200, 1600) * env(n_(.10), .002, .02), .5, 0))      # cloth, then air
S['land'] = mix((sat(sweep(150, 52, .20) * env(n_(.20), .001, .05), 2), 1, 0), (filt(nz(.16), 130, 1300) * env(n_(.16), .002, .035), .8, 0), (crackle(.25, 90) * env(n_(.25), .01, .06), .35, .02))      # boots, then grit
for k, x in S.items(): save(f'{sys.argv[1]}/{k}.wav', x)
print('wrote', *S)
