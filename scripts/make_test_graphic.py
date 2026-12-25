"""Create a long test graphic (384x2000 by default) for IrfanView print tests.

Usage: python scripts/make_test_graphic.py [out.png] [height]
"""
import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 384, 2000
out = r"C:\FunPrintBridge\tests\graphic_long.png"
if len(sys.argv) > 1:
    out = sys.argv[1]
if len(sys.argv) > 2:
    H = int(sys.argv[2])
img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)
try:
    font = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 20)
except Exception:
    font = ImageFont.load_default()

d.rectangle((0, 0, W - 1, 39), fill="black")
d.text((8, 8), f"LONG GRAPHIC {W}x{H}", font=font, fill="white")
for y in range(60, H, 100):
    d.line((0, y, W - 1, y), fill="black", width=2)
    d.text((8, y + 6), f"y={y}", font=font, fill="black")
d.rectangle((0, H - 40, W - 1, H - 1), fill="black")
d.text((8, H - 32), "END OF GRAPHIC", font=font, fill="white")

img.save(out)
print("saved:", out, img.size)
