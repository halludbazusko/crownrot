"""Tileable pixel textures + normal maps, element colour ramps, noise. Needs numpy (Blender's python has it)."""
import numpy as np, zlib, struct, os, sys
OUT = sys.argv[1] if len(sys.argv) > 1 else 'assets/textures'; os.makedirs(OUT, exist_ok=True); N = 128
rng = np.random.default_rng(7)


def png(path, a):
    a = np.clip(np.round(a), 0, 255).astype(np.uint8); h, w = a.shape[:2]; c = 1 if a.ndim == 2 else a.shape[2]
    raw = b''.join(b'\0' + a[y].tobytes() for y in range(h)); ch = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    open(os.path.join(OUT, path), 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, {1: 0, 3: 2, 4: 6}[c], 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw, 9)) + ch(b'IEND', b''))


def noise(n, f, seed):
    """periodic value noise with quintic fade"""
    r = np.random.default_rng(seed).random((f, f)); x = np.arange(n) * f / n; i = x.astype(int); t = x - i; t = t * t * t * (t * (t * 6 - 15) + 10); j = (i + 1) % f
    a = r[np.ix_(i, i)]; b = r[np.ix_(i, j)]; c = r[np.ix_(j, i)]; d = r[np.ix_(j, j)]; tx = t[None, :]; ty = t[:, None]
    return (a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty


def fbm(n, f, seed, o=4, g=.5):
    s = 0; a = 1; t = 0
    for k in range(o): s = s + a * noise(n, min(f * 2 ** k, n), seed + k * 17); t += a; a *= g
    return s / t


def voronoi(n, k, seed, jitter=.9):
    r = np.random.default_rng(seed); g = np.stack(np.meshgrid(np.arange(k), np.arange(k), indexing='ij'), -1).reshape(-1, 2); p = (g + .5 + (r.random((k * k, 2)) - .5) * jitter) / k
    y, x = np.mgrid[0:n, 0:n] / n; d = np.stack([np.hypot((x - q[1] + .5) % 1 - .5, (y - q[0] + .5) % 1 - .5) for q in p]); o = np.argsort(d, 0)
    return np.take_along_axis(d, o[:1], 0)[0], np.take_along_axis(d, o[1:2], 0)[0], o[0]


def normal(h, s):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * s; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * s; z = np.ones_like(h); l = np.sqrt(dx * dx + dy * dy + 1)
    return np.stack([-dx / l, dy / l, z / l], -1) * 127.5 + 127.5


def post(v, levels): return np.round(v * (levels - 1)) / (levels - 1)


def ramp(v, cols):
    c = np.array([[int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in cols], float); x = np.clip(v, 0, 1) * (len(cols) - 1); i = np.minimum(x.astype(int), len(cols) - 2); f = (x - i)[..., None]
    return c[i] * (1 - f) + c[i + 1] * f


def save(name, h, cols, ns, levels=9):
    h = (h - h.min()) / (np.ptp(h) + 1e-9); png(name + '.png', ramp(post(h, levels), cols)); png(name + '_n.png', normal(h, ns))


# --- ground set
a, b, cid = voronoi(N, 9, 3); edge = np.clip((b - a) * 9 * 2.4, 0, 1); tone = np.random.default_rng(1).random(81)[cid]
save('cobble', edge ** .6 * (.62 + .38 * tone) + .16 * fbm(N, 16, 5), ['#0e1115', '#23282f', '#3b424b', '#565d64', '#757a7c', '#95958f'], 3.0)
a, b, cid = voronoi(N, 4, 9, .55); edge = np.clip((b - a) * 4 * 5, 0, 1); tone = np.random.default_rng(2).random(16)[cid]; crack = np.abs(fbm(N, 6, 77) - .5) < .012
save('flagstone', edge * (.6 + .3 * tone) + .2 * fbm(N, 12, 6) - .12 * crack, ['#0f1216', '#262b31', '#424850', '#5e636a', '#777a7a', '#8f8d86'], 3.0)
save('mud', fbm(N, 6, 21, 5, .62) + .15 * (voronoi(N, 14, 5)[0] < .018), ['#120f0e', '#231d1a', '#382f28', '#4e4336', '#655846'], 3.4)
g = fbm(N, 8, 31, 4, .6); blades = np.zeros((N, N)); r = np.random.default_rng(4)
for _ in range(900):
    x, y = r.integers(0, N, 2); L = r.integers(3, 9); s = r.choice([-1, 0, 0, 1]); v = r.random()
    for k in range(L): blades[(y - k) % N, (x + (k // 3) * s) % N] = max(blades[(y - k) % N, (x + (k // 3) * s) % N], .35 + .65 * v * k / L)
save('deadgrass', .45 * g + .7 * blades, ['#14170f', '#262b1b', '#3b4028', '#565636', '#777048', '#948a5c'], 2.2)
# --- Cursed Forest ground: leaf litter, moss, root-bound soil
r2 = np.random.default_rng(23); lf = np.zeros((N, N)); 
for _ in range(620):
    x, y = r2.integers(0, N, 2); a = r2.random() * 6.283; L = r2.uniform(3, 6); v = r2.random()
    for t in np.linspace(-1, 1, 15):
        for w in np.linspace(-1, 1, 7): hw = (1 - t * t) * L * .42; px = int(x + np.cos(a) * t * L - np.sin(a) * w * hw) % N; py = int(y + np.sin(a) * t * L + np.cos(a) * w * hw) % N; lf[py, px] = .25 + .65 * v + .12 * (abs(w) < .2)
save('leaflitter', lf * .8 + .25 * fbm(N, 8, 201), ['#14120d', '#241e16', '#372d1f', '#4a3d29', '#5f5034', '#776641'], 2.6)
save('moss', .62 * fbm(N, 12, 211, 5, .62) + .45 * np.clip(voronoi(N, 15, 212)[0] * 15, 0, 1), ['#12170c', '#212b14', '#34431c', '#4b5c27', '#677636', '#87904c'], 2.8)
rt = np.abs(fbm(N, 4, 221, 3) - .5); rt2 = np.abs(fbm(N, 6, 227, 3) - .5); save('rootsoil', np.maximum(np.clip(1 - rt * 16, 0, 1), .8 * np.clip(1 - rt2 * 18, 0, 1)) * .75 + .4 * fbm(N, 10, 223, 4), ['#110f0c', '#201a14', '#33291e', '#493a29', '#604e37', '#78664a'], 3.4)
# --- surface detail for models (luma multiplies painted colour; neutral = 128)
def detail(name, h, ns, lo=.62, hi=1.32):
    h = (h - h.min()) / np.ptp(h); png(name + '.png', post(lo + (hi - lo) * h, 24) * 128 * .92); png(name + '_n.png', normal(h, ns))
detail('d_stone', .8 * fbm(N, 7, 41, 5, .58) + .22 * np.clip(voronoi(N, 9, 8)[0] * 9, 0, 1), 1.7, .66, 1.32)
sc = np.zeros((N, N))
for _ in range(150):
    x, y = r.integers(0, N, 2); L = r.integers(4, 22); d = r.choice([1, 1, 2, -1]); v = r.choice([-1, 1]) * r.random()
    for k in range(L): sc[(y + k // max(1, abs(d))) % N, (x + k * int(np.sign(d))) % N] += v
detail('d_metal', fbm(N, 6, 51, 4, .5) + .16 * sc, 1.5, .66, 1.32)
yy, xx = np.mgrid[0:N, 0:N]; weave = .5 + .25 * (((xx // 2 + yy // 2) % 2) * 2 - 1) * (.4 + .6 * fbm(N, 8, 61)); detail('d_cloth', weave * .55 + .6 * fbm(N, 5, 62, 4), 1.6, .70, 1.24)
detail('d_bone', fbm(N, 10, 71, 5, .65) - .4 * (np.abs(fbm(N, 9, 72) - .5) < .018), 2.0, .62, 1.26)
wood = fbm(N, 4, 81, 3); st = np.sin((xx / N * 14 + wood * 3) * 2 * np.pi) * .5 + .5; detail('d_wood', .6 * st * (.5 + fbm(N, 16, 82)) + .4 * fbm(N, 8, 83), 2.6, .55, 1.3)
# --- noise atlas used by every VFX shader: R fbm, G ridged, B voronoi distance, A streaks
M = 256; f = fbm(M, 6, 91, 5); f = (f - f.min()) / np.ptp(f); ri = 1 - np.abs(fbm(M, 5, 95, 4) * 2 - 1); ri = ((ri - ri.min()) / np.ptp(ri)) ** 3; v = np.clip(voronoi(M, 10, 12)[0] * 9, 0, 1)
png('fx_noise.png', np.stack([f, ri, v, np.repeat(noise(M, 32, 99)[:1], M, 0) * .5 + .5 * fbm(M, 8, 98)], -1) * 255)
# --- element ramps, one row each, left = cold edge, right = white core
ROWS = dict(fire=['#1a0508', '#5a0f0c', '#a82410', '#e8541a', '#ff9a2e', '#ffd66b', '#fff6d0'], lightning=['#0a0d2a', '#1c2a78', '#2f5fd8', '#4fa8ff', '#9fe0ff', '#dff8ff', '#ffffff'],
            ice=['#0b1c2c', '#1c4a63', '#2f8aa8', '#63c8d8', '#a6ecee', '#dcfbf6', '#ffffff'], dark=['#05030a', '#1a0a33', '#3d1470', '#6f24b8', '#a44be8', '#d99bff', '#f8e6ff'],
            holy=['#2a1a05', '#6b4310', '#b87a1c', '#efb23c', '#ffdf7d', '#fff4c4', '#ffffff'], steel=['#12161f', '#34425c', '#6a83a6', '#a8bfdc', '#d9e6f5', '#f4faff', '#ffffff'],
            arcane=['#1a0522', '#4d0f5c', '#94208f', '#dd3fa8', '#ff7fc4', '#ffc4e4', '#fff2fb'], hostile=['#160003', '#4a0410', '#8f0a1c', '#d9152c', '#ff4a3d', '#ffb09a', '#ffffff'],
            royal=['#04121f', '#0a3450', '#0f6a8f', '#25a9cf', '#7fd8ff', '#c9f2ff', '#ffffff'], smoke=['#07070a', '#121216', '#1e1e24', '#2d2c33', '#413f45', '#5a565a', '#777173'],
            poison=['#071005', '#17330c', '#2f6614', '#5aa31f', '#93d63a', '#cff57e', '#f8ffd9'], xp=['#04181a', '#083f45', '#0d7a78', '#1fbfa6', '#63ecc4', '#bffbe2', '#ffffff'])
png('fx_ramps.png', np.concatenate([post(np.linspace(0, 1, 64), 14)[None].repeat(1, 0) * 0 + 0 for _ in ()] + [ramp(post(np.linspace(0, 1, 64), 13)[None], c) for c in ROWS.values()], 0))
B = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]); png('bayer4.png', (B + .5) / 16 * 255)
# --- Ashen Wasteland ground: drifted ash, basalt pavement, clinker, burnt brick, and the map of its seams
yy_, xx_ = np.mgrid[0:N, 0:N] / N; w1 = fbm(N, 3, 301, 3); save('ashdrift', .5 * (np.sin((yy_ * 9 + w1 * 1.6 + .25 * np.sin(xx_ * 6.283)) * 6.283) * .5 + .5) * (.35 + .65 * fbm(N, 5, 303)) + .55 * fbm(N, 14, 305, 4, .6), ['#5a5450', '#77706a', '#8f877f', '#a39a90', '#b5aca0', '#c6beb1'], 1.5)
a, b, cid = voronoi(N, 6, 311, .5); edge = np.clip((b - a) * 6 * 4.5, 0, 1); tone = np.random.default_rng(6).random(36)[cid]; save('basalt', edge * (.55 + .3 * tone) + .22 * fbm(N, 14, 313), ['#0f0d10', '#1f1c20', '#302b30', '#413a3f', '#534a4c', '#6a5f5d'], 3.0)
a, b, cid = voronoi(N, 17, 321); save('clinker', np.clip(1 - a * 17 * 1.1, 0, 1) * (.5 + .5 * np.random.default_rng(8).random(289)[cid]) + .35 * fbm(N, 9, 323), ['#1a1617', '#2b2525', '#403735', '#584b46', '#74665d', '#948578'], 3.4)
by = (yy_ * 10); row = by.astype(int); bx = (xx_ * 5 + .5 * (row % 2)) % 5; m1 = np.minimum(np.minimum(bx % 1, 1 - bx % 1) * 2.0, np.minimum(by % 1, 1 - by % 1)); tn = np.random.default_rng(9).random((10, 5))[row % 10, bx.astype(int) % 5]; save('burntbrick', np.clip(m1 * 9, 0, 1) * (.5 + .35 * tn) + .22 * fbm(N, 12, 331), ['#1b1412', '#33211d', '#4c2f27', '#653f33', '#7d5445', '#96705f'], 2.6)


def wasteland(n=512, span=184.0):
    """R: how close a seam between the plates is. G: metal that never cools. B: bare basalt. CPU and shader read the same file."""
    c = (np.arange(n) + .5) / n * span - span / 2; X, Z = np.meshgrid(c, c); wob = lambda f, s, k: (fbm(n, f, s, 3) - .5) * k; x = X + wob(10, 401, 5.5); z = Z + wob(10, 403, 5.5); cell = 10.5; r = np.random.default_rng(77); M_ = 24; jit = (r.random((M_, M_, 2)) - .5) * .85
    gx = np.floor(x / cell).astype(int); gz = np.floor(z / cell).astype(int); d1 = np.full((n, n), 1e9); d2 = np.full((n, n), 1e9); p1 = np.zeros((n, n, 2)); p2 = np.zeros((n, n, 2))
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            q = jit[(gx + i) % M_, (gz + j) % M_]; px = (gx + i + .5 + q[..., 0]) * cell; pz = (gz + j + .5 + q[..., 1]) * cell; d = np.hypot(x - px, z - pz); P = np.stack([px, pz], -1); a = d < d1; b = (~a) & (d < d2)
            d2 = np.where(a, d1, np.where(b, d, d2)); p2 = np.where(a[..., None], p1, np.where(b[..., None], P, p2)); d1 = np.where(a, d, d1); p1 = np.where(a[..., None], P, p1)
    m = (p1 + p2) / 2; v = p2 - p1; v /= np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9; e = np.abs((x - m[..., 0]) * v[..., 0] + (z - m[..., 1]) * v[..., 1])          # distance to the border between two plates
    gap = fbm(n, 9, 411, 3); seam = np.clip(1 - e / 1.9, 0, 1) * np.clip((gap - .36) * 9, 0, 1)
    pads = [(0, 40, 9), (-37, 2, 9), (38, -2, 9), (0, 22, 6)]
    for (a, b, k) in pads: seam *= np.clip((np.hypot(X - a, Z - b) - k) / 4, 0, 1)
    seam *= np.clip((66 - np.hypot(X, Z)) / 6, 0, 1); g = np.zeros((n, n)); rag = wob(26, 421, 2.2)
    def stream(P, w):
        nonlocal g
        P = np.array(P, float); Q = np.concatenate([P[i] + (P[i + 1] - P[i]) * np.linspace(0, 1, 24)[:, None] for i in range(len(P) - 1)]); ker = np.hanning(25); ker /= ker.sum(); S = np.stack([np.convolve(np.pad(Q[:, k], 12, 'edge'), ker, 'valid') for k in (0, 1)], 1); W = np.interp(np.linspace(0, 1, len(S)), np.linspace(0, 1, len(w)), w)
        for q, ww in zip(S, W): g = np.maximum(g, np.clip((ww + 1.0 - (np.hypot(X - q[0], Z - q[1]) + rag)) / 2.0, 0, 1)) if ww > .05 else g
    # two runnels from the lake with crusted fords, the ladle's spill, and pools
    stream([(-27, -40), (-29, -26), (-24, -14)], [2.0, 1.5, .9]); stream([(-22, -7), (-20, 4), (-25, 14)], [1.0, 1.5, .9]); stream([(-29, 21), (-38, 27), (-50, 26)], [.9, 1.6, 2.2])
    stream([(27, -40), (31, -28), (27, -17)], [2.0, 1.5, .9]); stream([(21, -8), (17, 4), (20, 13)], [.9, 1.5, 1.0]); stream([(26, 20), (35, 22), (48, 16)], [.9, 1.7, 2.0])
    for (a, b, k) in ((-9, 7, 2.4), (10, 33, 2.0), (-14, 47, 2.3), (46, -28, 3.0), (-52, -14, 2.8), (33, 44, 2.4), (-38, 46, 2.6), (3, -2, 1.7), (53, 32, 2.6), (12, 56, 2.0)): stream([(a - k * .5, b), (a + k * .6, b + k * .3)], [k * .75, k])
    seam = np.where(g > .05, seam * np.clip(1 - g * 2.5, 0, 1), seam); bas = np.clip((fbm(n, 12, 431, 4) - .5) * 5 + .45, 0, 1); bas = np.maximum(bas, np.clip(g * 3, 0, 1)); bas = np.maximum(bas, seam * .8)
    png('wasteland_map.png', np.stack([seam, g, bas], -1) * 255)
wasteland()
# --- Ancient Abyss: drowned pavement, the mosaic of the processional way, and the map of its cracks and inlay
vn = np.abs(fbm(N, 4, 501, 4) - .5); vn2 = np.abs(fbm(N, 7, 503, 3) - .5); save('drownstone', .80 * fbm(N, 6, 505, 5, .55) + .13 * np.clip(vn * 14, 0, 1) + .05 * np.clip(vn2 * 16, 0, 1), ['#5a5560', '#6f6a74', '#847e87', '#97919a', '#aaa4aa', '#beb8ba'], 1.7)
a, b, cid = voronoi(N, 15, 511, .35); save('mosaic', np.clip((b - a) * 15 * 3.4, 0, 1) * (.42 + .5 * np.random.default_rng(12).random(225)[cid]) + .15 * fbm(N, 12, 513), ['#1d1a24', '#38343f', '#544f5a', '#726c76', '#928b92', '#b6afb2'], 2.8)


def abyss(n=1024, span=184.0):
    """R: metres to the nearest crack, .5 is its edge. G: gold inlay. B: tone of the slab. CPU and shader read the same file."""
    c = (np.arange(n) + .5) / n * span - span / 2; X, Z = np.meshgrid(c, c); cell = 4.6; r = np.random.default_rng(91); M_ = 48; jit = (r.random((M_, M_, 2)) - .5) * .78; tone = r.random((M_, M_)); nzf = lambda f, sd, k: (fbm(n, f, sd, 3) - .5) * k
    x = X + nzf(14, 521, 1.6); z = Z + nzf(14, 523, 1.6); gx = np.floor(x / cell).astype(int); gz = np.floor(z / cell).astype(int); d1 = np.full((n, n), 1e9); d2 = d1.copy(); p1 = np.zeros((n, n, 2)); p2 = p1.copy(); tn = np.zeros((n, n))
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            q = jit[(gx + i) % M_, (gz + j) % M_]; P = np.stack([(gx + i + .5 + q[..., 0]) * cell, (gz + j + .5 + q[..., 1]) * cell], -1); d = np.hypot(x - P[..., 0], z - P[..., 1]); a = d < d1; b = (~a) & (d < d2)
            d2 = np.where(a, d1, np.where(b, d, d2)); p2 = np.where(a[..., None], p1, np.where(b[..., None], P, p2)); d1 = np.where(a, d, d1); tn = np.where(a, tone[(gx + i) % M_, (gz + j) % M_], tn); p1 = np.where(a[..., None], P, p1)
    m = (p1 + p2) / 2; v = p2 - p1; v /= np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9; e = np.abs((x - m[..., 0]) * v[..., 0] + (z - m[..., 1]) * v[..., 1])
    A = np.hypot(X, Z + 22); mid = 2.2 * np.sin(Z * .07 + .5); road = np.clip((3.4 - np.abs(X - mid)) / 1.5, 0, 1) * np.clip((Z + 6) / 6, 0, 1); calm = np.maximum(np.clip((23 - A) / 3, 0, 1), road); w = np.clip((fbm(n, 7, 531, 4) - .40) * 3.4, 0, 1) * .95 + .04; w = w * (1 - calm * .93)
    R_ = np.clip(.5 + (e - w) / 4, 0, 1); lw = .20; ln = lambda q, k=lw: np.clip(1 - np.abs(q) / k * .75, 0, 1); G = np.zeros((n, n))
    for q in (6.6, 13.2, 13.9, 19.2): G = np.maximum(G, ln(A - q))
    th = np.arctan2(X, Z + 22); G = np.maximum(G, ln(((th / (np.pi / 4)) % 1 - .5 + .5) * 0 + (np.abs(((th / (np.pi / 4) + .5) % 1) - .5) * (np.pi / 4)) * A) * (A > 6.6) * (A < 19.2)); G = np.maximum(G, ln(np.abs(((th / (np.pi / 12) + .5) % 1) - .5) * (np.pi / 12) * A, .16) * (A > 13.9) * (A < 19.2) * (A % 1.3 < .8) * .8)
    G = np.maximum(G, ln(np.abs(X - mid) - 3.0) * (Z > 0) * (Z < 63) * (np.hypot(X, Z) < 63))
    rs = np.random.default_rng(5); st = [np.array([rs.uniform(-58, 58), rs.uniform(-58, 58)]) for _ in range(150)]; st = [q for q in st if np.hypot(*q) < 58 and np.hypot(q[0], q[1] + 22) > 24]          # a sky somebody laid into the floor
    for i, q in enumerate(st):
        G = np.maximum(G, np.clip(1.2 - np.hypot(X - q[0], Z - q[1]) / (.34 + .3 * (i % 3 == 0)), 0, 1)); L_ = sorted(st, key=lambda o: np.hypot(*(o - q)))[1:3]
        for o in L_:
            d = o - q; l = np.hypot(*d); 
            if l > 13: continue
            t = np.clip(((X - q[0]) * d[0] + (Z - q[1]) * d[1]) / (l * l), .08, .92); G = np.maximum(G, ln(np.hypot(X - q[0] - d[0] * t, Z - q[1] - d[1] * t), .17) * .8)
    png('abyss_map.png', np.stack([R_, G, tn], -1) * 255)
abyss()
print('TEX ok', list(ROWS))
