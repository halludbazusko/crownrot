"""Three original faces, rendered to BMFont (.fnt + .png).
 crown  : textura capitals/lowercase written by a simulated 38-degree broad nib over hand-placed skeletons
 clerk  : hand-set bitmap serif for descriptions      numeral : engraved figures for timers and damage"""
import sys, os, math
from PIL import Image
OUT = sys.argv[1] if len(sys.argv) > 1 else 'assets/fonts'; os.makedirs(OUT, exist_ok=True)


def write(name, glyphs, line, base, space, track=1):
    """glyphs: char -> (Image L, yoffset, advance)"""
    W = 512; x = y = 1; rh = 0; pos = {}
    for c, (im, yo, ad) in glyphs.items():
        if x + im.width + 1 > W: x = 1; y += rh + 1; rh = 0
        pos[c] = (x, y); x += im.width + 1; rh = max(rh, im.height)
    H = y + rh + 1; at = Image.new('RGBA', (W, H), (255, 255, 255, 0))
    for c, (im, yo, ad) in glyphs.items(): at.paste(Image.merge('RGBA', [Image.new('L', im.size, 255)] * 3 + [im]), pos[c])
    at.save(f'{OUT}/{name}.png'); L = [f'info face="{name}" size={line} bold=0 italic=0 charset="" unicode=1 stretchH=100 smooth=0 aa=1 padding=0,0,0,0 spacing=1,1', f'common lineHeight={line} base={base} scaleW={W} scaleH={H} pages=1 packed=0', f'page id=0 file="{name}.png"', f'chars count={len(glyphs)+1}', f'char id=32 x=0 y=0 width=0 height=0 xoffset=0 yoffset=0 xadvance={space} page=0 chnl=15']
    for c, (im, yo, ad) in glyphs.items(): L.append(f'char id={ord(c)} x={pos[c][0]} y={pos[c][1]} width={im.width} height={im.height} xoffset=0 yoffset={yo} xadvance={ad+track} page=0 chnl=15')
    open(f'{OUT}/{name}.fnt', 'w').write('\n'.join(L) + '\n')


# ---------------------------------------------------------------- crown: skeletons on a grid, x 0..~6, y 0 (baseline) .. 10 (cap), x-height 6.6
D = '0.0,0.7 0.7,0'  # diamond foot helper
CAP = {
 'A': (7.2, ['0.2,0 1.2,0.6 3.0,9.0 3.9,10', '3.6,9.8 5.6,1.0 6.6,0 7.2,0.6', '1.6,3.9 5.0,3.9', '1.4,9.2 3.4,10']), 'B': (6.6, ['1.4,0.4 1.4,9.4', '0.2,8.6 1.4,9.8 4.4,9.8 5.4,8.6 5.2,6.6 3.6,5.4 1.6,5.4', '3.6,5.4 5.8,4.4 5.9,1.4 4.4,0.1 0.4,0.2']),
 'C': (6.0, ['5.6,8.4 4.6,9.8 2.2,9.6 0.9,7.6 0.9,2.4 2.4,0.2 4.4,0.2 5.8,1.6', '2.9,9.0 2.9,1.4']), 'D': (6.8, ['1.6,0.6 1.6,9.2', '0.2,8.8 1.4,9.8 4.4,9.6 6.0,7.4 6.0,2.6 4.2,0.2 0.4,0.2']),
 'E': (6.0, ['5.5,8.6 4.5,9.8 2.2,9.6 0.9,7.6 0.9,2.4 2.4,0.2 4.4,0.2 5.8,1.6', '1.2,5.2 4.8,5.2']), 'F': (5.8, ['1.6,0 1.6,8.8 2.8,9.8 4.6,9.2 5.8,9.9', '1.6,5.2 4.6,5.2', '0.4,0.6 1.6,0 2.6,0.5']),
 'G': (6.8, ['5.8,8.6 4.6,9.8 2.2,9.6 0.9,7.6 0.9,2.4 2.4,0.2 4.4,0.2 5.6,1.4 5.6,4.4', '3.4,4.8 6.6,4.8', '2.9,9.0 2.9,1.4']), 'H': (7.2, ['0.3,9.0 1.5,9.8 1.5,0.6 0.4,0', '4.6,9.4 5.7,9.8 5.7,0.8 6.8,0', '1.5,4.8 3.6,5.6 5.7,4.8']),
 'I': (3.8, ['0.3,9.0 1.6,9.8 3.4,9.2', '1.9,9.2 1.9,0.8', '0.3,0.8 1.9,0.1 3.4,0.8']), 'J': (4.6, ['0.8,9.0 2.2,9.8 4.2,9.2', '3.0,9.4 3.0,1.2 1.6,-0.8 0.2,0.2']),
 'K': (6.8, ['1.4,0.2 1.4,9.0 0.3,9.8', '5.6,9.6 4.4,8.6 1.6,5.2', '2.8,6.0 5.2,1.2 6.6,0']), 'L': (5.6, ['1.6,9.8 1.6,1.0', '0.4,8.8 1.6,9.8 2.8,9.0', '0.3,0.6 1.6,0.2 4.2,0.2 5.5,1.8']),
 'M': (9.2, ['0.2,8.8 1.5,9.8 1.5,0.6 0.4,0', '1.5,8.6 3.2,9.8 4.6,8.8 4.6,0.4', '4.6,8.6 6.4,9.8 7.7,8.6 7.7,0.8 8.8,0']), 'N': (7.0, ['0.2,8.8 1.5,9.8 1.5,0.6 0.4,0', '1.5,8.4 3.6,9.8 5.5,8.4 5.5,0.8 6.7,0']),
 'O': (6.8, ['3.2,9.9 1.0,8.0 1.0,2.0 3.2,0.1 5.6,2.0 5.6,8.0 3.2,9.9', '3.3,8.4 3.3,1.6']), 'P': (6.2, ['1.5,-0.4 1.5,9.2', '0.2,8.6 1.5,9.8 4.2,9.6 5.4,8.0 5.4,5.8 3.8,4.4 1.7,4.6']),
 'Q': (6.8, ['3.2,9.9 1.0,8.0 1.0,2.0 3.2,0.1 5.6,2.0 5.6,8.0 3.2,9.9', '3.2,2.6 5.0,0.2 6.6,-1.0']), 'R': (6.8, ['1.5,0.2 1.5,9.2', '0.2,8.6 1.5,9.8 4.2,9.6 5.3,8.2 5.1,6.2 3.4,5.2 1.7,5.2', '3.4,5.2 5.2,1.0 6.6,0']),
 'S': (5.8, ['5.2,8.6 3.8,9.8 1.8,9.4 0.9,7.8 1.6,6.2 4.4,4.2 5.2,2.4 4.2,0.4 2.0,0.1 0.4,1.6']), 'T': (6.2, ['0.2,8.4 1.4,9.6 4.6,9.2 6.0,9.9', '3.1,9.4 3.1,1.2 4.4,0.1 5.6,1.0', '1.4,8.6 1.0,4.4']),
 'U': (7.0, ['0.3,9.0 1.5,9.8 1.5,1.8 3.0,0.1 5.3,1.6', '5.4,9.8 5.4,0.8 6.6,0']), 'V': (6.8, ['0.3,9.0 1.5,9.8 1.5,3.2 3.6,0.1 5.6,3.0 5.6,8.4 4.4,9.8']), 'W': (9.2, ['0.3,9.0 1.5,9.8 1.5,2.0 2.8,0.1 4.6,1.8 4.6,9.6', '4.6,1.8 6.2,0.1 7.8,2.4 7.8,8.4 6.8,9.8']),
 'X': (6.4, ['0.4,9.2 1.6,9.6 4.8,0.6 6.0,0.2', '5.6,9.6 0.8,0.2', '1.6,5.0 4.8,5.0']), 'Y': (6.4, ['0.3,9.0 1.5,9.8 1.6,6.2 3.2,4.8 5.2,6.2', '5.2,9.8 5.2,2.0 3.6,-0.4 1.4,0.4']), 'Z': (6.0, ['0.4,8.4 1.4,9.6 5.2,9.6 0.8,0.4 4.4,0.2 5.8,1.4', '1.6,5.0 4.6,5.0'])}
LOW = {
 'a': (5.2, ['0.9,5.6 2.2,6.6 3.7,5.4 3.7,0.9 4.8,0.1', '3.7,3.8 1.8,3.4 0.9,2.2 0.9,1.0 2.0,0.1 3.7,1.3']), 'b': (5.2, ['1.1,9.8 1.1,1.1 2.4,0.1 4.1,1.2 4.1,5.2 2.8,6.6 1.1,5.4']), 'c': (4.4, ['4.0,5.4 2.7,6.6 1.0,5.3 1.0,1.3 2.4,0.1 4.0,1.2']),
 'd': (5.2, ['1.6,9.8 4.0,7.0 4.0,1.2 2.4,0.1 1.0,1.3 1.0,5.3 2.4,6.4 4.0,5.4']), 'e': (4.6, ['1.0,3.0 3.7,4.2 3.7,5.6 2.6,6.6 1.0,5.3 1.0,1.3 2.4,0.1 4.1,1.3']), 'f': (4.0, ['1.4,-0.4 1.4,8.4 2.6,9.8 3.9,8.8', '0.2,6.4 3.3,6.4']),
 'g': (5.2, ['4.0,6.6 4.0,-1.2 2.4,-2.8 0.7,-1.7', '4.0,5.4 2.5,6.6 1.0,5.3 1.0,1.3 2.4,0.1 4.0,1.3']), 'h': (5.4, ['1.1,9.8 1.1,0.7 0.3,0.0', '1.1,5.2 2.8,6.6 4.1,5.4 4.1,0.9 3.4,-1.0']), 'i': (2.8, ['0.3,5.7 1.2,6.6 1.2,0.9 2.3,0.1', '0.9,8.4 1.7,9.0']), 'j': (2.8, ['0.5,5.7 1.5,6.6 1.5,-1.2 0.2,-2.6', '1.2,8.4 2.0,9.0']),
 'k': (5.0, ['1.1,9.8 1.1,0.7 0.3,0.0', '1.1,3.6 3.4,6.4 3.5,4.8 1.9,3.8 3.6,1.0 4.7,0.1']), 'l': (2.8, ['1.2,9.8 1.2,0.9 2.4,0.1']), 'm': (8.0, ['0.2,5.7 1.1,6.6 1.1,0.7 0.4,0.1', '1.1,5.3 2.6,6.6 3.8,5.5 3.8,0.4', '3.8,5.3 5.4,6.6 6.5,5.5 6.5,0.9 7.6,0.1']), 'n': (5.4, ['0.2,5.7 1.1,6.6 1.1,0.7 0.4,0.1', '1.1,5.3 2.8,6.6 3.9,5.5 3.9,0.9 5.0,0.1']),
 'o': (5.0, ['2.5,6.6 1.0,5.3 1.0,1.3 2.5,0.1 4.0,1.4 4.0,5.4 2.5,6.6']), 'p': (5.2, ['0.2,5.7 1.1,6.6 1.1,-2.4', '1.1,5.3 2.8,6.6 4.1,5.4 4.1,1.3 2.7,0.1 1.1,1.1']), 'q': (5.2, ['4.0,6.6 4.0,-2.4', '4.0,5.4 2.5,6.6 1.0,5.3 1.0,1.3 2.4,0.1 4.0,1.3']), 'r': (4.0, ['0.2,5.7 1.2,6.6 1.2,0.9 2.2,0.1', '1.2,5.2 2.7,6.6 3.7,5.6']),
 's': (4.2, ['3.6,5.6 2.4,6.6 1.0,5.5 1.2,4.3 3.2,2.7 3.5,1.3 2.2,0.1 0.6,1.1']), 't': (3.6, ['1.3,8.4 1.3,1.1 2.4,0.1 3.4,1.0', '0.2,6.4 3.1,6.4']), 'u': (5.4, ['0.2,5.7 1.1,6.6 1.1,1.3 2.4,0.1 4.0,1.4', '4.0,6.6 4.0,0.9 5.0,0.1']), 'v': (5.0, ['0.2,5.7 1.1,6.6 1.1,1.8 2.6,0.1 4.1,1.8 4.1,5.4 3.2,6.6']),
 'w': (7.6, ['0.2,5.7 1.1,6.6 1.1,1.4 2.4,0.1 3.8,1.5 3.8,6.4', '3.8,1.5 5.2,0.1 6.6,1.8 6.6,5.4 5.8,6.6']), 'x': (4.6, ['0.4,6.2 1.4,6.4 3.2,0.4 4.4,0.2', '4.0,6.4 0.6,0.2']), 'y': (5.2, ['0.2,5.7 1.1,6.6 1.1,1.3 2.4,0.1 4.0,1.4', '4.0,6.6 4.0,-1.0 2.4,-2.6 0.8,-1.8']), 'z': (4.4, ['0.5,5.8 1.2,6.5 3.8,6.4 0.8,0.4 3.2,0.2 4.2,1.1'])}
PUN = {'.': (2.2, ['0.7,0.3 1.3,0.8']), ',': (2.2, ['0.8,0.8 1.3,0.2 0.6,-1.2']), "'": (1.8, ['0.8,9.8 0.7,8.0']), '-': (3.6, ['0.6,3.4 3.0,3.8']), ':': (2.2, ['0.7,0.6 1.3,1.1', '0.7,5.0 1.3,5.5']), '!': (2.4, ['1.2,9.8 1.1,3.0', '0.8,0.3 1.4,0.8']), '?': (4.6, ['0.6,8.6 2.0,9.8 3.8,8.4 3.4,6.4 1.9,4.6 1.9,3.0', '1.6,0.3 2.2,0.8']), '&': (6.6, ['5.8,3.6 3.4,0.1 1.2,0.6 1.0,2.8 4.0,7.6 3.0,9.8 1.6,8.2 5.6,0.4 6.4,0.2'])}
DIG = {'0': (5.4, ['2.6,9.8 1.0,8.2 1.0,1.8 2.6,0.1 4.3,1.8 4.3,8.2 2.6,9.8']), '1': (3.8, ['0.6,8.0 2.1,9.8 2.1,0.6', '0.8,0.2 3.4,0.2']), '2': (5.2, ['0.8,8.2 2.4,9.8 4.2,8.4 4.0,6.2 0.8,0.4 4.8,0.3']), '3': (5.2, ['0.8,8.8 2.4,9.8 4.0,8.4 3.8,6.2 2.2,5.2 4.3,3.8 4.2,1.4 2.4,0.1 0.7,1.2']), '4': (5.4, ['3.7,0.0 3.7,9.8 0.6,3.2 4.9,3.2']), '5': (5.2, ['4.3,9.6 1.3,9.6 1.1,5.6 3.0,6.2 4.3,4.6 4.2,1.6 2.4,0.1 0.7,1.2']), '6': (5.2, ['4.0,9.0 2.4,9.6 1.0,7.0 1.0,1.6 2.6,0.1 4.3,1.6 4.2,4.2 2.7,5.6 1.1,4.2']), '7': (5.0, ['0.6,8.6 1.4,9.6 4.5,9.6 2.2,0.2', '1.4,5.0 4.0,5.0']), '8': (5.2, ['2.6,5.4 1.0,7.0 1.2,8.8 2.6,9.8 4.0,8.8 4.1,7.0 1.0,3.4 1.1,1.4 2.6,0.1 4.2,1.4 4.2,3.6 2.6,5.4']), '9': (5.2, ['1.2,0.8 2.8,0.3 4.2,2.8 4.2,8.2 2.6,9.8 1.0,8.4 1.0,5.8 2.6,4.4 4.1,5.6'])}
SYM = {'/': (4.0, ['0.4,-0.4 3.4,10']), '+': (5.0, ['2.4,2.4 2.4,7.4', '0.4,4.9 4.6,4.9']), '%': (7.0, ['1.0,0.0 5.8,9.8', '1.6,9.6 0.7,8.2 1.6,6.8 2.5,8.2 1.6,9.6', '5.2,3.2 4.3,1.8 5.2,0.4 6.1,1.8 5.2,3.2']), 'x': (4.6, ['0.6,5.6 4.0,1.0', '4.0,5.6 0.6,1.0'])}


def pen(strokes, adv, u, nib, ang, thick, up=6):
    """sweep a nib (parallelogram) along the skeleton; returns L image and top offset"""
    pad = 2; W = int((adv + 1.0) * u) + pad * 2; H = int(14.5 * u) + pad * 2; im = Image.new('L', (W * up, H * up), 0); from PIL import ImageDraw; d = ImageDraw.Draw(im)
    dx, dy = math.cos(ang) * nib / 2, math.sin(ang) * nib / 2; tx, ty = -math.sin(ang) * thick / 2, math.cos(ang) * thick / 2
    q = [(dx + tx, dy + ty), (dx - tx, dy - ty), (-dx - tx, -dy - ty), (-dx + tx, -dy + ty)]; M = lambda x, y: (((x + .4) * u + pad) * up, ((10.6 - y) * u + pad) * up)
    from itertools import pairwise
    def hull(P):
        P = sorted(set(P)); c = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]); lo = []; hi = []
        for p in P:
            while len(lo) > 1 and c(lo[-2], lo[-1], p) <= 0: lo.pop()
            lo.append(p)
        for p in reversed(P):
            while len(hi) > 1 and c(hi[-2], hi[-1], p) <= 0: hi.pop()
            hi.append(p)
        return lo[:-1] + hi[:-1]
    for s in strokes:
        P = [tuple(map(float, p.split(','))) for p in s.split()]
        for a, b in pairwise(P): d.polygon(hull([M(p[0] + o[0], p[1] + o[1]) for p in (a, b) for o in q]), fill=255)
    return im.resize((W, H), Image.BOX).point(lambda v: 255 if v > 118 else 0), pad


def face(name, sets, size, nib, ang, thick, line, track, space, mono=None):
    u = size / 10; g = {}
    for S in sets:
        for c, (ad, st) in S.items():
            im, pad = pen(st, ad, u, nib, math.radians(ang), thick); bb = im.getbbox(); im2 = im.crop((0, bb[1], bb[2], bb[3])); g[c] = (im2, bb[1] - pad, round((mono if mono and c.isdigit() else ad) * u))
    write(name, g, line, round(10.6 * u), space, track)


face('crown_l', [CAP, LOW, PUN, DIG], 44, 1.75, 38, .42, 62, 2, 16)
face('crown_m', [CAP, LOW, PUN, DIG], 22, 1.55, 38, .50, 32, 1, 8)
face('numeral_l', [DIG, PUN, SYM], 28, 1.35, 22, .55, 38, 1, 10, 5.4); face('numeral_m', [DIG, PUN, SYM], 15, 1.40, 22, .75, 20, 1, 5, 5.3)

# ---------------------------------------------------------------- clerk: hand-set 9px serif bitmaps. rows top->bottom, 'x' = ink; 9 cap rows + 3 descender rows
def bm(s): return [r for r in s.strip('\n').split('\n')]
CL = '''
A ..xx..|..xx..|.x..x.|.x..x.|.x..x.|xxxxxx|x....x|xx..xx
B xxxx.|.x..x|.x..x|.xxx.|.x..x|.x..x|.x..x|xxxx.
C .xxxx|xx..x|x....|x....|x....|x....|xx..x|.xxx.
D xxxx..|.x..x.|.x...x|.x...x|.x...x|.x...x|.x..x.|xxxx..
E xxxxx|.x..x|.x...|.xxx.|.x...|.x...|.x..x|xxxxx
F xxxxx|.x..x|.x...|.xxx.|.x...|.x...|.x...|xxx..
G .xxxx.|xx..x.|x.....|x.....|x..xxx|x...x.|xx..x.|.xxxx.
H xx..xx|.x..x.|.x..x.|.xxxx.|.x..x.|.x..x.|.x..x.|xx..xx
I xxx|.x.|.x.|.x.|.x.|.x.|.x.|xxx
J .xxx|..x.|..x.|..x.|..x.|..x.|x.x.|xx..
K xx.xx|.x.x.|.xx..|.x...|.xx..|.x.x.|.x.x.|xx.xx
L xxx..|.x...|.x...|.x...|.x...|.x...|.x..x|xxxxx
M xx...xx|.xx.xx.|.xx.xx.|.x.x.x.|.x.x.x.|.x...x.|.x...x.|xx...xx
N xx..xx|.xx..x|.xx..x|.x.x.x|.x.x.x|.x..xx|.x..xx|xx...x
O .xxxx.|xx..xx|x....x|x....x|x....x|x....x|xx..xx|.xxxx.
P xxxx.|.x..x|.x..x|.x..x|.xxx.|.x...|.x...|xxx..
Q .xxxx.|xx..xx|x....x|x....x|x....x|x....x|xx..xx|.xxxx.|...xx.|....xx
R xxxx..|.x..x.|.x..x.|.xxx..|.xx...|.x.x..|.x..x.|xx..xx
S .xxxx|x...x|x....|.xx..|...x.|....x|x...x|xxxx.
T xxxxx|x.x.x|..x..|..x..|..x..|..x..|..x..|.xxx.
U xx..xx|.x..x.|.x..x.|.x..x.|.x..x.|.x..x.|.x..x.|..xx..
V xx..xx|.x..x.|.x..x.|.x..x.|.x..x.|..xx..|..xx..|..xx..
W xx.x.xx|.x.x.x.|.x.x.x.|.x.x.x.|.xx.xx.|.xx.xx.|..x.x..|..x.x..
X xx..xx|.x..x.|..xx..|..xx..|..xx..|..xx..|.x..x.|xx..xx
Y xx..xx|.x..x.|.x..x.|..xx..|..xx..|..xx..|..xx..|.xxxx.
Z xxxxx|x...x|...x.|..x..|..x..|.x...|x...x|xxxxx
a ||.xxx.|....x|.xxxx|x...x|x..xx|.xx.x
b xx...|.x...|.xxx.|.xx.x|.x..x|.x..x|.x..x|.xxx.
c ||.xxx|xx.x|x...|x...|xx.x|.xx.
d ..xx.|...x.|.xxx.|x..x.|x..x.|x..x.|x..x.|.xxxx
e ||.xxx.|x...x|xxxxx|x....|x...x|.xxx.
f .xx|x.x|x..|xxx|x..|x..|x..|x..
g ||.xxxx|x..x.|x..x.|.xx..|x....|.xxx.|x...x|.xxx.
h xx...|.x...|.xxx.|.xx.x|.x..x|.x..x|.x..x|xx.xx
i x.|..|xx|.x|.x|.x|.x|.x
j .x|..|xx|.x|.x|.x|.x|.x|.x|x.
k xx...|.x...|.x.xx|.x.x.|.xx..|.xx..|.x.x.|xx.xx
l xx|.x|.x|.x|.x|.x|.x|.x
m ||xxx.xx.|.xx.x.x|.x..x.x|.x..x.x|.x..x.x|xx..x.x
n ||xxxx.|.xx.x|.x..x|.x..x|.x..x|xx.xx
o ||.xxx.|xx.xx|x...x|x...x|xx.xx|.xxx.
p ||xxxx.|.xx.x|.x..x|.x..x|.xx.x|.xxx.|.x...|xxx..
q ||.xxxx|x.xx.|x..x.|x..x.|x.xx.|.xxx.|...x.|..xxx
r ||xx.x|.xxx|.x..|.x..|.x..|xxx.
s ||.xxx|x..x|.xx.|...x|x..x|xxx.
t .x.|.x.|xxx|.x.|.x.|.x.|.x.|..x
u ||xx.xx|.x..x|.x..x|.x..x|.x.xx|..xxx
v ||xx.xx|.x.x.|.x.x.|.x.x.|..x..|..x..
w ||xx.x.xx|.x.x.x.|.x.x.x.|.x.x.x.|..x.x..|..x.x..
x ||xx.xx|.x.x.|..x..|..x..|.x.x.|xx.xx
y ||xx.xx|.x.x.|.x.x.|.x.x.|..x..|..x..|.x...|xx...
z ||xxxx|x..x|..x.|.x..|x..x|xxxx
0 .xxx.|x...x|x...x|x...x|x...x|x...x|x...x|.xxx.
1 .x.|xx.|.x.|.x.|.x.|.x.|.x.|xxx
2 .xxx.|x...x|....x|...x.|..x..|.x...|x...x|xxxxx
3 .xxx.|x...x|....x|..xx.|....x|....x|x...x|.xxx.
4 ...x.|..xx.|..xx.|.x.x.|x..x.|xxxxx|...x.|..xxx
5 xxxxx|x....|x....|xxxx.|....x|....x|x...x|.xxx.
6 ..xx.|.x...|x....|xxxx.|x...x|x...x|x...x|.xxx.
7 xxxxx|x...x|....x|...x.|...x.|..x..|..x..|..x..
8 .xxx.|x...x|x...x|.xxx.|x...x|x...x|x...x|.xxx.
9 .xxx.|x...x|x...x|x...x|.xxxx|....x|...x.|.xx..
. |||||||x
, |||||||x|x
' x|x
" x.x|x.x
- |||||xxx
: |||x||||x
; |||x||||x|x
! x|x|x|x|x|x||x
? xxx.|x..x|...x|..x.|.x..|.x..||.x..
/ ...x|...x|..x.|..x.|.x..|.x..|x...|x...
( .x|x.|x.|x.|x.|x.|x.|.x
) x.|.x|.x|.x|.x|.x|.x|x.
[ xx|x.|x.|x.|x.|x.|x.|xx
] xx|.x|.x|.x|.x|.x|.x|xx
+ ||..x..|..x..|xxxxx|..x..|..x..
% xx...x|xx..x.|...x..|..x...|..x...|.x....|x..xx.|...xx.
& .xx...|x..x..|x..x..|.xx...|x.xx.x|x..xx.|x...x.|.xxx.x
> ||x...|.x..|..x.|..x.|.x..|x...
< ||...x|..x.|.x..|.x..|..x.|...x
= |||xxxx||xxxx
* |x.x|.x.|x.x
_ ||||||||xxxxx
'''
g = {}
for ln in bm(CL):
    c, r = ln[0], ln[2:].split('|'); w = max(len(x) for x in r); im = Image.new('L', (max(w, 1), len(r)), 0)
    for y, row in enumerate(r):
        for x, ch in enumerate(row):
            if ch == 'x': im.putpixel((x, y), 255)
    g[c] = (im, 2, w)
em = Image.new('L', (7, 7), 0); [em.putpixel((x, 5), 255) for x in range(7)]; g['\u2014'] = (em, 2, 7); dt = Image.new('L', (2, 6), 0); [dt.putpixel((x, y), 255) for x in (0, 1) for y in (4, 5)]; g['\u00b7'] = (dt, 2, 2)
write('clerk', g, 14, 10, 4, 1)
def sheet():
    im = Image.new('RGB', (760, 330), (24, 26, 32)); y = 8
    for n, t in (('crown_l', 'Crownrot The Hollow King'), ('crown_l', 'ABCDEFGHIJKLMNOP'), ('crown_m', 'Oathblade of the Ninth Bell QRSTUVWXYZ jkpqvxyz?'), ('numeral_l', '0123456789 09:41 x12 +35%'), ('numeral_m', '0123456789 LV 100/120'.replace('LV ', '')), ('clerk', 'Slashes loose a crescent that pierces every foe it meets. (+18% damage, "Burn") JKQZ 0123456789; fix & go?')):
        ch = {}; at = Image.open(f'{OUT}/{n}.png'); lh = 0
        for l in open(f'{OUT}/{n}.fnt'):
            kv = dict(p.split('=', 1) for p in l.split()[1:] if '=' in p)
            if l.startswith('char '): ch[int(kv['id'])] = {k: int(v) for k, v in kv.items() if k != 'chnl'}
            if l.startswith('common'): lh = int(kv['lineHeight'])
        x = 10
        for c in t:
            k = ch.get(ord(c));
            if not k: continue
            if k['width']: a = at.crop((k['x'], k['y'], k['x'] + k['width'], k['y'] + k['height'])); im.paste((226, 208, 170), (x, y + k['yoffset']), a.split()[3])
            x += k['xadvance']
        y += lh + 4
    return im
if len(sys.argv) > 2: sheet().resize((1520, 660), Image.NEAREST).save(sys.argv[2])
print('FONTS ok')
