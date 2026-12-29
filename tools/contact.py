"""Montage helper: contact.py out.png cols img..."""
import sys
from PIL import Image
o, c, fs = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
im = [Image.open(f).convert('RGB') for f in fs]; w, h = im[0].size; r = -(-len(im) // c); s = Image.new('RGB', (w * c, h * r))
for i, x in enumerate(im): s.paste(x.resize((w, h)), (i % c * w, i // c * h))
s.save(o)
