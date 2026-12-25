"""Render a bridge-preview PNG of a probe PDF (what would be printed).

Uses the real pipeline (bridge.render_page + bridge.prep_img), so the preview
is exactly what goes to the 384-dot print head.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bridge
import pymupdf
from PIL import Image

pdf = sys.argv[1]
out = sys.argv[2]
doc = pymupdf.open(pdf)
imgs = []
for page in doc:
    rows = bridge.prep_img(bridge.render_page(page))
    w = bridge.PRINTER_WIDTH
    h = len(rows)
    im = Image.new("L", (w, h), 255)
    px = im.load()
    for y, r in enumerate(rows):
        for x in range(w):
            if r[x // 8] & (1 << (x % 8)):
                px[x, y] = 0
    imgs.append(im)
doc.close()
total_h = sum(i.height for i in imgs) + 10 * (len(imgs) - 1)
strip = Image.new("L", (384, total_h), 255)
y = 0
for im in imgs:
    strip.paste(im, (0, y))
    y += im.height + 10
strip.save(out)
print("preview saved:", out, strip.size, "rows:", sum(i.height for i in imgs))
